from tests.conftest import make_user


def _sale(client, user_id, earning=40):
    r = client.post("/api/v1/sales", json={"user_id": user_id, "brand": "brand_1", "earning": earning})
    assert r.status_code == 201, r.text
    return r.json()


def test_advance_payout_credits_10_percent(client):
    u = make_user(client)
    for _ in range(3):
        _sale(client, u, 40)

    r = client.post("/api/v1/advance-payouts/run")
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["sales_processed"] == 3
    assert data["total_advance_paid"] == 12  # 10% of 40 * 3

    bal = client.get(f"/api/v1/users/{u}/balance").json()
    assert bal["balance"] == 12


def test_advance_payout_is_idempotent(client):
    u = make_user(client)
    for _ in range(3):
        _sale(client, u, 40)

    for _ in range(5):  # run 5 times
        client.post("/api/v1/advance-payouts/run")

    bal = client.get(f"/api/v1/users/{u}/balance").json()
    assert bal["balance"] == 12, "advance must be paid only once per sale"
