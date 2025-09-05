from pydantic import BaseModel, EmailStr, field_serializer
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from datetime import date


# User Schemas  
class UserBase(BaseModel):
    username: str
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserOut(UserBase):
    id: int
    class Config:
        from_attributes = True



# Auth Schemas
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    username: Optional[str] = None

class LoginSchema(BaseModel):
    email: EmailStr
    password: str

class RefreshRequest(BaseModel):
    refresh_token: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str

    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    email: Optional[str] = None
    username: Optional[str] = None
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None
    personal_info: Optional[str] = None



# Transaction Schemas 
class TransactionBase(BaseModel):
    deposit_amount: Decimal = Decimal("0.00")
    withdrawal_amount: Decimal = Decimal("0.00")
    transfer_amount: Decimal = Decimal("0.00")


class TransactionCreate(TransactionBase):
    pass

class TransactionUpdate(TransactionBase):
    pass

class TransactionResponse(BaseModel):
    id: int
    user_id: int
    deposit_amount: Decimal
    withdrawal_amount: Decimal
    transfer_amount: Decimal
    account_balance: Decimal
    created_at: datetime

    @field_serializer("created_at")
    def serialize_created_at(self, value: datetime) -> str:
        return value.date().isoformat()

    class Config:
        from_attributes = True





# Budget Schemas

class BudgetBase(BaseModel):
    user_id: int
    month: date
    goal_amount: float
    spent_amount: float = 0.0

class BudgetCreate(BudgetBase):
    pass

class BudgetResponse(BaseModel):
    id: int
    user_id: int
    month: date
    goal_amount: float
    spent_amount: float
    status_msg: str 

    class Config:
        from_attributes = True





class AllUsersResponse(BaseModel):
    id: int
    username: str
    email: str
    account_balance: float
    personal_info: Optional[str] = None
    goal_amount: Optional[float] = None  #  include budget goal if available
    spent_amount: Optional[float] = None  #  include budget spent if available
    transactions: List[TransactionResponse] = []   #  include transactions


    class Config:
        from_attributes = True


class UserDetailResponse(BaseModel):
    id: int
    username: str
    email: str
    account_balance: float
    personal_info: Optional[str] = None
    goal_amount: float = 0.0
    spent_amount: float = 0.0
    transaction_history: List[TransactionResponse] = []

    class Config:
        from_attributes = True