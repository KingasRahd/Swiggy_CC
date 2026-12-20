from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class OrderItem(BaseModel):
    item_id: str
    name: str
    quantity: int = Field(gt=0)
    unit_price: float = Field(ge=0)


class KitchenOrder(BaseModel):
    kitchen_id: str
    kitchen_name: str
    items: list[OrderItem]
    subtotal: float = Field(ge=0)
    delivery_fee: float = Field(ge=0, default=0)


class OrderCreate(BaseModel):
    user_id: str
    payment_id: str
    delivery_date: date
    kitchens: list[KitchenOrder] = Field(min_length=1)
    total_amount: float = Field(ge=0)
    platform_fee: float = Field(ge=0, default=0)


class Order(OrderCreate):
    order_id: str
    order_status: Literal["CONFIRMED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED", "CANCELLED"] = "CONFIRMED"
    payment_status: Literal["SUCCESS"] = "SUCCESS"
    created_at: datetime = Field(default_factory=datetime.now)


class Sign_up(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=80)
    email: EmailStr
    password: str = Field(min_length=8)


class User(BaseModel):
    name: str
    email: EmailStr
    password_hash: str
    user_id: str


class UserReference(BaseModel):
    user_id: str
