from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Customer, Transaction
from app.routers.customers import _calculate_balance
from app.schemas import DashboardCustomerBalance, DashboardSummaryOut

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummaryOut)
def get_dashboard_summary(db: Session = Depends(get_db)):
    customers = (
        db.query(Customer)
        .options(joinedload(Customer.transactions))
        .order_by(Customer.name.asc())
        .all()
    )

    balances = [
        DashboardCustomerBalance(
            id=c.id,
            name=c.name,
            phone=c.phone,
            balance=_calculate_balance(c.transactions),
        )
        for c in customers
    ]

    # Only positive balances represent money currently owed to the shopkeeper.
    total_pending = round(sum(b.balance for b in balances if b.balance > 0), 2)
    top_debtors = sorted(
        [b for b in balances if b.balance > 0],
        key=lambda b: b.balance,
        reverse=True,
    )[:5]

    today_utc = datetime.now(timezone.utc).date()
    all_transactions = db.query(Transaction).all()
    todays_entries = sum(
        1
        for tx in all_transactions
        if (
            tx.date.replace(tzinfo=timezone.utc) if tx.date.tzinfo is None else tx.date.astimezone(timezone.utc)
        ).date()
        == today_utc
    )

    return DashboardSummaryOut(
        total_pending=total_pending,
        todays_entries=todays_entries,
        top_debtors=top_debtors,
        balances=balances,
    )
