from datetime import datetime, timedelta, timezone
import token
from xmlrpc import client
import jwt
import pytest
from routers.auth import login
from security import ALGORITHM, SECRET_KEY, hash_password, verify_password
from tests.test_post import create_post, OLGA_POST, NICK_POST, MARY_POST
from tests.test_auth import register_user,login_user, get_token, OLGA, NICK, MARY, NESTOR   



# ---------------------------
# Helper functions
# -----------------------------

def react_to_post(client, token, post_id, reaction_value):
    response = client.put(
        f"/posts/{post_id}/reaction",
        headers={"Authorization": f"Bearer {token}"},
        json={"value": reaction_value},
    )
    assert response.status_code == 200
    return response


# ---------------------------
# Tests
# -----------------------------

def test_TC08_Nick_and_Olga_like_Marys_post(client):
    #register users
    for user in [OLGA, NICK, MARY]:
        register = client.post("/auth/register", json=user)
        assert register.status_code == 201

    # Get tokens for each user
    olga_token = get_token(client, OLGA)
    nick_token = get_token(client, NICK)
    mary_token = get_token(client, MARY)

    # Mary creates a post
    post = create_post(client, mary_token, MARY_POST)
    post_id=post.json()["id"]

    # Nick reacts to Mary's post
    response = react_to_post(client, nick_token, post_id, "like")
    assert response.status_code == 200

    # Olga reacts to Mary's post
    response = react_to_post(client, olga_token, post_id, "like")
    assert response.status_code == 200


def test_TC09_Nestor_reacts_to_Nick_and_Marys_post(client):
    #register users
    for user in [ NICK, MARY, NESTOR]:
        register = client.post("/auth/register", json=user)
        assert register.status_code == 201

    # Get tokens for each user
    nick_token = get_token(client, NICK)
    mary_token = get_token(client, MARY)
    nestor_token = get_token(client, NESTOR)

    # Mary creates a post
    post = create_post(client, mary_token, MARY_POST)
    mary_post_id=post.json()["id"]

    # Nick creates a post
    post = create_post(client, nick_token, NICK_POST)
    nick_post_id=post.json()["id"]

    # nestor reacts to Mary's post
    response = react_to_post(client, nestor_token, mary_post_id, "like")
    assert response.status_code == 200

    # Nestor reacts to Nick's post
    response = react_to_post(client, nestor_token, nick_post_id, "dislike")
    assert response.status_code == 200




