from tests.conftest import make_user


def _seed(client, u):
    client.post("/api/v1/sales", json={"user_id": u, "brand": "brand_1", "earning": 1000})
    client.post("/api/v1/advance-payouts/run")  # +100


def test_failed_withdrawal_refunds_balance(client):
    u = make_user(client)
    _seed(client, u)

    assert client.get(f"/api/v1/users/{u}/balance").json()["balance"] == 100

    w = client.post("/api/v1/withdrawals", json={"user_id": u, "amount": 40}).json()
    assert client.get(f"/api/v1/users/{u}/balance").json()["balance"] == 60

    r = client.post(
        f"/api/v1/withdrawals/{w['id']}/mark-failed",
        json={"status": "failed", "reason": "gateway_down"},
    )
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "failed"

    # Balance restored to full 100
    assert client.get(f"/api/v1/users/{u}/balance").json()["balance"] == 100


def test_success_does_not_refund(client):
    u = make_user(client)
    _seed(client, u)

    w = client.post("/api/v1/withdrawals", json={"user_id": u, "amount": 40}).json()
    r = client.post(f"/api/v1/withdrawals/{w['id']}/mark-success", json={"reference": "TXN123"})
    assert r.status_code == 200
    assert client.get(f"/api/v1/users/{u}/balance").json()["balance"] == 60


def test_double_mark_is_conflict(client):
    u = make_user(client)
    _seed(client, u)
    w = client.post("/api/v1/withdrawals", json={"user_id": u, "amount": 40}).json()
    client.post(f"/api/v1/withdrawals/{w['id']}/mark-success", json={})
    r = client.post(f"/api/v1/withdrawals/{w['id']}/mark-failed", json={"status": "failed"})
    assert r.status_code == 409
