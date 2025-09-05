from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import requests
from datetime import datetime
import config
import models, schemas
from database import get_db
from config import API_KEY, BASE_URL

router = APIRouter(prefix="/currency", tags=["Currency"])

@router.get("/convert_balance")
def convert_balance(
    user_id: int,
    currency: str = Query(default="USD"),
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Call Open Exchange Rates API
    url = f"{BASE_URL}/{API_KEY}/latest/USD"
    data = requests.get(url).json()

    rates = data.get("conversion_rates", {})
    rate = rates.get(target_currency)
    if not rate:
        return Response({"error": "Invalid target currency"}, status=400)

    # Convert balance
    converted = float(user_profile.account_balance) * rate

    return Response({
        "original_balance": user_profile.account_balance,
        "currency": target_currency,
        "converted_balance": round(converted, 2)
    })