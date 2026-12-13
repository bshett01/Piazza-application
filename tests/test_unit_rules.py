from datetime import timedelta
from unittest.mock import patch

from fastapi import HTTPException
import pytest
from  helpers import utc_now,register_users,get_token,create_post,react_to_post
from security import hash_password
from tests.conftest import client
import models
from routers.reaction import set_reaction
from routers.topics import get_most_active_posts
import schemas
# ----------------------------------------------
# Expiry boundary testing
# ----------------------------------------------

def test_U1_Marys_attempt_to_react_one_second_before_expiry(db_session):
    #Create user 
    nestor=models.User(email="nestor@test.com",
                       hashed_password=hash_password("Password123"))
    mary=models.User(email="mary@test.com",
                       hashed_password=hash_password("Password123"))
    db_session.add_all([nestor,mary])
    db_session.commit()
    db_session.refresh(nestor)
    db_session.refresh(mary)

    expiry_time = utc_now() + timedelta(hours=1)
   #Get the seeded health topic
    health_topic=(db_session.query(models.Topic).filter(models.Topic.topic_name=="Health").first())
    post=models.Post(
        title="Health Post",
        body="Test",
        expires_at=expiry_time,
        author_id=nestor.id,
    )
    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)
    #Link post to health topic
    post_topic = models.PostTopic(
    post_id=post.id,
    topic_id=health_topic.id)
    db_session.add(post_topic)
    db_session.commit()
    with patch("routers.reaction.utc_now",return_value=expiry_time - timedelta(seconds=1)):
        result=set_reaction(post_id=post.id,
                reaction=schemas.ReactionCreateOrUpdate(value="like"),
                current_user=mary,
                db=db_session)
    assert result["like_count"]==1



def test_U2_Marys_attempt_to_react_one_second_after_expiry(db_session):
    #Create user 
    nestor=models.User(email="nestor@test.com",
                       hashed_password=hash_password("Password123"))
    mary=models.User(email="mary@test.com",
                       hashed_password=hash_password("Password123"))
    db_session.add_all([nestor,mary])
    db_session.commit()
    db_session.refresh(nestor)
    db_session.refresh(mary)

    expiry_time = utc_now() + timedelta(hours=1)
   #Get the seeded health topic
    health_topic=(db_session.query(models.Topic).filter(models.Topic.topic_name=="Health").first())
    post=models.Post(
        title="Health Post",
        body="Test",
        expires_at=expiry_time,
        author_id=nestor.id,
    )
    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)
    #Link post to health topic
    post_topic = models.PostTopic(
    post_id=post.id,
    topic_id=health_topic.id)
    db_session.add(post_topic)
    db_session.commit()
    with patch("routers.reaction.utc_now",return_value=expiry_time + timedelta(seconds=1)):
        with pytest.raises(HTTPException) as exc_info:#
            set_reaction(post_id=post.id,
                reaction=schemas.ReactionCreateOrUpdate(value="like"),
                current_user=mary,
                db=db_session)
    assert exc_info.value.status_code==409
    assert exc_info.value.detail=="Cannot react to an expired post"

def test_U3_Marys_attempt_to_react_at_expiry(db_session):
    #Create user 
    nestor=models.User(email="nestor@test.com",
                       hashed_password=hash_password("Password123"))
    mary=models.User(email="mary@test.com",
                       hashed_password=hash_password("Password123"))
    db_session.add_all([nestor,mary])
    db_session.commit()
    db_session.refresh(nestor)
    db_session.refresh(mary)

    expiry_time = utc_now() + timedelta(hours=1)
   #Get the seeded health topic
    health_topic=(db_session.query(models.Topic).filter(models.Topic.topic_name=="Health").first())
    post=models.Post(
        title="Health Post",
        body="Test",
        expires_at=expiry_time,
        author_id=nestor.id,
    )
    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)
    #Link post to health topic
    post_topic = models.PostTopic(
    post_id=post.id,
    topic_id=health_topic.id)
    db_session.add(post_topic)
    db_session.commit()
    with patch("routers.reaction.utc_now",return_value=expiry_time):
        with pytest.raises(HTTPException) as exc_info:#
            set_reaction(post_id=post.id,
                reaction=schemas.ReactionCreateOrUpdate(value="like"),
                current_user=mary,
                db=db_session)
    assert exc_info.value.status_code==409
    assert exc_info.value.detail=="Cannot react to an expired post"

def test_U4_reaction_transition_like_to_dislike(db_session):
    #Create user 
    nestor=models.User(email="nestor@test.com",
                       hashed_password=hash_password("Password123"))
    mary=models.User(email="mary@test.com",
                       hashed_password=hash_password("Password123"))
    db_session.add_all([nestor,mary])
    db_session.commit()
    db_session.refresh(nestor)
    db_session.refresh(mary)

    expiry_time = utc_now() + timedelta(hours=1)
   #Get the seeded health topic
    health_topic=(db_session.query(models.Topic).filter(models.Topic.topic_name=="Health").first())
    #create post
    post=models.Post(
        title="Health Post",
        body="Test",
        expires_at=utc_now() + timedelta(hours=1),
        author_id=nestor.id,
       
    )
    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)
    #Link post to health topic
    post_topic = models.PostTopic(
    post_id=post.id,
    topic_id=health_topic.id)
    db_session.add(post_topic)
    db_session.commit()
    #initial LIKE
    set_reaction(post_id=post.id,
                reaction=schemas.ReactionCreateOrUpdate(value="like"),
                current_user=mary,
                db=db_session)
    #Change to DISLIKE
    result=set_reaction(post_id=post.id,
                    reaction=schemas.ReactionCreateOrUpdate(value="dislike"),
                    current_user=mary,
                    db=db_session)
    #verify counts
    assert result["like_count"]==0
    assert result["dislike_count"]==1



def test_U5_highest_activity_post_ranks_first(db_session):
    #Create user 
    nestor=models.User(email="nestor@test.com",
                       hashed_password=hash_password("Password123"))
    mary=models.User(email="mary@test.com",
                       hashed_password=hash_password("Password123"))
    db_session.add_all([nestor,mary])
    db_session.commit()
    db_session.refresh(nestor)
    db_session.refresh(mary)

    expiry_time = utc_now() + timedelta(hours=1)
   #Get the seeded health topic
    health_topic=(db_session.query(models.Topic).filter(models.Topic.topic_name=="Health").first())

    #create post 1
    post1=models.Post(
        title="Health Post",
        body="Test",
        expires_at=utc_now() + timedelta(hours=1),
        author_id=nestor.id,
       
    )

    #create post 2
    post2=models.Post(
        title="Health Post",
        body="Test",
        expires_at=utc_now() + timedelta(hours=1),
        author_id=nestor.id,
       
    )
    db_session.add_all([post1,post2])
    db_session.commit()

    #Link post to health topic
    db_session.add_all([models.PostTopic(
    post_id=post1.id,
    topic_id=health_topic.id),
    models.PostTopic(
    post_id=post2.id,
    topic_id=health_topic.id)])
    db_session.commit()
    #Post 1 gets more activity
    db_session.add_all([models.Comment(post_id=post1.id,
                                       author_id=nestor.id,
                                       body="comment"),
    models.Reaction(post_id=post1.id,
                     author_id=nestor.id,
                    reaction_value="like")])

#Post 2 gets less activity
    db_session.add(
    models.Reaction(post_id=post2.id,
                     author_id=mary.id,
                    reaction_value="like"))
    db_session.commit()
    result=get_most_active_posts(topic="Health",current_user=mary.id,db=db_session)
    assert result[0]["id"]==post1.id




