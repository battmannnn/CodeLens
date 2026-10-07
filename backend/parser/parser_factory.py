from backend.parser.language_detector import detect_language

from backend.parser.languages.base_parser import (
    BaseLanguageParser,
)

from backend.parser.languages.python_language_parser import (
    PythonLanguageParser,
)

from backend.parser.languages.java_parser import (
    JavaLanguageParser,
)

from backend.parser.languages.javascript_parser import (
    JavaScriptLanguageParser,
)

from backend.parser.languages.typescript_parser import (
    TypeScriptLanguageParser,
)

from backend.parser.languages.c_cpp_parser import (
    CCppLanguageParser,
)


class ParserFactory:

    _parsers: dict[str, BaseLanguageParser] = {

        "python": PythonLanguageParser(),

        "java": JavaLanguageParser(),

        "javascript": JavaScriptLanguageParser(),

        "typescript": TypeScriptLanguageParser(),

        "c": CCppLanguageParser(),

        "cpp": CCppLanguageParser(),
    }

    @classmethod
    def get_parser(
        cls,
        file_path: str,
    ) -> BaseLanguageParser:

        language = detect_language(file_path)

        if language is None:

            raise ValueError(
                f"Unsupported programming language: {file_path}"
            )

        parser = cls._parsers.get(language)

        if parser is None:

            raise ValueError(
                f"No parser implemented for language: {language}"
            )

        return parser