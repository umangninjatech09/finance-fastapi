from fastapi import FastAPI
from database import Base, engine
from models import User
from routers import auth_router

app = FastAPI()

# Create DB tables
Base.metadata.create_all(bind=engine)

# Routers
app.include_router(auth_router.router)
