from fastapi import FastAPI

import models
from database import engine,SessionLocal
from routers import auth, comment, profile,post, reaction,topics,health
from utils import seed_topics


def create_app(db_engine=engine):
    models.Base.metadata.create_all(bind=db_engine)
    db=SessionLocal()
    try:
        seed_topics(db)
    finally:
        db.close()
    app = FastAPI()
    app.include_router(auth.router, prefix="/auth")
    app.include_router(profile.router, prefix="/profile")
    app.include_router(post.router, prefix="/posts")
    app.include_router(reaction.router, prefix="/posts")
    app.include_router(comment.router, prefix="/posts")
    app.include_router(topics.router, prefix="/topics")
    app.include_router(health.router, prefix="/health")
    

    @app.get("/")
    def home():
        return {"message": "Week 4 auth API is running"}

    return app