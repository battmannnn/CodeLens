
from backend.llm.ollama_llm import CodeLensLLM
from backend.parser.code_analysis import analyze_python_code
from backend.parser.repository_metadata import analyze_repository
from backend.rag.context_builder import build_context, build_prompt
from backend.rag.query_router import classify_query
from backend.rag.evidence_verifier import EvidenceVerifier
from backend.retrieval.hybrid_retriever import HybridRetriever


class RAGPipeline:

    def __init__(self):
        self.hybrid_retriever = HybridRetriever()
        self.llm = CodeLensLLM()
        self.last_context = ""
        self.last_verification = {}

    def _answer_metadata_query(
        self,
        question_type: str,
        repo_path: str,
    ) -> str:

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
                lines.append(f"{index}. `{file_path}`")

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

    def _add_deterministic_analysis(
        self,
        context: str,
        vector_results: list[dict],
    ) -> str:

        analysis_parts = []

        for result in vector_results:

            if result.get("language") != "python":
                continue

            findings = analyze_python_code(
                result.get("content", "")
            )

            if not findings:
                continue

            analysis_parts.append(
                f"""
File: {result.get('file')}
Entity: {result.get('entity_name')}

Deterministic Code Analysis:
{chr(10).join(findings)}
"""
            )

        if analysis_parts:
            context += (
                "\n\n===== DETERMINISTIC ANALYSIS =====\n"
            )

            context += "\n".join(analysis_parts)

        return context

    def ask(
        self,
        question: str,
        repo_id: str | None = None,
        repo_path: str | None = None,
        limit: int = 5,
    ) -> str:

        question_type = classify_query(question)

        # --------------------------------------------------
        # DETERMINISTIC REPOSITORY METADATA
        # --------------------------------------------------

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

        # --------------------------------------------------
        # VALIDATE INPUT
        # --------------------------------------------------

        if not repo_id:
            return (
                "Repository ID is required for semantic "
                "repository questions."
            )

        # --------------------------------------------------
        # HYBRID RETRIEVAL
        # --------------------------------------------------

        retrieval_results = self.hybrid_retriever.retrieve(
            question=question,
            repo_id=repo_id,
        )

        vector_results = retrieval_results.get(
            "vector_results",
            [],
        )

        graph_results = retrieval_results.get(
            "graph_results",
            [],
        )

        # --------------------------------------------------
        # EVIDENCE VERIFICATION
        # --------------------------------------------------

        if repo_path:
            verifier = EvidenceVerifier(repo_path)

            verification = verifier.verify_all(
                vector_results
            )

            vector_results = verification[
                "verified_evidence"
            ]

            self.last_verification = verification

            verification_context = f"""
===== EVIDENCE VERIFICATION =====

Verified vector evidence: {verification['verified_count']}
Rejected vector evidence: {verification['rejected_count']}

Only verified vector evidence is included below.
"""

            if verification["rejected_evidence"]:
                verification_context += "\nRejected evidence:\n"

                for item in verification["rejected_evidence"]:
                    verification_context += (
                        f"- {item['file']}: {item['reason']}\n"
                    )

        else:
            self.last_verification = {
                "verified_count": 0,
                "rejected_count": 0,
                "verified_evidence": [],
                "rejected_evidence": [],
                "status": "unavailable",
            }

            verification_context = """
===== EVIDENCE VERIFICATION =====

Verification unavailable: repository path was not supplied.
Vector evidence has not been independently verified.
"""

        # --------------------------------------------------
        # BUILD FILTERED RETRIEVAL CONTEXT
        # --------------------------------------------------

        filtered_results = {
            "vector_results": vector_results,
            "graph_results": graph_results,
        }

        context = build_context(filtered_results)

        context += "\n\n" + verification_context

        # --------------------------------------------------
        # DETERMINISTIC ANALYSIS
        # --------------------------------------------------

        context = self._add_deterministic_analysis(
            context=context,
            vector_results=vector_results,
        )

        self.last_context = context

        # --------------------------------------------------
        # BUILD GROUNDED PROMPT
        # --------------------------------------------------

        prompt = build_prompt(
            question=question,
            context=context,
        )

        # --------------------------------------------------
        # GENERATE ANSWER
        # --------------------------------------------------

        return self.llm.generate(prompt)

    def close(self):
        """Close external resources."""
        self.hybrid_retriever.close()
