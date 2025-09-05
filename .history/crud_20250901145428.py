from sqlalchemy.orm import Session
import models, schemas
from auth import get_password_hash
from fastapi import HTTPException
from models import Budget, Users
from datetime import date

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = models.User(
        username=user.username,
        email=user.email,
        password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_users(db: Session, skip: int = 0, limit: int = 10):
    return db.query(models.User).offset(skip).limit(limit).all()

def update_user(db: Session, user_id: int, user_update: schemas.UserUpdate):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user:
        for key, value in user_update.dict(exclude_unset=True).items():
            setattr(db_user, key, value)
        db.commit()
        db.refresh(db_user)
    return db_user

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def delete_user(db: Session, user_id: int):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user:
        db.delete(db_user)
        db.commit()
    return db_user


def create_transaction(db: Session, user_id: int, transaction: schemas.TransactionCreate):
    # ✅ Check if user exists
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # ✅ Create transaction object
    db_transaction = models.Transaction(
        user_id=user_id,
        deposit_amount=transaction.deposit_amount,
        withdrawal_amount=transaction.withdrawal_amount,
        transfer_amount=transaction.transfer_amount,
        account_balance=user.account_balance,  # will update later
    )
    db.add(db_transaction)

    # ✅ Apply balance logic
    if transaction.deposit_amount > 0:
        user.account_balance += transaction.deposit_amount

    if transaction.withdrawal_amount > 0:
        if user.account_balance < transaction.withdrawal_amount:
            db.rollback()
            raise HTTPException(status_code=400, detail="Insufficient balance")
        user.account_balance -= transaction.withdrawal_amount

    if transaction.transfer_amount > 0:
        if user.account_balance < transaction.transfer_amount:
            db.rollback()
            raise HTTPException(status_code=400, detail="Insufficient balance")
        user.account_balance -= transaction.transfer_amount

    # ✅ Save updates
    db.commit()
    db.refresh(user)
    db_transaction.account_balance = user.account_balance
    db.commit()
    db.refresh(db_transaction)

    return db_transaction

# ---------------- READ ----------------
def get_transactions(db: Session, skip: int = 0, limit: int = 10):
    return db.query(models.Transaction).offset(skip).limit(limit).all()


def get_transaction(db: Session, transaction_id: int):
    return db.query(models.Transaction).filter(models.Transaction.id == transaction_id).first()


# ---------------- UPDATE ----------------
def update_transaction(db: Session, transaction_id: int, transaction_update: schemas.TransactionCreate):
    db_transaction = db.query(models.Transaction).filter(models.Transaction.id == transaction_id).first()
    if not db_transaction:
        return None

    user = db.query(models.User).filter(models.User.id == db_transaction.user_id).first()
    if not user:
        return None

    # Reverse previous transaction effects
    user.account_balance -= db_transaction.deposit_amount
    user.account_balance += db_transaction.withdrawal_amount
    user.account_balance += db_transaction.transfer_amount

    # Apply new transaction effects
    if transaction_update.deposit_amount > 0:
        user.account_balance += transaction_update.deposit_amount

    if transaction_update.withdrawal_amount > 0:
        if user.account_balance < transaction_update.withdrawal_amount:
            db.rollback()
            raise HTTPException(status_code=400, detail="Insufficient balance")
        user.account_balance -= transaction_update.withdrawal_amount

    if transaction_update.transfer_amount > 0:
        if user.account_balance < transaction_update.transfer_amount:
            db.rollback()
            raise HTTPException(status_code=400, detail="Insufficient balance")
        user.account_balance -= transaction_update.transfer_amount

    # Update transaction record
    db_transaction.deposit_amount = transaction_update.deposit_amount
    db_transaction.withdrawal_amount = transaction_update.withdrawal_amount
    db_transaction.transfer_amount = transaction_update.transfer_amount
    db_transaction.account_balance = user.account_balance

    db.commit()
    db.refresh(db_transaction)
    return db_transaction


# ---------------- DELETE ----------------
def delete_transaction(db: Session, transaction_id: int):
    db_transaction = db.query(models.Transaction).filter(models.Transaction.id == transaction_id).first()
    if not db_transaction:
        return None

    user = db.query(models.User).filter(models.User.id == db_transaction.user_id).first()
    if not user:
        return None

    # Reverse transaction effects on user balance
    user.account_balance -= db_transaction.deposit_amount
    user.account_balance += db_transaction.withdrawal_amount
    user.account_balance += db_transaction.transfer_amount

    db.delete(db_transaction)
    db.commit()
    return db_transaction




# -------------------- BUDGETS --------------------

def create_budget(db: Session, user_id: int, budget: schemas.BudgetCreate):
    db_user = db.query(Users).filter(Users.id == user_id).first()
    if not db_user:
        return None

    new_budget = Budget(
        user_id=user_id,
        month=budget.month or date.today(),
        goal_amount=budget.goal_amount,
        spent_amount=0.00
    )
    db.add(new_budget)
    db.commit()
    db.refresh(new_budget)
    return new_budget


# Get all budgets for a user
def get_budgets(db: Session, user_id: int):
    return db.query(Budget).filter(Budget.user_id == user_id).all()


# Update budget
def update_budget(db: Session, user_id: int, budget_id: int, budget_data: schemas.BudgetUpdate):
    budget = db.query(Budget).filter(Budget.id == budget_id, Budget.user_id == user_id).first()
    if not budget:
        return None

    if budget_data.month is not None:
        budget.month = budget_data.month
    if budget_data.goal_amount is not None:
        budget.goal_amount = budget_data.goal_amount
    if budget_data.spent_amount is not None:
        budget.spent_amount = budget_data.spent_amount

    db.commit()
    db.refresh(budget)
    return budget


# Delete budget
def delete_budget(db: Session, user_id: int, budget_id: int):
    budget = db.query(Budget).filter(Budget.id == budget_id, Budget.user_id == user_id).first()
    if not budget:
        return None

    db.delete(budget)
    db.commit()
    return budget