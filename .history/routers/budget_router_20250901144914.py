from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import schemas, crud
from database import get_db
from typing import List

router = APIRouter            (prefix="/budgets",tags=["Budgets"])


@router.post("/{user_id}", response_model=schemas.BudgetResponse)
def create_budget(user_id: int, budget: schemas.BudgetCreate, db: Session = Depends(get_db)):
    db_budget = crud.create_budget(db, user_id, budget)
    if not db_budget:
        raise HTTPException(status_code=404, detail="User not found")
    return db_budget


@router.get("/{user_id}", response_model=List[schemas.BudgetResponse])
def get_budgets(user_id: int, db: Session = Depends(get_db)):
    return crud.get_budgets(db, user_id)


@router.put("/{user_id}/{budget_id}", response_model=schemas.BudgetResponse)
def update_budget(user_id: int, budget_id: int, budget: schemas.BudgetUpdate, db: Session = Depends(get_db)):
    db_budget = crud.update_budget(db, user_id, budget_id, budget)
    if not db_budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    return db_budget


@router.delete("/{user_id}/{budget_id}")
def delete_budget(user_id: int, budget_id: int, db: Session = Depends(get_db)):
    db_budget = crud.delete_budget(db, user_id, budget_id)
    if not db_budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    return {"message": "Budget deleted successfully"}
