from tests.conftest import make_user


def _seed_balance(client, user_id, amount=100):
    # 10 sales of `amount` earning → advance credits amount
    for _ in range(1):
        client.post("/api/v1/sales", json={"user_id": user_id, "brand": "brand_1", "earning": amount * 10})
    client.post("/api/v1/advance-payouts/run")


def test_second_withdrawal_within_24h_is_rate_limited(client):
    u = make_user(client)
    _seed_balance(client, u, 100)  # balance = 100

    r1 = client.post("/api/v1/withdrawals", json={"user_id": u, "amount": 10})
    assert r1.status_code == 201, r1.text

    r2 = client.post("/api/v1/withdrawals", json={"user_id": u, "amount": 5})
    assert r2.status_code == 429
    body = r2.json()
    assert body["error"]["code"] == "rate_limited"
    assert body["error"]["retry_after_seconds"] > 0


def test_insufficient_balance_rejected(client):
    u = make_user(client)
    r = client.post("/api/v1/withdrawals", json={"user_id": u, "amount": 10})
    assert r.status_code == 400
    assert "insufficient" in r.json()["error"]["message"]
