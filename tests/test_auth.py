from datetime import datetime, timedelta, timezone
from  helpers import auth_header, utc_now,register_user,register_users,login_user,get_token,create_post,react_to_post,add_comment
from security import ALGORITHM, SECRET_KEY, hash_password, verify_password
import pytest
import time

from tests.conftest import client

# =====================================================
# Test Data
# =====================================================
USER = { "email": "student@example.com", "password": "secret123"}
OLGA = { "email": "Olga@example.com", "password": "secret123"}
NICK = { "email": "Nick@example.com", "password": "secret1234"}
MARY = { "email": "Mary@example.com", "password": "secret12345"}
NESTOR = { "email": "Nestor@example.com", "password": "secret123456"}

USERS=[OLGA, NICK, MARY, NESTOR]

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
# Tests
# ---------------------------


def test_tc01_register_four_users(client):
    for user in USERS:
        registered = register_user(client, user)
        assert registered.status_code == 201
        assert set(registered.json()) == {"id", "email"}

        

def test_tc02_login_four_users_and_receive_token(client):
        for user in USERS:
            register_user(client, user)         
        for user in USERS:
            token = get_token(client, user)
            assert token is not None


def test_tc03_Olga_request_without_token_rejected(client):
    register_user(client, OLGA)
    response = client.get("/profile/me")
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}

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
    register_users(client,OLGA,NICK,MARY)
    create_post(client, get_token(client, OLGA), OLGA_POST)
    create_post(client, get_token(client, NICK), NICK_POST)
    create_post(client, get_token(client, MARY), MARY_POST) 
    # Browse posts with topic "Tech"
    token= get_token(client, OLGA)
    response = client.get("/posts", params={"topics": "Tech"}, headers= auth_header(get_token(client, OLGA)))
    assert response.status_code == 200
    posts = response.json()
    assert len(posts) == 3
    for post in posts:
        assert "Tech" in post["topics"]
        assert post["dislike_count"] == 0
        assert post["like_count"] == 0
        # if cooments are rerturned, check that they are empty pending implementation of comments







@pytest.fixture
def reaction_scenario(client):
    register_users(client,OLGA,NICK,MARY,NESTOR,)
    mary_token = get_token(client, MARY)
    nick_token = get_token(client, NICK)
    olga_token = get_token(client, OLGA)
    nestor_token = get_token(client, NESTOR)
    mary_post = create_post(client,mary_token, MARY_POST,).json()
    nick_post = create_post(client,nick_token, NICK_POST,).json()
    mary_post_id = mary_post["id"]
    nick_post_id = nick_post["id"]

    react_to_post(client,olga_token,mary_post_id,"like",)

    react_to_post( client,nick_token, mary_post_id,"like",)

    react_to_post(client,nestor_token,mary_post_id,"dislike",)

    react_to_post(client,nestor_token,nick_post_id,"like",)

    return {"mary_post_id": mary_post_id, "nick_post_id": nick_post_id}


# ---------------------------
# Tests
# -----------------------------

def test_TC08_Nick_and_Olga_like_Marys_post(client):
    #register users
    register_users(client,OLGA,NICK,MARY)

    # Mary creates a post
    post = create_post(client, get_token(client, MARY), MARY_POST)
    post_id=post.json()["id"]

    # Nick reacts to Mary's post
    response = react_to_post(client, get_token(client, NICK), post_id, "like")
    assert response.status_code == 200

    # Olga reacts to Mary's post
    response = react_to_post(client, get_token(client, OLGA), post_id, "like")
    assert response.status_code == 200


def test_TC09_Nestor_reacts_to_Nick_and_Marys_post(client):
    #register users
    register_users(client,NICK,MARY,NESTOR)

    # Mary creates a post
    post = create_post(client, get_token(client, MARY), MARY_POST)
    mary_post_id=post.json()["id"]

    # Nick creates a post
    post = create_post(client, get_token(client, NICK), NICK_POST)
    nick_post_id=post.json()["id"]

    # nestor reacts to Mary's post
    response = react_to_post(client, get_token(client, NESTOR), mary_post_id, "like")
    assert response.status_code == 200

    # Nestor reacts to Nick's post
    response = react_to_post(client, get_token(client, NESTOR), nick_post_id, "dislike")
    assert response.status_code == 200
   



def test_TC10_counts_show_mary_two_likes_one_dislike_and_nick_one_like(client,reaction_scenario):
    mary_post_id, nick_post_id = reaction_scenario["mary_post_id"], reaction_scenario["nick_post_id"]
    # create reactions needed for this scenario
    mary_response = client.get(
        f"/posts/{mary_post_id}",
        headers=auth_header(get_token(client, MARY))
    )
    assert mary_response.status_code == 200
    mary_post = mary_response.json()[0]
    assert mary_post["like_count"] == 2
    assert mary_post["dislike_count"] == 1   

    nick_response = client.get(
        f"/posts/{nick_post_id}",headers=auth_header(get_token(client, NICK)))
    assert nick_response.status_code == 200
    nick_post = nick_response.json()[0]
    assert nick_post["like_count"] == 1
    assert nick_post["dislike_count"] == 0


def test_TC11_mary_cannot_react_to_her_own_post(client):
    register_user(client, MARY)
    post = create_post(client, get_token(client, MARY), MARY_POST)
    post_id=post.json()["id"]
    response = client.put(f"/posts/{post_id}/reaction",headers=auth_header(get_token(client, MARY)),json={"value": "like"},)
    response_json = response.json()
    assert response.status_code == 403


def test_TC12_Nick_Olga_add_tw0_comments_to_Marys_post(client):
    #register users
    register_users(client,OLGA,NICK,MARY)
    # Mary creates a post
    post = create_post(client, get_token(client, MARY), MARY_POST)
    post_id=post.json()["id"]

    # Nick adds a comment to Mary's post
    response = add_comment(client, get_token(client, NICK), post_id, "Great question! Abstraction is the process of hiding implementation details and showing only the essential features of an object.")
    assert response.status_code == 201

    # Olga adds a comment to Mary's post
    response = add_comment(client, get_token(client, OLGA), post_id, "Abstraction allows us to focus on what an object does instead of how it does it.")
    assert response.status_code == 201


def test_TC13_browsing_returns_correct_reaction_comments_count(client,reaction_scenario):
    mary_post_id, nick_post_id = reaction_scenario["mary_post_id"], reaction_scenario["nick_post_id"]
    add_comment(client, get_token(client, NICK), mary_post_id, "Great question! Abstraction is the process of hiding implementation details and showing only the essential features of an object.")
    add_comment(client, get_token(client, OLGA), mary_post_id, "Abstraction allows us to focus on what an object does instead of how it does it.")
    response = client.get("/posts", params={"topics": "Tech"}, headers= auth_header(get_token(client, MARY)))
    assert response.status_code == 200
    posts = response.json()
    mary_post = next((post for post in posts if post["id"] == mary_post_id), None)
    assert mary_post["like_count"] == 2
    assert mary_post["dislike_count"] == 1
    assert len(mary_post["comments"]) == 2



def test_TC17_Marys_attempt_to_react_expiry_post_rejected(client):
    register_users(client,NICK,MARY)
    # Mary creates a post with expiry timestamp in the past
    short_lived_post_data = {
        "title": "Expired Post",
        "body": "This post has expired.",
        "topics": ["Tech"],
        "expires_at": (utc_now() + timedelta(seconds=1)).isoformat()  # Expired 10 seconds ago
    }
    post = create_post(client, get_token(client, NICK), short_lived_post_data)
    time.sleep(2)  # Wait for the post to expire
    post_id=post.json()["id"]

    # Mary attempts to react to her own expired post
    response = react_to_post(client, get_token(client, MARY), post_id, "like")
    assert response.status_code == 409

def test_TC19_search_expiredpost_sport_topic_returns_no_results(client):
    register_users(client,MARY)
    create_post(client, get_token(client, MARY), MARY_POST)
    response=client.get("/posts", params={"topics": "Sport", "status": "Expired"}, headers= auth_header(get_token(client, MARY)))
    assert response.json()==[]


   