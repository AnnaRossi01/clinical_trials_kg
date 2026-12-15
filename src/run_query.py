"""Run a SPARQL query file on the graph and print the result.

Usage:
    python src/run_query.py kg/queries/q01_recruiting_in_italy.rq [graph.ttl]
"""
import sys
from pathlib import Path

from rdflib import Graph

query_path = Path(sys.argv[1])
graph_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("kg/clinical_trials.ttl")

g = Graph()
g.parse(graph_path, format="turtle")
for row in g.query(query_path.read_text()):
    print(" | ".join(str(v) for v in row))