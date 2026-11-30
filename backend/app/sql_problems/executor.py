import psycopg2
from app.core.config import settings
from app.sql_problems.validator import validate_sql
from app.sql_problems.problems import SqlProblem

class SqlExecutionError(Exception):
    pass

class SqlTimeoutError(Exception):
    pass

def compare_results(expected_cols, expected_rows, actual_cols, actual_rows, order_sensitive=False):
    if len(expected_cols) != len(actual_cols):
        return False
        
    if len(expected_rows) != len(actual_rows):
        return False
        
    def normalize_val(v):
        from decimal import Decimal
        if isinstance(v, Decimal):
            return float(v)
        if isinstance(v, int):
            return float(v)
        return v
        
    def normalize_row(row):
        return tuple(normalize_val(v) for v in row)
        
    norm_expected = [normalize_row(r) for r in expected_rows]
    norm_actual = [normalize_row(r) for r in actual_rows]
    
    if not order_sensitive:
        def sort_key(row):
            return tuple((v is None, v) for v in row)
        
        try:
            norm_expected = sorted(norm_expected, key=sort_key)
            norm_actual = sorted(norm_actual, key=sort_key)
        except Exception:
            pass # fallback if sort fails
            
    for er, ar in zip(norm_expected, norm_actual):
        for ev, av in zip(er, ar):
            if ev != av:
                return False
                
    return True

def execute_sql(problem: SqlProblem, candidate_query: str) -> dict:
    try:
        validate_sql(candidate_query)
    except ValueError as e:
        return {
            "status": str(e),
            "passed": False,
            "score": 0,
            "returned_rows": [],
            "expected_columns": []
        }

    conn = None
    cursor = None
    try:
        # Remove +psycopg2 if present so psycopg2 native connect parses it correctly
        db_url = settings.sql_assessment_database_url.replace("+psycopg2", "")
        conn = psycopg2.connect(db_url)
        # Apply timeout
        cursor = conn.cursor()
        cursor.execute(f"SET statement_timeout = {settings.sql_assessment_timeout_seconds * 1000}")
        
        # 1. Execute expected query to get baseline
        cursor.execute(problem.expected_query)
        expected_cols = [desc[0] for desc in cursor.description]
        expected_rows = cursor.fetchall()
        
        # 2. Execute candidate query
        cursor.execute(candidate_query)
        actual_cols = [desc[0] for desc in cursor.description]
        actual_rows = cursor.fetchall()
        
        is_correct = compare_results(expected_cols, expected_rows, actual_cols, actual_rows, problem.order_sensitive)
        
        return {
            "status": "Accepted" if is_correct else "Wrong Answer",
            "passed": is_correct,
            "score": 100 if is_correct else 0,
            "returned_rows": actual_rows,
            "expected_columns": actual_cols
        }
        
    except psycopg2.errors.QueryCanceled:
        return {
            "status": "Time Limit Exceeded",
            "passed": False,
            "score": 0,
            "returned_rows": [],
            "expected_columns": []
        }
    except psycopg2.Error as e:
        # Syntax errors, undefined tables, etc from pg
        return {
            "status": f"SQL Error: {e.pgerror or str(e)}",
            "passed": False,
            "score": 0,
            "returned_rows": [],
            "expected_columns": []
        }
    except Exception as e:
        return {
            "status": f"Execution Error: {str(e)}",
            "passed": False,
            "score": 0,
            "returned_rows": [],
            "expected_columns": []
        }
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
