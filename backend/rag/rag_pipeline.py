from backend.embeddings.embedding_model import CodeEmbeddingModel
from backend.llm.ollama_llm import CodeLensLLM
from backend.parser.code_analysis import analyze_python_code
from backend.rag.context_builder import build_context, build_prompt
from backend.vectorstore.qdrant_store import CodeVectorStore


class RAGPipeline:

    def __init__(self):
        self.embedding_model = CodeEmbeddingModel()
        self.vector_store = CodeVectorStore()
        self.llm = CodeLensLLM()
        self.last_context = ""

    def ask(self, question: str, limit: int = 5) -> str:
        query_vector = self.embedding_model.embed(question)

        results = self.vector_store.search(
            query_vector=query_vector,
            limit=limit,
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
            context += "\n\n===== DETERMINISTIC ANALYSIS =====\n"
            context += "\n".join(analysis_parts)

        self.last_context = context

        prompt = build_prompt(
            question=question,
            context=context,
        )

        return self.llm.generate(prompt)