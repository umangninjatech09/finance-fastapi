from sqlalchemy import Column, Integer, String, DECIMAL, Text, ForeignKey, DateTime, func
from database import Base
from sqlalchemy.orm import relationship, declarative_base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    account_balance = Column(DECIMAL(10, 2), default=0.00)
    personal_info = Column(Text, nullable=True) 

    transactions = relationship("Transaction", back_populates="user")


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    deposit_amount = Column(DECIMAL(10, 2), default=0.00)
    withdrawal_amount = Column(DECIMAL(10, 2), default=0.00)
    transfer_amount = Column(DECIMAL(10, 2), default=0.00)
    account_balance = Column(DECIMAL(10, 2), default=0.00)
    created_at = Column(DateTime, default=func.now())

    user = relationship("User", back_populates="transactions")
    
    def __repr__(self):
        return f"<Transaction(id={self.id}, user_id={self.user_id}, amount={self.amount})>"


class Budget(Base):
    __tablename__ = "budgets"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    category = Column(String, nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    created_at = Column(DateTime, default=func.now())

    user = relationship("User", back_populates="budgets")               