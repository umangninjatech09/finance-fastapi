from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import requests
from datetime import datetime

import models, schemas
from database import get_db
from config import OPEN_EXCHANGE_API_KEY, OPEN_EXCHANGE_BASE_URL

router = APIRouter(prefix="/currency", tags=["Currency"])

@router.get("/convert_balance")
def convert_balance(
    user_id: int,
    currency: str = Query(default="USD"),
    db: Session = Depends(get_db)
):
    # find user
    user = db.query(models.Users).filter(models.Users.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # fetch rates
    url = f"{OPEN_EXCHANGE_BASE_URL}/latest.json?app_id={OPEN_EXCHANGE_API_KEY}"
    res = requests.get(url)
    if res.status_code != 200:
        raise HTTPException(status_code=502, detail="Failed to fetch exchange rates")

    data = res.json()
    rates = data.get("rates", {})
    rate = rates.get(currency.upper())
    if not rate:
        raise HTTPException(status_code=400, detail="Invalid target currency")

    converted_balance = float(user.account_balance) * rate

    return {
        "user_id": user.id,
        "original_balance": user.account_balance,
        "currency": currency.upper(),
        "converted_balance": round(converted_balance, 2),
        "timestamp": datetime.utcnow()
    }
