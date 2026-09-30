from backend.parser.chunk_builder import build_chunks


file_path = "data/test_repo/auth.py"

chunks = build_chunks(file_path)

print(f"Chunks created: {len(chunks)}")

for chunk in chunks:
    print("\n--- CHUNK ---")
    print("Type:", chunk.entity_type)
    print("Name:", chunk.entity_name)
    print("File:", chunk.file)
    print("Lines:", chunk.start_line, "-", chunk.end_line)
    print("Content:")
    print(chunk.content)