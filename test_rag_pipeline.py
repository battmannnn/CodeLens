from backend.rag.rag_pipeline import RAGPipeline


pipeline = RAGPipeline()

question = "What does login call?"

repo_id = "test-codelens-repository"
repo_path = "data/github_repo"

answer = pipeline.ask(
    question=question,
    repo_id=repo_id,
    repo_path=repo_path,
)

print("===== RETRIEVED CONTEXT =====")
print(pipeline.last_context)

print("\n===== QUESTION =====")
print(question)

print("\n===== ANSWER =====")
print(answer)

pipeline.close()