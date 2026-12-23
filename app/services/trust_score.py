from datetime import datetime, timedelta, timezone
from typing import Any, Optional


def _to_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def calculate_trust_score(
    customers: list[dict[str, Any]],
    transactions: list[dict[str, Any]],
    now: Optional[datetime] = None,
) -> dict[str, Any]:
    """Calculate the 0-100 Business Trust Score using a transparent 4-part formula."""
    ref_now = _to_utc(now or datetime.now(timezone.utc))

    if not customers:
        return {
            "score": 0,
            "breakdown": {
                "repayment_rate": {
                    "points": 0.0,
                    "max_points": 40,
                    "explanation": "Add customers and record transactions to build your repayment score.",
                },
                "consistency": {
                    "points": 0.0,
                    "max_points": 30,
                    "explanation": "Record entries regularly over the last 30 days to show steady activity.",
                },
                "low_overdue": {
                    "points": 0.0,
                    "max_points": 20,
                    "explanation": "No customer records yet to evaluate overdue balances.",
                },
                "completeness": {
                    "points": 0.0,
                    "max_points": 10,
                    "explanation": "No transactions recorded yet to check record completeness.",
                },
            },
        }

    valid_customer_ids = {c["id"] for c in customers}

    # 1. Repayment rate (40%): total payments / total credit given
    total_credit = sum(
        tx["amount"] for tx in transactions if tx.get("type") == "credit" and tx.get("amount", 0) > 0
    )
    total_payment = sum(
        tx["amount"] for tx in transactions if tx.get("type") == "payment" and tx.get("amount", 0) > 0
    )
    if total_credit > 0:
        repayment_ratio = min(total_payment / total_credit, 1.0)
    else:
        repayment_ratio = 1.0 if total_payment > 0 else 0.0
    repayment_points = round(repayment_ratio * 40, 1)

    # 2. Consistency (30%): distinct days with entries in last 30 days / 30
    cutoff_30d = ref_now - timedelta(days=30)
    active_days = {
        _to_utc(tx["date"]).date()
        for tx in transactions
        if tx.get("date") is not None and cutoff_30d <= _to_utc(tx["date"]) <= ref_now
    }
    consistency_ratio = min(len(active_days) / 30.0, 1.0)
    consistency_points = round(consistency_ratio * 30, 1)

    # 3. Low overdue (20%): share of customer balances not overdue
    # Overdue = balance > 0 and last payment (or earliest credit if never paid) > 14 days ago.
    overdue_cutoff = ref_now - timedelta(days=14)
    overdue_count = 0
    for customer in customers:
        cid = customer["id"]
        cust_txs = [tx for tx in transactions if tx.get("customer_id") == cid]
        balance = sum(
            tx["amount"] if tx.get("type") == "credit" else -tx["amount"]
            for tx in cust_txs
            if tx.get("amount", 0) > 0
        )
        if balance <= 0:
            continue

        payment_dates = [
            _to_utc(tx["date"])
            for tx in cust_txs
            if tx.get("type") == "payment" and tx.get("date") is not None
        ]
        if payment_dates:
            last_activity = max(payment_dates)
        else:
            credit_dates = [
                _to_utc(tx["date"])
                for tx in cust_txs
                if tx.get("type") == "credit" and tx.get("date") is not None
            ]
            last_activity = min(credit_dates) if credit_dates else ref_now

        if last_activity < overdue_cutoff:
            overdue_count += 1

    non_overdue_ratio = (len(customers) - overdue_count) / len(customers)
    low_overdue_points = round(non_overdue_ratio * 20, 1)

    # 4. Completeness (10%): entries with a valid customer and positive amount
    if transactions:
        valid_entries = sum(
            1
            for tx in transactions
            if tx.get("customer_id") in valid_customer_ids
            and isinstance(tx.get("amount"), (int, float))
            and tx["amount"] > 0
        )
        completeness_ratio = valid_entries / len(transactions)
    else:
        completeness_ratio = 0.0
    completeness_points = round(completeness_ratio * 10, 1)

    total_score = round(
        repayment_points + consistency_points + low_overdue_points + completeness_points
    )
    total_score = max(0, min(100, int(total_score)))

    return {
        "score": total_score,
        "breakdown": {
            "repayment_rate": {
                "points": repayment_points,
                "max_points": 40,
                "explanation": f"{int(round(repayment_ratio * 100))}% of credit given has been repaid so far.",
            },
            "consistency": {
                "points": consistency_points,
                "max_points": 30,
                "explanation": f"Entries were recorded on {len(active_days)} out of the last 30 days.",
            },
            "low_overdue": {
                "points": low_overdue_points,
                "max_points": 20,
                "explanation": f"{len(customers) - overdue_count} of {len(customers)} customers are up to date with no 14+ day overdue balance.",
            },
            "completeness": {
                "points": completeness_points,
                "max_points": 10,
                "explanation": f"{int(round(completeness_ratio * 100))}% of ledger entries have a valid customer and amount.",
            },
        },
    }
