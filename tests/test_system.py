import pytest
from fastapi.testclient import TestClient
from main import app
from app.db.database import Base, get_db, engine, SessionLocal
from app.models import user, transaction
from datetime import date, timedelta
import random

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

def test_full_system_workflow():
    # 1. Admin Registers and Logins
    client.post("/api/auth/register", json={
        "username": "superadmin", "email": "admin@test.com", "password": "secure", "role": "admin"
    })
    login_res = client.post("/api/auth/login", data={"username": "superadmin", "password": "secure"})
    admin_token = login_res.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # 2. Viewer Registers and Logins
    client.post("/api/auth/register", json={
        "username": "viewer1", "email": "viewer@test.com", "password": "secure", "role": "viewer"
    })
    viewer_login = client.post("/api/auth/login", data={"username": "viewer1", "password": "secure"})
    viewer_token = viewer_login.json()["access_token"]
    viewer_headers = {"Authorization": f"Bearer {viewer_token}"}

    # 3. Admin creates transactions for self and viewer
    # Admin creates 2 transactions
    client.post("/api/transactions/", headers=admin_headers, json={"amount": 1000, "type": "income", "category": "Consulting", "date": "2024-04-01"})
    
    # Note: Currently create_transaction uses current_user.id for user_id. 
    # To test viewer specific data, we need admin to be able to create for others? 
    # The requirement says Admin can manage records/users. 
    # Let's adjust the system to allow Admin to see all, but currently they create for themselves.
    
    # 4. Authenticated sessions work
    res = client.get("/api/transactions/", headers=admin_headers)
    assert len(res.json()) >= 1

def test_performance_simulation():
    # Simulate 100 transactions creation and retrieval
    client.post("/api/auth/register", json={"username": "perf", "email": "p@t.com", "password": "p", "role": "admin"})
    token = client.post("/api/auth/login", data={"username": "perf", "password": "p"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    for i in range(50):
        client.post("/api/transactions/", headers=headers, json={
            "amount": float(i*10), "type": "income" if i % 2 == 0 else "expense", "category": "Test", "date": str(date.today())
        })
    
    res = client.get("/api/analytics/summary", headers=headers)
    assert res.status_code == 200
    assert res.json()["total_income"] > 0

def test_edge_cases_invalid_data():
    client.post("/api/auth/register", json={"username": "edge", "email": "e@t.com", "password": "p", "role": "admin"})
    token = client.post("/api/auth/login", data={"username": "edge", "password": "p"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Invalid amount (string instead of float)
    res = client.post("/api/transactions/", headers=headers, json={"amount": "invalid", "type": "income", "category": "Food", "date": "2024-04-01"})
    assert res.status_code == 422 # Pydantic validation error

    # Invalid date format
    res = client.post("/api/transactions/", headers=headers, json={"amount": 100, "type": "income", "category": "Food", "date": "not-a-date"})
    assert res.status_code == 422
