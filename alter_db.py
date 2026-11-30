import psycopg2

conn = psycopg2.connect("postgresql://postgres:2005@localhost:5432/career_digital_twin")
cursor = conn.cursor()
try:
    cursor.execute("ALTER TABLE interview_assessments ADD COLUMN metadata_ JSONB;")
    conn.commit()
    print("Added metadata_ column successfully.")
except Exception as e:
    print("Error or already exists:", e)
    
cursor.close()
conn.close()
