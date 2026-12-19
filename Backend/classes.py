
from pydantic import BaseModel, Field, EmailStr
from typing import Literal
from datetime import date, datetime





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
    delivery_fee: float = Field(ge=0)


class OrderCreate(BaseModel):
    user_id: str
    payment_id: str
    delivery_date: date
    kitchens: list[KitchenOrder]
    total_amount: float = Field(ge=0)


class Order(BaseModel):
    order_id: str
    user_id: str
    payment_id: str
    delivery_date: date
    kitchens: list[KitchenOrder]
    total_amount: float = Field(ge=0)
    order_status: Literal[
        "CONFIRMED", "PREPARING", "OUT_FOR_DELIVERY",
        "DELIVERED", "CANCELLED"
    ] = "CONFIRMED"
    payment_status: Literal["SUCCESS"] = "SUCCESS"
    created_at: datetime = Field(default_factory=datetime.now)

class Sign_up(BaseModel):
    email: EmailStr
    password: str

class User(BaseModel):
    email: EmailStr
    password: str
    user_id:str