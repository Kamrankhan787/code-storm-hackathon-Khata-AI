import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


# Use an in-memory SQLite DB with StaticPool so all test requests share one connection.
SQLALCHEMY_TEST_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture()
def client():
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


def test_health_check(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_create_and_list_customers(client):
    res = client.post("/customers", json={"name": "Ali", "phone": "923001234567"})
    assert res.status_code == 201
    created = res.json()
    assert created["name"] == "Ali"
    assert created["phone"] == "923001234567"
    assert created["balance"] == 0.0

    list_res = client.get("/customers")
    assert list_res.status_code == 200
    customers = list_res.json()
    assert len(customers) == 1
    assert customers[0]["id"] == created["id"]


def test_get_customer_not_found(client):
    res = client.get("/customers/999")
    assert res.status_code == 404


def test_transactions_and_balance_calculation(client):
    cust = client.post("/customers", json={"name": "Bilal"}).json()
    cid = cust["id"]

    t1 = client.post(
        "/transactions",
        json={"customer_id": cid, "type": "credit", "amount": 500, "note": "Sugar"},
    )
    assert t1.status_code == 201

    t2 = client.post(
        "/transactions",
        json={"customer_id": cid, "type": "payment", "amount": 200, "note": "Cash"},
    )
    assert t2.status_code == 201

    cust_detail = client.get(f"/customers/{cid}").json()
    assert cust_detail["balance"] == 300.0

    txs = client.get(f"/transactions?customer_id={cid}").json()
    assert len(txs) == 2

    del_res = client.delete(f"/transactions/{t2.json()['id']}")
    assert del_res.status_code == 200
    assert client.get(f"/customers/{cid}").json()["balance"] == 500.0


def test_validation_errors(client):
    # Blank customer name
    res = client.post("/customers", json={"name": "   "})
    assert res.status_code == 422

    cust = client.post("/customers", json={"name": "Usman"}).json()

    # Non-positive amount
    res_amount = client.post(
        "/transactions",
        json={"customer_id": cust["id"], "type": "credit", "amount": 0},
    )
    assert res_amount.status_code == 422

    # Invalid transaction type
    res_type = client.post(
        "/transactions",
        json={"customer_id": cust["id"], "type": "loan", "amount": 100},
    )
    assert res_type.status_code == 422

    # Unknown customer_id
    res_missing = client.post(
        "/transactions",
        json={"customer_id": 9999, "type": "credit", "amount": 100},
    )
    assert res_missing.status_code == 404


def test_voice_dashboard_and_trust_endpoints(client):
    voice_ok = client.post("/voice/parse", json={"text": "Ali ko 500 ka udhaar diya"})
    assert voice_ok.status_code == 200
    assert voice_ok.json() == {"name": "Ali", "amount": 500.0, "type": "credit"}

    voice_bad = client.post("/voice/parse", json={"text": "hello world"})
    assert voice_bad.status_code == 422

    cust = client.post("/customers", json={"name": "Ali"}).json()
    client.post(
        "/transactions",
        json={"customer_id": cust["id"], "type": "credit", "amount": 500},
    )

    summary = client.get("/dashboard/summary").json()
    assert summary["total_pending"] == 500.0
    assert summary["todays_entries"] == 1
    assert len(summary["top_debtors"]) == 1

    trust = client.get("/trust-score").json()
    assert 0 <= trust["score"] <= 100
    assert "repayment_rate" in trust["breakdown"]

