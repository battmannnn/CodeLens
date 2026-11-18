from backend.rag.rag_pipeline import RAGPipeline


pipeline = RAGPipeline()

repo_id = "eaf80e722b3c"

question = "How does the RAG pipeline work?"

answer = pipeline.ask(
    question=question,
    repo_id=repo_id,
)

print("\n===== ANSWER =====\n")
print(answer)

print("\n===== RETRIEVED CONTEXT =====\n")
print(pipeline.last_context)