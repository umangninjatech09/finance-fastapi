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
# @router.put("/{transaction_id}", response_model=schemas.TransactionResponse)
# def update_transaction(transaction_id: int, transaction_update: schemas.TransactionCreate, db: Session = Depends(get_db)):
#     db_transaction = crud.update_transaction(db, transaction_id, transaction_update)
#     if not db_transaction:
#         raise HTTPException(status_code=404, detail="Transaction not found")
#     return db_transaction


@router.put("/users/{user_id}/transactions/{transaction_id}", response_model=schemas.TransactionResponse)
def update_transaction(user_id: int, transaction_id: int, transaction_update: schemas.TransactionUpdate, db: Session = Depends(get_db)):
    # ---- Get user & transaction ----
    user = db.query(models.Users).filter(models.Users.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    transaction = db.query(models.Transaction).filter(
        models.Transaction.id == transaction_id,
        models.Transaction.user_id == user_id
    ).first()
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    # ---- Remove old transaction effect ----
    if transaction.deposit_amount > 0:
        user.account_balance -= transaction.deposit_amount

    if transaction.withdrawal_amount > 0:
        user.account_balance += transaction.withdrawal_amount

    if transaction.transfer_amount > 0:
        user.account_balance += transaction.transfer_amount

    # ---- Update transaction values ----
    for field, value in transaction_update.dict(exclude_unset=True).items():
        setattr(transaction, field, Decimal(value))

    # ---- Apply new effect ----
    if transaction.deposit_amount > 0:
        user.account_balance += transaction.deposit_amount

    if transaction.withdrawal_amount > 0:
        if user.account_balance < transaction.withdrawal_amount:
            raise HTTPException(status_code=400, detail="Insufficient balance")
        user.account_balance -= transaction.withdrawal_amount

    if transaction.transfer_amount > 0:
        if user.account_balance < transaction.transfer_amount:
            raise HTTPException(status_code=400, detail="Insufficient balance")
        user.account_balance -= transaction.transfer_amount

    # ---- Save changes ----
    transaction.account_balance = user.account_balance
    db.add(user)
    db.add(transaction)
    db.commit()
    db.refresh(transaction)

    return transaction

# DELETE
@router.delete("/{transaction_id}")
def delete_transaction(transaction_id: int, db: Session = Depends(get_db)):
    db_transaction = crud.delete_transaction(db, transaction_id)
    if not db_transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"detail": "Transaction deleted successfully"}
