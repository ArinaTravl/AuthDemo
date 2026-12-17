from fastapi import FastAPI

from app import models
from app.database import Base, engine
from app.routers import auth

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Auth Demo API",
    description="Registration, password hashing, JWT login and protected /auth/me endpoint",
    version="1.0.0",
)

app.include_router(auth.router)


@app.get("/")
def root():
    return {"message": "Auth Demo API is running"}
