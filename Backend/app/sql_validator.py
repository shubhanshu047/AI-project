import re

ALLOWED_OPERATIONS = {"select", "insert", "update", "delete"}

def validate_sql(sql: str) -> str:
    sql_clean = sql.strip().lower()

    if ";" in sql_clean[:-1]:
        raise ValueError("Multiple SQL statements are not allowed")

    match = re.match(r"^(select|insert|update|delete)\b", sql_clean)
    if not match:
        raise ValueError("Only SELECT, INSERT, UPDATE, DELETE are allowed")

    forbidden = ["drop", "alter", "truncate", "create"]
    for word in forbidden:
        if word in sql_clean:
            raise ValueError(f"Forbidden keyword detected: {word}")

    return sql
