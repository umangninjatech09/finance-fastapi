from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, datetime, timedelta
import models, schemas
from fastapi import BackgroundTasks
# from utils.email import send_email_alert
from database import get_db
from utils.tasks import send_email_alert_task  

router = APIRouter  (prefix="/budgets",tags=["Budgets"])


# Set or Update Budget

@router.post("/", response_model=schemas.BudgetBase)
def set_budget(budget: schemas.BudgetCreate, db: Session = Depends(get_db)):
    # Normalize month to first day of month
    month = budget.month.replace(day=1)

    if budget.goal_amount <= 0:
        raise HTTPException(status_code=400, detail="Goal amount must be greater than 0")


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
            spent_amount=0
        )
        db.add(new_budget)
        db.commit()
        db.refresh(new_budget)
        return new_budget



# Get Budget Status

# @router.get("/status/{user_id}", response_model=schemas.BudgetResponse)
# def get_budget_status(
#     user_id: int,
#     month: str = Query(default=date.today().strftime("%Y-%m-%d")),
#     db: Session = Depends(get_db),
#     background_tasks: BackgroundTasks = None
# ):
#     # Convert month string -> date, normalize to 1st of month
#     try:
#         month_date = datetime.strptime(month, "%Y-%m-%d").date().replace(day=1)
#     except ValueError:
#         raise HTTPException(status_code=400, detail="Invalid month format. Use YYYY-MM-DD.")

#     budget = (db.query(models.Budget).filter(models.Budget.user_id == user_id, models.Budget.month == month_date).first())

#     if not budget:
#         raise HTTPException(status_code=404, detail="No budget set for this month")

#     # Start and end of month
#     start_month = month_date
#     end_month = (month_date.replace(day=28) + timedelta(days=4)).replace(day=1)

#     # Calculate total spent = withdrawals + transfers
#     total_spent = (
#         db.query(
#             func.coalesce(func.sum(models.Transaction.withdrawal_amount), 0)
#             + func.coalesce(func.sum(models.Transaction.transfer_amount), 0)
#         )
#         .filter(
#             models.Transaction.user_id == user_id,
#             models.Transaction.created_at >= start_month,
#             models.Transaction.created_at < end_month,
#         )
#         .scalar()
#     )

#     # Update budget
#     budget.spent_amount = total_spent
#     db.commit()
#     db.refresh(budget)

#     status_msg = "Within budget" if budget.spent_amount <= budget.goal_amount else "Exceeded budget"

#     if budget.spent_amount > budget.goal_amount:
#         user = db.query(models.User).filter(models.User.id == user_id).first()
#         if user and background_tasks:
#             subject = " Budget Exceeded Alert"
#             body = (
#                 f"Hello {user.username},\n\n"
#                 f"Your budget for {budget.month.strftime('%B %Y')} has been exceeded!\n"
#                 f"Goal: {budget.goal_amount}\n"
#                 f"Spent: {budget.spent_amount}\n\n"
#                 f"Please review your transactions."
#             )
#             # background task → avoids blocking API response
#             background_tasks.add_task(send_email_alert, user.email, subject, body)


#     return schemas.BudgetResponse(
#         id=budget.id,
#         user_id=budget.user_id,
#         month=budget.month,
#         goal_amount=float(budget.goal_amount),
#         spent_amount=float(budget.spent_amount),
#         status_msg=status_msg
#     )


@router.get("/status/{user_id}", response_model=schemas.BudgetResponse)
def get_budget_status(
    user_id: int,
    month: str = Query(default=date.today().strftime("%Y-%m-%d")),
    db: Session = Depends(get_db)
):
    # ✅ Validate month format
    try:
        month_date = datetime.strptime(month, "%Y-%m-%d").date().replace(day=1)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid month format. Use YYYY-MM-DD."
        )

    # ✅ Check if user exists
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # ✅ Fetch budget
    budget = (
        db.query(models.Budget)
        .filter(models.Budget.user_id == user_id, models.Budget.month == month_date)
        .first()
    )
    if not budget:
        raise HTTPException(status_code=404, detail="No budget set for this month")

    # ✅ Ensure goal amount is positive
    if budget.goal_amount <= 0:
        raise HTTPException(status_code=400, detail="Goal amount must be greater than 0")

    # Start and end of month
    start_month = month_date
    end_month = (month_date.replace(day=28) + timedelta(days=4)).replace(day=1)

    # ✅ Calculate total spent (withdrawals + transfers)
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

    # Update budget with actual spent
    budget.spent_amount = total_spent
    db.commit()
    db.refresh(budget)

    # Status
    status_msg = (
        "Within budget" if budget.spent_amount <= budget.goal_amount else "Exceeded budget"
    )

    # ✅ If exceeded, trigger Celery email
    if budget.spent_amount > budget.goal_amount:
        subject = "Budget Exceeded Alert"
        body = (
            f"Hello {user.username},\n\n"
            f"Your budget for {budget.month.strftime('%B %Y')} has been exceeded!\n"
            f"Goal: {budget.goal_amount}\n"
            f"Spent: {budget.spent_amount}\n\n"
            f"Please review your transactions."
        )
        send_email_alert_task.delay(user.email, subject, body)

    return schemas.BudgetResponse(
        id=budget.id,
        user_id=budget.user_id,
        month=budget.month,
        goal_amount=float(budget.goal_amount),
        spent_amount=float(budget.spent_amount),
        status_msg=status_msg,
    )