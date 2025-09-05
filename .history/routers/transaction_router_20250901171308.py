from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import models, schemas, crud, database
from database import get_db
import csv
import io
from fastapi.responses import StreamingResponse



router = APIRouter(prefix="/transactions", tags=["Transactions"])

@router.get("/export")
def export_transactions(db: Session = Depends(database.get_db)):
    transactions = crud.get_all_transactions(db)

    # Create in-memory CSV
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write CSV header (adjust fields based on your Transaction model)
    writer.writerow(["ID", "User ID", "Amount", "Type", "Created At"])
    
    # Write each transaction row
    for t in transactions:
        writer.writerow([
            t.id,
            t.user_id,
            t.amount,
            t.type,
            t.created_at.strftime("%Y-%m-%d %H:%M:%S") if t.created_at else None
        ])

    output.seek(0)

    # Return as downloadable CSV
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=all_transactions.csv"
        }
    )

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

