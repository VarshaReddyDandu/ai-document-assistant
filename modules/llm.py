import ollama

def ask_llama_stream(context, question, model="llama3"):

    prompt = f"""
You are a document assistant.

Use ONLY the context below.

Rules:
- Do NOT guess.
- If the answer is not present say "Not found".
- Return only the answer value.

Context:
{context}

Question:
{question}

Answer:
"""

    stream = ollama.chat(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        stream=True
    )

    return stream