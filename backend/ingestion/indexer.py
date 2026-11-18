
import hashlib
import json
import subprocess

from pathlib import Path

from backend.ingestion.repository_loader import load_repository
from backend.parser.chunk_builder import build_chunks
from backend.embeddings.chunk_embeddings import ChunkEmbeddingGenerator
from backend.vectorstore.qdrant_store import CodeVectorStore


STATE_FILE = Path.home() / ".codelens" / "index_state.json"

SUPPORTED_EXTENSIONS = {
    ".py", ".java", ".js", ".jsx",
    ".ts", ".tsx", ".c", ".cpp",
    ".cc", ".cxx",
}


def generate_point_id(repo_id: str, chunk) -> int:
    """Generate a deterministic Qdrant point ID for a code chunk."""
    raw_id = (
        f"{repo_id}:"
        f"{chunk.file}:"
        f"{chunk.entity_type}:"
        f"{chunk.entity_name}:"
        f"{chunk.start_line}:"
        f"{chunk.end_line}"
    )

    hash_value = hashlib.sha256(raw_id.encode("utf-8")).hexdigest()
    return int(hash_value[:16], 16)


def run_git(repo_path: str, *args: str) -> str:
    """Execute a Git command inside the repository."""
    result = subprocess.run(
        ["git", "-C", repo_path, *args],
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "Git command failed.")

    return result.stdout.strip()


def load_state() -> dict:
    """Load previously saved indexing state."""
    if not STATE_FILE.exists():
        return {}

    with STATE_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_state(state: dict):
    """Persist indexing state between executions."""
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)

    with STATE_FILE.open("w", encoding="utf-8") as file:
        json.dump(state, file, indent=4)


def get_changed_files(repo_path: str, previous_commit: str):
    """
    Detect changed, added and deleted files since the previous indexing.

    Includes:
    - Committed changes
    - Staged changes
    - Unstaged changes
    - Untracked files
    """
    changed = set()

    if previous_commit:
        try:
            changed.update(
                run_git(
                    repo_path,
                    "diff",
                    "--name-only",
                    previous_commit,
                    "HEAD",
                ).splitlines()
            )
        except RuntimeError:
            return None

    # Detect staged and unstaged changes.
    changed.update(
        run_git(
            repo_path,
            "diff",
            "--name-only",
            "HEAD",
        ).splitlines()
    )

    # Detect untracked files.
    changed.update(
        run_git(
            repo_path,
            "ls-files",
            "--others",
            "--exclude-standard",
        ).splitlines()
    )

    return changed


def index_repository(
    repo_path: str,
    repo_id: str,
    incremental: bool = True,
):
    """
    Index a Git repository using full or incremental indexing.

    First execution:
        Performs full repository indexing.

    Subsequent executions:
        Processes only changed or added source files.
        Deletes vectors belonging to deleted or unsupported files.

    Returns:
        int: Number of newly stored chunks.
    """

    root = Path(repo_path).resolve()

    if not root.exists() or not root.is_dir():
        raise ValueError(f"Invalid repository path: {repo_path}")

    if not (root / ".git").exists():
        raise ValueError("Path is not a Git repository.")

    repo_path = str(root)

    current_commit = run_git(
        repo_path,
        "rev-parse",
        "HEAD",
    )

    state = load_state()

    previous = state.get(repo_id, {})

    previous_commit = previous.get("commit")
    previous_path = previous.get("path")

    vector_store = CodeVectorStore()

    full_index = (
        not incremental
        or not previous_commit
        or previous_path != repo_path
    )

    # --------------------------------------------------
    # 1. DETECT FILES TO PROCESS AND DELETE
    # --------------------------------------------------

    if full_index:
        print("\nStarting FULL repository indexing.")

        files_to_process = load_repository(repo_path)
        files_to_delete = []

    else:
        print("\nStarting INCREMENTAL repository indexing.")

        changed_paths = get_changed_files(
            repo_path,
            previous_commit,
        )

        if changed_paths is None:
            print("Previous Git history unavailable. Full indexing required.")

            files_to_process = load_repository(repo_path)
            files_to_delete = []
            full_index = True

        else:
            files_to_process = []
            files_to_delete = []

            for relative_path in changed_paths:
                absolute_path = root / relative_path

                if absolute_path.is_file():
                    if absolute_path.suffix in SUPPORTED_EXTENSIONS:
                        files_to_process.append(absolute_path)
                    else:
                        # Remove previously indexed vectors if a file
                        # was renamed to an unsupported extension.
                        files_to_delete.append(str(absolute_path))

                else:
                    # File was deleted.
                    files_to_delete.append(str(absolute_path))

    print(f"Files to process: {len(files_to_process)}")
    print(f"Files to delete: {len(files_to_delete)}")

    # --------------------------------------------------
    # 2. HANDLE NO-CHANGE CASE
    # --------------------------------------------------

    if not files_to_process and not files_to_delete:
        print("No repository changes detected.")

        save_state({
            **state,
            repo_id: {
                "path": repo_path,
                "commit": current_commit,
            },
        })

        return vector_store.count_repository(repo_id)

    # --------------------------------------------------
    # 3. BUILD CHUNKS
    # --------------------------------------------------

    embedded_chunks = []
    successfully_processed = []
    errors = []

    for file_path in files_to_process:
        try:
            chunks = build_chunks(str(file_path))

            successfully_processed.append(str(file_path))

            embedded_chunks.append({
                "file": str(file_path),
                "chunks": chunks,
            })

            print(f"Processed: {file_path}")

        except Exception as error:
            print(f"Failed: {file_path} - {error}")

            errors.append({
                "file": str(file_path),
                "error": str(error),
            })

    # --------------------------------------------------
    # 4. GENERATE EMBEDDINGS
    # --------------------------------------------------

    all_chunks = [
        chunk
        for item in embedded_chunks
        for chunk in item["chunks"]
    ]

    generator = ChunkEmbeddingGenerator()

    embedded_results = generator.generate(all_chunks)

    # --------------------------------------------------
    # 5. UPDATE QDRANT VECTORS
    # --------------------------------------------------

    if full_index:
        print("Clearing previous repository vectors.")

        vector_store.delete_repository(repo_id)

    else:
        # Remove old vectors for successfully processed files.
        for file_path in successfully_processed:
            vector_store.delete_file(
                repo_id,
                file_path,
            )

        # Remove vectors belonging to deleted/unsupported files.
        for file_path in files_to_delete:
            vector_store.delete_file(
                repo_id,
                file_path,
            )

    # --------------------------------------------------
    # 6. STORE UPDATED VECTORS
    # --------------------------------------------------

    stored_count = 0

    for item in embedded_results:
        chunk = item["chunk"]

        payload = {
            "repo_id": repo_id,
            "content": chunk.content,
            "file": chunk.file,
            "language": chunk.language,
            "entity_type": chunk.entity_type,
            "entity_name": chunk.entity_name,
            "start_line": chunk.start_line,
            "end_line": chunk.end_line,
        }

        point_id = generate_point_id(
            repo_id,
            chunk,
        )

        vector_store.add_vector(
            vector=item["vector"],
            payload=payload,
            point_id=point_id,
        )

        stored_count += 1

    # --------------------------------------------------
    # 7. SAVE STATE
    # --------------------------------------------------

    if not errors:
        save_state({
            **state,
            repo_id: {
                "path": repo_path,
                "commit": current_commit,
            },
        })

    # --------------------------------------------------
    # 8. SUMMARY
    # --------------------------------------------------

    summary = {
        "mode": "full" if full_index else "incremental",
        "processed": len(successfully_processed),
        "deleted": len(files_to_delete),
        "stored": stored_count,
        "errors": errors,
    }

    print("\nIndexing complete.")
    print(summary)

    total_count = vector_store.count_repository(repo_id)
    print(f"Total indexed chunks: {total_count}")
    return total_count
