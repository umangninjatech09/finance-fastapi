from fastapi import FastAPI
import models
from database import engine
from routers import auth_router, transaction_router, budget_router, user_router, currency,

# Create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Finance FastAPI with JWT")

# Include routers
app.include_router(auth_router.router)
app.include_router(user_router.router)
app.include_router(transaction_router.router)
app.include_router(budget_router.router)
app.include_router(currency.router)

