from pydantic import BaseModel, ConfigDict, Field, EmailStr, model_validator, field_validator
from typing import Optional
from datetime import date, datetime
from uuid import UUID

VALID_CURRENCIES = {"USD", "EUR", "GBP", "ARS", "BRL", "MXN"}

class VendorCreate(BaseModel):
    vendor_name: str = Field(..., min_length=2, max_length=255)
    tax_id: str = Field(..., description="Raw Tax ID, will be hashed before storage")
    contact_email: EmailStr
    bank_account: str = Field(..., min_length=10, max_length=50, description="Raw bank account, will be encrypted")

class InvoiceCreate(BaseModel):
    vendor_id: UUID
    invoice_number: str = Field(..., min_length=1, max_length=100)
    amount: float = Field(..., gt=0, lt=1_000_000_000, description="Amount must be positive and reasonable")
    currency: str = Field("USD", min_length=3, max_length=3)
    invoice_date: date
    due_date: date
    status: str = Field("UNPAID", pattern="^(UNPAID|PARTIALLY_PAID|PAID|VOID)$")

    @field_validator('currency')
    @classmethod
    def check_currency(cls, v: str) -> str:
        if v.upper() not in VALID_CURRENCIES:
            raise ValueError(f"Currency must be one of {VALID_CURRENCIES}")
        return v.upper()

    @model_validator(mode='after')
    def check_dates(self) -> 'InvoiceCreate':
        if self.due_date < self.invoice_date:
            raise ValueError("due_date cannot be earlier than invoice_date")
        return self

class TransactionCreate(BaseModel):
    vendor_id: UUID
    reference_number: str = Field(..., min_length=1, max_length=100)
    amount: float = Field(..., gt=0, lt=1_000_000_000, description="Amount must be positive and reasonable")
    currency: str = Field("USD", min_length=3, max_length=3)
    transaction_date: datetime
    
    @field_validator('currency')
    @classmethod
    def check_currency(cls, v: str) -> str:
        if v.upper() not in VALID_CURRENCIES:
            raise ValueError(f"Currency must be one of {VALID_CURRENCIES}")
        return v.upper()
