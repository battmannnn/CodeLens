from backend.rag.rag_pipeline import RAGPipeline


pipeline = RAGPipeline()

question = "How does the user authentication work?"

answer = pipeline.ask(question)

print("===== RETRIEVED CONTEXT =====")
print(pipeline.last_context)

print("\n===== QUESTION =====")
print(question)

print("\n===== ANSWER =====")
print(answer)