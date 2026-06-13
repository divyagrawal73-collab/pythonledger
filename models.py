from dataclasses import dataclass, field
from typing import Optional

@dataclass
class Party:
    id: Optional[int] = None
    name: str = ""
    type: str = "customer"  # customer, supplier, both
    phone: str = ""
    address: str = ""
    opening_balance: float = 0.0

@dataclass
class Transaction:
    id: Optional[int] = None
    party_id: int = 0
    type: str = "sale"  # sale, purchase, payment_received, payment_made
    date: str = ""
    total: float = 0.0
    notes: str = ""

@dataclass
class TransactionItem:
    id: Optional[int] = None
    transaction_id: int = 0
    item_name: str = ""
    quantity: float = 0.0
    rate: float = 0.0
    amount: float = 0.0

@dataclass
class Payment:
    id: Optional[int] = None
    transaction_id: Optional[int] = None
    party_id: int = 0
    amount: float = 0.0
    date: str = ""
    mode: str = "cash"
    reference: str = ""

@dataclass
class Settings:
    id: int = 1
    business_name: str = "My Business"
    address: str = ""
    phone: str = ""
    gst_number: str = ""
