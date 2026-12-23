from datetime import datetime, timedelta, timezone

from app.services.trust_score import calculate_trust_score


def test_empty_dataset_returns_zero():
    result = calculate_trust_score([], [])
    assert result["score"] == 0
    assert result["breakdown"]["repayment_rate"]["points"] == 0.0
    assert result["breakdown"]["consistency"]["points"] == 0.0
    assert result["breakdown"]["low_overdue"]["points"] == 0.0
    assert result["breakdown"]["completeness"]["points"] == 0.0


def test_healthy_active_shop_high_score():
    now = datetime(2026, 12, 23, 12, 0, tzinfo=timezone.utc)
    customers = [{"id": 1, "name": "Ali"}, {"id": 2, "name": "Bilal"}]
    transactions = []

    # Record 30 days of consistent activity where all credit is repaid.
    for day in range(30):
        tx_date = now - timedelta(days=day)
        transactions.append(
            {"customer_id": 1, "type": "credit", "amount": 100.0, "date": tx_date}
        )
        transactions.append(
            {"customer_id": 1, "type": "payment", "amount": 100.0, "date": tx_date}
        )
    transactions.append(
        {"customer_id": 2, "type": "credit", "amount": 500.0, "date": now - timedelta(days=2)}
    )
    transactions.append(
        {"customer_id": 2, "type": "payment", "amount": 500.0, "date": now - timedelta(days=1)}
    )

    result = calculate_trust_score(customers, transactions, now=now)
    assert result["score"] == 100
    assert result["breakdown"]["repayment_rate"]["points"] == 40.0
    assert result["breakdown"]["consistency"]["points"] == 30.0
    assert result["breakdown"]["low_overdue"]["points"] == 20.0
    assert result["breakdown"]["completeness"]["points"] == 10.0


def test_overdue_and_partial_repayment_dataset():
    now = datetime(2026, 12, 23, 12, 0, tzinfo=timezone.utc)
    customers = [{"id": 1, "name": "Ali"}, {"id": 2, "name": "Usman"}]
    transactions = [
        # Customer 1: repaid in full recently (not overdue)
        {"customer_id": 1, "type": "credit", "amount": 1000.0, "date": now - timedelta(days=5)},
        {"customer_id": 1, "type": "payment", "amount": 1000.0, "date": now - timedelta(days=2)},
        # Customer 2: unpaid credit from 20 days ago (overdue > 14 days)
        {"customer_id": 2, "type": "credit", "amount": 1000.0, "date": now - timedelta(days=20)},
    ]

    result = calculate_trust_score(customers, transactions, now=now)
    # Repayment: 1000 / 2000 = 0.5 -> 20.0 pts
    # Consistency: 3 distinct days / 30 -> 3.0 pts
    # Low overdue: 1 of 2 customers not overdue -> 10.0 pts
    # Completeness: 3/3 valid -> 10.0 pts
    # Total: 43
    assert result["breakdown"]["repayment_rate"]["points"] == 20.0
    assert result["breakdown"]["consistency"]["points"] == 3.0
    assert result["breakdown"]["low_overdue"]["points"] == 10.0
    assert result["breakdown"]["completeness"]["points"] == 10.0
    assert result["score"] == 43
