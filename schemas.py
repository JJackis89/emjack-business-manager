from pydantic import BaseModel, Field, validator
from decimal import Decimal
from datetime import datetime
from typing import Optional, List

# Helper function to format Ghanaian Cedis
def format_cedis(amount: Decimal) -> str:
    """Format amount as Ghanaian Cedis with ₵ symbol"""
    return f"₵ {amount:,.2f}"

# Client Schemas
class ClientBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    phone: str = Field(..., min_length=10, max_length=20)
    address: Optional[str] = None

class ClientCreate(ClientBase):
    pass

class ClientUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    phone: Optional[str] = Field(None, min_length=10, max_length=20)
    address: Optional[str] = None

class ClientResponse(ClientBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Sale Schemas
class SaleBase(BaseModel):
    client_id: int
    product_name: str = Field(..., min_length=1, max_length=255)
    quantity: int = Field(..., gt=0)
    unit_price: Decimal = Field(..., gt=0, decimal_places=2)
    is_credit: bool = False

class SaleCreate(BaseModel):
    client_name: str = Field(..., min_length=1, max_length=255)  # Changed to client_name
    client_phone: Optional[str] = Field(None, max_length=20)  # Optional client phone
    client_address: Optional[str] = Field(None, max_length=500)  # Optional client address
    product_name: str = Field(..., min_length=1, max_length=255)
    quantity: int = Field(..., gt=0)
    unit_price: Decimal = Field(..., gt=0, decimal_places=2)
    is_credit: bool = False
    amount_paid: Optional[Decimal] = Field(None, ge=0, decimal_places=2)  # Amount paid at time of sale
    date_time: Optional[datetime] = None  # Optional datetime for manual override
    
    @validator('unit_price')
    def validate_unit_price(cls, v):
        if v <= 0:
            raise ValueError('Unit price must be greater than 0')
        return round(v, 2)
    
    @validator('amount_paid')
    def validate_amount_paid(cls, v):
        if v is not None and v < 0:
            raise ValueError('Amount paid cannot be negative')
        return round(v, 2) if v is not None else v

class SaleResponse(SaleBase):
    id: int
    invoice_number: str
    total_amount: Decimal
    is_fully_paid: bool = False  # New field for payment status
    amount_paid: Decimal = Decimal('0.00')  # Total amount paid so far
    balance_due: Decimal = Decimal('0.00')  # Remaining balance
    payment_count: int = 0  # Number of payments made
    date_time: datetime
    created_at: datetime
    
    # Format total amount as Cedis
    @property
    def total_amount_formatted(self) -> str:
        return format_cedis(self.total_amount)
    
    @property
    def unit_price_formatted(self) -> str:
        return format_cedis(self.unit_price)
    
    @property
    def amount_paid_formatted(self) -> str:
        return format_cedis(self.amount_paid)
    
    @property
    def balance_due_formatted(self) -> str:
        return format_cedis(self.balance_due)
    
    @property
    def payment_status(self) -> str:
        """Return human-readable payment status"""
        if self.is_fully_paid:
            return "Fully Paid"
        elif self.amount_paid > 0:
            return "Partially Paid"
        else:
            return "Unpaid"
    
    class Config:
        from_attributes = True

# Payment Schemas
class PaymentBase(BaseModel):
    client_id: int
    amount_paid: Decimal = Field(..., gt=0, decimal_places=2)
    sale_id: Optional[int] = None
    notes: Optional[str] = None

class PaymentCreate(PaymentBase):
    date_time: Optional[datetime] = None  # Optional datetime for manual override
    
    @validator('amount_paid')
    def validate_amount_paid(cls, v):
        if v <= 0:
            raise ValueError('Amount paid must be greater than 0')
        return round(v, 2)

class PaymentResponse(PaymentBase):
    id: int
    date_time: datetime
    created_at: datetime
    
    @property
    def amount_paid_formatted(self) -> str:
        return format_cedis(self.amount_paid)
    
    class Config:
        from_attributes = True

# Detailed Sale with Payment History
class SaleWithPayments(SaleResponse):
    payments: List[PaymentResponse] = []  # List of all payments for this sale
    
    class Config:
        from_attributes = True

# Inventory Schemas
class InventoryBase(BaseModel):
    product_name: str = Field(..., min_length=1, max_length=255)
    stock_quantity: int = Field(..., ge=0)
    unit_price: Decimal = Field(..., gt=0, decimal_places=2)
    description: Optional[str] = None

class InventoryCreate(InventoryBase):
    @validator('unit_price')
    def validate_unit_price(cls, v):
        if v <= 0:
            raise ValueError('Unit price must be greater than 0')
        return round(v, 2)

class InventoryUpdate(BaseModel):
    product_name: Optional[str] = Field(None, min_length=1, max_length=255)
    stock_quantity: Optional[int] = Field(None, ge=0)
    unit_price: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    description: Optional[str] = None
    
    @validator('unit_price')
    def validate_unit_price(cls, v):
        if v is not None and v <= 0:
            raise ValueError('Unit price must be greater than 0')
        return round(v, 2) if v is not None else v

class InventoryResponse(InventoryBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    @property
    def unit_price_formatted(self) -> str:
        return format_cedis(self.unit_price)
    
    @property
    def total_value_formatted(self) -> str:
        total_value = self.stock_quantity * self.unit_price
        return format_cedis(total_value)
    
    class Config:
        from_attributes = True

# Report Schemas
class OutstandingBalance(BaseModel):
    client_id: int
    client_name: str
    phone: str
    total_sales: Decimal
    total_payments: Decimal
    outstanding_balance: Decimal
    
    @property
    def total_sales_formatted(self) -> str:
        return format_cedis(self.total_sales)
    
    @property
    def total_payments_formatted(self) -> str:
        return format_cedis(self.total_payments)
    
    @property
    def outstanding_balance_formatted(self) -> str:
        return format_cedis(self.outstanding_balance)

class SalesSummary(BaseModel):
    period: str
    total_sales: Decimal
    total_credit_sales: Decimal
    total_cash_sales: Decimal
    number_of_transactions: int
    
    @property
    def total_sales_formatted(self) -> str:
        return format_cedis(self.total_sales)
    
    @property
    def total_credit_sales_formatted(self) -> str:
        return format_cedis(self.total_credit_sales)
    
    @property
    def total_cash_sales_formatted(self) -> str:
        return format_cedis(self.total_cash_sales)

class TopCustomer(BaseModel):
    client_id: int
    client_name: str
    phone: str
    total_purchases: Decimal
    number_of_purchases: int
    
    @property
    def total_purchases_formatted(self) -> str:
        return format_cedis(self.total_purchases)