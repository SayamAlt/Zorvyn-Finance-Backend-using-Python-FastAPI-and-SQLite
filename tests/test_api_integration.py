import pytest

class TestTransactionsAPI:
    def test_create_transaction_admin(self, client):
        # Register and Login
        client.post("/api/auth/register", json={"username": "admin_t", "email": "a@t.com", "password": "p", "role": "admin"})
        token = client.post("/api/auth/login", data={"username": "admin_t", "password": "p"}).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        res = client.post("/api/transactions/", headers=headers, json={
            "amount": 500, "type": "income", "category": "Gift", "date": "2024-04-01"
        })
        assert res.status_code == 200
        assert res.json()["amount"] == 500

    def test_read_transactions_with_filters(self, client):
        client.post("/api/auth/register", json={"username": "filter_u", "email": "f@t.com", "password": "p", "role": "admin"})
        token = client.post("/api/auth/login", data={"username": "filter_u", "password": "p"}).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create different types
        client.post("/api/transactions/", headers=headers, json={"amount": 100, "type": "income", "category": "A", "date": "2024-04-01"})
        client.post("/api/transactions/", headers=headers, json={"amount": 200, "type": "expense", "category": "B", "date": "2024-04-02"})
        
        # Filter by type
        res = client.get("/api/transactions/?type=income", headers=headers)
        assert len(res.json()) == 1
        assert res.json()[0]["type"] == "income"

    def test_unauthorized_access(self, client):
        res = client.get("/api/transactions/")
        assert res.status_code == 401

class TestAnalyticsAPI:
    def test_analyst_can_access_summary(self, client):
        client.post("/api/auth/register", json={"username": "ana", "email": "ana@t.com", "password": "p", "role": "analyst"})
        token = client.post("/api/auth/login", data={"username": "ana", "password": "p"}).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        res = client.get("/api/analytics/summary", headers=headers)
        assert res.status_code == 200

    def test_viewer_cannot_access_global_summary(self, client):
        client.post("/api/auth/register", json={"username": "view", "email": "v@t.com", "password": "p", "role": "viewer"})
        token = client.post("/api/auth/login", data={"username": "view", "password": "p"}).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        res = client.get("/api/analytics/summary", headers=headers)
        assert res.status_code == 403
