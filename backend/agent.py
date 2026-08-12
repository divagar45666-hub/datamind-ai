from ollama import chat
import re

from backend.tools.schema_tool import get_schema
from backend.tools.query_tool import execute_query


# ============================================================
# CONFIG
# ============================================================

MODEL = "qwen2.5:7b"


# ============================================================
# SCHEMA TEXT
# ============================================================

def build_schema_text(schema):
    """
    Convert the actual SQLite schema into compact text
    that Qwen can understand.
    """

    # schema_tool returns:
    # {
    #   "database": "SQLite",
    #   "tables": {...}
    # }

    if not isinstance(schema, dict):
        return str(schema)

    tables = schema.get("tables", {})

    if not isinstance(tables, dict):
        return str(schema)

    lines = []

    for table_name, table_info in tables.items():

        lines.append(
            f"TABLE: {table_name}"
        )

        if not isinstance(table_info, dict):
            continue

        columns = table_info.get(
            "columns",
            []
        )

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

            nullable = column.get(
                "nullable",
                True
            )

            line = (
                f"  - {name} {data_type}"
            )

            if primary_key:
                line += " PRIMARY KEY"

            if not nullable:
                line += " NOT NULL"

            lines.append(line)

        foreign_keys = table_info.get(
            "foreign_keys",
            []
        )

        for fk in foreign_keys:

            if not isinstance(fk, dict):
                continue

            lines.append(
                f"  FK: {fk.get('column')} -> "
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
    Ask local Qwen to generate exactly one SQLite SELECT query.

    Handles both dictionary-style and Ollama ChatResponse objects.
    """

    prompt = f"""
You are the SQL engine for DataMind.

DATABASE SCHEMA
===============

{schema_text}

===============

USER QUESTION
===============

{user_message}

===============

RULES
===============

1. Use ONLY tables present in the database schema.
2. Use ONLY columns present in the database schema.
3. NEVER invent a table name.
4. NEVER invent a column name.
5. Return exactly ONE SQLite SELECT query.
6. WITH queries are allowed.
7. Never use INSERT.
8. Never use UPDATE.
9. Never use DELETE.
10. Never use DROP.
11. Never use ALTER.
12. Never use CREATE.
13. Never use PRAGMA.
14. For expensive products, use products.price.
15. For revenue, use orders.total_amount.
16. For number of orders, use COUNT(*) FROM orders.
17. For top 5 results, use ORDER BY and LIMIT 5.
18. Join tables only when necessary.
19. Return ONLY SQL.
20. Do not use markdown.
21. Do not explain anything.

IMPORTANT DATABASE FACTS:

products:
- product_id
- product_name
- category
- price

orders:
- order_id
- customer_id
- product_id
- quantity
- order_date
- total_amount

customers:
- customer_id
- name
- email
- city
- signup_date

inventory:
- inventory_id
- product_id
- stock_quantity
- warehouse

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

        print(
            "\n[QWEN RESPONSE TYPE]:",
            type(response)
        )

        # ====================================================
        # Extract Qwen response
        # ====================================================

        content = None

        # ----------------------------------------------------
        # Case 1: dictionary
        # ----------------------------------------------------

        if isinstance(response, dict):

            message = response.get(
                "message"
            )

            if isinstance(message, dict):

                content = message.get(
                    "content"
                )

        # ----------------------------------------------------
        # Case 2: Ollama ChatResponse object
        # ----------------------------------------------------

        if content is None:

            try:

                message = response.message

                if message is not None:

                    content = message.content

            except Exception:
                pass

        # ----------------------------------------------------
        # Case 3: model_dump()
        # ----------------------------------------------------

        if content is None:

            try:

                dumped = response.model_dump()

                message = dumped.get(
                    "message"
                )

                if isinstance(
                    message,
                    dict
                ):

                    content = message.get(
                        "content"
                    )

            except Exception:
                pass

        # ====================================================
        # Validate response
        # ====================================================

        if not isinstance(
            content,
            str
        ):

            print(
                "\n[QWEN RAW RESPONSE]"
            )

            print(
                response
            )

            return {
                "success": False,
                "error": (
                    "Could not extract SQL "
                    "from Qwen response."
                )
            }

        sql = content.strip()

        # ====================================================
        # Remove markdown fences
        # ====================================================

        sql = re.sub(
            r"```sql",
            "",
            sql,
            flags=re.IGNORECASE
        )

        sql = re.sub(
            r"```sqlite",
            "",
            sql,
            flags=re.IGNORECASE
        )

        sql = sql.replace(
            "```",
            ""
        )

        sql = sql.strip()

        # ====================================================
        # Remove accidental SQL: prefix
        # ====================================================

        if sql.upper().startswith("SQL:"):

            sql = sql[4:].strip()

        # ====================================================
        # Find SELECT / WITH
        # ====================================================

        match = re.search(
            r"\b(SELECT|WITH)\b",
            sql,
            flags=re.IGNORECASE
        )

        if match:

            sql = sql[
                match.start():
            ]

        sql = sql.strip()

        # ====================================================
        # Remove trailing semicolon duplicates
        # ====================================================

        sql = sql.rstrip(";").strip()

        if not sql:

            return {
                "success": False,
                "error": "Qwen returned empty SQL."
            }

        sql += ";"

        print(
            "\n[QWEN SQL]"
        )

        print(
            sql
        )

        return {
            "success": True,
            "sql": sql
        }

    except Exception as error:

        print(
            "\n[QWEN ERROR]",
            error
        )

        return {
            "success": False,
            "error": str(error)
        }


# ============================================================
# SQL VALIDATION
# ============================================================

def validate_sql(sql):
    """
    Allow only SELECT / WITH queries.
    """

    if not isinstance(sql, str):

        return {
            "success": False,
            "error": "SQL must be a string."
        }

    sql = sql.strip()

    if not sql:

        return {
            "success": False,
            "error": "Empty SQL query."
        }

    upper = sql.upper()

    if not (
        upper.startswith("SELECT")
        or upper.startswith("WITH")
    ):

        return {
            "success": False,
            "error": (
                "Only SELECT or WITH "
                "queries are allowed."
            )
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

def generate_answer(
    user_message,
    data
):
    """
    Generate the natural-language answer locally
    without another LLM call.
    """

    if not data:

        return "No results were found."

    if not isinstance(data, list):

        return str(data)

    if not isinstance(data[0], dict):

        return str(data)

    columns = list(
        data[0].keys()
    )

    text = user_message.lower()

    # ========================================================
    # TOP / HIGHEST / MOST
    # ========================================================

    if len(columns) >= 2:

        first_column = columns[0]
        second_column = columns[1]

        if (
            "top" in text
            or "highest" in text
            or "most expensive" in text
            or "most" in text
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

                if isinstance(
                    value,
                    float
                ):

                    formatted = (
                        f"{value:,.2f}"
                    )

                elif isinstance(
                    value,
                    int
                ):

                    formatted = (
                        f"{value:,}"
                    )

                else:

                    formatted = str(value)

                lines.append(
                    f"{index}. "
                    f"{name} - "
                    f"{formatted}"
                )

            return (
                f"The top {len(data)} "
                f"results by {metric} are:\n\n"
                + "\n".join(lines)
            )

    # ========================================================
    # SINGLE VALUE
    # ========================================================

    if (
        len(data) == 1
        and len(columns) == 1
    ):

        value = data[0].get(
            columns[0]
        )

        if isinstance(
            value,
            float
        ):

            return f"{value:,.2f}"

        if isinstance(
            value,
            int
        ):

            return f"{value:,}"

        return str(value)

    # ========================================================
    # GENERIC TABLE RESULT
    # ========================================================

    lines = []

    for row in data:

        values = []

        for column in columns:

            values.append(
                f"{column}: "
                f"{row.get(column)}"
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
        # 1. LOAD SCHEMA
        # ====================================================

        schema = get_schema()

        schema_text = build_schema_text(
            schema
        )

        print(
            "\n[SCHEMA LOADED]"
        )

        # ====================================================
        # 2. GENERATE SQL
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
                    "Invalid SQL generator response."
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

        print(
            sql
        )

        # ====================================================
        # 3. VALIDATE SQL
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
                    "SQL validation failed."
                ),
                "data": [],
                "columns": [],
                "tools_used": []
            }

        # ====================================================
        # 4. EXECUTE SQL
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

        if not isinstance(
            query_result,
            dict
        ):

            return {
                "success": False,
                "answer": "",
                "error": (
                    "Invalid database response."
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
                ],
                "tool_calls": [
                    {
                        "tool": "execute_query",
                        "sql": sql,
                        "result": query_result
                    }
                ]
            }

        # ====================================================
        # 5. EXTRACT DATA
        # ====================================================

        data = query_result.get(
            "data",
            []
        )

        columns = query_result.get(
            "columns",
            []
        )

        # ====================================================
        # 6. GENERATE ANSWER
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

        print(
            answer
        )

        # ====================================================
        # 7. FINAL RESPONSE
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