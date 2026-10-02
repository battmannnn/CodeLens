from backend.rag.rag_pipeline import RAGPipeline


pipeline = RAGPipeline()

repo_path = "data/github_repo"


questions = [
    "What classes are present?",
    "What functions are present?",
    "What files are present?",
    "What imports are used?",
]


for question in questions:

    print("\n" + "=" * 60)
    print("QUESTION:", question)
    print("=" * 60)

    answer = pipeline.ask(
        question=question,
        repo_path=repo_path,
    )

    print(answer)