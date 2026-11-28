from datetime import datetime, timedelta, timezone
import pytest
from tests.test_auth import register_user,login_user, get_token, OLGA, NICK, MARY, NESTOR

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

def test_tc04_olga_techpost_with_expirytimestamp(client):
    register = register_user(client, OLGA)
    assert register.status_code == 201
    token = get_token(client, OLGA)
    post = create_post(client, token, OLGA_POST)
    return post

def test_tc05_nick_techpost(client):
    register = register_user(client, NICK)
    assert register.status_code == 201
    token = get_token(client, NICK)
    post = create_post(client, token, NICK_POST)
    return post


def test_tc05_mary_techpost(client):
    register = register_user(client, MARY)
    assert register.status_code == 201
    token = get_token(client, MARY)
    post = create_post(client, token, MARY_POST)
    return post