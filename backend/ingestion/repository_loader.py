from pathlib import Path


SUPPORTED_EXTENSIONS = {
    ".py",
    ".java",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".c",
    ".cpp",
    ".cc",
    ".cxx",
}


def load_repository(repo_path: str) -> list[Path]:
    """
    Find all supported source-code files in a repository.
    """

    root = Path(repo_path)

    if not root.exists():
        raise FileNotFoundError(f"Repository not found: {repo_path}")

    if not root.is_dir():
        raise ValueError(f"Path is not a directory: {repo_path}")

    files = []

    for file_path in root.rglob("*"):
        if file_path.is_file() and file_path.suffix in SUPPORTED_EXTENSIONS:
            files.append(file_path)

    return files