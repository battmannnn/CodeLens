from backend.embeddings.embedding_model import CodeEmbeddingModel
from backend.llm.ollama_llm import CodeLensLLM
from backend.rag.context_builder import build_context, build_prompt
from backend.vectorstore.qdrant_store import CodeVectorStore


question = "How does the user authentication work?"

# 1. Create query embedding
embedding_model = CodeEmbeddingModel()
query_vector = embedding_model.embed(question)

# 2. Retrieve relevant code
store = CodeVectorStore()

results = store.search(
    query_vector=query_vector,
    limit=3,
)

# 3. Build context
context = build_context(results)

# 4. Build grounded prompt
prompt = build_prompt(
    question=question,
    context=context,
)

# 5. Ask local Mistral
llm = CodeLensLLM()

answer = llm.generate(prompt)

print("===== QUESTION =====")
print(question)

print("\n===== ANSWER =====")
print(answer)