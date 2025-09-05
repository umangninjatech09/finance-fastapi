from sqlalchemy import Column, Integer, String, DECIMAL, Text, ForeignKey, DateTime, func
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    account_balance = Column(DECIMAL(10, 2), default=0.00)
    personal_info = Column(Text, nullable=True) 

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    amount = Column(DECIMAL(10, 2))
    transaction_type = Column(String(20))
    category = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=func.now())

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    amount = Column(DECIMAL(10, 2))
    transaction_type = Column(String(20))
    category = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=func.now())