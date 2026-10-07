from pathlib import Path

from backend.graph.neo4j_client import Neo4jClient
from backend.parser.parser_factory import ParserFactory
from backend.ingestion.repository_loader import load_repository


class GraphBuilder:
    def __init__(self, neo4j_client: Neo4jClient):
        self.client = neo4j_client

    def clear_graph(self):
        """Delete all existing nodes and relationships."""
        query = """
        MATCH (n)
        DETACH DELETE n
        """

        with self.client.driver.session(
            database=self.client.database
        ) as session:
            session.run(query)

    def create_repository_node(self, repo_path: str):
        """Create the root Repository node."""
        repo_name = Path(repo_path).name

        query = """
        MERGE (r:Repository {path: $path})
        SET r.name = $name
        """

        with self.client.driver.session(
            database=self.client.database
        ) as session:
            session.run(
                query,
                path=str(Path(repo_path).resolve()),
                name=repo_name,
            )

    def create_file_node(self, repo_path: str, file_path: str):
        """Create a File node and connect it to the Repository."""
        repo_path = str(Path(repo_path).resolve())
        file_path = str(Path(file_path).resolve())

        query = """
        MERGE (r:Repository {path: $repo_path})

        MERGE (f:File {path: $file_path})
        SET f.name = $file_name

        MERGE (r)-[:CONTAINS]->(f)
        """

        with self.client.driver.session(
            database=self.client.database
        ) as session:
            session.run(
                query,
                repo_path=repo_path,
                file_path=file_path,
                file_name=Path(file_path).name,
            )

    def create_entity_nodes(
        self,
        file_path: str,
        entities: list[dict],
    ):
        """Create code entity nodes and connect them to a File."""

        file_path = str(Path(file_path).resolve())

        query = """
        MATCH (f:File {path: $file_path})

        MERGE (e:CodeEntity {
            file: $file_path,
            entity_type: $entity_type,
            name: $name,
            start_line: $start_line,
            end_line: $end_line
        })

        SET e.language = $language

        MERGE (f)-[:CONTAINS]->(e)
        """

        with self.client.driver.session(
            database=self.client.database
        ) as session:

            for entity in entities:

                # Calls are relationships, not CodeEntity nodes.
                if entity["entity_type"] == "call":
                    continue

                session.run(
                    query,
                    file_path=file_path,
                    entity_type=entity["entity_type"],
                    name=entity["name"],
                    start_line=entity["start_line"],
                    end_line=entity["end_line"],
                    language=entity["language"],
                )

    def create_import_relationships(
        self,
        file_path: str,
        entities: list[dict],
    ):
        """Create IMPORTS relationships for import entities."""

        file_path = str(Path(file_path).resolve())

        query = """
        MATCH (f:File {path: $file_path})

        MERGE (i:Import {
            file: $file_path,
            name: $name,
            start_line: $start_line
        })

        SET i.language = $language

        MERGE (f)-[:IMPORTS]->(i)
        """

        with self.client.driver.session(
            database=self.client.database
        ) as session:

            for entity in entities:

                if entity["entity_type"] != "import":
                    continue

                session.run(
                    query,
                    file_path=file_path,
                    name=entity["name"],
                    start_line=entity["start_line"],
                    language=entity["language"],
                )

    def create_call_relationships(
        self,
        file_path: str,
        entities: list[dict],
    ):
        """
        Create CALLS relationships.

        If the called function/method exists inside the repository,
        connect directly to its CodeEntity node.

        Otherwise create a CallTarget node for an external call.
        """

        file_path = str(Path(file_path).resolve())

        query = """
        MATCH (caller:CodeEntity {
            file: $file_path,
            name: $caller_name
        })

        OPTIONAL MATCH (target_entity:CodeEntity {
            file: $file_path,
            name: $target_name
        })

        FOREACH (_ IN CASE
            WHEN target_entity IS NOT NULL
            THEN [1]
            ELSE []
        END |
            MERGE (caller)-[r:CALLS]->(target_entity)
            SET r.file = $file_path,
                r.start_line = $start_line,
                r.end_line = $end_line,
                r.resolved = true
        )

        FOREACH (_ IN CASE
            WHEN target_entity IS NULL
            THEN [1]
            ELSE []
        END |
            MERGE (target:CallTarget {
                name: $target_name,
                language: $language
            })

            MERGE (caller)-[r:CALLS]->(target)

            SET r.file = $file_path,
                r.start_line = $start_line,
                r.end_line = $end_line,
                r.resolved = false
        )
        """

        with self.client.driver.session(
            database=self.client.database
        ) as session:

            for entity in entities:

                if entity["entity_type"] != "call":
                    continue

                caller_name = entity.get("caller")

                if not caller_name:
                    continue

                session.run(
                    query,
                    file_path=file_path,
                    caller_name=caller_name,
                    target_name=entity["name"],
                    language=entity["language"],
                    start_line=entity["start_line"],
                    end_line=entity["end_line"],
                )

    def build(self, repo_path: str):
        """
        Build a knowledge graph from a repository.

        Current graph:

        Repository
            |
            | CONTAINS
            v
          File
          / |  \
         /  |   \
        /   |    \
   CONTAINS |   IMPORTS
      /     |      \
     v      |       v
 CodeEntity |     Import
     |
    CALLS
     |
     +--------------------+
     |                    |
     v                    v
CodeEntity          CallTarget
(resolved)          (external)
        """

        print(f"Building graph for: {repo_path}")

        self.create_repository_node(repo_path)

        files = load_repository(repo_path)

        print(f"Found {len(files)} supported files.")

        for file_path in files:

            print(f"Processing: {file_path}")

            self.create_file_node(
                repo_path=repo_path,
                file_path=str(file_path),
            )

            try:

                parser = ParserFactory.get_parser(
                    str(file_path)
                )

                parsed = parser.parse_file(
                    str(file_path)
                )

                entities = parsed.get(
                    "entities",
                    [],
                )

                # Create code entities.
                self.create_entity_nodes(
                    file_path=str(file_path),
                    entities=entities,
                )

                # Create import relationships.
                self.create_import_relationships(
                    file_path=str(file_path),
                    entities=entities,
                )

                # Create call relationships.
                self.create_call_relationships(
                    file_path=str(file_path),
                    entities=entities,
                )

            except ValueError as error:

                print(
                    f"Skipping {file_path}: {error}"
                )

        print(
            "✅ Knowledge graph construction completed."
        )