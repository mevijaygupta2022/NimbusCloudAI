"""Pydantic request/response schemas."""
from pydantic import BaseModel
from typing import List


class UserCreate(BaseModel):
    name: str
    email: str
    company_name: str
    password: str


class PasswordChange(BaseModel):
    old_password: str
    new_password: str


class QuoteItem(BaseModel):
    product_id: int
    quantity: int


class QuoteRequest(BaseModel):
    items: List[QuoteItem]
