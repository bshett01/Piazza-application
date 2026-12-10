from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timezone
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from security import  get_current_user
from collections import defaultdict
from sqlalchemy import func
router = APIRouter()


def seed_topics(db:Session):
    predefined_topics=["Politics","Health","Sport","Tech"]
    for topic_name in predefined_topics:
        exists=(db.query(models.Topic).filter(models.Topic.topic_name==topic_name).first())
        if not exists:
            db.add(models.Topic(topic_name=topic_name))
    db.commit()

def get_valid_topics(
    topics: list[str],
    db: Session 
):
        #Fetch topic frpm database and check if they exist
        db_topics = db.query(models.Topic).filter(models.Topic.topic_name.in_(topics)).all()
        valid_topic_names = set()
        for topic in db_topics:
            valid_topic_names.add(topic.topic_name)
        invalid_topics = set(topics) - valid_topic_names
        if invalid_topics:
            raise HTTPException(
                status_code=422,
                detail=f"Invalid topics: {', '.join(invalid_topics)}",
            )
        return db_topics


def utc_now():
    return datetime.now(timezone.utc)

def as_utc(dt):
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)

def get_author_name(posts: list[models.Post], db: Session):
    author_ids={post.author_id for post in posts}
    users=(db.query(models.User).filter(models.User.id.in_(author_ids)).all())
    return {user.id:user.email for user in users}

def get_topics_by_post(posts: list[models.Post], db: Session):
    # Fetch topics for the posts
    post_ids = [post.id for post in posts]
    topic_rows = (
        db.query(
            models.PostTopic.post_id,
            models.Topic.topic_name,
        )
        .join(
            models.Topic,
            models.Topic.id == models.PostTopic.topic_id,
        )
        .filter(models.PostTopic.post_id.in_(post_ids))
        .all()
    )

    topics_by_post = defaultdict(list)
    #build a dictionary or lookup table with post_id as key and list of topic names as value
    for post_id, topic_name in topic_rows:
        topics_by_post[post_id].append(topic_name)

    return topics_by_post



def get_comments_by_post(post_ids: list[int], db: Session):
    # Fetch comments
    comment_rows = (
        db.query(
            models.Comment.post_id,
            models.Comment.comment,
        )
        .filter(models.Comment.post_id.in_(post_ids))
        .all()
    )

    comments_by_post = defaultdict(list)
    #Build a dictionary or lookup table with post_id as key and list of comments as value
    for post_id, comment in comment_rows:
        comments_by_post[post_id].append(comment)

    return comments_by_post



def get_reaction_counts(post_ids: list[int], db: Session):
    
    # Fetch reactions
    reaction_rows = (
        db.query(
            models.Reaction.post_id,
            models.Reaction.reaction_value,
            func.count().label("count"),
        )
        .filter(models.Reaction.post_id.in_(post_ids))
        .group_by(
            models.Reaction.post_id,
            models.Reaction.reaction_value,
        )
        .all()
    )

    reaction_counts = defaultdict(
        lambda: {"like": 0, "dislike": 0}
    )

    for post_id, reaction_value, count in reaction_rows:
        reaction_counts[post_id][reaction_value] = count
    return reaction_counts


def build_post_response(posts: list[models.Post], db: Session):
    if not posts:
        return []
# Get post ids
    post_ids = [post.id for post in posts]

    topics_by_post = get_topics_by_post(posts, db)

    comments_by_post = get_comments_by_post(post_ids, db)

    reaction_counts = get_reaction_counts(post_ids, db)

    author_email=get_author_name(posts,db)

    result = []

    for post in posts:
        result.append(
            {
                "id": post.id,
                "author":author_email.get(post.author_id),
                "title": post.title,
                "body": post.body,
                "status": post.status,
                "created_at": post.created_at,
                "expires_at": post.expires_at,
                "like_count": reaction_counts[post.id]["like"],
                "dislike_count": reaction_counts[post.id]["dislike"],
                "topics": topics_by_post[post.id],
                "comments": comments_by_post[post.id],
            }
        )

    return result