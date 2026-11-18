
import subprocess
from pathlib import Path
from typing import Optional


class GitHistory:
    """Extract temporal intelligence from a Git repository."""

    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path).resolve()

        if not self.repo_path.exists():
            raise ValueError(f"Repository path does not exist: {repo_path}")

        if not (self.repo_path / ".git").exists():
            raise ValueError("The supplied path is not a Git repository.")

    def _run_git(self, *args: str) -> str:
        """Execute a Git command and return its output."""
        result = subprocess.run(
            ["git", "-C", str(self.repo_path), *args],
            capture_output=True,
            text=True,
            check=False
        )

        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip() or "Git command failed.")

        return result.stdout.strip()

    def get_repository_info(self) -> dict:
        """Return basic repository information."""
        return {
            "repository_path": str(self.repo_path),
            "current_branch": self._run_git(
                "branch", "--show-current"
            ),
            "latest_commit": self._run_git(
                "rev-parse", "HEAD"
            ),
            "total_commits": int(
                self._run_git("rev-list", "--count", "HEAD")
            )
        }

    def get_commit_history(self, limit: int = 20) -> list:
        """Return recent commits and their changed files."""
        if limit < 1:
            raise ValueError("Limit must be greater than zero.")

        output = self._run_git(
            "log",
            f"-n{limit}",
            "--format=%H%x1f%an%x1f%ae%x1f%aI%x1f%s"
        )

        commits = []

        if not output:
            return commits

        for line in output.splitlines():
            parts = line.split("\x1f", 4)

            if len(parts) != 5:
                continue

            commit_hash, author, email, timestamp, message = parts

            changed_files = self._run_git(
                "diff-tree",
                "--no-commit-id",
                "--name-status",
                "-r",
                commit_hash
            )

            files = []

            for changed in changed_files.splitlines():
                fields = changed.split("\t")

                if len(fields) >= 2:
                    files.append({
                        "status": fields[0],
                        "file": fields[-1]
                    })

            commits.append({
                "commit_hash": commit_hash,
                "short_hash": commit_hash[:7],
                "author": author,
                "email": email,
                "timestamp": timestamp,
                "message": message,
                "changed_files": files
            })

        return commits

    def get_file_history(self, file_path: str, limit: int = 10) -> list:
        """Return the commit history of a particular file."""
        if limit < 1:
            raise ValueError("Limit must be greater than zero.")

        output = self._run_git(
            "log",
            "--follow",
            f"-n{limit}",
            "--format=%H%x1f%an%x1f%aI%x1f%s",
            "--",
            file_path
        )

        history = []

        for line in output.splitlines():
            parts = line.split("\x1f", 3)

            if len(parts) == 4:
                history.append({
                    "commit_hash": parts[0],
                    "author": parts[1],
                    "timestamp": parts[2],
                    "message": parts[3],
                    "file": file_path
                })

        return history

    def get_changed_files(
        self,
        base: str,
        target: str = "HEAD"
    ) -> list:
        """Return files changed between two Git references."""
        output = self._run_git(
            "diff",
            "--name-status",
            f"{base}...{target}"
        )

        changes = []

        for line in output.splitlines():
            fields = line.split("\t")

            if len(fields) >= 2:
                changes.append({
                    "status": fields[0],
                    "file": fields[-1]
                })

        return changes

    def get_latest_commit(self) -> dict:
        """Return details of the latest commit."""
        commits = self.get_commit_history(limit=1)
        return commits[0] if commits else {}
