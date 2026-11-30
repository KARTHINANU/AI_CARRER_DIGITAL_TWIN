import httpx
import uuid

base_url = "http://127.0.0.1:8000/api/v1"
test_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
httpx.post(f"{base_url}/auth/register", json={
    "email": test_email, "password": "testpassword", "name": "Test User"
})
r = httpx.post(f"{base_url}/auth/login", data={
    "username": test_email, "password": "testpassword"
})
TOKEN = r.json()["access_token"]
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

# Also need to set profile so it doesn't fail?
httpx.post(f"{base_url}/profile", json={
    "target_domain": "IT",
    "target_role": "Software Engineer"
}, headers=HEADERS)

res = httpx.get(f"{base_url}/skill-gaps?target_domain=IT&target_role=Software Engineer", headers=HEADERS)
print("Status:", res.status_code)
print("Body:", res.text)
