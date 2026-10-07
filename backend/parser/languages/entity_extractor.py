from abc import ABC, abstractmethod


class BaseEntityExtractor(ABC):
    """
    Common interface for extracting code entities
    from parsed syntax trees.
    """

    @abstractmethod
    def extract(self, tree, source_code: str, file_path: str) -> list[dict]:
        """
        Extract structured entities from a syntax tree.
        """
        raise NotImplementedError
    