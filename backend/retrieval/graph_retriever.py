from backend.graph.neo4j_client import Neo4jClient


class GraphRetriever:

    def __init__(self):
        self.client = Neo4jClient()

    def get_callers(
        self,
        function_name: str,
        repo_id: str,
    ) -> list[dict]:

        query = """
        MATCH (caller:CodeEntity)-[r:CALLS]->(target:CodeEntity)

        WHERE target.name = $function_name
          AND target.repo_id = $repo_id

        RETURN
            caller.name AS caller,
            caller.file AS file,
            caller.language AS language,
            target.name AS target,
            r.resolved AS resolved,
            r.start_line AS line

        ORDER BY caller, line
        """

        return self._run_query(
            query,
            function_name=function_name,
            repo_id=repo_id,
        )

    def get_callees(
        self,
        function_name: str,
        repo_id: str,
    ) -> list[dict]:

        query = """
        MATCH (caller:CodeEntity)-[r:CALLS]->(target)

        WHERE caller.name = $function_name
          AND caller.repo_id = $repo_id

        RETURN
            caller.name AS caller,
            caller.file AS file,
            caller.language AS language,
            target.name AS target,
            labels(target) AS target_type,
            r.resolved AS resolved,
            r.start_line AS line

        ORDER BY line
        """

        return self._run_query(
            query,
            function_name=function_name,
            repo_id=repo_id,
        )

    def get_imports(
        self,
        file_name: str,
        repo_id: str,
    ) -> list[dict]:

        query = """
        MATCH (f:File)-[:IMPORTS]->(i:Import)

        WHERE f.name = $file_name
          AND f.repo_id = $repo_id

        RETURN
            f.name AS file,
            i.name AS imported_item,
            i.language AS language,
            i.start_line AS line

        ORDER BY line
        """

        return self._run_query(
            query,
            file_name=file_name,
            repo_id=repo_id,
        )

    def get_file_entities(
        self,
        file_name: str,
        repo_id: str,
    ) -> list[dict]:

        query = """
        MATCH (f:File)-[:CONTAINS]->(e:CodeEntity)

        WHERE f.name = $file_name
          AND f.repo_id = $repo_id

        RETURN
            e.name AS name,
            e.entity_type AS entity_type,
            e.language AS language,
            e.start_line AS start_line,
            e.end_line AS end_line

        ORDER BY e.start_line
        """

        return self._run_query(
            query,
            file_name=file_name,
            repo_id=repo_id,
        )

    def _run_query(
        self,
        query: str,
        **parameters,
    ) -> list[dict]:

        with self.client.driver.session(
            database=self.client.database
        ) as session:

            result = session.run(
                query,
                **parameters,
            )

            return [
                record.data()
                for record in result
            ]

    def close(self):
        self.client.close()