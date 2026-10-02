from backend.ingestion.github_loader import clone_github_repository
from backend.ingestion.indexer import index_repository


REPO_URL = "https://github.com/battmannnn/CodeLens.git"


repo_path, repo_id = clone_github_repository(
    repo_url=REPO_URL,
    destination="data/github_repo",
)

print("\n===== REPOSITORY CLONED =====")
print("Repository path:", repo_path)
print("Repository ID:", repo_id)


indexed_chunks = index_repository(
    repo_path=repo_path,
    repo_id=repo_id,
)

print("\n===== INDEXING COMPLETE =====")
print("Total chunks indexed:", indexed_chunks)