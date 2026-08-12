import re


FORBIDDEN_KEYWORDS = {
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "CREATE",
    "REPLACE",
    "TRUNCATE",
    "ATTACH",
    "DETACH",
}


def validate_sql(sql: str) -> tuple[bool, str]:
    """
    Validate that SQL is read-only.

    Returns:
        tuple: (is_valid, message)
    """

    if not sql or not sql.strip():
        return False, "SQL query cannot be empty."

    cleaned_sql = sql.strip()

    # Remove trailing semicolon
    cleaned_sql = cleaned_sql.rstrip(";").strip()

    # Only allow SELECT or WITH queries
    if not re.match(r"^(SELECT|WITH)\b", cleaned_sql, re.IGNORECASE):
        return False, "Only SELECT and WITH queries are allowed."

    # Reject dangerous SQL operations
    for keyword in FORBIDDEN_KEYWORDS:
        pattern = rf"\b{keyword}\b"

        if re.search(pattern, cleaned_sql, re.IGNORECASE):
            return False, f"Forbidden SQL operation: {keyword}"

    # Reject multiple statements
    if ";" in cleaned_sql:
        return False, "Multiple SQL statements are not allowed."

    return True, "SQL query is valid."