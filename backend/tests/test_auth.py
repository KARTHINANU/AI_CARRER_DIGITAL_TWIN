def test_register_success(client):
    response = client.post(
        "/api/v1/auth/register",
        json={"name": "New User", "email": "newuser@example.com", "password": "securepassword"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert data["name"] == "New User"
    assert "password" not in data
    assert "password_hash" not in data

def test_register_duplicate_email(client, test_user):
    response = client.post(
        "/api/v1/auth/register",
        json={"name": "Duplicate", "email": "testuser@example.com", "password": "securepassword"}
    )
    assert response.status_code == 409

def test_register_invalid_email(client):
    response = client.post(
        "/api/v1/auth/register",
        json={"name": "Invalid", "email": "not-an-email", "password": "securepassword"}
    )
    assert response.status_code == 422

def test_register_short_password(client):
    response = client.post(
        "/api/v1/auth/register",
        json={"name": "Short", "email": "short@example.com", "password": "short"}
    )
    assert response.status_code == 422

def test_login_success(client, test_user):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "testuser@example.com", "password": "testpassword"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_login_incorrect_password(client, test_user):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "testuser@example.com", "password": "wrongpassword"}
    )
    assert response.status_code == 401

def test_login_unknown_email(client):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "unknown@example.com", "password": "testpassword"}
    )
    assert response.status_code == 401

def test_get_current_user(client, test_token, test_user):
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {test_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == test_user.email
    assert data["id"] == str(test_user.id)
    assert "password" not in data
    assert "password_hash" not in data

def test_get_current_user_no_token(client):
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401
