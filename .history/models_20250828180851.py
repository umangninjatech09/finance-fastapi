from sqlalchemy import Column, Integer, String, DECIMAL, Text
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    account_balance = Column(DECIMAL(10, 2), default=0.00)
    personal_info = Column(Text, nullable=True) 

