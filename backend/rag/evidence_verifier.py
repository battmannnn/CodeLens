
from pathlib import Path


class EvidenceVerifier:
    """
    Validates retrieved code evidence against repository source files.

    Checks:
    1. Source file exists.
    2. Source file belongs to the selected repository.
    3. Line range is valid.
    4. Retrieved content matches the source lines.
    """

    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path).resolve()

        if not self.repo_path.exists():
            raise ValueError(
                f"Repository path does not exist: {repo_path}"
            )

        if not self.repo_path.is_dir():
            raise ValueError(
                f"Repository path is not a directory: {repo_path}"
            )

    def verify(self, evidence: dict) -> dict:
        file_path = evidence.get("file", "")
        content = evidence.get("content", "")
        start_line = evidence.get("start_line")
        end_line = evidence.get("end_line")

        if not file_path:
            return self._failure("Missing source file path.")

        try:
            source_path = Path(file_path)

            if not source_path.is_absolute():
                source_path = self.repo_path / source_path

            source_path = source_path.resolve()

            # Prevent evidence from referencing files outside
            # the selected repository.
            if not source_path.is_relative_to(self.repo_path):
                return self._failure(
                    "Source file is outside the selected repository."
                )

            if not source_path.is_file():
                return self._failure(
                    "Source file does not exist."
                )

            if not isinstance(start_line, int) or not isinstance(end_line, int):
                return self._failure(
                    "Invalid line number format."
                )

            if start_line < 1 or end_line < start_line:
                return self._failure(
                    "Invalid source line range."
                )

            source_lines = source_path.read_text(
                encoding="utf-8",
                errors="replace",
            ).splitlines()

            if end_line > len(source_lines):
                return self._failure(
                    "Evidence line range exceeds source file length."
                )

            actual_content = "\n".join(
                source_lines[start_line - 1:end_line]
            )

            if not content.strip():
                return self._failure(
                    "Retrieved evidence content is empty."
                )

            if actual_content.strip() != content.strip():
                return self._failure(
                    "Retrieved content does not match source lines."
                )

            return {
                "verified": True,
                "file": str(source_path),
                "start_line": start_line,
                "end_line": end_line,
                "message": "Source evidence verified successfully.",
            }

        except (OSError, UnicodeError, ValueError) as error:
            return self._failure(
                f"Evidence verification error: {error}"
            )

    @staticmethod
    def _failure(message: str) -> dict:
        return {
            "verified": False,
            "message": message,
        }

    def verify_all(self, evidence_list: list[dict]) -> dict:
        verified = []
        rejected = []

        for evidence in evidence_list:
            result = self.verify(evidence)

            if result["verified"]:
                verified.append(evidence)
            else:
                rejected.append({
                    "file": evidence.get("file", ""),
                    "reason": result["message"],
                })

        return {
            "verified_evidence": verified,
            "rejected_evidence": rejected,
            "verified_count": len(verified),
            "rejected_count": len(rejected),
        }
