from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import crud, schemas
from database import get_db

router = APIRouter()

@router.get("/users/{user_id}", response_model=schemas.UserDetailResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = crud.get_user_detail(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.get("/users", response_model=List[schemas.UserDetailResponse])
def get_all_users(db: Session = Depends(get_db)):
    users = crud.get_all_users_detail(db)
    return users

@router.put()



