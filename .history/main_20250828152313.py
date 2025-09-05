from fastapi import FastAPI
import models
import database
from .routers import auth_router

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Finance FastAPI")

app.include_router(auth_router.router)

