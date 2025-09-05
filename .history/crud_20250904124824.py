from sqlalchemy.orm import Session, joinedload
import models, schemas
from auth import get_password_hash
from fastapi import HTTPException
from models import Budget, User, Transaction
from datetime import date
from datetime import timedelta
from sqlalchemy import func
import csv, os, auth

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

def get_user_by_id(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_users(db: Session, skip: int = 0, limit: int = 10):
    return db.query(models.User).offset(skip).limit(limit).all()

# def update_user(db: Session, user_id: int, user_update: schemas.UserUpdate):
#     db_user = db.query(models.User).filter(models.User.id == user_id).first()
#     if db_user:
#         for key, value in user_update.dict(exclude_unset=True).items():
#             setattr(db_user, key, value)
#         db.commit()
#         db.refresh(db_user)
#     return db_user

def update_user(db: Session, user: models.User, update_data: schemas.UserUpdate):
    if update_data.username:
        user.username = update_data.username
    if update_data.email:
        user.email = update_data.email
    if update_data.password:
        user.password = auth.get_password_hash(update_data.password)
    if update_data.personal_info:
        user.personal_info = update_data.personal_info

    db.commit()
    db.refresh(user)
    return user
    

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def delete_user(db: Session, user_id: int):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user:
        db.delete(db_user)
        db.commit()
    return db_user

def update_user_email(db: Session, user_id: int, new_email: str):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        return None
    user.email = new_email
    db.commit()
    db.refresh(user)
    return user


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
# def get_transactions(db: Session, skip: int = 0, limit: int = 10):
#     return db.query(models.Transaction).offset(skip).limit(limit).all()


def get_transaction(db: Session, transaction_id: int):
    return db.query(models.Transaction).filter(models.Transaction.id == transaction_id).first()

def get_transactions(db: Session):
    return db.query(models.Transaction).all()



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

def set_budget(db: Session, budget: schemas.BudgetCreate):
    month = budget.month.replace(day=1)

    db_budget = (
        db.query(models.Budget)
        .filter(models.Budget.user_id == budget.user_id, models.Budget.month == month)
        .first()
    )

    if db_budget:
        # Update existing budget
        db_budget.goal_amount = budget.goal_amount
        db.commit()
        db.refresh(db_budget)
        return db_budget
    else:
        # Create new budget
        new_budget = models.Budget(
            user_id=budget.user_id,
            month=month,
            goal_amount=budget.goal_amount,
            spent_amount=0,
        )
        db.add(new_budget)
        db.commit()
        db.refresh(new_budget)
        return new_budget


def get_budget_status(db: Session, user_id: int, month: date):
    month_date = month.replace(day=1)

    budget = (
        db.query(models.Budget)
        .filter(models.Budget.user_id == user_id, models.Budget.month == month_date)
        .first()
    )

    if not budget:
        return None

    # Calculate first and last day of month
    start_month = month_date
    end_month = (month_date.replace(day=28) + timedelta(days=4)).replace(day=1)

    # Calculate total spent = withdrawals + transfers
    total_spent = (
        db.query(
            func.coalesce(func.sum(models.Transaction.withdrawal_amount), 0)
            + func.coalesce(func.sum(models.Transaction.transfer_amount), 0)
        )
        .filter(
            models.Transaction.user_id == user_id,
            models.Transaction.created_at >= start_month,
            models.Transaction.created_at < end_month,
        )
        .scalar()
    )

    budget.spent_amount = total_spent
    db.commit()
    db.refresh(budget)
    return budget



def get_user_detail(db, user_id: int):
    user = (
        db.query(models.User)
        .options(
            joinedload(models.User.transactions),
            joinedload(models.User.budgets))
            .filter(models.User.id == user_id).first())
    if not user:
        return None

    # pick the first budget (like in your Django serializer)
    budget = user.budgets[0] if user.budgets else None  

    return schemas.UserDetailResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        account_balance=user.account_balance,
        personal_info=user.personal_info,
        goal_amount=budget.goal_amount if budget else 0.0,
        spent_amount=budget.spent_amount if budget else 0.0,
        transaction_history=[
            schemas.TransactionResponse.from_orm(tx)
            for tx in sorted(user.transactions, key=lambda x: x.created_at)
        ]
    )


def get_all_transactions(db: Session):
    return db.query(models.Transaction).all()



def save_transactions_to_csv(db: Session):
    folder_path = r"D:\Finance_FastAPI"  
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
                tx.created_at.strftime("%Y-%m-%d")         ])

    return file_path



def get_all_users_detail(db):
    users = (db.query(models.User).options(joinedload(models.User.transactions),joinedload(models.User.budgets)).all())

    user_details = []
    for user in users:
        # pick the first budget if it exists
        budget = user.budgets[0] if user.budgets else None

        user_details.append(
            schemas.UserDetailResponse(
                id=user.id,
                username=user.username,
                email=user.email,
                account_balance=user.account_balance,
                personal_info=user.personal_info,
                goal_amount=budget.goal_amount if budget else 0.0,
                spent_amount=sum(tx.withdrawal_amount + tx.transfer_amount for tx in user.transactions),
                transaction_history=[
                    schemas.TransactionResponse.from_orm(tx)
                    for tx in sorted(user.transactions, key=lambda x: x.created_at)
                ]
            )
        )
    return user_details