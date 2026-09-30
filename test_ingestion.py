from backend.ingestion.repository_loader import load_repository


repo_path = "data/test_repo"

files = load_repository(repo_path)

print("Files found:")

for file in files:
    print(file)