from backend.ingestion.indexer import index_repository


repo_path = "data/github_repo"
repo_id = "test-codelens-repository"


indexed_chunks = index_repository(
    repo_path=repo_path,
    repo_id=repo_id,
)

print(f"Total chunks indexed: {indexed_chunks}")