# app/domain/orm.py

from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    ForeignKey,
    DateTime,
    Enum,
)
from sqlalchemy.orm import relationship

from app.db.connections import Base


class User(db.model):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(128), nullable=False)
    balance = Column(Float, nullable=False, default=0.0)
    is_admin = Column(Boolean, nullable=False, default=False)

    # Relationships
    portfolios = relationship("Portfolio", back_populates="user")
    transactions = relationship("Transaction", back_populates="user")


class Portfolio(db.model):
    __tablename__ = "portfolios"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    description = Column(String(255), nullable=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="portfolios")

    investments = relationship("Investment", back_populates="portfolio")
    transactions = relationship("Transaction", back_populates="portfolio")


class Security(db.model):
    __tablename__ = "securities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ticker = Column(String(10), unique=True, nullable=False)
    issuer = Column(String(100), nullable=False)
    price = Column(Float, nullable=False)

    investments = relationship("Investment", back_populates="security")
    transactions = relationship("Transaction", back_populates="security")


class Investment(db.model):
    __tablename__ = "investments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    quantity = Column(Integer, nullable=False)
    purchase_price = Column(Float, nullable=False)

    portfolio_id = Column(Integer, ForeignKey("portfolios.id"), nullable=False)
    security_id = Column(Integer, ForeignKey("securities.id"), nullable=False)

    portfolio = relationship("Portfolio", back_populates="investments")
    security = relationship("Security", back_populates="investments")


class Transaction(db.model):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # "BUY" or "SELL"
    type = Column(
        Enum("BUY", "SELL", name="transaction_type"),
        nullable=False,
    )

    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"), nullable=False)
    security_id = Column(Integer, ForeignKey("securities.id"), nullable=False)

    user = relationship("User", back_populates="transactions")
    portfolio = relationship("Portfolio", back_populates="transactions")
    security = relationship("Security", back_populates="transactions")
