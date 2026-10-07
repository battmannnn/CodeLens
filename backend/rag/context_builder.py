def build_context(results: dict) -> str:
    """
    Build RAG context from vector and graph retrieval results.

    Expected structure:

    {
        "vector_results": [...],
        "graph_results": [...]
    }
    """

    vector_results = results.get("vector_results", [])
    graph_results = results.get("graph_results", [])

    sections = []

    # ============================================================
    # VECTOR EVIDENCE
    # ============================================================

    if vector_results:

        vector_lines = [
            "VECTOR EVIDENCE"
        ]

        for index, result in enumerate(vector_results, start=1):

            vector_lines.append(
                f"\n--- VECTOR RESULT {index} ---"
            )

            vector_lines.append(
                f"File: {result.get('file', '')}"
            )

            vector_lines.append(
                f"Language: {result.get('language', '')}"
            )

            vector_lines.append(
                f"Entity: {result.get('entity_name', '')}"
            )

            vector_lines.append(
                f"Entity Type: {result.get('entity_type', '')}"
            )

            vector_lines.append(
                f"Lines: "
                f"{result.get('start_line', '')}-"
                f"{result.get('end_line', '')}"
            )

            vector_lines.append(
                f"Relevance Score: "
                f"{result.get('score', 0):.4f}"
            )

            vector_lines.append(
                "Source:"
            )

            vector_lines.append(
                result.get("content", "")
            )

        sections.append(
            "\n".join(vector_lines)
        )

    # ============================================================
    # GRAPH EVIDENCE
    # ============================================================

    if graph_results:

        graph_lines = [
            "GRAPH EVIDENCE"
        ]

        for index, result in enumerate(
            graph_results,
            start=1,
        ):

            graph_lines.append(
                f"\n--- GRAPH RESULT {index} ---"
            )

            for key, value in result.items():

                graph_lines.append(
                    f"{key}: {value}"
                )

        sections.append(
            "\n".join(graph_lines)
        )

    # ============================================================
    # EMPTY RESULT
    # ============================================================

    if not sections:

        return (
            "No repository evidence was retrieved."
        )

    return "\n\n".join(sections)


def build_prompt(
    question: str,
    context: str,
) -> str:
    """
    Build the final prompt sent to the LLM.
    """

    return f"""
You are CodeLens, an AI system for understanding
software repositories.

Answer the user's question using ONLY the repository
evidence provided below.

IMPORTANT RULES:

1. Do not invent code, functions, files, classes,
   relationships, or behavior.

2. If the evidence does not contain enough information
   to answer the question, explicitly say that the
   available repository evidence is insufficient.

3. Prefer exact source evidence over assumptions.

4. For function calls, only claim that one function
   calls another when the graph evidence or source
   evidence supports it.

5. If a graph relationship is marked as unresolved,
   explain that the target could not be resolved to
   an internal repository entity.

6. Distinguish between:
   - vector evidence
   - graph evidence
   - deterministic analysis

7. Mention relevant file names and line numbers when
   available.

8. Do not use general programming knowledge to fill
   missing repository evidence.

REPOSITORY EVIDENCE:

{context}

USER QUESTION:

{question}

Provide a concise, evidence-grounded answer.
"""