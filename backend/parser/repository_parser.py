from backend.ingestion.repository_loader import load_repository
from backend.parser.python_parser import parse_python_file


def parse_repository(repo_path: str) -> list[dict]:
    """
    Parse all supported files in a repository.
    """

    files = load_repository(repo_path)

    parsed_files = []

    for file_path in files:
        result = parse_python_file(str(file_path))
        parsed_files.append(result)

    return parsed_files