from backend.parser.languages.base_parser import BaseLanguageParser
from backend.parser.languages.python_parser import parse_python_file


class PythonLanguageParser(BaseLanguageParser):
    """
    Adapter around the existing V1 Python parser.
    """

    def parse_file(self, file_path: str) -> dict:
        return parse_python_file(file_path)