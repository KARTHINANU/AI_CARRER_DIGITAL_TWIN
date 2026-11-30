import httpx
import sys
import uuid

base_url = "http://127.0.0.1:8000/api/v1"

# 1. Health
print("--- Health ---")
r = httpx.get(f"{base_url}/health")
print("Health Status:", r.status_code)
if r.status_code == 200:
    print("Health Data:", r.json())

# 2. Auth Register
print("\n--- Register ---")
test_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
r_reg = httpx.post(f"{base_url}/auth/register", json={
    "email": test_email,
    "password": "testpassword123",
    "name": "Test User"
})
print("Register Status:", r_reg.status_code)

# 3. Auth Login
print("\n--- Login ---")
r_login = httpx.post(f"{base_url}/auth/login", data={
    "username": test_email,
    "password": "testpassword123"
})
print("Login Status:", r_login.status_code)
if r_login.status_code == 200:
    print("JWT received!")
else:
    print("Login Data:", r_login.json())
