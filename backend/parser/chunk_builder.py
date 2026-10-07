from pathlib import Path

from backend.parser.chunks import CodeChunk
from backend.parser.parser_factory import ParserFactory


def build_chunks(file_path: str) -> list[CodeChunk]:
    """
    Convert parsed entities from any supported language
    into searchable code chunks.

    Supports both:
    - CodeEntity dataclass objects
    - dictionary-based entities from Tree-sitter parsers
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    source_lines = path.read_text(
        encoding="utf-8"
    ).splitlines()

    # Get the appropriate parser for the file.
    parser = ParserFactory.get_parser(
        str(file_path)
    )

    # Parse the file.
    parsed = parser.parse_file(
        str(file_path)
    )

    chunks = []

    for entity in parsed.get("entities", []):

        # ---------------------------------------------------------
        # Support both CodeEntity objects and dictionaries
        # ---------------------------------------------------------

        if isinstance(entity, dict):

            entity_type = entity["entity_type"]
            entity_name = entity["name"]
            entity_file = entity["file"]
            entity_language = entity["language"]
            start_line = entity["start_line"]
            end_line = entity["end_line"]

        else:

            entity_type = entity.entity_type
            entity_name = entity.name
            entity_file = entity.file
            entity_language = entity.language
            start_line = entity.start_line
            end_line = entity.end_line

        # ---------------------------------------------------------
        # Calls are relationships, not semantic code chunks.
        # ---------------------------------------------------------

        if entity_type == "call":
            continue

        start = start_line - 1
        end = end_line

        content = "\n".join(
            source_lines[start:end]
        )

        # Ignore empty chunks.
        if not content.strip():
            continue

        chunks.append(
            CodeChunk(
                content=content,
                file=entity_file,
                language=entity_language,
                entity_type=entity_type,
                entity_name=entity_name,
                start_line=start_line,
                end_line=end_line,
            )
        )

    return chunks