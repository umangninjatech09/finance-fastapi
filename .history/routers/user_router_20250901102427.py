from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
import schemas, crud, auth, models, config
from database import get_db
from datetime import timedelta
from typing import List


router = APIRouter(prefix="/auth", tags=["Authentication"])



@router.get("/me", response_model=schemas.UserResponse)
def get_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user


@router.put("/me", response_model=schemas.UserUpdate)
def update_me(update_data: schemas.UserUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    if update_data.personal_info is not None:
        current_user.personal_info = update_data.personal_info
    db.commit()
    db.refresh(current_user)
    return current_user

@router.get("/users", response_model=List[schemas.AllUsersResponse])
def get_all_users(db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    users = crud.get_users(db)
    return users