from backend.parser.python_parser import parse_python_file


file_path = "data/test_repo/auth.py"

result = parse_python_file(file_path)

print("File:")
print(result["file"])

print("\nLanguage:")
print(result["language"])

print("\nEntities:")

for entity in result["entities"]:
    print(entity)