from backend.retrieval.vector_retriever import VectorRetriever
from backend.retrieval.graph_retriever import GraphRetriever


class HybridRetriever:

    def __init__(self, vector_top_k: int = 5):
        self.vector_retriever = VectorRetriever(top_k=vector_top_k)
        self.graph_retriever = GraphRetriever()

    def retrieve(
        self,
        question: str,
        repo_id: str,
    ) -> dict:

        if not question.strip():
            return {
                "vector_results": [],
                "graph_results": [],
            }

        if not repo_id:
            raise ValueError("repo_id is required for hybrid retrieval.")

        # -----------------------------------
        # Vector retrieval
        # -----------------------------------

        vector_results = self.vector_retriever.retrieve(
            question=question,
            repo_id=repo_id,
        )

        # -----------------------------------
        # Graph retrieval
        # -----------------------------------

        graph_results = self._retrieve_graph_evidence(
            question=question,
            repo_id=repo_id,
        )

        return {
            "vector_results": vector_results,
            "graph_results": graph_results,
        }

    def _retrieve_graph_evidence(
        self,
        question: str,
        repo_id: str,
    ) -> list[dict]:

        question_lower = question.lower()

        # -----------------------------------
        # Query: What does X call?
        # -----------------------------------

        if "what does" in question_lower and "call" in question_lower:

            function_name = self._extract_function_name(question)

            if function_name:
                return self.graph_retriever.get_callees(
                    function_name=function_name,
                    repo_id=repo_id,
                )

        # -----------------------------------
        # Query: Who calls X?
        # -----------------------------------

        if "who calls" in question_lower:

            function_name = self._extract_function_name(question)

            if function_name:
                return self.graph_retriever.get_callers(
                    function_name=function_name,
                    repo_id=repo_id,
                )

        # -----------------------------------
        # Query: What does X import?
        # -----------------------------------

        if "import" in question_lower:

            file_name = self._extract_file_name(question)

            if file_name:
                return self.graph_retriever.get_imports(
                    file_name=file_name,
                    repo_id=repo_id,
                )

        # -----------------------------------
        # No graph-specific query detected
        # -----------------------------------

        return []

    @staticmethod
    def _extract_function_name(question: str) -> str | None:

        question_lower = question.lower()

        markers = [
            "what does",
            "who calls",
        ]

        for marker in markers:

            if marker in question_lower:

                remaining = question_lower.split(
                    marker,
                    1
                )[1]

                remaining = remaining.strip()

                # "what does login call?"
                if "call" in remaining:
                    function_name = remaining.split(
                        "call",
                        1
                    )[0].strip()

                    if function_name:
                        return function_name

                # "who calls login?"
                if "?" in remaining:
                    function_name = remaining.split(
                        "?",
                        1
                    )[0].strip()

                    if function_name:
                        return function_name

        return None

    @staticmethod
    def _extract_file_name(question: str) -> str | None:

        question_lower = question.lower()

        # Simple extraction for questions such as:
        # "What does test.js import?"
        # "Show imports of test.js"

        extensions = [
            ".py",
            ".java",
            ".js",
            ".jsx",
            ".ts",
            ".tsx",
            ".c",
            ".cpp",
            ".cc",
            ".cxx",
        ]

        words = (
            question_lower
            .replace("?", " ")
            .replace(",", " ")
            .split()
        )

        for word in words:

            cleaned = word.strip(".,!?;:")

            for extension in extensions:

                if cleaned.endswith(extension):
                    return cleaned

        return None

    def close(self):
        self.graph_retriever.close()