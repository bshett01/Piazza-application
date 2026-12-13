from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field,field_validator,ConfigDict


# Request body for registration.
class UserCreate(BaseModel):
  
    email: EmailStr
    password: str = Field(min_length=6)


# Request body for login.
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# Response body for a user.
# Notice that the password is not included.
class UserResponse(BaseModel):
    id: int
    email: EmailStr
    model_config = ConfigDict(from_attributes=True)


# Response body returned after login.
class TokenResponse(BaseModel):
    access_token: str
    token_type: str



class PostCreate(BaseModel):
  
    title: str= Field(min_length=1)
    body: str = Field(min_length=1) 
    topics: list[str]= Field(min_length=1) 
    expires_at: datetime

    @field_validator("title", "body")
    @classmethod
    def validate_not_blank(cls, value: str):
        if not value.strip():
            raise ValueError("Title and body must contain non-whitespace text")
        return value
    

    @field_validator("expires_at")
    @classmethod
    def validate_expiry(cls, value):
        if value.tzinfo is None:
            raise ValueError("expires_at must include a timezone offset")
        value = value.astimezone(timezone.utc)
        if value <= datetime.now(timezone.utc):
            raise ValueError("expires_at must be in the future")
        return value

class PostResponse(BaseModel):
    id: int
    author:str
    title: str
    body: str
    status: str
    created_at: datetime
    expires_at: datetime
    like_count: int
    dislike_count: int
    topics: list[str]
    comments: list[str]
    model_config = ConfigDict(from_attributes=True)
    


class PostTopic(BaseModel):
    post_id: str
    topic_id: str


class ReactionCreateOrUpdate(BaseModel):
    value: Literal["like", "dislike"]

class ReactionResponse(BaseModel):
    message: str
    like_count:int
    dislike_count:int
    model_config = ConfigDict(from_attributes=True)


class CommentCreate(BaseModel):
    body: str = Field(min_length=1)

    @field_validator("body")
    @classmethod
    def validate_not_blank(cls, value: str):
        if not value.strip():
            raise ValueError("Comment must contain non-whitespace text")
        return value

class CommentResponse(BaseModel):
    id: int
    body: str
    author_id: int
    post_id: int
    created_at:datetime
    model_config = ConfigDict(from_attributes=True)

