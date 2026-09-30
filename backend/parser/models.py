from dataclasses import dataclass


@dataclass
class CodeEntity:
    entity_type: str
    name: str
    file: str
    language: str
    start_line: int
    end_line: int