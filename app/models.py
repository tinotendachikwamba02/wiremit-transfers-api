from sqlalchemy import Column, Float, ForeignKey, Integer, String, text
from sqlalchemy.orm import relationship

from app.database import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    phone = Column(String, nullable=False)
    created_at = Column(String, nullable=False, server_default=text("(datetime('now'))"))

    recipients = relationship("Recipient", back_populates="customer", cascade="all, delete-orphan")
    transfers = relationship("Transfer", back_populates="customer")


class Recipient(Base):
    __tablename__ = "recipients"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    full_name = Column(String, nullable=False)
    country = Column(String, nullable=False)
    payout_method = Column(String, nullable=False)
    account_reference = Column(String, nullable=False)
    created_at = Column(String, nullable=False, server_default=text("(datetime('now'))"))

    customer = relationship("Customer", back_populates="recipients")
    transfers = relationship("Transfer", back_populates="recipient")


class Transfer(Base):
    __tablename__ = "transfers"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    recipient_id = Column(Integer, ForeignKey("recipients.id"), nullable=False)
    amount = Column(Float, nullable=False)
    fee = Column(Float, nullable=False)
    total = Column(Float, nullable=False)
    status = Column(String, nullable=False, default="PENDING")
    created_at = Column(String, nullable=False, server_default=text("(datetime('now'))"))

    customer = relationship("Customer", back_populates="transfers")
    recipient = relationship("Recipient", back_populates="transfers")
