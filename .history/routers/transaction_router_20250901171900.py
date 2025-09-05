from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import models, schemas, crud, database
from database import get_db
import csv
import io
from fastapi.responses import StreamingResponse



router = APIRouter(prefix="/transactions", tags=["Transactions"])

def save_transactions_to_csv(db: Session):
    folder_path = r"D:\Finance management System"  
    file_path = os.path.join(folder_path, "Transactions.csv")
    os.makedirs(folder_path, exist_ok=True)

    with open(file_path, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([
            "Transaction ID", "User", "Deposit", "Withdrawal",
            "Transfer", "Balance", "Created At"
        ])

        # get all transactions ordered by created_at
        transactions = db.query(Transaction).order_by(Transaction.created_at).all()

        for tx in transactions:
            writer.writerow([
                tx.id,
                tx.user.username,   # assuming Transaction.user -> User model
                tx.deposit_amount,
                tx.withdrawal_amount,
                tx.transfer_amount,
                tx.account_balance,
                tx.created_at,
            ])

    return file_path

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

