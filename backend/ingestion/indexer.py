import hashlib

from backend.ingestion.repository_loader import load_repository
from backend.parser.chunk_builder import build_chunks
from backend.embeddings.chunk_embeddings import ChunkEmbeddingGenerator
from backend.vectorstore.qdrant_store import CodeVectorStore


def generate_point_id(
    repo_id: str,
    chunk,
) -> int:
    """
    Generate a deterministic Qdrant point ID
    based on repository and chunk location.
    """

    raw_id = (
        f"{repo_id}:"
        f"{chunk.file}:"
        f"{chunk.entity_type}:"
        f"{chunk.entity_name}:"
        f"{chunk.start_line}:"
        f"{chunk.end_line}"
    )

    hash_value = hashlib.sha256(
        raw_id.encode("utf-8")
    ).hexdigest()

    # Qdrant accepts unsigned integer IDs.
    return int(hash_value[:16], 16)


def index_repository(
    repo_path: str,
    repo_id: str,
):
    """
    Index all supported source files in a repository.

    Pipeline:
    Repository → Files → Chunks → Embeddings → Qdrant
    """

    print(f"\nIndexing repository: {repo_path}")
    print(f"Repository ID: {repo_id}")

    # ---------------------------------------------------------
    # 1. Load repository files
    # ---------------------------------------------------------

    files = load_repository(repo_path)

    print(
        f"Found {len(files)} supported files."
    )

    if not files:
        print(
            "No supported source files found."
        )
        return 0

    # ---------------------------------------------------------
    # 2. Build code chunks
    # ---------------------------------------------------------

    all_chunks = []

    for file_path in files:

        try:
            chunks = build_chunks(
                str(file_path)
            )

            all_chunks.extend(chunks)

        except Exception as error:
            print(
                f"Skipping file: {file_path}"
            )
            print(
                f"Reason: {error}"
            )

    print(
        f"Created {len(all_chunks)} code chunks."
    )

    if not all_chunks:
        print(
            "No code chunks created."
        )
        return 0

    # ---------------------------------------------------------
    # 3. Generate embeddings
    # ---------------------------------------------------------

    embedding_generator = (
        ChunkEmbeddingGenerator()
    )

    embedded_chunks = (
        embedding_generator.generate(
            all_chunks
        )
    )

    print(
        f"Generated "
        f"{len(embedded_chunks)} embeddings."
    )

    # ---------------------------------------------------------
    # 4. Initialize vector store
    # ---------------------------------------------------------

    vector_store = CodeVectorStore()

    # ---------------------------------------------------------
    # 5. Remove previous vectors
    # ---------------------------------------------------------

    print(
        f"Removing previous vectors for "
        f"repository: {repo_id}"
    )

    vector_store.delete_repository(
        repo_id=repo_id
    )

    # ---------------------------------------------------------
    # 6. Store vectors
    # ---------------------------------------------------------

    stored_count = 0

    for item in embedded_chunks:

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
            repo_id=repo_id,
            chunk=chunk,
        )

        vector_store.add_vector(
            vector=item["vector"],
            payload=payload,
            point_id=point_id,
        )

        stored_count += 1

    print(
        f"Stored {stored_count} vectors "
        f"in Qdrant."
    )

    print(
        "Repository indexing complete!\n"
    )

    return stored_count