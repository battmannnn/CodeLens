import tree_sitter_javascript
from tree_sitter import Language

from backend.parser.languages.tree_sitter_parser import (
    TreeSitterLanguageParser,
)
from backend.parser.languages.javascript_entity_extractor import (
    JavaScriptEntityExtractor,
)


class JavaScriptLanguageParser(TreeSitterLanguageParser):
    """
    Tree-sitter parser for JavaScript source files.
    """

    def __init__(self):
        language = Language(
            tree_sitter_javascript.language()
        )

        super().__init__(language)

        self.entity_extractor = JavaScriptEntityExtractor()

    def parse_file(self, file_path: str) -> dict:
        result = super().parse_file(file_path)

        result["language"] = "javascript"

        result["entities"] = self.entity_extractor.extract(
            tree=result["tree"],
            source_code=result["source_code"],
            file_path=result["file"],
        )

        return result