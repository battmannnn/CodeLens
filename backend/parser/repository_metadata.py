from pathlib import Path
import ast

from backend.ingestion.repository_loader import load_repository


def analyze_python_file(file_path: str) -> dict:
    """
    Analyze a Python file and extract repository metadata.
    """

    path = Path(file_path)

    source_code = path.read_text(encoding="utf-8")

    try:
        tree = ast.parse(source_code)
    except SyntaxError:
        return {
            "file": str(path),
            "language": "python",
            "classes": [],
            "functions": [],
            "imports": [],
        }

    classes = []
    functions = []
    imports = []

    for node in ast.walk(tree):

        # Classes
        if isinstance(node, ast.ClassDef):
            classes.append(
                {
                    "name": node.name,
                    "file": str(path),
                    "start_line": node.lineno,
                    "end_line": node.end_lineno,
                }
            )

        # Functions
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.append(
                {
                    "name": node.name,
                    "file": str(path),
                    "start_line": node.lineno,
                    "end_line": node.end_lineno,
                    "type": (
                        "async_function"
                        if isinstance(node, ast.AsyncFunctionDef)
                        else "function"
                    ),
                }
            )

        # Imports
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            imports.append(
                {
                    "name": ast.unparse(node),
                    "file": str(path),
                    "line": node.lineno,
                }
            )

    return {
        "file": str(path),
        "language": "python",
        "classes": classes,
        "functions": functions,
        "imports": imports,
    }


def analyze_repository(repo_path: str) -> dict:
    """
    Analyze an entire repository and build deterministic metadata.
    """

    files = load_repository(repo_path)

    metadata = {
        "repository": str(repo_path),
        "language": "python",
        "files": [],
        "classes": [],
        "functions": [],
        "imports": [],
    }

    for file_path in files:

        metadata["files"].append(str(file_path))

        file_metadata = analyze_python_file(str(file_path))

        metadata["classes"].extend(
            file_metadata["classes"]
        )

        metadata["functions"].extend(
            file_metadata["functions"]
        )

        metadata["imports"].extend(
            file_metadata["imports"]
        )

    return metadata