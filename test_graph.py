from backend.graph.neo4j_client import Neo4jClient
from backend.graph.graph_builder import GraphBuilder


REPO_PATH = "data/github_repo"

REPO_ID = "test-codelens-repository"


client = Neo4jClient()

print(
    "Checking Neo4j connection..."
)

client.verify_connection()

print(
    "✅ Connected to Neo4j"
)


builder = GraphBuilder(client)


print(
    "Clearing existing graph..."
)

builder.clear_graph()


print(
    "Building graph..."
)

builder.build(
    repo_path=REPO_PATH,
    repo_id=REPO_ID,
)


client.close()


print(
    "✅ Graph test completed"
)