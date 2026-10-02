from backend.parser.repository_metadata import analyze_repository


repo_path = "data/github_repo"

metadata = analyze_repository(repo_path)


print("\n===== REPOSITORY METADATA =====")

print("\nFILES:")
for file in metadata["files"]:
    print(file)


print("\nCLASSES:")
for item in metadata["classes"]:
    print(
        f"{item['name']} "
        f"-> {item['file']} "
        f"(lines {item['start_line']}-{item['end_line']})"
    )


print("\nFUNCTIONS:")
for item in metadata["functions"]:
    print(
        f"{item['name']} "
        f"-> {item['file']} "
        f"(lines {item['start_line']}-{item['end_line']})"
    )


print("\nIMPORTS:")
for item in metadata["imports"]:
    print(
        f"{item['name']} "
        f"-> {item['file']} "
        f"(line {item['line']})"
    )


print("\n===== SUMMARY =====")

print("Files:", len(metadata["files"]))
print("Classes:", len(metadata["classes"]))
print("Functions:", len(metadata["functions"]))
print("Imports:", len(metadata["imports"]))