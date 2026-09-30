from backend.llm.ollama_llm import CodeLensLLM


llm = CodeLensLLM()

response = llm.generate(
    "Explain what a Python function is in one sentence."
)

print("===== LLM RESPONSE =====")
print(response)