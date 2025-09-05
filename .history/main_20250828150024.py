# main.py
from fastapi import FastAPI
from database import Base, engine
from routers import auth_router

app = FastAPI()

Base.metadata.create_all(bind=engine)

app.include_router(auth_router.router)
