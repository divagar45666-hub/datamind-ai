from ollama import chat
import re

from backend.tools.schema_tool import get_schema
from backend.tools.query_tool import execute_query


# ============================================================
# CONFIG
# ============================================================

MODEL = "qwen2.5:7b"


# ============================================================
# HELPERS
# ============================================================

def safe_dict(value):
    """
    Convert a possible tool response into a dictionary.

    Some project tools may return:
        dict
    or
        string
    """

    if isinstance(value, dict):
        return value

    return {
        "success": False,
        "error": str(value)
    }


# ============================================================
# SCHEMA TEXT
# ============================================================

def build_schema_text(schema):
    """
    Convert the database schema into compact text for Qwen.
    """

    # Some schema tools may return:
    # {"success": True, "schema": {...}}
    if isinstance(schema, dict):

        if "schema" in schema and isinstance(
            schema["schema"],
            dict
        ):
            schema = schema["schema"]

    # If schema is still not a dictionary,
    # safely convert it to text.
    if not isinstance(schema, dict):

        return str(schema)

    lines = []

    for table_name, table_info in schema.items():

        # Ignore metadata fields if present
        if not isinstance(table_info, dict):
            continue

        lines.append(
            f"TABLE: {table_name}"
        )

        columns = table_info.get(
            "columns",
            []
        )

        if isinstance(columns, list):

            for column in columns:

                if not isinstance(column, dict):
                    continue

                name = column.get(
                    "name",
                    ""
                )

                data_type = column.get(
                    "type",
                    ""
                )

                primary_key = column.get(
                    "primary_key",
                    False
                )

                line = (
                    f"  - {name} {data_type}"
                )

                if primary_key:
                    line += " PRIMARY KEY"

                lines.append(line)

        foreign_keys = table_info.get(
            "foreign_keys",
            []
        )

        if isinstance(foreign_keys, list):

            for fk in foreign_keys:

                if not isinstance(fk, dict):
                    continue

                lines.append(
                    f"  FK: "
                    f"{fk.get('column')} -> "
                    f"{fk.get('references_table')}."
                    f"{fk.get('references_column')}"
                )

        lines.append("")

    return "\n".join(lines)


# ============================================================
# QWEN SQL GENERATOR
# ============================================================

def ask_qwen_for_sql(
    user_message,
    schema_text
):
    """
    Generate exactly one SQLite SELECT query.
    """

    prompt = f"""
You are the SQL engine for DataMind.

DATABASE SCHEMA:

{schema_text}

USER QUESTION:

{user_message}

RULES:

1. Use ONLY tables present in the schema.
2. Use ONLY columns present in the schema.
3. NEVER invent table names.
4. NEVER invent column names.
5. Return exactly ONE SQLite SELECT query.
6. WITH queries are allowed.
7. Never use INSERT, UPDATE, DELETE, DROP, ALTER,
   CREATE, REPLACE, TRUNCATE, ATTACH, DETACH or PRAGMA.
8. For revenue, use the actual revenue field in the schema.
9. For top N, use ORDER BY and LIMIT N.
10. Use proper foreign-key relationships.
11. Return ONLY SQL.
12. Do not use markdown.
13. Do not explain anything.

SQL:
"""

    try:

        response = chat(
            model=MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            options={
                "temperature": 0
            }
        )

        # Ollama response is normally a dictionary,
        # but handle unexpected responses safely.
        if isinstance(response, dict):

            message = response.get(
                "message",
                {}
            )

            if isinstance(message, dict):

                sql = message.get(
                    "content",
                    ""
                )

            else:

                sql = str(message)

        else:

            sql = str(response)

        sql = sql.strip()

        # Remove markdown fences.
        sql = re.sub(
            r"```sql",
            "",
            sql,
            flags=re.IGNORECASE
        )

        sql = sql.replace(
            "```",
            ""
        )

        sql = sql.strip()

        if not sql:

            return {
                "success": False,
                "error": "Qwen returned empty SQL."
            }

        return {
            "success": True,
            "sql": sql
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


# ============================================================
# SQL VALIDATION
# ============================================================

def validate_sql(sql):

    if not isinstance(sql, str):

        return {
            "success": False,
            "error": "SQL must be a string."
        }

    cleaned = sql.strip()

    if not cleaned:

        return {
            "success": False,
            "error": "Empty SQL query."
        }

    upper = cleaned.upper()

    if not (
        upper.startswith("SELECT")
        or upper.startswith("WITH")
    ):

        return {
            "success": False,
            "error": "Only SELECT or WITH queries are allowed."
        }

    forbidden = [
        "INSERT ",
        "UPDATE ",
        "DELETE ",
        "DROP ",
        "ALTER ",
        "CREATE ",
        "REPLACE ",
        "TRUNCATE ",
        "ATTACH ",
        "DETACH ",
        "PRAGMA "
    ]

    for keyword in forbidden:

        if keyword in upper:

            return {
                "success": False,
                "error": (
                    f"Unsafe SQL detected: "
                    f"{keyword.strip()}"
                )
            }

    return {
        "success": True
    }


# ============================================================
# FAST ANSWER GENERATION
# ============================================================

def format_value(value):

    if isinstance(value, float):

        if value.is_integer():

            return f"{int(value):,}"

        return f"{value:,.2f}"

    if isinstance(value, int):

        return f"{value:,}"

    return str(value)


def generate_answer(
    user_message,
    data
):

    if not data:

        return "No results were found."

    if not isinstance(data, list):

        return str(data)

    if not isinstance(data[0], dict):

        return "\n".join(
            str(item)
            for item in data
        )

    columns = list(
        data[0].keys()
    )

    text = user_message.lower()

    # ========================================================
    # SINGLE VALUE
    # ========================================================

    if len(data) == 1 and len(columns) == 1:

        value = data[0].get(
            columns[0]
        )

        return (
            f"{columns[0].replace('_', ' ').title()}: "
            f"{format_value(value)}"
        )

    # ========================================================
    # COUNT / TOTAL / AVERAGE
    # ========================================================

    if len(data) == 1 and len(columns) >= 2:

        lines = []

        for column in columns:

            value = data[0].get(column)

            lines.append(
                f"{column.replace('_', ' ').title()}: "
                f"{format_value(value)}"
            )

        return "\n".join(lines)

    # ========================================================
    # TOP / MOST / HIGHEST / EXPENSIVE
    # ========================================================

    if len(columns) >= 2:

        first_column = columns[0]
        second_column = columns[1]

        if (
            "top" in text
            or "highest" in text
            or "most" in text
            or "expensive" in text
            or "best" in text
        ):

            metric = second_column.replace(
                "_",
                " "
            )

            lines = []

            for index, row in enumerate(
                data,
                start=1
            ):

                name = row.get(
                    first_column
                )

                value = row.get(
                    second_column
                )

                lines.append(
                    f"{index}. "
                    f"{name} - "
                    f"{format_value(value)}"
                )

            return (
                f"The top {len(data)} "
                f"results by {metric} are:\n\n"
                + "\n".join(lines)
            )

    # ========================================================
    # GENERIC TABLE RESULT
    # ========================================================

    lines = []

    for row in data:

        values = []

        for column in columns:

            values.append(
                f"{column.replace('_', ' ').title()}: "
                f"{format_value(row.get(column))}"
            )

        lines.append(
            " | ".join(values)
        )

    return "\n".join(lines)


# ============================================================
# MAIN AGENT
# ============================================================

def run_agent(
    user_message: str
) -> dict:

    try:

        # ====================================================
        # 1. VALIDATE QUESTION
        # ====================================================

        if not isinstance(
            user_message,
            str
        ) or not user_message.strip():

            return {
                "success": False,
                "answer": "",
                "error": "Please enter a question.",
                "data": [],
                "columns": [],
                "tools_used": []
            }

        # ====================================================
        # 2. LOAD SCHEMA
        # ====================================================

        raw_schema = get_schema()

        print(
            "\n[SCHEMA LOADED]"
        )

        # IMPORTANT:
        # get_schema() may return either a dictionary
        # or a wrapped response.

        if isinstance(
            raw_schema,
            dict
        ):

            if (
                "schema" in raw_schema
                and isinstance(
                    raw_schema["schema"],
                    dict
                )
            ):

                schema = raw_schema["schema"]

            else:

                schema = raw_schema

        else:

            schema = raw_schema

        schema_text = build_schema_text(
            schema
        )

        # ====================================================
        # 3. GENERATE SQL
        # ====================================================

        print(
            "\n[LLM] Generating SQL..."
        )

        generated = ask_qwen_for_sql(
            user_message,
            schema_text
        )

        if not isinstance(
            generated,
            dict
        ):

            return {
                "success": False,
                "answer": "",
                "error": (
                    "SQL generator returned "
                    "an invalid response."
                ),
                "data": [],
                "columns": [],
                "tools_used": []
            }

        if not generated.get(
            "success",
            False
        ):

            return {
                "success": False,
                "answer": "",
                "error": generated.get(
                    "error",
                    "SQL generation failed."
                ),
                "data": [],
                "columns": [],
                "tools_used": []
            }

        sql = generated.get(
            "sql",
            ""
        )

        print(
            "\n[SQL]"
        )

        print(sql)

        # ====================================================
        # 4. VALIDATE SQL
        # ====================================================

        validation = validate_sql(
            sql
        )

        if not validation.get(
            "success",
            False
        ):

            return {
                "success": False,
                "answer": "",
                "error": validation.get(
                    "error",
                    "Invalid SQL."
                ),
                "data": [],
                "columns": [],
                "tools_used": []
            }

        # ====================================================
        # 5. EXECUTE SQL
        # ====================================================

        print(
            "\n[TOOL] execute_query"
        )

        query_result = execute_query(
            sql
        )

        print(
            "\n[RESULT]"
        )

        print(
            query_result
        )

        # IMPORTANT:
        # Protect against the exact error we are seeing:
        #
        # 'str' object has no attribute 'get'

        if not isinstance(
            query_result,
            dict
        ):

            return {
                "success": False,
                "answer": "",
                "error": (
                    "Database tool returned "
                    f"unexpected data: {query_result}"
                ),
                "data": [],
                "columns": [],
                "tools_used": [
                    "execute_query"
                ]
            }

        if not query_result.get(
            "success",
            False
        ):

            return {
                "success": False,
                "answer": "",
                "error": query_result.get(
                    "error",
                    "Database query failed."
                ),
                "data": [],
                "columns": [],
                "tools_used": [
                    "execute_query"
                ]
            }

        # ====================================================
        # 6. EXTRACT RESULT
        # ====================================================

        data = query_result.get(
            "data",
            []
        )

        columns = query_result.get(
            "columns",
            []
        )

        if not isinstance(
            data,
            list
        ):

            data = []

        # ====================================================
        # 7. BUILD ANSWER
        # ====================================================

        print(
            "\n[ANSWER] Building response..."
        )

        answer = generate_answer(
            user_message,
            data
        )

        print(
            "\n[ANSWER]"
        )

        print(answer)

        # ====================================================
        # 8. RETURN
        # ====================================================

        return {
            "success": True,
            "answer": answer,
            "data": data,
            "columns": columns,
            "tools_used": [
                "execute_query"
            ],
            "tool_calls": [
                {
                    "tool": "execute_query",
                    "sql": sql,
                    "result": query_result
                }
            ]
        }

    except Exception as error:

        print(
            "\n[AGENT ERROR]",
            error
        )

        return {
            "success": False,
            "answer": "",
            "error": str(error),
            "data": [],
            "columns": [],
            "tools_used": []
        }