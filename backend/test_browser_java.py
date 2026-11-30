import httpx
import uuid
import time

base_url = "http://127.0.0.1:8000/api/v1"

def get_test_token():
    test_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    httpx.post(f"{base_url}/auth/register", json={
        "email": test_email,
        "password": "testpassword",
        "name": "Test User"
    })
    r = httpx.post(f"{base_url}/auth/login", data={
        "username": test_email,
        "password": "testpassword"
    })
    return r.json()["access_token"]

TOKEN = get_test_token()
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

code = """class Solution {
    public int[] twoSum(int[] nums, int target) {
        // your code here
        return new int[]{0, 1};
    }
}"""

print("Submitting code...")
res = httpx.post(f"{base_url}/assessments/code/run", json={
    "problem_id": "0",
    "language": "Java",
    "source_code": code
}, headers=HEADERS)

print(res.status_code, res.json())
token = res.json()["submission_token"]

while True:
    res_get = httpx.get(f"{base_url}/assessments/code/result/{token}", headers=HEADERS)
    data = res_get.json()
    if data.get("status_id", 0) > 2:
        print(data)
        break
    time.sleep(1)
