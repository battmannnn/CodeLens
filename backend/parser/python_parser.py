import ast
from pathlib import Path

from backend.parser.models import CodeEntity


def parse_python_file(file_path: str) -> dict:
    """
    Parse a Python file and extract functions, classes, and imports.
    """

    path = Path(file_path)

    source_code = path.read_text(encoding="utf-8")
    tree = ast.parse(source_code)

    entities = []

    for node in ast.walk(tree):

        if isinstance(node, ast.FunctionDef):
            entities.append(
                CodeEntity(
                    entity_type="function",
                    name=node.name,
                    file=str(path),
                    language="python",
                    start_line=node.lineno,
                    end_line=node.end_lineno,
                )
            )

        elif isinstance(node, ast.AsyncFunctionDef):
            entities.append(
                CodeEntity(
                    entity_type="async_function",
                    name=node.name,
                    file=str(path),
                    language="python",
                    start_line=node.lineno,
                    end_line=node.end_lineno,
                )
            )

        elif isinstance(node, ast.AsyncFunctionDef):
            entities.append({
                "type": "async_function",
                "name": node.name,
                "file": str(path),
                "start_line": node.lineno,
                "end_line": node.end_lineno,
            })

        elif isinstance(node, ast.ClassDef):
            entities.append(
                CodeEntity(
                    entity_type="class",
                    name=node.name,
                    file=str(path),
                    language="python",
                    start_line=node.lineno,
                    end_line=node.end_lineno,
                )
            )

        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            entities.append(
                CodeEntity(
                    entity_type="import",
                    name=ast.unparse(node),
                    file=str(path),
                    language="python",
                    start_line=node.lineno,
                    end_line=node.end_lineno,
                )
            )

    return {
        "file": str(path),
        "language": "python",
        "entities": entities,
    }