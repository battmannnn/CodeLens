from pathlib import Path

from backend.graph.neo4j_client import Neo4jClient
from backend.parser.parser_factory import ParserFactory
from backend.ingestion.repository_loader import load_repository


class GraphBuilder:

    def __init__(self, neo4j_client: Neo4jClient):
        self.client = neo4j_client

    @staticmethod
    def _entity_value(entity, key):
        """Read an entity field from either a dict or dataclass."""

        if isinstance(entity, dict):
            return entity[key]

        return getattr(entity, key)

    def clear_graph(self):
        """Delete all nodes and relationships."""

        query = """
        MATCH (n)
        DETACH DELETE n
        """

        with self.client.driver.session(
            database=self.client.database
        ) as session:
            session.run(query)

    def create_repository_node(
        self,
        repo_path: str,
        repo_id: str,
    ):
        repo_name = Path(repo_path).name

        query = """
        MERGE (r:Repository {
            repo_id: $repo_id
        })
        SET r.name = $name,
            r.path = $path
        """

        with self.client.driver.session(
            database=self.client.database
        ) as session:
            session.run(
                query,
                repo_id=repo_id,
                name=repo_name,
                path=str(
                    Path(repo_path).resolve()
                ),
            )

    def create_file_node(
        self,
        repo_id: str,
        repo_path: str,
        file_path: str,
    ):
        file_path = str(
            Path(file_path).resolve()
        )

        query = """
        MATCH (r:Repository {
            repo_id: $repo_id
        })

        MERGE (f:File {
            repo_id: $repo_id,
            path: $file_path
        })

        SET f.name = $file_name

        MERGE (r)-[:CONTAINS]->(f)
        """

        with self.client.driver.session(
            database=self.client.database
        ) as session:
            session.run(
                query,
                repo_id=repo_id,
                file_path=file_path,
                file_name=Path(
                    file_path
                ).name,
            )

    def create_entity_nodes(
        self,
        repo_id: str,
        file_path: str,
        entities: list,
    ):
        file_path = str(
            Path(file_path).resolve()
        )

        query = """
        MATCH (f:File {
            repo_id: $repo_id,
            path: $file_path
        })

        MERGE (e:CodeEntity {
            repo_id: $repo_id,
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

                entity_type = self._entity_value(
                    entity,
                    "entity_type",
                )

                if entity_type == "call":
                    continue

                session.run(
                    query,
                    repo_id=repo_id,
                    file_path=file_path,
                    entity_type=entity_type,
                    name=self._entity_value(
                        entity,
                        "name",
                    ),
                    start_line=self._entity_value(
                        entity,
                        "start_line",
                    ),
                    end_line=self._entity_value(
                        entity,
                        "end_line",
                    ),
                    language=self._entity_value(
                        entity,
                        "language",
                    ),
                )

    def create_import_relationships(
        self,
        repo_id: str,
        file_path: str,
        entities: list,
    ):
        file_path = str(
            Path(file_path).resolve()
        )

        query = """
        MATCH (f:File {
            repo_id: $repo_id,
            path: $file_path
        })

        MERGE (i:Import {
            repo_id: $repo_id,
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

                if (
                    self._entity_value(
                        entity,
                        "entity_type",
                    )
                    != "import"
                ):
                    continue

                session.run(
                    query,
                    repo_id=repo_id,
                    file_path=file_path,
                    name=self._entity_value(
                        entity,
                        "name",
                    ),
                    start_line=self._entity_value(
                        entity,
                        "start_line",
                    ),
                    language=self._entity_value(
                        entity,
                        "language",
                    ),
                )

    def create_call_relationships(
        self,
        repo_id: str,
        file_path: str,
        entities: list,
    ):
        file_path = str(
            Path(file_path).resolve()
        )

        query = """
        MATCH (caller:CodeEntity {
            repo_id: $repo_id,
            file: $file_path,
            name: $caller_name
        })

        OPTIONAL MATCH (
            target_entity:CodeEntity {
                repo_id: $repo_id,
                name: $target_name
            }
        )

        FOREACH (_ IN CASE
            WHEN target_entity IS NOT NULL
            THEN [1]
            ELSE []
        END |
            MERGE (caller)-[r:CALLS]->(
                target_entity
            )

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
                repo_id: $repo_id,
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

                if (
                    self._entity_value(
                        entity,
                        "entity_type",
                    )
                    != "call"
                ):
                    continue

                caller_name = (
                    entity.get("caller")
                    if isinstance(entity, dict)
                    else getattr(
                        entity,
                        "caller",
                        None,
                    )
                )

                if not caller_name:
                    continue

                session.run(
                    query,
                    repo_id=repo_id,
                    file_path=file_path,
                    caller_name=caller_name,
                    target_name=self._entity_value(
                        entity,
                        "name",
                    ),
                    language=self._entity_value(
                        entity,
                        "language",
                    ),
                    start_line=self._entity_value(
                        entity,
                        "start_line",
                    ),
                    end_line=self._entity_value(
                        entity,
                        "end_line",
                    ),
                )

    def build(
        self,
        repo_path: str,
        repo_id: str,
    ):
        print(
            f"Building graph for: {repo_path}"
        )

        print(
            f"Repository ID: {repo_id}"
        )

        self.create_repository_node(
            repo_path=repo_path,
            repo_id=repo_id,
        )

        files = load_repository(
            repo_path
        )

        print(
            f"Found {len(files)} "
            f"supported files."
        )

        for file_path in files:

            print(
                f"Processing: {file_path}"
            )

            self.create_file_node(
                repo_id=repo_id,
                repo_path=repo_path,
                file_path=str(file_path),
            )

            try:

                parser = (
                    ParserFactory.get_parser(
                        str(file_path)
                    )
                )

                parsed = parser.parse_file(
                    str(file_path)
                )

                entities = parsed.get(
                    "entities",
                    [],
                )

                self.create_entity_nodes(
                    repo_id=repo_id,
                    file_path=str(file_path),
                    entities=entities,
                )

                self.create_import_relationships(
                    repo_id=repo_id,
                    file_path=str(file_path),
                    entities=entities,
                )

                self.create_call_relationships(
                    repo_id=repo_id,
                    file_path=str(file_path),
                    entities=entities,
                )

            except ValueError as error:

                print(
                    f"Skipping {file_path}: "
                    f"{error}"
                )

        print(
            "✅ Knowledge graph construction "
            "completed."
        )