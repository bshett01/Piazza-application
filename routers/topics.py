from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import models
import schemas
from database import get_db
from security import  get_current_user
from datetime import datetime, timezone
from utils import as_utc,utc_now,get_reaction_counts,build_post_response
router = APIRouter()


@router.get( "/topics/{topic}/most-active",
    response_model=list[schemas.PostResponse],
    status_code=200)
def get_most_active_posts(
    topic: str,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    
    # Check if topic exists
    topic_obj = (
        db.query(models.Topic).filter(models.Topic.topic_name == topic).first()
    )
    if not topic_obj:
        raise HTTPException(status_code=422,detail="Topic not found")


    # Set status to expiry if expires_at of posts is less than current time
    now = utc_now()
    db.query(models.Post).filter(models.Post.expires_at <= now,models.Post.status != "Expired").update({"status": "Expired"},synchronize_session=False)
    db.commit()

    

    try:
        # Retreive live posts for the given topic
        posts = (
            db.query(models.Post)
            .join(models.PostTopic, models.Post.id == models.PostTopic.post_id)
            .join(models.Topic, models.PostTopic.topic_id == models.Topic.id)
            .filter(models.Topic.topic_name == topic, models.Post.status == "Live").all()
        )

        if not posts:
            return []
        post_ids = [post.id for post in posts]
        reaction_counts = get_reaction_counts(post_ids, db)
      

        #choose the post with the highest number of reactions
        winner_post = max(posts, key=lambda post:( reaction_counts[post.id]["like"] + reaction_counts[post.id]["dislike"], #activity is defined as the sum of likes and dislikes
                        post.created_at,#newest timestamp
                        -post.id)  ) #lowest post id in case of tie
        return build_post_response([winner_post], db)
    except Exception as e:
        db.rollback()
        
        print(e)

        raise HTTPException(
            status_code=422,
            detail="Invalid request data"
           
        )