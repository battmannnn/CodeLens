def build_context(results) -> str:
    """
    Convert retrieved Qdrant results into LLM-ready context.
    """

    context_parts = []

    for result in results:
        payload = result.payload

        context_parts.append(
            f"""
File: {payload.get("file")}
Entity: {payload.get("entity_name")}
Type: {payload.get("entity_type")}
Lines: {payload.get("start_line")} - {payload.get("end_line")}

Code:
{payload.get("content")}
"""
        )

    return "\n---\n".join(context_parts)

def build_prompt(question: str, context: str) -> str:
    """
    Build a grounded prompt using the user's question and retrieved code.
    """

    return f"""
You are CodeLens, an AI assistant that understands software repositories.

Answer the user's question using ONLY the provided repository context.

If the context does not contain enough information to answer the question,
say that the available repository context is insufficient.

Do not invent code, files, functions, or behavior.

Repository Context:
{context}

User Question:
{question}

Answer:
"""