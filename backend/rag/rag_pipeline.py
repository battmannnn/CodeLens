from backend.embeddings.embedding_model import CodeEmbeddingModel
from backend.llm.ollama_llm import CodeLensLLM
from backend.parser.code_analysis import analyze_python_code
from backend.parser.repository_metadata import analyze_repository
from backend.rag.context_builder import build_context, build_prompt
from backend.rag.query_router import classify_query
from backend.vectorstore.qdrant_store import CodeVectorStore


class RAGPipeline:

    def __init__(self):
        self.embedding_model = CodeEmbeddingModel()
        self.vector_store = CodeVectorStore()
        self.llm = CodeLensLLM()
        self.last_context = ""

    def _answer_metadata_query(
        self,
        question_type: str,
        repo_path: str,
    ) -> str:
        """
        Answer repository inventory questions using
        deterministic AST-based metadata.
        """

        metadata = analyze_repository(repo_path)

        if question_type == "class":
            items = metadata["classes"]

            if not items:
                return "No classes were found in the repository."

            lines = [
                "The repository contains the following classes:\n"
            ]

            for index, item in enumerate(items, start=1):
                lines.append(
                    f"{index}. `{item['name']}` — "
                    f"{item['file']} "
                    f"(lines {item['start_line']}-{item['end_line']})"
                )

            return "\n".join(lines)

        if question_type == "function":
            items = metadata["functions"]

            if not items:
                return "No functions were found in the repository."

            lines = [
                "The repository contains the following functions:\n"
            ]

            for index, item in enumerate(items, start=1):
                lines.append(
                    f"{index}. `{item['name']}` — "
                    f"{item['file']} "
                    f"(lines {item['start_line']}-{item['end_line']})"
                )

            return "\n".join(lines)

        if question_type == "file":
            items = metadata["files"]

            if not items:
                return "No supported source files were found."

            lines = [
                "The repository contains the following supported files:\n"
            ]

            for index, file_path in enumerate(items, start=1):
                lines.append(
                    f"{index}. `{file_path}`"
                )

            return "\n".join(lines)

        if question_type == "import":
            items = metadata["imports"]

            if not items:
                return "No imports were found in the repository."

            lines = [
                "The repository contains the following imports:\n"
            ]

            for index, item in enumerate(items, start=1):
                lines.append(
                    f"{index}. `{item['name']}` — "
                    f"{item['file']} "
                    f"(line {item['line']})"
                )

            return "\n".join(lines)

        return "This repository question could not be classified."

    def ask(
        self,
        question: str,
        repo_id: str | None = None,
        repo_path: str | None = None,
        limit: int = 5,
    ) -> str:

        question_type = classify_query(question)

        # ---------------------------------------------------------
        # Deterministic repository metadata questions
        # ---------------------------------------------------------

        if question_type != "semantic":

            if not repo_path:
                return (
                    "Repository path is required for repository "
                    "metadata questions."
                )

            answer = self._answer_metadata_query(
                question_type=question_type,
                repo_path=repo_path,
            )

            self.last_context = (
                "Answer generated from deterministic "
                "repository AST metadata."
            )

            return answer

        # ---------------------------------------------------------
        # Semantic RAG questions
        # ---------------------------------------------------------

        if not repo_id:
            return (
                "Repository ID is required for semantic "
                "repository questions."
            )

        query_vector = self.embedding_model.embed(question)

        results = self.vector_store.search(
            query_vector=query_vector,
            limit=limit,
            repo_id=repo_id,
        )

        context = build_context(results)

        analysis_parts = []

        for result in results:
            payload = result.payload

            if payload.get("language") == "python":

                findings = analyze_python_code(
                    payload.get("content", "")
                )

                if findings:

                    analysis_parts.append(
                        f"""
File: {payload.get("file")}
Entity: {payload.get("entity_name")}

Deterministic Code Analysis:
{chr(10).join(findings)}
"""
                    )

        if analysis_parts:

            context += (
                "\n\n===== DETERMINISTIC ANALYSIS =====\n"
            )

            context += "\n".join(analysis_parts)

        self.last_context = context

        prompt = build_prompt(
            question=question,
            context=context,
        )

        return self.llm.generate(prompt)