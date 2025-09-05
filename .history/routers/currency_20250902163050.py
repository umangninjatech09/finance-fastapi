from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import requests

import models, database

router = APIRouter(prefix="/currency", tags=["Currency"])

API_KEY = "b6aa1525fb15edf46f842b57"
BASE_URL = "https://v6.exchangerate-api.com/v6"

# Dependency to get DB session
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/convert_balance")
def convert_balance(
    user_id: int,
    currency: str = Query(default="USD"),
    db: Session = Depends(get_db)
):
    # Get user profile
    user = db.query(models.Users).filter(models.Users.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User profile not found")

    # Call exchange rate API
    url = f"{BASE_URL}/{API_KEY}/latest/USD"
    try:
        res = requests.get(url)
        data = res.json()
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"API request failed: {str(e)}")

    # Get conversion rate
    rates = data.get("conversion_rates", {})
    rate = rates.get(currency.upper())
    if not rate:
        raise HTTPException(status_code=400, detail="Invalid target currency")

    # Convert balance
    converted = float(user.account_balance) * rate

    return {
        "original_balance": float(user.account_balance),
        "currency": currency.upper(),
        "converted_balance": round(converted, 2)
    }
