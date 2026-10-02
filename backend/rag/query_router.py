def classify_query(question: str) -> str:
    """
    Classify a user question into a repository-fact query
    or a semantic/code-understanding query.
    """

    question_lower = question.lower().strip()

    metadata_keywords = {
        "class": [
            "what classes",
            "which classes",
            "list classes",
            "classes present",
            "all classes",
        ],
        "function": [
            "what functions",
            "which functions",
            "list functions",
            "functions present",
            "all functions",
        ],
        "file": [
            "what files",
            "which files",
            "list files",
            "files present",
            "all files",
        ],
        "import": [
            "what imports",
            "which imports",
            "list imports",
            "imports used",
            "all imports",
        ],
    }

    for query_type, patterns in metadata_keywords.items():
        for pattern in patterns:
            if pattern in question_lower:
                return query_type

    return "semantic"