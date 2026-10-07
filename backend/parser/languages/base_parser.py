from abc import ABC, abstractmethod


class BaseLanguageParser(ABC):
    """
    Common interface for all CodeLens language parsers.
    """

    @abstractmethod
    def parse_file(self, file_path: str) -> dict:
        """
        Parse a source file and return structured code information.
        """
        raise NotImplementedError