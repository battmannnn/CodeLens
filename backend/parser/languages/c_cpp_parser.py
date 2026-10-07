from pathlib import Path

import tree_sitter_c
import tree_sitter_cpp

from tree_sitter import Language, Parser

from backend.parser.languages.tree_sitter_parser import (
    TreeSitterLanguageParser,
)

from backend.parser.languages.c_cpp_entity_extractor import (
    CCppEntityExtractor,
)


class CCppLanguageParser(TreeSitterLanguageParser):

    def __init__(self):
        # Create the Tree-sitter parser.
        self.parser = Parser()

        # Create language grammars.
        self.c_language = Language(
            tree_sitter_c.language()
        )

        self.cpp_language = Language(
            tree_sitter_cpp.language()
        )

        # Entity extractor.
        self.entity_extractor = CCppEntityExtractor()

    def parse_file(self, file_path: str) -> dict:

        extension = Path(file_path).suffix.lower()

        # Select the correct grammar.
        if extension == ".c":

            self.parser.language = self.c_language
            language = "c"

        elif extension in {
            ".cpp",
            ".cc",
            ".cxx",
        }:

            self.parser.language = self.cpp_language
            language = "cpp"

        else:

            raise ValueError(
                f"Unsupported C/C++ file: {file_path}"
            )

        # Parse the source file.
        result = super().parse_file(file_path)

        # Add language information.
        result["language"] = language

        # Extract entities.
        result["entities"] = (
            self.entity_extractor.extract(
                tree=result["tree"],
                source_code=result["source_code"],
                file_path=result["file"],
            )
        )

        return result