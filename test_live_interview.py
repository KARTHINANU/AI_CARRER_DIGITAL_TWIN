import httpx
import json

BASE_URL = "http://127.0.0.1:8000/api/v1"

# 1. Register a test user
test_user = f"test_{__import__('uuid').uuid4().hex[:8]}@example.com"
r = httpx.post(f"{BASE_URL}/auth/register", json={
    "email": test_user,
    "name": "Live Interview Tester",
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

# 3. Get Questions
print("Fetching Interview Questions...")
q_r = httpx.get(f"{BASE_URL}/assessments/interview/questions", headers=headers)
print("Questions Status:", q_r.status_code)
if q_r.status_code != 200:
    print("Failed:", q_r.text)
    exit(1)

attempt_id = q_r.json()["attempt_id"]
first_q_id = q_r.json()["questions"][0]["id"]

# 4. Submit Answer
print("Submitting Interview Answer...")
good_answer = "First, we use encapsulation. Second, polymorphism allows reuse. Third, inheritance is helpful. For example, classes and objects."
sub_r = httpx.post(f"{BASE_URL}/assessments/interview/submit", json={
    "attempt_id": attempt_id,
    "answers": {
        first_q_id: good_answer
    }
}, headers=headers)

print("Submit Status:", sub_r.status_code)
print("Submit Response:", json.dumps(sub_r.json(), indent=2))

# 5. Check Database
import psycopg2
print("\n--- DB RESULTS ---")
conn = psycopg2.connect("postgresql://postgres:2005@localhost:5432/career_digital_twin")
cursor = conn.cursor()

print("\nFROM interview_assessments:")
cursor.execute("SELECT id, user_id, communication_score, clarity_score, structure_score, confidence_score, filler_score, relevance_score, created_at FROM interview_assessments ORDER BY created_at DESC LIMIT 1;")
row = cursor.fetchone()
if row:
    print(f"ID: {row[0]}, Score: {row[2]}, Clarity: {row[3]}, Structure: {row[4]}, Confidence: {row[5]}, Filler: {row[6]}, Relevance: {row[7]}")
else:
    print("No row found.")

print("\nFROM assessments (mirrored):")
cursor.execute("SELECT assessment_type, score, max_score, percentage, created_at FROM assessments WHERE assessment_type = 'interview' ORDER BY created_at DESC LIMIT 1;")
row2 = cursor.fetchone()
if row2:
    print(f"Type: {row2[0]}, Score: {row2[1]}, Max Score: {row2[2]}, Percentage: {row2[3]}")
else:
    print("No row found.")

cursor.close()
conn.close()
