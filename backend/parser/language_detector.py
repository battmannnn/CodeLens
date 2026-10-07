from pathlib import Path


EXTENSION_TO_LANGUAGE = {
    ".py": "python",
    ".java": "java",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".cxx": "cpp",
    ".c": "c",
}


def detect_language(file_path: str) -> str | None:
    """
    Detect the programming language from a file extension.

    Returns:
        Language name if supported, otherwise None.
    """

    extension = Path(file_path).suffix.lower()

    return EXTENSION_TO_LANGUAGE.get(extension)