from backend.retrieval.graph_retriever import GraphRetriever


retriever = GraphRetriever()

print("\n=== CALLEES OF login ===")

results = retriever.get_callees("login")

for result in results:
    print(result)


print("\n=== CALLERS OF validateUser ===")

results = retriever.get_callers("validateUser")

for result in results:
    print(result)


print("\n=== IMPORTS OF test.js ===")

results = retriever.get_imports("test.js")

for result in results:
    print(result)


print("\n=== ENTITIES IN test.js ===")

results = retriever.get_file_entities("test.js")

for result in results:
    print(result)


retriever.close()