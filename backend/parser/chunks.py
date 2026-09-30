from dataclasses import dataclass


@dataclass
class CodeChunk:
    content: str
    file: str
    language: str
    entity_type: str
    entity_name: str
    start_line: int
    end_line: int