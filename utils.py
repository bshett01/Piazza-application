from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timezone
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from security import  get_current_user

router = APIRouter()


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

def update_reaction_counts(db:Session,post_id:int):
    post = (
            db.query(models.Post).filter(models.Post.id == post_id).first()
         )
    post.like_count=(db.query(models.Reaction).filter(models.Reaction.post_id==post_id,models.Reaction.reaction_value=="like").count())
    post.dislike_count=(db.query(models.Reaction).filter(models.Reaction.post_id==post_id,models.Reaction.reaction_value=="dislike").count())



def utc_now():
    return datetime.now(timezone.utc)

def as_utc(dt):
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)