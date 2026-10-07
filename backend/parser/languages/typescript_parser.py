import tree_sitter_typescript
from tree_sitter import Language

from backend.parser.languages.tree_sitter_parser import (
    TreeSitterLanguageParser,
)
from backend.parser.languages.typescript_entity_extractor import (
    TypeScriptEntityExtractor,
)


class TypeScriptLanguageParser(TreeSitterLanguageParser):
    """
    Tree-sitter parser for TypeScript source files.
    """

    def __init__(self):
        language = Language(
            tree_sitter_typescript.language_typescript()
        )

        super().__init__(language)

        self.entity_extractor = TypeScriptEntityExtractor()

    def parse_file(self, file_path: str) -> dict:
        result = super().parse_file(file_path)

        result["language"] = "typescript"

        result["entities"] = self.entity_extractor.extract(
            tree=result["tree"],
            source_code=result["source_code"],
            file_path=result["file"],
        )

        return result   