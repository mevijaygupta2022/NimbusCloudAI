from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    company_name = Column(String)
    hashed_password = Column(String)  # <--- THIS IS THE REQUIRED COLUMN
    # Relationships
    orders = relationship("Order", back_populates="user")

class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)  # e.g., "Enterprise SaaS License"
    description = Column(String)
    price = Column(Float)
    is_active = Column(Boolean, default=True)

class Order(Base):
    __tablename__ = "orders"
    
    # This represents the "Contract/Quote" stage of QTC
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity = Column(Integer, default=1)
    status = Column(String, default="pending")  # pending, active, cancelled
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="orders")
    product = relationship("Product")
    invoices = relationship("Invoice", back_populates="order")

class Invoice(Base):
    __tablename__ = "invoices"
    
    # This represents the "Billing" stage of QTC
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    amount_due = Column(Float)
    status = Column(String, default="unpaid")  # unpaid, paid, void
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    order = relationship("Order", back_populates="invoices")
    payments = relationship("Payment", back_populates="invoice")

class Payment(Base):
    __tablename__ = "payments"
    
    # This represents the "Collection & Reconciliation" stage of QTC
    id = Column(Integer, primary_key=True, index=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id"))
    stripe_transaction_id = Column(String, unique=True, index=True) # Our Fake Stripe ID
    amount_paid = Column(Float)
    status = Column(String, default="successful") 
    payment_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    invoice = relationship("Invoice", back_populates="payments")