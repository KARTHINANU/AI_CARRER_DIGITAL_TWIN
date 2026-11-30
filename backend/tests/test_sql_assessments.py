import pytest
from app.sql_problems.validator import validate_sql
from app.sql_problems.executor import execute_sql
from app.sql_problems.problems import get_sql_problem

def test_sql_questions_endpoint(client, test_token):
    res = client.get("/api/v1/assessments/sql/questions", headers={"Authorization": f"Bearer {test_token}"})
    assert res.status_code == 200
    data = res.json()
    assert len(data) > 0
    assert "problem_id" in data[0]

def test_sql_run_unauthorized(client):
    res = client.post("/api/v1/assessments/sql/run", json={"problem_id": "sql_0", "source_code": "SELECT * FROM employees"})
    assert res.status_code == 401

def test_sql_validation_allowed():
    assert validate_sql("SELECT * FROM employees") is True
    assert validate_sql("SELECT name, salary FROM employees WHERE salary > 1000 ORDER BY salary DESC") is True
    assert validate_sql("SELECT e.name, d.department_name FROM employees e JOIN departments d ON e.department_id = d.department_id") is True
    assert validate_sql("WITH ranked AS (SELECT name, RANK() OVER (ORDER BY salary DESC) as r FROM employees) SELECT * FROM ranked") is True

def test_sql_validation_rejected():
    with pytest.raises(ValueError, match="only read-only SELECT"):
        validate_sql("INSERT INTO employees (name) VALUES ('test')")
    with pytest.raises(ValueError, match="only read-only SELECT"):
        validate_sql("UPDATE employees SET salary = 1000")
    with pytest.raises(ValueError, match="only read-only SELECT"):
        validate_sql("DELETE FROM employees")
    with pytest.raises(ValueError, match="only read-only SELECT"):
        validate_sql("DROP TABLE employees")
    with pytest.raises(ValueError, match="Only a single SQL"):
        validate_sql("SELECT * FROM employees; DROP TABLE employees;")
    with pytest.raises(ValueError, match="destructive operations are not allowed inside CTEs"):
        validate_sql("WITH del AS (DELETE FROM employees RETURNING *) SELECT * FROM del")

def test_sql_run_correct(client, test_token):
    res = client.post("/api/v1/assessments/sql/run", json={
        "problem_id": "sql_0",
        "source_code": "SELECT DISTINCT salary FROM employees ORDER BY salary DESC LIMIT 1 OFFSET 1;"
    }, headers={"Authorization": f"Bearer {test_token}"})
    
    assert res.status_code == 200
    data = res.json()
    assert data["passed"] is True
    assert data["status"] == "Accepted"
    assert data["score"] == 100
    assert len(data["returned_rows"]) == 1

def test_sql_run_wrong_answer(client, test_token):
    res = client.post("/api/v1/assessments/sql/run", json={
        "problem_id": "sql_0",
        "source_code": "SELECT MIN(salary) FROM employees;"
    }, headers={"Authorization": f"Bearer {test_token}"})
    
    assert res.status_code == 200
    data = res.json()
    assert data["passed"] is False
    assert data["status"] == "Wrong Answer"
    assert data["score"] == 0

def test_sql_run_db_isolation(client, test_token):
    res = client.post("/api/v1/assessments/sql/run", json={
        "problem_id": "sql_0",
        "source_code": "SELECT * FROM users;" # users table does not exist in career_assessment db
    }, headers={"Authorization": f"Bearer {test_token}"})
    
    assert res.status_code == 200
    data = res.json()
    assert data["passed"] is False
    assert "SQL Error" in data["status"]
    assert "does not exist" in data["status"]

def test_sql_run_destructive_fail(client, test_token):
    res = client.post("/api/v1/assessments/sql/run", json={
        "problem_id": "sql_0",
        "source_code": "DROP TABLE employees;"
    }, headers={"Authorization": f"Bearer {test_token}"})
    
    assert res.status_code == 200
    data = res.json()
    assert data["passed"] is False
    assert "Query rejected" in data["status"]

from app.sql_problems.executor import compare_results
from decimal import Decimal

def test_compare_results_decimals():
    # 1. Decimal vs Decimal with different precision
    assert compare_results(["col"], [[Decimal("90000.00")]], ["col2"], [[Decimal("90000.0")]]) is True
    # 2. Decimal vs float
    assert compare_results(["col"], [[Decimal("90000.00")]], ["col2"], [[90000.0]]) is True
    # 3. int vs float
    assert compare_results(["col"], [[90000]], ["col2"], [[90000.0]]) is True
    # 4. NULL vs NULL
    assert compare_results(["col"], [[None]], ["col2"], [[None]]) is True
    # 5. Different numeric values
    assert compare_results(["col"], [[90000]], ["col2"], [[80000]]) is False
    # 6. Different row counts
    assert compare_results(["col"], [[1], [2]], ["col2"], [[1]]) is False
    # 7. Different columns length
    assert compare_results(["c1", "c2"], [[1, 2]], ["c1"], [[1]]) is False

def test_compare_results_ordering():
    # 8. Same unordered rows with different order -> equal when order_sensitive=false
    expected = [[1, "a"], [2, "b"]]
    actual = [[2, "b"], [1, "a"]]
    assert compare_results(["c1", "c2"], expected, ["c1", "c2"], actual, order_sensitive=False) is True
    
    # 9. Same rows with different order -> NOT equal when order_sensitive=true
    assert compare_results(["c1", "c2"], expected, ["c1", "c2"], actual, order_sensitive=True) is False

def test_sql_run_second_highest_salary_alias(client, test_token):
    # 10. The exact Second Highest Salary query shown above
    query = """
    SELECT MAX(salary) AS second_highest_salary
    FROM employees
    WHERE salary < (SELECT MAX(salary) FROM employees);
    """
    res = client.post("/api/v1/assessments/sql/run", json={
        "problem_id": "sql_0",
        "source_code": query
    }, headers={"Authorization": f"Bearer {test_token}"})
    
    assert res.status_code == 200
    data = res.json()
    assert data["passed"] is True
    assert data["status"] == "Accepted"
    assert data["score"] == 100

