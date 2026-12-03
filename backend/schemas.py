"""Request bodies with input validation."""
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator


def _digits(value: str) -> str:
    return "".join(ch for ch in value if ch.isdigit())


class VerifyRequest(BaseModel):
    order_id: str
    method: Literal["phone_last4", "pincode"]
    value: str

    @field_validator("order_id")
    @classmethod
    def clean_order_id(cls, v):
        v = _digits(v)  # accepts "8978 2837"
        if len(v) != 8:
            raise ValueError("Order ID must be 8 digits.")
        return v

    @field_validator("value")
    @classmethod
    def clean_value(cls, v):
        return _digits(v)


class TicketCreate(BaseModel):
    customer_id: str = Field(min_length=1, max_length=16)
    order_id: Optional[str] = Field(default=None, max_length=16)
    issue: str = Field(min_length=10, max_length=2000)
    priority: Literal["low", "medium", "high"] = "medium"

    @field_validator("customer_id")
    @classmethod
    def clean_customer(cls, v):
        return v.strip().upper()

    @field_validator("order_id")
    @classmethod
    def clean_order(cls, v):
        if v is None or not v.strip():
            return None
        v = _digits(v)
        if len(v) != 8:
            raise ValueError("Order ID must be 8 digits.")
        return v

    @field_validator("issue")
    @classmethod
    def clean_issue(cls, v):
        return " ".join(v.split())


class TicketUpdate(BaseModel):
    status: Literal["open", "in_progress", "resolved", "closed"]


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1000)


class SpeakRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1500)
