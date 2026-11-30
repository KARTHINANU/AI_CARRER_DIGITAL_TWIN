import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

DB_HOST = "localhost"
DB_PORT = "5432"
DB_USER = "postgres"
DB_PASS = "2005"

DB_ASSESS_NAME = "career_assessment"
RO_USER = "career_assessment_user"
RO_PASS = "assessment_pass"

def setup_db():
    # 1. Connect to default postgres to create db and user
    conn = psycopg2.connect(host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASS, dbname="postgres")
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()

    try:
        cursor.execute(f"DROP DATABASE IF EXISTS {DB_ASSESS_NAME};")
        cursor.execute(f"CREATE DATABASE {DB_ASSESS_NAME};")
    except Exception as e:
        print("Database creation error:", e)

    try:
        cursor.execute(f"DROP USER IF EXISTS {RO_USER};")
        cursor.execute(f"CREATE USER {RO_USER} WITH PASSWORD '{RO_PASS}';")
    except Exception as e:
        print("User creation error:", e)
        
    cursor.close()
    conn.close()

    # 2. Connect to the new database to create tables and grant permissions
    conn = psycopg2.connect(host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASS, dbname=DB_ASSESS_NAME)
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()

    schema_sql = """
    DROP TABLE IF EXISTS employees, departments, customers, orders, products CASCADE;

    CREATE TABLE departments (
        department_id INT PRIMARY KEY,
        department_name VARCHAR(100)
    );

    CREATE TABLE employees (
        employee_id INT PRIMARY KEY,
        name VARCHAR(100),
        department_id INT REFERENCES departments(department_id),
        salary DECIMAL(10, 2),
        hire_date DATE
    );

    CREATE TABLE customers (
        customer_id INT PRIMARY KEY,
        name VARCHAR(100),
        city VARCHAR(100)
    );

    CREATE TABLE orders (
        order_id INT PRIMARY KEY,
        customer_id INT REFERENCES customers(customer_id),
        order_date DATE,
        amount DECIMAL(10, 2)
    );

    CREATE TABLE products (
        product_id INT PRIMARY KEY,
        product_name VARCHAR(100),
        category VARCHAR(100),
        price DECIMAL(10, 2)
    );
    """

    data_sql = """
    INSERT INTO departments (department_id, department_name) VALUES
    (1, 'Engineering'), (2, 'Sales'), (3, 'Marketing'), (4, 'HR');

    INSERT INTO employees (employee_id, name, department_id, salary, hire_date) VALUES
    (1, 'Alice', 1, 95000, '2020-01-15'),
    (2, 'Bob', 1, 90000, '2021-03-22'),
    (3, 'Charlie', 2, 75000, '2019-11-05'),
    (4, 'David', 2, 85000, '2022-08-11'),
    (5, 'Eve', 1, 95000, '2020-05-19'),
    (6, 'Frank', 3, 60000, '2021-01-10'),
    (7, 'Grace', 3, 65000, '2022-02-28');

    INSERT INTO customers (customer_id, name, city) VALUES
    (1, 'TechCorp', 'New York'),
    (2, 'BizInc', 'San Francisco'),
    (3, 'RetailGlobal', 'London');

    INSERT INTO orders (order_id, customer_id, order_date, amount) VALUES
    (101, 1, '2023-01-10', 1500.00),
    (102, 2, '2023-02-15', 2400.50),
    (103, 1, '2023-03-20', 800.00),
    (104, 3, '2023-04-05', 3000.00),
    (105, 2, '2023-04-12', 1200.00);

    INSERT INTO products (product_id, product_name, category, price) VALUES
    (1, 'Laptop', 'Electronics', 1200.00),
    (2, 'Mouse', 'Electronics', 25.00),
    (3, 'Desk', 'Furniture', 350.00),
    (4, 'Chair', 'Furniture', 150.00);
    """

    perms_sql = f"""
    GRANT CONNECT ON DATABASE {DB_ASSESS_NAME} TO {RO_USER};
    GRANT USAGE ON SCHEMA public TO {RO_USER};
    GRANT SELECT ON ALL TABLES IN SCHEMA public TO {RO_USER};
    ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO {RO_USER};
    """

    try:
        cursor.execute(schema_sql)
        cursor.execute(data_sql)
        cursor.execute(perms_sql)
        print("Assessment database, tables, seed data, and user permissions setup successfully.")
    except Exception as e:
        print("Error setting up schema/data:", e)

    cursor.close()
    conn.close()

if __name__ == "__main__":
    setup_db()
