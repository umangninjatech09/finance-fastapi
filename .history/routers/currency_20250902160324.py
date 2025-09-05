import requests
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime

import models, schemas
from database import get_db
from config import OPEN_EXCHANGE_API_KEY, OPEN_EXCHANGE_BASE_URL

router = APIRouter(prefix="/currency", tags=["Currency"])

@router.get("/convert_balance")
def convert_balance(
    user_id: int,
    currency: str = Query(default="USD"),
    db: Session = Depends(get_db)):

    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    url = f"{OPEN_EXCHANGE_BASE_URL}/latest.json?app_id={OPEN_EXCHANGE_API_KEY}"
    response = requests.get(url)
    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="Currency conversion service unavailable")
    
    data = response.json()
    rates = data.get("rates", {})
    rate = rates.get(currency.upper())

    if not rates:
        raise HTTPException(status_code=502, detail="Invalid target currency")

    converted_balance = float(user.account_balance) * rate

    return {
        "user_id": user.id,
        "original_balance": user.account_balance,
        "currency": currency.upper(),
        "converted_balance": round(converted_balance, 2),
        "timestamp": datetime.utcnow()
        