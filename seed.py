from datetime import datetime, timedelta, timezone

from app.database import Base, SessionLocal, engine
from app.models import Customer, Transaction


def seed():
    """Populate SQLite with 6 sample customers and 40 transactions over 30 days."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # Reset existing data so running seed.py always gives a clean demo state.
        db.query(Transaction).delete()
        db.query(Customer).delete()
        db.commit()

        now = datetime.now(timezone.utc)

        customers_data = [
            {"name": "Ali Hassan", "phone": "923001234567"},
            {"name": "Bilal Ahmed", "phone": "923217654321"},
            {"name": "Usman Tariq", "phone": "923331122334"},
            {"name": "Zainab Bibi", "phone": "923459988776"},
            {"name": "Farhan Malik", "phone": None},
            {"name": "Sadia Raza", "phone": "923124455667"},
        ]

        customers = []
        for item in customers_data:
            c = Customer(
                name=item["name"],
                phone=item["phone"],
                created_at=now - timedelta(days=30),
            )
            db.add(c)
            customers.append(c)
        db.flush()

        # (customer_index, type, amount, note, days_ago) -> 40 realistic entries
        entries = [
            (0, "credit", 1500, "Atta and sugar", 29),
            (0, "payment", 1000, "Cash payment", 25),
            (0, "credit", 800, "Cooking oil 2L", 20),
            (0, "payment", 800, "Cleared oil", 16),
            (0, "credit", 1200, "Rice 5kg", 10),
            (0, "credit", 500, "Tea and milk", 4),
            (0, "payment", 500, "Partial payment", 1),
            (0, "credit", 600, "Biscuits and soap", 0),

            (1, "credit", 2500, "Monthly grocery", 28),
            (1, "credit", 900, "Pulses and spices", 22),
            (1, "payment", 1200, "Cash received", 18),
            (1, "credit", 1100, "Flour bag", 12),
            (1, "credit", 750, "Cold drinks", 5),
            (1, "payment", 500, "Evening payment", 2),
            (1, "credit", 450, "Bread and eggs", 0),

            (2, "credit", 3000, "Shop supplies", 27),
            (2, "payment", 1000, "First installment", 21),
            (2, "credit", 1500, "Detergent and oil", 19),
            # No payment in last 14 days for Usman so overdue logic can be demonstrated.
            (2, "credit", 600, "Snacks", 15),

            (3, "credit", 1800, "Kitchen staples", 26),
            (3, "payment", 1800, "Full payment", 20),
            (3, "credit", 950, "Sugar and tea", 13),
            (3, "payment", 950, "Paid next day", 12),
            (3, "credit", 700, "Ghee 1kg", 6),
            (3, "payment", 400, "Partial cash", 3),
            (3, "payment", 300, "Remaining cleared", 0),

            (4, "credit", 1400, "Tea stall supplies", 24),
            (4, "payment", 700, "Half paid", 20),
            (4, "credit", 1100, "Milk cartons", 17),
            # Also overdue (>14 days since last payment) with no phone number.
            (4, "credit", 500, "Sugar 3kg", 11),

            (5, "credit", 2000, "Household ration", 23),
            (5, "payment", 1500, "Cash received", 18),
            (5, "credit", 850, "Cooking oil", 14),
            (5, "payment", 850, "Cleared", 9),
            (5, "credit", 1300, "Rice and lentils", 7),
            (5, "payment", 600, "Advance", 5),
            (5, "credit", 400, "Spices", 3),
            (5, "payment", 400, "Paid", 2),
            (5, "credit", 550, "Milk and bread", 1),
            (5, "credit", 350, "Eggs 1 dozen", 0),
        ]

        for idx, tx_type, amount, note, days_ago in entries:
            tx = Transaction(
                customer_id=customers[idx].id,
                type=tx_type,
                amount=amount,
                note=note,
                date=now - timedelta(days=days_ago),
            )
            db.add(tx)

        db.commit()
        print(f"Seeded {len(customers)} customers and {len(entries)} transactions.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
