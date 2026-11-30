from typing import List, Dict, Any

class SqlProblem:
    def __init__(self, problem_id: str, title: str, description: str, schema: str, expected_query: str, order_sensitive: bool = False):
        self.problem_id = problem_id
        self.title = title
        self.description = description
        self.schema = schema
        self.expected_query = expected_query
        self.order_sensitive = order_sensitive

SQL_PROBLEMS = {
    "sql_0": SqlProblem(
        problem_id="sql_0",
        title="Second Highest Salary",
        description="Write a query returning the second highest distinct salary from the employees table.",
        schema="employees(employee_id, name, department_id, salary, hire_date)\ndepartments(department_id, department_name)",
        expected_query="SELECT DISTINCT salary FROM employees ORDER BY salary DESC LIMIT 1 OFFSET 1;"
    ),
    "sql_1": SqlProblem(
        problem_id="sql_1",
        title="Department Average Salary",
        description="Find department names and their average salary for departments whose average salary is greater than 80000. Return department_name and avg_salary.",
        schema="employees(employee_id, name, department_id, salary, hire_date)\ndepartments(department_id, department_name)",
        expected_query="""
            SELECT d.department_name, AVG(e.salary) as avg_salary
            FROM departments d
            JOIN employees e ON d.department_id = e.department_id
            GROUP BY d.department_name
            HAVING AVG(e.salary) > 80000;
        """
    ),
    "sql_2": SqlProblem(
        problem_id="sql_2",
        title="Employee + Department JOIN",
        description="Return employee name, department name and salary for all employees.",
        schema="employees(employee_id, name, department_id, salary, hire_date)\ndepartments(department_id, department_name)",
        expected_query="""
            SELECT e.name, d.department_name, e.salary
            FROM employees e
            JOIN departments d ON e.department_id = d.department_id;
        """
    ),
    "sql_3": SqlProblem(
        problem_id="sql_3",
        title="Rank Employees",
        description="Return employees (name, salary) with their salary rank within the company (highest salary is rank 1). Return name, salary, and rank.",
        schema="employees(employee_id, name, department_id, salary, hire_date)",
        expected_query="""
            SELECT name, salary, RANK() OVER (ORDER BY salary DESC) as rank
            FROM employees;
        """,
        order_sensitive=True
    ),
    "sql_4": SqlProblem(
        problem_id="sql_4",
        title="Highest Paid Employee Per Department",
        description="Return the highest-paid employee's name, department_id, and salary from each department.",
        schema="employees(employee_id, name, department_id, salary, hire_date)",
        expected_query="""
            WITH RankedEmployees AS (
                SELECT name, department_id, salary,
                       RANK() OVER (PARTITION BY department_id ORDER BY salary DESC) as rnk
                FROM employees
            )
            SELECT name, department_id, salary
            FROM RankedEmployees
            WHERE rnk = 1;
        """
    )
}

def get_sql_problem(problem_id: str) -> SqlProblem | None:
    return SQL_PROBLEMS.get(problem_id)
