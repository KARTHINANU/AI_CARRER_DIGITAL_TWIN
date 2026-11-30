def test_create_profile(client, test_token):
    response = client.post(
        "/api/v1/profile",
        headers={"Authorization": f"Bearer {test_token}"},
        json={"degree": "B.Tech", "branch": "CSE", "cgpa": 8.5, "graduation_year": 2025}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["degree"] == "B.Tech"
    assert data["cgpa"] == 8.5

def test_create_profile_duplicate(client, test_token):
    # Create first
    client.post(
        "/api/v1/profile",
        headers={"Authorization": f"Bearer {test_token}"},
        json={"degree": "B.Tech"}
    )
    # Try again
    response = client.post(
        "/api/v1/profile",
        headers={"Authorization": f"Bearer {test_token}"},
        json={"degree": "M.Tech"}
    )
    assert response.status_code == 409

def test_get_profile(client, test_token):
    # Create first
    client.post(
        "/api/v1/profile",
        headers={"Authorization": f"Bearer {test_token}"},
        json={"degree": "B.Tech"}
    )
    # Get profile
    response = client.get(
        "/api/v1/profile",
        headers={"Authorization": f"Bearer {test_token}"}
    )
    assert response.status_code == 200
    assert response.json()["degree"] == "B.Tech"

def test_get_profile_not_found(client, test_token):
    response = client.get(
        "/api/v1/profile",
        headers={"Authorization": f"Bearer {test_token}"}
    )
    assert response.status_code == 404

def test_update_profile(client, test_token):
    # Create first
    client.post(
        "/api/v1/profile",
        headers={"Authorization": f"Bearer {test_token}"},
        json={"degree": "B.Tech"}
    )
    # Update profile
    response = client.put(
        "/api/v1/profile",
        headers={"Authorization": f"Bearer {test_token}"},
        json={"cgpa": 9.0}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["degree"] == "B.Tech"
    assert data["cgpa"] == 9.0

def test_unauthenticated_profile_access(client):
    response = client.get("/api/v1/profile")
    assert response.status_code == 401
