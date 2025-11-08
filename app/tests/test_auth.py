def test_register_and_login(client):
    # Register a new user
    resp = client.post("/auth/register", json={"email": "test@example.com", "password": "secret"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == "test@example.com"

    # Login
    resp = client.post("/auth/token", data={"username": "test@example.com", "password": "secret"})
    assert resp.status_code == 200
    token_data = resp.json()
    assert "access_token" in token_data

    # Get current user
    headers = {"Authorization": f"Bearer {token_data['access_token']}"}
    resp = client.get("/auth/me", headers=headers)
    assert resp.status_code == 200
    me = resp.json()
    assert me["email"] == "test@example.com"
