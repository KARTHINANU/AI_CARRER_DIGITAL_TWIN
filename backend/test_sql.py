import httpx
import uuid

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

query = """
WITH t AS (
    SELECT salary,
           DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk
    FROM employees
)
SELECT salary
FROM t
WHERE rnk = 2;
"""

res = httpx.post(f"{base_url}/assessments/sql/run", json={
    "problem_id": "sql_0",
    "source_code": query
}, headers={"Authorization": f"Bearer {TOKEN}"}, timeout=10.0)

print(res.json())
