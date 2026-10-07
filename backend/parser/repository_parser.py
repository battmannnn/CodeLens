from backend.ingestion.repository_loader import load_repository
from backend.parser.parser_factory import ParserFactory


def parse_repository(repo_path: str) -> list[dict]:
    """
    Parse all supported files using the appropriate
    language parser.

    Files whose language parser has not been implemented
    yet are skipped.
    """

    files = load_repository(repo_path)

    parsed_files = []

    for file_path in files:

        try:
            parser = ParserFactory.get_parser(
                str(file_path)
            )

            result = parser.parse_file(
                str(file_path)
            )

            parsed_files.append(result)

        except ValueError as error:
            print(
                f"Skipping unsupported parser: "
                f"{file_path} — {error}"
            )

    return parsed_files