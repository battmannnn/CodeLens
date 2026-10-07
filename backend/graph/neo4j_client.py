import os

from dotenv import load_dotenv
from neo4j import GraphDatabase


load_dotenv(override=True)


class Neo4jClient:
    def __init__(self):
        self.uri = os.getenv("NEO4J_URI")
        self.username = os.getenv("NEO4J_USERNAME")
        self.password = os.getenv("NEO4J_PASSWORD")
        self.database = os.getenv("NEO4J_DATABASE")

        if not self.uri:
            raise ValueError("NEO4J_URI is not set")

        if not self.username:
            raise ValueError("NEO4J_USERNAME is not set")

        if not self.password:
            raise ValueError("NEO4J_PASSWORD is not set")

        if not self.database:
            raise ValueError("NEO4J_DATABASE is not set")

        self.driver = GraphDatabase.driver(
            self.uri,
            auth=(self.username, self.password),
        )

    def verify_connection(self):
        with self.driver.session(
            database=self.database
        ) as session:
            session.run("RETURN 1").single()

        return True

    def close(self):
        self.driver.close()