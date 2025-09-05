from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import models, schemas, crud, database
from database import get_db
import csv
import io
from fastapi.responses import StreamingResponse, FileResponse



router = APIRouter(prefix="/transactions", tags=["Transactions"])

@router.get("/export", response_class=FileResponse)
def export_transactions(db: Session = Depends(database.get_db)):
    file_path = crud.save_transactions_to_csv(db)
    return FileResponse(
        path=file_path,
        filename="Transactions.csv",
        media_type="text/csv"
    )
  
# CREATE
@router.post("/{user_id}", response_model=schemas.TransactionResponse)
def create_transaction(user_id: int, transaction: schemas.TransactionCreate, db: Session = Depends(get_db)):
        if transaction.deposit_amount == 0 and transaction.withdrawal_amount == 0 and transaction.transfer_amount == 0:
        raise HTTPException(status_code=400, detail="At least one amount must be greater than 0")

    db_transaction = crud.create_transaction(db, user_id, transaction)
    if not db_transaction:
        raise HTTPException(status_code=400, detail="Transaction failed")
    return db_transaction


# READ ALL
@router.get("/", response_model=List[schemas.TransactionResponse])
def read_transactions(db: Session = Depends(get_db)):
    return crud.get_transactions(db)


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


@router.get("/{user_id}", response_model=List[schemas.TransactionResponse])
def get_transactions(
    user_id: int,
    db: Session = Depends(get_db),
    start_date: Optional[str] = Query(None,description="Start date in YYYY-MM-DD format"),
    end_date: Optional[str] = Query(None,description="End date in YYYY-MM-DD format"),
    min_amount: Optional[float] = Query(None, description="Minimum transaction amount"),
    max_amount: Optional[float] = Query(None, description="Maximum transaction amount"),
    type: Optional[str] = Query(None, description="Type: deposit | withdrawal | transfer") 
):
    query = db.query(models.Transaction).filter(models.Transaction.user_id == user_id)

    if start_date:
        query = query.filter(models.Transaction.created_at >= start_date)
    if end_date:
        query = query.filter(models.Transaction.created_at <= end_date)

    
    if min_amount is not None:
        query = query.filter(
            (models.Transaction.deposit_amount >= min_amount) |
            (models.Transaction.withdrawal_amount >= min_amount) |
            (models.Transaction.transfer_amount >= min_amount)
        )
    if max_amount is not None:
        query = query.filter(
            (models.Transaction.deposit_amount <= max_amount) |
            (models.Transaction.withdrawal_amount <= max_amount) |
            (models.Transaction.transfer_amount <= max_amount)
        )

    if type:
        if type == "deposit":
            query = query.filter(models.Transaction.deposit_amount > 0)
        elif type == "withdrawal":
            query = query.filter(models.Transaction.withdrawal_amount > 0)
        elif type == "transfer":
            query = query.filter(models.Transaction.transfer_amount > 0)
        else:
            raise HTTPException(status_code=400, detail="Invalid transaction type")
        
    transactions = query.order_by(models.Transaction.created_at.desc()).all()

    return transactions