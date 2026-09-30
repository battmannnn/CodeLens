from backend.embeddings.embedding_model import CodeEmbeddingModel


model = CodeEmbeddingModel()

text = """
def authenticate_user(username, password):
    return username == "admin"
"""

vector = model.embed(text)

print("Embedding generated successfully.")
print("Vector dimensions:", len(vector))
print("First 5 values:", vector[:5])