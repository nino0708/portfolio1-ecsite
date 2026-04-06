from pydantic import BaseModel, EmailStr
from typing import Optional, List
from decimal import Decimal


# ===== Auth =====
class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_name: str


# ===== Products =====
class Product(BaseModel):
    product_id: str
    name: str
    description: str
    price: float
    image_url: str
    category: str
    stock: int


# ===== Cart =====
class CartItem(BaseModel):
    product_id: str
    quantity: int


class CartItemResponse(BaseModel):
    product_id: str
    name: str
    price: float
    image_url: str
    quantity: int


# ===== Orders =====
class OrderCreate(BaseModel):
    shipping_name: str
    shipping_address: str
    shipping_phone: str


class OrderItem(BaseModel):
    product_id: str
    name: str
    price: float
    quantity: int


class OrderResponse(BaseModel):
    order_id: str
    user_id: str
    items: List[OrderItem]
    total_price: float
    shipping_name: str
    shipping_address: str
    shipping_phone: str
    status: str
    created_at: str
