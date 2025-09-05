from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import requests
import os
from routers import currency   
from database import get_db
import models

app = FastAPI()

app.include_router(currency.router, prefix="/currency", tags=["Currency"])


# Use environment variable instead of hardcoding API key
API_KEY = os.getenv("EXCHANGE_API_KEY", "b6aa1525fb15edf46f842b57")
BASE_URL = "https://v6.exchangerate-api.com/v6"


@app.get("/convert_balance")
def convert_balance(currency: str = "USD", db: Session = Depends(get_db)):
    # Get user profile (for demo, fetch first user – replace with JWT auth later)
    user_profile = db.query(models.User).first()
    if not user_profile:
        raise HTTPException(status_code=404, detail="User profile not found")

    # Call exchange rate API
    url = f"{BASE_URL}/{API_KEY}/latest/USD"
    try:
        data = requests.get(url).json()
    except Exception:
        raise HTTPException(status_code=502, detail="Failed to fetch exchange rates")

    # Extract conversion rate
    rates = data.get("conversion_rates", {})
    rate = rates.get(currency.upper())
    if not rate:
        raise HTTPException(status_code=400, detail="Invalid target currency")

    # Convert balance
    converted = float(user_profile.account_balance) * rate

    return {
        "original_balance": float(user_profile.account_balance),
        "currency": currency.upper(),
        "converted_balance": round(converted, 2)
    }
