from sqlalchemy import Column,Integer,String,Float,DateTime,ForeignKey
from datetime import datetime
from .database import Base

class Merchant(Base):
    __tablename__='merchants'
    id=Column(Integer, primary_key=True)
    merchant_id=Column(String, unique=True, index=True)
    merchant_name=Column(String)

class Transaction(Base):
    __tablename__='transactions'
    id=Column(Integer, primary_key=True)
    transaction_id=Column(String, unique=True, index=True)
    merchant_id=Column(String, ForeignKey('merchants.merchant_id'))
    amount=Column(Float)
    currency=Column(String)
    payment_status=Column(String, default='pending')
    settlement_status=Column(String, default='pending')
    created_at=Column(DateTime, default=datetime.utcnow)

class Event(Base):
    __tablename__='events'
    id=Column(Integer, primary_key=True)
    event_id=Column(String, unique=True, index=True)
    transaction_id=Column(String, index=True)
    event_type=Column(String)
    timestamp=Column(DateTime)
