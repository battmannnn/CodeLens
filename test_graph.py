from backend.graph.neo4j_client import Neo4jClient
from backend.graph.graph_builder import GraphBuilder


client = Neo4jClient()

print("Checking Neo4j connection...")
client.verify_connection()
print("✅ Connected to Neo4j")

builder = GraphBuilder(client)

print("Clearing existing graph...")
builder.clear_graph()

print("Building graph...")
builder.build("data/v2_test")

client.close()

print("✅ Graph test completed")
