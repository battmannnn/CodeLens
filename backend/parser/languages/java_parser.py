import tree_sitter_java
from tree_sitter import Language

from backend.parser.languages.tree_sitter_parser import (
    TreeSitterLanguageParser,
)
from backend.parser.languages.java_entity_extractor import (
    JavaEntityExtractor,
)


class JavaLanguageParser(TreeSitterLanguageParser):
    """
    Tree-sitter parser for Java source files.
    """

    def __init__(self):
        language = Language(
            tree_sitter_java.language()
        )

        super().__init__(language)

        self.entity_extractor = JavaEntityExtractor()

    def parse_file(self, file_path: str) -> dict:
        result = super().parse_file(file_path)

        result["language"] = "java"

        result["entities"] = self.entity_extractor.extract(
            tree=result["tree"],
            source_code=result["source_code"],
            file_path=result["file"],
        )

        return result