
from pathlib import Path

from backend.rag.evidence_verifier import EvidenceVerifier


def test_valid_evidence(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        "def hello():\n"
        "    return 'Hello CodeLens'\n",
        encoding="utf-8",
    )

    verifier = EvidenceVerifier(str(tmp_path))

    evidence = {
        "file": str(source),
        "content": "def hello():\n    return 'Hello CodeLens'",
        "start_line": 1,
        "end_line": 2,
    }

    result = verifier.verify(evidence)

    assert result["verified"] is True


def test_modified_evidence_is_rejected(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        "def hello():\n"
        "    return 'Original'\n",
        encoding="utf-8",
    )

    verifier = EvidenceVerifier(str(tmp_path))

    evidence = {
        "file": str(source),
        "content": "def hello():\n    return 'Fabricated'",
        "start_line": 1,
        "end_line": 2,
    }

    result = verifier.verify(evidence)

    assert result["verified"] is False


def test_invalid_line_range_is_rejected(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text("print('Hello')\n", encoding="utf-8")

    verifier = EvidenceVerifier(str(tmp_path))

    evidence = {
        "file": str(source),
        "content": "print('Hello')",
        "start_line": 1,
        "end_line": 10,
    }

    result = verifier.verify(evidence)

    assert result["verified"] is False


def test_missing_file_is_rejected(tmp_path):
    verifier = EvidenceVerifier(str(tmp_path))

    evidence = {
        "file": str(tmp_path / "missing.py"),
        "content": "print('Hello')",
        "start_line": 1,
        "end_line": 1,
    }

    result = verifier.verify(evidence)

    assert result["verified"] is False


def test_file_outside_repository_is_rejected(tmp_path):
    repository = tmp_path / "repository"
    repository.mkdir()

    outside_file = tmp_path / "outside.py"
    outside_file.write_text("print('Outside')\n", encoding="utf-8")

    verifier = EvidenceVerifier(str(repository))

    evidence = {
        "file": str(outside_file),
        "content": "print('Outside')",
        "start_line": 1,
        "end_line": 1,
    }

    result = verifier.verify(evidence)

    assert result["verified"] is False
