from langchain_ollama import ChatOllama


class CodeLensLLM:

    def __init__(self, model_name: str = "mistral:latest"):
        self.llm = ChatOllama(
            model=model_name,
            temperature=0,
        )

    def generate(self, prompt: str) -> str:
        response = self.llm.invoke(prompt)

        return response.content