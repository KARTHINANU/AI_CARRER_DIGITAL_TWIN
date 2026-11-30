import httpx
import json
import pymupdf

BASE_URL = "http://127.0.0.1:8000/api/v1"

# Create a test PDF
doc = pymupdf.open()
page = doc.new_page()
page.insert_text(pymupdf.Point(50, 50), "John Doe\nSoftware Engineer\nSkills: Python, Java, SQL, Machine Learning\nExperience:\n- Built a scalable backend in Python\n- Designed PostgreSQL database schema\nCertifications:\n- AWS Certified Developer")
pdf_path = "test_resume.pdf"
doc.save(pdf_path)
doc.close()

# 1. Register/Login
test_user = f"test_{__import__('uuid').uuid4().hex[:8]}@example.com"
httpx.post(f"{BASE_URL}/auth/register", json={
    "email": test_user,
    "name": "Live Resume Tester",
    "password": "password123"
})
r = httpx.post(f"{BASE_URL}/auth/login", data={"username": test_user, "password": "password123"})
token = r.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# 2. Upload Resume
print("Uploading Resume...")
with open(pdf_path, "rb") as f:
    files = {"file": ("test_resume.pdf", f, "application/pdf")}
    upload_r = httpx.post(f"{BASE_URL}/resumes/upload", headers=headers, files=files)

print("Upload Status:", upload_r.status_code)
if upload_r.status_code == 201:
    res = upload_r.json()
    print("Parsed Data Extraction:")
    print(json.dumps(res.get("parsed_data", {}), indent=2))
else:
    print("Upload Failed:", upload_r.text)
