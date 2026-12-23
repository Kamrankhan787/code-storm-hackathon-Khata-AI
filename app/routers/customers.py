from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Customer
from app.schemas import CustomerCreate, CustomerOut

router = APIRouter(prefix="/customers", tags=["customers"])


def _calculate_balance(transactions) -> float:
    """Credit increases what the customer owes; payments reduce it."""
    total = 0.0
    for tx in transactions:
        if tx.type == "credit":
            total += tx.amount
        else:
            total -= tx.amount
    return round(total, 2)


def _to_customer_out(customer: Customer) -> CustomerOut:
    return CustomerOut(
        id=customer.id,
        name=customer.name,
        phone=customer.phone,
        created_at=customer.created_at,
        balance=_calculate_balance(customer.transactions),
    )


@router.get("", response_model=list[CustomerOut])
def list_customers(db: Session = Depends(get_db)):
    customers = (
        db.query(Customer)
        .options(joinedload(Customer.transactions))
        .order_by(Customer.name.asc())
        .all()
    )
    return [_to_customer_out(c) for c in customers]


@router.post("", response_model=CustomerOut, status_code=status.HTTP_201_CREATED)
def create_customer(payload: CustomerCreate, db: Session = Depends(get_db)):
    customer = Customer(name=payload.name, phone=payload.phone)
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return CustomerOut(
        id=customer.id,
        name=customer.name,
        phone=customer.phone,
        created_at=customer.created_at,
        balance=0.0,
    )


@router.get("/{customer_id}", response_model=CustomerOut)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = (
        db.query(Customer)
        .options(joinedload(Customer.transactions))
        .filter(Customer.id == customer_id)
        .first()
    )
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer {customer_id} not found",
        )
    return _to_customer_out(customer)
