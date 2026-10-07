from pathlib import Path

from backend.parser.chunks import CodeChunk
from backend.parser.languages.python_parser import parse_python_file


def build_chunks(file_path: str) -> list[CodeChunk]:
    """
    Convert parsed Python entities into searchable code chunks.
    """

    path = Path(file_path)
    source_lines = path.read_text(encoding="utf-8").splitlines()

    parsed = parse_python_file(file_path)

    chunks = []

    for entity in parsed["entities"]:
        start = entity.start_line - 1
        end = entity.end_line

        content = "\n".join(source_lines[start:end])

        chunks.append(
            CodeChunk(
                content=content,
                file=entity.file,
                language=entity.language,
                entity_type=entity.entity_type,
                entity_name=entity.name,
                start_line=entity.start_line,
                end_line=entity.end_line,
            )
        )

    return chunks