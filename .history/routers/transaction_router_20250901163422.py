from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

import models, schemas, crud
from database import get_db

router = APIRouter(prefix="/transactions", tags=["Transactions"])


# CREATE
@router.post("/{user_id}", response_model=schemas.TransactionResponse)
def create_transaction(user_id: int, transaction: schemas.TransactionCreate, db: Session = Depends(get_db)):
    db_transaction = crud.create_transaction(db, user_id, transaction)
    if not db_transaction:
        raise HTTPException(status_code=400, detail="Transaction failed")
    return db_transaction


# READ ALL
@router.get("/", response_model=List[schemas.TransactionResponse])
def read_transactions(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return crud.get_transactions(db, skip=skip, limit=limit)


# READ ONE
@router.get("/{transaction_id}", response_model=schemas.TransactionResponse)
def read_transaction(transaction_id: int, db: Session = Depends(get_db)):
    db_transaction = crud.get_transaction(db, transaction_id)
    if not db_transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return db_transaction


# UPDATE
@router.put("/{transaction_id}", response_model=schemas.TransactionResponse)
def update_transaction(transaction_id: int, transaction_update: schemas.TransactionUpdate, db: Session = Depends(get_db)):
    db_transaction = crud.update_transaction(db, transaction_id, transaction_update)
    if not db_transaction:
        raise HTTPException(status_code=404, detail="Transaction not found or update failed")
    return db_transaction 



# DELETE
@router.delete("/{transaction_id}")
def delete_transaction(transaction_id: int, db: Session = Depends(get_db)):
    db_transaction = crud.delete_transaction(db, transaction_id)
    if not db_transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"detail": "Transaction deleted successfully"}


@router.get("/users", response_model=List[schemas.AllUsersResponse])
def get_all_users(db: Session = Depends(get_db)):
    return crud.get_all_users_with_data(db)
