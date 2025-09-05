from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
import schemas, crud, auth, models, config
from database import get_db
from datetime import timedelta
from typing import List

router = APIRouter(prefix="/auth", tags=["Authentication"])



# ----- Register -----
@router.post("/register", response_model=schemas.UserOut)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_user(db=db, user=user)



# ----- Login -----
@router.post("/login", response_model=schemas.Token)
def login(login_data: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, login_data.email)
    if not user or not auth.verify_password(login_data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token_expires = timedelta(minutes=config.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    refresh_token = auth.create_refresh_token(data={"sub": user.email})

    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}




# ----- Refresh Token -----
@router.post("/refresh")
def refresh_token(request: schemas.RefreshRequest):
    payload = auth.verify_token(
        request.refresh_token,
        config.REFRESH_SECRET_KEY,
        [config.ALGORITHM]
    )
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    email: str = payload.get("sub")
    if not email:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    # 🔑 Create only a new access token
    access_token = auth.create_access_token(
        data={"sub": email},
        expires_delta=timedelta(minutes=config.ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    return {"access_token": access_token}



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
def get_all_users(db: Session = Depends(get_db)):
    return crud.get_users(db)

@router.delete("/me")
def delete_me(db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    crud.delete_user(db, user_id=current_user.id)
    return {"detail": "User deleted successfully"}

# ----- Transactions -----



@router.get("/transactions", response_model=List[schemas.TransactionBase])
def get_transactions(db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    transactions = crud.get_transactions(db, user_id=current_user.id)
    return transactions

@router.get("/transaction/{transaction_id}", response_model=schemas.TransactionBase)
def get_transaction(transaction_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    transaction = crud.get_transaction(db, transaction_id=transaction_id)
    if not transaction or transaction.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction

