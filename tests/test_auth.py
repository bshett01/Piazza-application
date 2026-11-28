from datetime import datetime, timedelta, timezone
import jwt
import pytest

from security import ALGORITHM, SECRET_KEY, hash_password, verify_password


OLGA = { "email": "Olga@example.com", "password": "secret123"}
NICK = { "email": "Nick@example.com", "password": "secret1234"}
MARY = { "email": "Mary@example.com", "password": "secret12345"}
NESTOR = { "email": "Nestor@example.com", "password": "secret123456"}

USERS=[OLGA, NICK, MARY, NESTOR]

# ---------------------------
# Helper functions
# ---------------------------
def register_user(client, user):
    return client.post("/auth/register", json=user)

        
def login_user(client, user):
    return client.post("/auth/login", json=user)


def get_token(client, user):
    response = login_user(client, user)
    assert response.status_code == 200
    assert "access_token" in response.json()

    return response.json()["access_token"]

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
    login_user(client, OLGA)
    response = client.get("/profile/me")
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}





