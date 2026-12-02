from datetime import datetime, timedelta, timezone
import pytest
import models
from tests.test_auth import USERS, register_user,login_user, get_token, OLGA, NICK, MARY, NESTOR, test_tc01_register_four_users

USER = { "email": "student@example.com", "password": "secret123"}

def utc_now():
    return datetime.now(timezone.utc)

OLGA_POST= {
  "title": "Cloud computing discussion",
  "body": "What are the advantages of containers?",
  "topics": [
    "Tech"
  ],
  "expires_at": (utc_now() + timedelta(days=1)).isoformat()
}

NICK_POST= {
  "title": "Machine Learning",
  "body": "What is supervised learning?",
  "topics": [
    "Tech"
  ],
  "expires_at": (utc_now() + timedelta(days=1)).isoformat()
}
MARY_POST= {
  "title": "Object Oriented Programming",
  "body": "What is abstraction in OOP?",
  "topics": [
    "Tech"
  ],
  "expires_at": (utc_now() + timedelta(days=1)).isoformat()
}



# ---------------------------
# Helper functions
# -----------------------------

def create_post(client, token, post_data):
    response = client.post(
        "/posts",
        headers={"Authorization": f"Bearer {token}"},
        json=post_data,
    )
    assert response.status_code == 201
    return response

# ---------------------------
# Tests
# ---------------------------

def test_tc04_olga_create_techpost_with_expirytimestamp(client):
    #register Olga
    register = register_user(client, OLGA)
    assert register.status_code == 201
    #Login Olga and get token
    token = get_token(client, OLGA)
    #Create a post with expiry timestamp
    post = create_post(client, token, OLGA_POST)
    assert post.status_code == 201

def test_tc05_nick_create_techpost(client):
    #register nick
    register = register_user(client, NICK)
    assert register.status_code == 201
    #Login Nick and get token
    token = get_token(client, NICK)
    #Create a post with expiry timestamp
    post = create_post(client, token, NICK_POST)
    assert post.status_code == 201


def test_tc06_mary_create_techpost(client):
    #register mary
    register = register_user(client, MARY)
    assert register.status_code == 201
    #login mary and get token and create a post
    post=create_post(client, get_token(client, MARY), MARY_POST)
    assert post.status_code == 201
  

def test_tc07_Tech_browse_three_posts(client):
    test_tc01_register_four_users(client)
    create_post(client, get_token(client, OLGA), OLGA_POST)
    create_post(client, get_token(client, NICK), NICK_POST)
    create_post(client, get_token(client, MARY), MARY_POST) 
    # Browse posts with topic "Tech"
    token= get_token(client, OLGA)
    response = client.get("/posts", params={"topics": "Tech"}, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    posts = response.json()
    assert len(posts) == 3
    for post in posts:
        assert "Tech" in post["topics"]
        assert post["dislike_count"] == 0
        assert post["like_count"] == 0
        # if cooments are rerturned, check that they are empty pending implementation of comments