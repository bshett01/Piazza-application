

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError 
import models
from routers import post
import schemas
from database import get_db
from security import  get_current_user
from datetime import datetime, timezone
from utils import as_utc,utc_now,get_reaction_counts
router = APIRouter()


@router.put("/{post_id}/reaction",response_model=schemas.ReactionResponse,status_code=200)
def set_reaction(
    post_id: int,
    reaction: schemas.ReactionCreateOrUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Check post exists
    post = (
        db.query(models.Post).filter(models.Post.id == post_id).first()
    )

    if not post:
        raise HTTPException(status_code=404,detail="Post not found")

    
    # Check whether post has expired
    if as_utc(post.expires_at) <= utc_now() :
        #if status is not already expired, update it to expired
        if post.status != "Expired":
            post.status = "Expired"
            db.commit()
        raise HTTPException(
        status_code=409,
        detail="Cannot react to an expired post"
    )

    # Authors cannot react to their own posts
    if int(post.author_id) == current_user.id:
        raise HTTPException(status_code=403,detail="You cannot react to your own post")



    try:
        # Check if user already reacted to this post
        existing_reaction = (db.query(models.Reaction).filter(models.Reaction.post_id == post_id,
        models.Reaction.author_id == current_user.id,).first())

        # User has already reacted
        if existing_reaction:

            # Same reaction -> do nothing
            if existing_reaction.reaction_value == reaction.value:
                reaction_counts=get_reaction_counts([post_id],db)
                return {"message":"Reaction already exists",
                "like_count":reaction_counts[post_id]["like"],
                "dislike_count":reaction_counts[post_id]["dislike"]}
            
            # Different reaction -> update
            existing_reaction.reaction_value = reaction.value
            
        else:
            #Create new reaction
            db_reaction=models.Reaction(author_id=current_user.id,post_id=post_id,reaction_value=reaction.value)
            db.add(db_reaction)

        #Push changes to DB session before counting
        db.flush()

        db.commit()
        reaction_counts=get_reaction_counts([post_id],db)
        return {"message":"Reaction updated successfully",
                "like_count":reaction_counts[post_id]["like"],
                "dislike_count":reaction_counts[post_id]["dislike"]}
    

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=422,
            detail="Invalid request data or reaction value"
           
        )
    except Exception:
        db.rollback()
        raise