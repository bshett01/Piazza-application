from time import timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
import models
import schemas
from database import get_db
from security import  get_current_user
from datetime import datetime, timezone
from utils import get_valid_topics,utc_now
from fastapi import Query
router = APIRouter()


@router.post("", response_model=schemas.PostResponse, status_code=201)
def create_post(
    post: schemas.PostCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        # get valid topics from the database
        db_topics: List[models.Topic] = get_valid_topics(post.topics, db)
        # Create Post
        db_post = models.Post(
            author_id=current_user.id,
            title=post.title,
            body=post.body,
            status="Live",
            created_at=utc_now(),
            expires_at=post.expires_at,
        )
        db.add(db_post)
        db.flush()  # generates post ID without committing
    #Insert topic details to postopic table
        for db_topic in db_topics:
            db.add(
                models.PostTopic(
                    post_id=db_post.id,
                    topic_id=db_topic.id
                )
            )

        db.commit()
        db.refresh(db_post)
# Return the post details along with the associated topics
        return {"id": db_post.id,
                "title": db_post.title,
                "body": db_post.body,
                "status": db_post.status,
                "created_at": db_post.created_at,
                "expires_at": db_post.expires_at,
                "like_count": db_post.like_count,
                "dislike_count": db_post.dislike_count,
                "topics": [t.topic_name for t in db_topics]
                }

    except HTTPException:
        raise

    except IntegrityError as e:
        db.rollback()
        print(e)

        raise HTTPException(
            status_code=409,
            detail="Failed to create post due to a database integrity error.",
        )

    except Exception as e:
        db.rollback()
        print(e)

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while creating the post."
        )

	
	
@router.get("", response_model=list[schemas.PostResponse],status_code=200)
def get_posts(
    topics: list[str] | None = Query(default=None),
    status: str | None =  Query(default=None),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = []

    # Set status to expiry if expires_at of posts is less than current time
    now = utc_now()
    db.query(models.Post).filter(models.Post.expires_at <= now,models.Post.status != "Expired").update({"status": "Expired"},synchronize_session=False)
    db.commit()

    # Join Post, PostTopic, and Topic tables to filter posts by topics
    posts = db.query(models.Post)
    if topics:
        posts = (
            posts
            .join(
                models.PostTopic,
                models.Post.id == models.PostTopic.post_id,
            )
            .join(
                models.Topic,
                models.PostTopic.topic_id == models.Topic.id,
            )
            .filter(models.Topic.topic_name.in_(topics))
        )
    now=utc_now()
    if status and status.lower()=="active":
        posts=posts.filter(models.Post.expires_at>now)

    if status and status.lower()=="expired":
            posts=posts.filter(models.Post.expires_at<=now)

    for post in posts.all():
        db_topics = ( db.query(models.Topic)
            .join(models.PostTopic, models.Topic.id == models.PostTopic.topic_id)
            .filter(models.PostTopic.post_id == post.id)
            .all()
        )
        result.append({"id": post.id, 
                       "title": post.title, 
                        "body": post.body,
                        "status": post.status,
                        "created_at": post.created_at,
                        "expires_at": post.expires_at, 
                        "like_count": post.like_count, 
                        "dislike_count": post.dislike_count, 
                        "topics": [t.topic_name for t in db_topics]
                       })
    return result




@router.get("/{post_id}", response_model=list[schemas.PostResponse],status_code=200)
def get_post(
    post_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = []

    # Set status to expiry if expires_at of posts is less than current time
    now = utc_now()
    db.query(models.Post).filter(models.Post.expires_at <= now,models.Post.status != "Expired").update({"status": "Expired"},synchronize_session=False)
    db.commit()


    post = (
        db.query(models.Post)
        .filter(models.Post.id == post_id)
        .first()
    )

    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    # Join Post, PostTopic, and Topic tables to filter posts by topics
    db_topics = ( db.query(models.Topic)
            .join(models.PostTopic, models.Topic.id == models.PostTopic.topic_id)
            .filter(models.PostTopic.post_id == post.id)
            .all()
        )
    result.append({"id": post.id, 
                       "title": post.title, 
                        "body": post.body,
                        "status": post.status,
                        "created_at": post.created_at,
                        "expires_at": post.expires_at, 
                        "like_count": post.like_count, 
                        "dislike_count": post.dislike_count, 
                        "topics": [t.topic_name for t in db_topics]
                       })
    return result