import json
from ollama import chat


MODEL = "qwen2.5:7b"


def explain_data(
    data,
    question="Explain these results."
):
    """
    Generate a natural-language explanation
    of structured database results using local Ollama.
    """

    if not data:
        return {
            "success": True,
            "explanation": "No data was returned."
        }

    prompt = f"""
You are DataMind, a database analysis assistant.

USER QUESTION:
{question}

DATABASE RESULTS:
{json.dumps(data, default=str)}

Explain the results clearly.

Rules:
1. Use ONLY the supplied data.
2. Do not invent facts.
3. Identify important patterns.
4. Mention the most significant values.
5. Keep the explanation concise.
"""

    response = chat(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        options={
            "temperature": 0,
            "num_predict": 200
        },
        keep_alive="5m",
    )

    return {
        "success": True,
        "explanation": response[
            "message"
        ][
            "content"
        ]
    }