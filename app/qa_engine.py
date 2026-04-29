import ollama


def ask_question(question, values, status):
    context = "\n".join(
        [f"{k}: {v} ({status.get(k)})" for k, v in values.items()]
    )

    prompt = f"""
You are a medical assistant.

Patient Report:
{context}

Question: {question}

Answer clearly.
"""

    try:
        response = ollama.chat(
            model="llama3",
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.3}
        )

        return response["message"]["content"]

    except Exception as e:
        return f"Error: {str(e)}"