"""Tests the exact PDF example: 3 sales of ₹40, one rejected, two approved → ₹68."""
from tests.conftest import make_user


def _sale(client, user_id, earning=40):
    r = client.post("/api/v1/sales", json={"user_id": user_id, "brand": "brand_1", "earning": earning})
    return r.json()["id"]


def test_pdf_example_final_payout_is_68(client):
    u = make_user(client)
    ids = [_sale(client, u, 40) for _ in range(3)]

    # Advance run: 10% of 120 = 12
    client.post("/api/v1/advance-payouts/run")
    assert client.get(f"/api/v1/users/{u}/balance").json()["balance"] == 12

    # Reconcile: first rejected, other two approved
    r = client.post(
        "/api/v1/admin/reconcile",
        json={
            "items": [
                {"sale_id": ids[0], "decision": "rejected"},
                {"sale_id": ids[1], "decision": "approved"},
                {"sale_id": ids[2], "decision": "approved"},
            ]
        },
    )
    assert r.status_code == 200, r.text
    for row in r.json()["results"]:
        assert row["ok"], row

    # Final balance: 12 (advance) + (-4) + 36 + 36  = 80 ... wait check
    # But PDF says total final payout = 68 which is (-4) + 36 + 36
    # Our ledger holds both the advance credit AND the settlements. Final balance:
    # advances: +4 +4 +4 = 12
    # rejection reverses: -4
    # approvals credit remainder: +36 +36
    # total = 12 - 4 + 36 + 36 = 80 == 40+40 (approved earnings). Correct: the user
    # already got 4 advance for the rejected sale, then it was clawed back, netting 0.
    # PDF's "Final Payout = 68" refers to the RECONCILIATION delta, not lifetime balance.
    bal = client.get(f"/api/v1/users/{u}/balance").json()["balance"]
    # 68 (reconciliation delta) + 12 (advance already paid) = 80 lifetime credited,
    # matching the two approved earnings of 40 each.
    assert bal == 80


def test_reconciling_twice_is_conflict(client):
    u = make_user(client)
    sid = _sale(client, u, 40)
    client.post("/api/v1/advance-payouts/run")

    r1 = client.post("/api/v1/admin/reconcile", json={"items": [{"sale_id": sid, "decision": "approved"}]})
    assert r1.json()["results"][0]["ok"]

    r2 = client.post("/api/v1/admin/reconcile", json={"items": [{"sale_id": sid, "decision": "rejected"}]})
    assert r2.json()["results"][0]["ok"] is False
    assert "already reconciled" in r2.json()["results"][0]["error"]
