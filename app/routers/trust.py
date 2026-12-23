from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Customer, Transaction
from app.schemas import TrustScoreOut
from app.services.trust_score import calculate_trust_score

router = APIRouter(prefix="/trust-score", tags=["trust"])


@router.get("", response_model=TrustScoreOut)
def get_trust_score(db: Session = Depends(get_db)):
    customers = [{"id": c.id, "name": c.name} for c in db.query(Customer).all()]
    transactions = [
        {
            "id": t.id,
            "customer_id": t.customer_id,
            "type": t.type,
            "amount": t.amount,
            "date": t.date,
        }
        for t in db.query(Transaction).all()
    ]
    return calculate_trust_score(customers, transactions)
