import httpx
import json

BASE_URL = "http://127.0.0.1:8000/api/v1"

# 1. Register a test user
test_user = f"test_{__import__('uuid').uuid4().hex[:8]}@example.com"
r = httpx.post(f"{BASE_URL}/auth/register", json={
    "email": test_user,
    "name": "Live DB Tester",
    "password": "password123"
})
if r.status_code != 201:
    print("Registration failed:", r.text)

# 2. Login
r = httpx.post(f"{BASE_URL}/auth/login", data={
    "username": test_user,
    "password": "password123"
})
token = r.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# 3. Test SQL
print("Running SQL Assessment...")
sql_r = httpx.post(f"{BASE_URL}/assessments/sql/run", json={
    "problem_id": "sql_0",
    "source_code": "SELECT DISTINCT salary FROM employees ORDER BY salary DESC LIMIT 1 OFFSET 1;"
}, headers=headers)
print("SQL Status:", sql_r.status_code)
if sql_r.status_code == 200:
    print("SQL Result:", sql_r.json().get("passed"))

# 4. Test Coding (Judge0)
print("Running Coding Assessment...")
code_r = httpx.post(f"{BASE_URL}/assessments/code/run", json={
    "problem_id": "0",
    "language": "python",
    "source_code": "def two_sum(nums, target):\n    seen = {}\n    for i, num in enumerate(nums):\n        if target - num in seen:\n            return [seen[target - num], i]\n        seen[num] = i\n"
}, headers=headers)
print("Code Submission Status:", code_r.status_code)

if code_r.status_code == 201:
    token = code_r.json().get("submission_token")

    import time
    while True:
        time.sleep(1)
        res_r = httpx.get(f"{BASE_URL}/assessments/code/result/{token}", headers=headers)
        if res_r.status_code == 200:
            if res_r.json().get("status_id", 0) > 2:
                print("Code Finished. Passed:", res_r.json().get("passed"))
                break
        else:
            print("Code polling failed:", res_r.text)
            break

# 5. Check Database
import psycopg2
conn = psycopg2.connect("postgresql://postgres:2005@localhost:5432/career_digital_twin")
cursor = conn.cursor()
cursor.execute("SELECT id, user_id, assessment_type, score, max_score, percentage FROM assessments ORDER BY created_at DESC LIMIT 2;")
rows = cursor.fetchall()
print("\n--- DB RESULTS ---")
for row in rows:
    print(f"DB Row - Type: {row[2]}, Score: {row[3]}, Max Score: {row[4]}, Percentage: {row[5]}")

cursor.close()
conn.close()
