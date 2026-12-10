from datetime import datetime, timedelta, timezone


def utc_now():
    return datetime.now(timezone.utc)


def olga_post():
    return {
        "title": "Cloud computing discussion",
         "body": "What are the advantages of containers?",
         "topics": [
           "Tech"
         ],
         "expires_at": (utc_now() + timedelta(days=1)).isoformat()
    }


def nick_post():
    return {
        "title": "Machine Learning",
          "body": "What is supervised learning?",
          "topics": [
            "Tech"
          ],
          "expires_at": (utc_now() + timedelta(days=1)).isoformat()
    }


def mary_post():
    return {
        "title": "Object Oriented Programming",
         "body": "What is abstraction in OOP?",
         "topics": [
           "Tech"
         ],
         "expires_at": (utc_now() + timedelta(days=1)).isoformat()
    }



def nestor_post():
    return {
        "title": "COVID-19",
          "body": "What happend in 2020?",
          "topics": [
            "Health"
          ],
          "expires_at": (utc_now() + timedelta(days=1)).isoformat()
    }


def auth_header(token):
    return {
        "Authorization": f"Bearer {token}"
    }


def register_user(client, user):
    response = client.post(
        "/auth/register",
        json=user,
    )

    return response


def register_users(client, *users):
    for user in users:
        register_user(client, user)


def login_user(client, user):
    return client.post(
        "/auth/login",
        json=user,
    )


def get_token(client, user):
    response = login_user(client, user)


    return response.json()["access_token"]


def create_post(client, token, post_data):
    response = client.post(
        "/posts",
        headers=auth_header(token),
        json=post_data,
    )

    return response


def react_to_post(
    client,
    token,
    post_id,
    reaction,
):
    response = client.put(
        f"/posts/{post_id}/reaction",
        headers=auth_header(token),
        json={"value": reaction},
    )

    return response


def add_comment(
    client,
    token,
    post_id,
    comment,
):
    response = client.post(
        f"/posts/{post_id}/comment",
        headers=auth_header(token),
        json={"comment": comment},
    )

    return response



