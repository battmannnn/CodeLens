def build_context(results) -> str:
    """
    Convert retrieved Qdrant results into structured evidence.
    """

    context_parts = []

    for index, result in enumerate(results, start=1):
        payload = result.payload

        context_parts.append(
            f"""
===== EVIDENCE {index} =====

SOURCE FILE:
{payload.get("file")}

ENTITY:
{payload.get("entity_name")}

ENTITY TYPE:
{payload.get("entity_type")}

LINE RANGE:
{payload.get("start_line")} - {payload.get("end_line")}

EXACT SOURCE CODE:
{payload.get("content")}

===== END EVIDENCE {index} =====
"""
        )

    return "\n".join(context_parts)


def build_prompt(question: str, context: str) -> str:
    """
    Build a strict evidence-grounded prompt.
    """

    return f"""
You are CodeLens, a software repository analysis assistant.

Your task is to answer the user's question using ONLY the EXACT SOURCE CODE
provided in the evidence below.

CRITICAL RULES:

1. Treat the provided source code as the only authority.
2. Do NOT invent code or behavior.
3. Do NOT rewrite or change the meaning of any expression.
4. Explain exactly what the code does.
5. Do NOT assume that a variable is compared with a value unless that
   comparison is explicitly present in the source code.
6. Do NOT claim that a function returns True or False unless the source
   code actually guarantees a Boolean result.
7. If the code returns an expression, explain that expression exactly.
8. If the evidence is insufficient, clearly say so.
9. Include the relevant source file and line range.
10. Include the relevant source code snippet when useful.
11. Keep the answer concise and technically precise.

IMPORTANT EXAMPLE:

If the source code is:

username == "admin" and password_hash

DO NOT interpret it as:

password_hash == "admin"

The first expression checks whether the username equals "admin" and then
evaluates password_hash as the second operand. These are different behaviors.

===== REPOSITORY EVIDENCE =====

{context}

===== END REPOSITORY EVIDENCE =====

USER QUESTION:
{question}

Provide a technically accurate answer based strictly on the repository evidence.
"""