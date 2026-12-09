

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import models
import schemas
from database import get_db
from security import  get_current_user
from datetime import datetime, timezone
from utils import as_utc,utc_now
router = APIRouter()


@router.post("/{post_id}/comment",response_model=schemas.CommentResponse,status_code=201)
def add_comment(
    post_id: int,
    comment: schemas.CommentCreate,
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
        detail="Cannot comment on an expired post"
    )

    try:

        # Create a new comment
        db_comment = models.Comment(post_id=post_id, author_id=current_user.id, comment=comment.comment)
        db.add(db_comment)
        db.commit()
        db.refresh(db_comment)
        return db_comment

    except Exception as e:
        db.rollback()
        
        print(e)

        raise HTTPException(
            status_code=422,
            detail="Invalid request data"
           
        )