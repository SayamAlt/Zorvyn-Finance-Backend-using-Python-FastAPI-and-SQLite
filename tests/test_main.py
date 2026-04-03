import pytest

def test_register_and_login(client):
    # Register
    response = client.post("/api/auth/register", json={
        "username": "testuser_main",
        "email": "test_main@example.com",
        "password": "password123",
        "role": "viewer"
    })
    assert response.status_code == 200
    assert response.json()["username"] == "testuser_main"

    # Login
    response = client.post("/api/auth/login", data={
        "username": "testuser_main",
        "password": "password123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_rbac_viewer_cannot_create_transaction(client):
    # Register viewer
    client.post("/api/auth/register", json={
        "username": "viewer_rbac",
        "email": "viewer_rbac@example.com",
        "password": "password",
        "role": "viewer"
    })
    
    # Login
    login_res = client.post("/api/auth/login", data={"username": "viewer_rbac", "password": "password"})
    token = login_res.json()["access_token"]
    
    # Try to create transaction
    response = client.post(
        "/api/transactions/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "amount": 100,
            "type": "expense",
            "category": "Food",
            "date": "2024-04-01"
        }
    )
    assert response.status_code == 403
