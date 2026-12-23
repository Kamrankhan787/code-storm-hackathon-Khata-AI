from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class CustomerCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    phone: Optional[str] = Field(default=None, max_length=30)

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Customer name cannot be empty")
        return cleaned

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class CustomerOut(BaseModel):
    id: int
    name: str
    phone: Optional[str]
    created_at: datetime
    balance: float = 0.0

    model_config = ConfigDict(from_attributes=True)


class TransactionCreate(BaseModel):
    customer_id: int = Field(..., gt=0)
    type: Literal["credit", "payment"]
    amount: float = Field(..., gt=0)
    note: Optional[str] = Field(default="", max_length=250)
    date: Optional[datetime] = None

    @field_validator("note")
    @classmethod
    def normalize_note(cls, value: Optional[str]) -> str:
        return (value or "").strip()


class TransactionOut(BaseModel):
    id: int
    customer_id: int
    type: Literal["credit", "payment"]
    amount: float
    note: str
    date: datetime

    model_config = ConfigDict(from_attributes=True)


class VoiceParseRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=500)

    @field_validator("text")
    @classmethod
    def text_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Voice text cannot be empty")
        return cleaned


class VoiceParseResponse(BaseModel):
    name: str
    amount: float
    type: Literal["credit", "payment"]


class DashboardCustomerBalance(BaseModel):
    id: int
    name: str
    phone: Optional[str]
    balance: float


class DashboardSummaryOut(BaseModel):
    total_pending: float
    todays_entries: int
    top_debtors: list[DashboardCustomerBalance]
    balances: list[DashboardCustomerBalance]


class TrustComponentOut(BaseModel):
    points: float
    max_points: int
    explanation: str


class TrustScoreOut(BaseModel):
    score: int
    breakdown: dict[str, TrustComponentOut]

