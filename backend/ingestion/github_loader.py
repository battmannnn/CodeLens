from pathlib import Path
import hashlib
import shutil

from git import Repo


def generate_repo_id(repo_url: str) -> str:
    """
    Generate a stable repository ID from a GitHub URL.
    """
    normalized_url = repo_url.strip().rstrip("/")

    if normalized_url.endswith(".git"):
        normalized_url = normalized_url[:-4]

    return hashlib.md5(
        normalized_url.encode("utf-8")
    ).hexdigest()[:12]


def clone_github_repository(
    repo_url: str,
    destination: str = "data/github_repo",
) -> tuple[str, str]:
    """
    Clone a GitHub repository locally.

    Returns:
        (local_repository_path, repository_id)
    """

    destination_path = Path(destination)

    if destination_path.exists():
        shutil.rmtree(destination_path)

    destination_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    Repo.clone_from(
        repo_url,
        destination_path,
    )

    repo_id = generate_repo_id(repo_url)

    return str(destination_path), repo_id