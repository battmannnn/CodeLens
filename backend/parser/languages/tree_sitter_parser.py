from pathlib import Path

from tree_sitter import Parser


class TreeSitterLanguageParser:
    """
    Base parser for languages supported by Tree-sitter.
    """

    def __init__(self, language):
        self.parser = Parser()
        self.parser.language = language

    def parse_file(self, file_path: str) -> dict:
        path = Path(file_path)

        source_code = path.read_text(
            encoding="utf-8"
        )

        source_bytes = source_code.encode(
            "utf-8"
        )

        tree = self.parser.parse(
            source_bytes
        )

        return {
            "file": str(path),
            "language": None,
            "tree": tree,
            "source_code": source_code,
        }