import sqlglot

def validate_sql(query: str) -> bool:
    """
    Validates that a SQL query is a read-only SELECT statement.
    Rejects multiple statements and destructive operations.
    Raises ValueError with details if invalid.
    """
    try:
        # Parse the query into an AST
        statements = sqlglot.parse(query, read="postgres")
    except Exception as e:
        raise ValueError(f"Syntax error: {str(e)}")

    if not statements:
        raise ValueError("No SQL statements found.")

    if len(statements) > 1:
        raise ValueError("Only a single SQL statement is allowed.")

    statement = statements[0]

    if statement is None:
        raise ValueError("Invalid SQL statement.")

    # We only allow SELECT statements
    # sqlglot represents SELECT as sqlglot.expressions.Select
    if not isinstance(statement, sqlglot.expressions.Select):
        # Allow UNIONs and similar set operations which are represented as SetOperation
        if not isinstance(statement, sqlglot.expressions.SetOperation):
            raise ValueError("Query rejected: only read-only SELECT queries are allowed.")
            
    # As an extra safety net, we check for any CTEs that might contain INSERT/UPDATE/DELETE
    for node in statement.walk():
        if isinstance(node, (
            sqlglot.expressions.Insert,
            sqlglot.expressions.Update,
            sqlglot.expressions.Delete,
            sqlglot.expressions.Drop,
            sqlglot.expressions.Create,
            sqlglot.expressions.Alter,
            sqlglot.expressions.Command,
            sqlglot.expressions.Transaction
        )):
            raise ValueError("Query rejected: destructive operations are not allowed inside CTEs.")
            
    return True
