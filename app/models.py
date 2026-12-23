from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


def _utc_now():
    return datetime.now(timezone.utc)


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    phone = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utc_now, nullable=False)

    # Cascade ensures deleting a customer also removes their ledger entries.
    transactions = relationship(
        "Transaction", back_populates="customer", cascade="all, delete-orphan"
    )


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False, index=True)
    type = Column(String, nullable=False)  # "credit" or "payment"
    amount = Column(Float, nullable=False)
    note = Column(String, nullable=False, default="")
    date = Column(DateTime(timezone=True), default=_utc_now, nullable=False)

    customer = relationship("Customer", back_populates="transactions")
