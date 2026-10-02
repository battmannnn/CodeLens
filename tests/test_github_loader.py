from backend.ingestion.github_loader import clone_github_repository


repo_url = "https://github.com/battmannnn/CodeLens.git"

repo_path = clone_github_repository(
    repo_url,
    "data/github_repo",
)

print("Repository cloned successfully!")
print("Local path:", repo_path)