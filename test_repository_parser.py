from backend.parser.repository_parser import parse_repository


repo_path = "data/test_repo"

results = parse_repository(repo_path)

print(f"Files parsed: {len(results)}")

for result in results:
    print("\nFile:", result["file"])
    print("Language:", result["language"])

    for entity in result["entities"]:
        print("  ", entity)