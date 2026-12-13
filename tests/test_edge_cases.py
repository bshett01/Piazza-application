from datetime import datetime, timedelta, timezone
from unittest.mock import patch
from fastapi.testclient import TestClient
from  helpers import auth_header, utc_now,register_user,register_users,login_user,get_token,create_post,react_to_post,add_comment,mary_post,nick_post
from security import ALGORITHM, SECRET_KEY
import jwt
from tests.conftest import client
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from application import create_app
from database import get_db
# =====================================================
# Test Data
# =====================================================
USER = { "email": "student@example.com", "password": "secret123"}
OLGA = { "email": "Olga@example.com", "password": "secret123"}
NICK = { "email": "Nick@example.com", "password": "secret1234"}
MARY = { "email": "Mary@example.com", "password": "secret12345"}
NESTOR = { "email": "Nestor@example.com", "password": "secret123456"}

USERS=[OLGA, NICK, MARY, NESTOR]


# ---------------------------
# Tests related to Authentication
# ---------------------------

def test_TC21_duplicate_registration_rejected(client: TestClient):
    response1 = register_user(client, MARY)
    response2 = register_user(client, MARY)

    assert response1.status_code == 201
    assert response2.status_code == 409


def test_TC22_incorrect_login_rejected(client: TestClient):
    register_user(client, MARY)

    response = login_user(
        client, NICK
    )
    assert response.status_code == 401

def test_TC23_invalid_token_rejected(client: TestClient):
    response = client.get(
        "/profile/me",
        headers={"Authorization": "Bearer invalidtoken"}
    )
    assert response.status_code == 401

def test_TC24_expired_token_rejected(client: TestClient):
    expired_token=jwt.encode(
                            {"sub":"mary@example.com",
                            "exp":datetime.now(timezone.utc)-timedelta(minutes=1)},SECRET_KEY,algorithm=ALGORITHM)
    response = client.get(
            "/profile/me",
            headers={"Authorization": f"Bearer {expired_token}"}
        )
    assert response.status_code==401


# ----------------------------------------------
# Tests related to Resource validation
# ----------------------------------------------


def test_TC025_react_to_nonexistent_post(client: TestClient):
    register_users(client,MARY)
    response = react_to_post(
        client,
        get_token(client, MARY),
        99,
        "like"
    )

    assert response.status_code == 404


def test_TC26_comment_to_nonexistent_post(client: TestClient):
    register_users(client,MARY)
    response = add_comment(
        client,
        get_token(client, MARY),
        99,
        "like"
    )

    assert response.status_code == 404

def test_TC027_unknown_topic(client: TestClient):
    register_users(client,MARY)
    response = client.get(
    "/posts",
    params={"topic": "Unknown"},
    headers=auth_header(get_token(client, MARY))
)
    assert response.status_code==422
    assert response.json()["detail"]=="Invalid topics: Unknown"




# ----------------------------------------------
# Tests related to Input validation
# ----------------------------------------------

def test_TC28_empty_comment_rejected(client: TestClient):

    register_users(client, MARY, NICK)
     # Mary creates a post
    post = create_post(client,get_token(client, MARY),mary_post())
    post_id = post.json()["id"]
    # Nick tries to add an empty comment
    response = add_comment(client,get_token(client, NICK),post_id,"")
    assert response.status_code == 422



def test_TC29_Invalid_reaction_value(client: TestClient):

    register_users(client, MARY, NICK)
     # Mary creates a post
    post = create_post(client,get_token(client, MARY),mary_post())
    post_id = post.json()["id"]
    # Nick tries to add an empty comment
    response = react_to_post( client,
        get_token(client,NICK),
        post_id,
        "wow",)
    assert response.status_code == 422

def test_TC30_repeated_same_reaction(client: TestClient):
    register_users(client, MARY, NICK)
     # Mary creates a post
    post = create_post(client,get_token(client, MARY),mary_post())
    post_id = post.json()["id"]
    react_to_post( client,
        get_token(client,NICK),
        post_id,
        "like",)

    response=react_to_post( client,
            get_token(client,NICK),
            post_id,
            "like",)
    assert response.json()["like_count"]==1
    assert response.json()["dislike_count"]==0




def test_TC31_switched_reaction(client: TestClient):
    register_users(client, MARY, NICK)
     # Mary creates a post
    post = create_post(client,get_token(client, MARY),mary_post())
    post_id = post.json()["id"]
    react_to_post( client,
        get_token(client,NICK),
        post_id,
        "like",)

    response=react_to_post( client,
            get_token(client,NICK),
            post_id,
            "dislike",)

    assert response.json()["like_count"]==0
    assert response.json()["dislike_count"]==1



def test_TC32_mulitple_topic_post_found_in_both_topics(client: TestClient):
    register_users(client, MARY)
    post_data= {
        "title": "Health and Tech Post",
        "body": "Biomarkers",
        "topics": ["Tech","Health"],
        "expires_at": (utc_now() + timedelta(seconds=2)).isoformat()  
    }
     # Mary creates a post
    post = create_post(client,get_token(client, MARY),post_data)
    post_id = post.json()["id"]

    post_tech=client.get("/posts", params={"topic":[ "Tech"] }, headers= auth_header(get_token(client, MARY))).json()
    post_Health=client.get("/posts", params={"topic":[ "Health"] }, headers= auth_header(get_token(client, MARY))).json()

    assert len(post_tech)==1
    assert len(post_Health)==1


def test_TC33_most_active_tie_return_new_post(client: TestClient):
    register_users(client, MARY,NICK)
    base_time=utc_now()
    with patch("routers.post.utc_now",return_value=base_time):
     # Mary creates a post
        post = create_post(client,get_token(client, MARY),mary_post())
    mary_post_id = post.json()["id"]
    react_to_post( client,
        get_token(client,NICK),
        mary_post_id,
        "like",)
    with patch("routers.post.utc_now",return_value=base_time+ timedelta(seconds=1)):
     #Nick create new post which is latest
        post = create_post(client,get_token(client, NICK),nick_post())
    nick_post_id = post.json()["id"]
    #Mary react to Nick post
    react_to_post( client,get_token(client,MARY),nick_post_id,"like",)
    # Retrieve the most active post
    response=client.get("/topics/Tech/most-active",headers=auth_header(get_token(client,MARY)))
    assert response.status_code==200
    posts=response.json()[0]
    # nick post is latest hence should win
    assert nick_post_id==posts["id"]


def test_TC34_no_live_posts_returns_empty_ranking(client: TestClient):
    register_users(client,MARY)
    response=client.get("/topics/Tech/most-active",headers=auth_header(get_token(client,MARY)))
    assert response.status_code==200
    assert response.json()==[]







# ----------------------------------------------
# Persistance testing
# ----------------------------------------------



def test_TC21_data_survives_restart_persistance(tmp_path):
    #Create temporary SQLite database file
    db_file = tmp_path / "piazza-test.db"
    #Create first application instance using database file
    engine = create_engine(
        f"sqlite:///{db_file}",
        connect_args={"check_same_thread": False},
    )
    sessions = sessionmaker(bind=engine)
    app = create_app(engine)
    # Override dependency so tests use the temporary database
    def override_db():
        with sessions() as session:
            yield session

    app.dependency_overrides[get_db] = override_db
    client1=TestClient(app)

    #Create test data
    register_user(client1,MARY)
    token=get_token(client1,MARY)
    response=create_post(client1,token,mary_post())
    post_id=response.json()["id"]
    #Simulate application shutdown
    client1.close()
    engine.dispose()

    #Restart application same DB file

    engine2 = create_engine(
            f"sqlite:///{db_file}",
            connect_args={"check_same_thread": False},
        )
    session2 = sessionmaker(bind=engine2)
    app2 = create_app(engine2)

    #Override dependency for the restarted application
    def override_db2():
            with session2() as session:
                yield session
    
    app2.dependency_overrides[get_db] = override_db2
    client2=TestClient(app2)

    #Verify previously created data still exists
    token=get_token(client2,MARY)
    response=client2.get(f"/posts/{post_id}",headers=auth_header(token))
    assert response.status_code==200
    assert response.json()["id"]==post_id
    client2.close()
    engine2.dispose()