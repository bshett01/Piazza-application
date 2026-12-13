import typing
from sqlalchemy import func
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
import models
import schemas
from database import get_db
from security import  get_current_user
from utils import get_valid_topics,utc_now,build_post_response
from fastapi import Query
from collections import defaultdict
router = APIRouter()


@router.post("", response_model=schemas.PostResponse, status_code=201)
def create_post(
    post: schemas.PostCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        # get valid topics from the database
        db_topics: typing.List[models.Topic] = get_valid_topics(post.topics, db)
        #   get user details
        author=db.query(models.User).filter(models.User.id==current_user.id).first()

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
                "author":author.email,
                "title": db_post.title,
                "body": db_post.body,
                "status": db_post.status,
                "created_at": db_post.created_at,
                "expires_at": db_post.expires_at,
                "like_count": 0,
                "dislike_count": 0,
                "topics": [t.topic_name for t in db_topics],
                "comments": []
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
    topic: list[str] | None = Query(default=None),
    status: str | None =  Query(default=None),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
    ):
    valid_statuses = ["Live", "Expired"]
    try:

        #Check filters are valid
        if topic:
            valid_topics = get_valid_topics(topic, db)
        if status and status not in valid_statuses:
            raise HTTPException(
                status_code=422,
                detail=f"Invalid status: {status}. Valid statuses are: {', '.join(valid_statuses)}",
            )
        
        # Mark expired posts
        now = utc_now()

        db.query(models.Post).filter(
            models.Post.expires_at <= now,
            models.Post.status != "Expired",
        ).update(
            {"status": "Expired"},
            synchronize_session=False,
        )

        db.commit()

        # Base query
        posts_query = db.query(models.Post)

        # Filter by topics
        if topic:
            posts_query = (
                posts_query
                .join(
                    models.PostTopic,
                    models.Post.id == models.PostTopic.post_id,
                )
                .join(
                    models.Topic,
                    models.PostTopic.topic_id == models.Topic.id,
                )
                .filter(models.Topic.topic_name.in_(topic))
                .distinct()
            )

        # Filter by status
        if status:
            if status == "Live":
                posts_query = posts_query.filter(
                    models.Post.expires_at > now
                )

            elif status == "Expired":
                posts_query = posts_query.filter(
                    models.Post.expires_at <= now
                )

        posts = posts_query.all()

        return build_post_response(posts, db)

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(e)

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while retrieving posts.",
        )
                    

@router.get("/{post_id}", response_model=schemas.PostResponse,status_code=200)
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

    response= build_post_response([post], db)
    if not response:
        raise  HTTPException(status_code=422, detail="Error building response")
    return response[0] #post is extracted from list
    