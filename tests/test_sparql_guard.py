from pathlib import Path

import pytest
from rdflib import Graph

from sparql_guard import QueryRejected, QueryTimeout, run_select

SAMPLE = Path(__file__).parent.parent / "kg" / "sample.ttl"
PREFIX = "PREFIX ctkg: <https://w3id.org/annarossi01/clinical-trials-kg/>\n"


@pytest.fixture(scope="module")
def graph():
    g = Graph()
    g.parse(SAMPLE, format="turtle")
    return g


def test_select_returns_rows(graph):
    result = run_select(graph, PREFIX + "SELECT ?s WHERE { ?s a ctkg:Study } LIMIT 5")
    assert result["vars"] == ["s"]
    assert 0 < len(result["rows"]) <= 5
    assert result["truncated"] is False


def test_rows_are_cut_and_flagged(graph):
    result = run_select(graph, "SELECT ?s ?p ?o WHERE { ?s ?p ?o }", max_rows=3)
    assert len(result["rows"]) == 3
    assert result["truncated"] is True


@pytest.mark.parametrize("query", [
    "ASK { ?s ?p ?o }",
    "CONSTRUCT { ?s ?p ?o } WHERE { ?s ?p ?o }",
    "DESCRIBE <https://w3id.org/annarossi01/clinical-trials-kg/study/NCT04256317>",
])
def test_only_select_is_allowed(graph, query):
    with pytest.raises(QueryRejected):
        run_select(graph, query)


@pytest.mark.parametrize("query", [
    "INSERT DATA { <http://a> <http://b> <http://c> }",
    "DELETE WHERE { ?s ?p ?o }",
    "DROP ALL",
])
def test_updates_are_rejected(graph, query):
    with pytest.raises(QueryRejected):
        run_select(graph, query)


def test_service_is_rejected(graph):
    query = "SELECT * WHERE { SERVICE <http://example.org/sparql> { ?s ?p ?o } }"
    with pytest.raises(QueryRejected):
        run_select(graph, query)


def test_invalid_syntax_is_rejected(graph):
    with pytest.raises(QueryRejected):
        run_select(graph, "SELEKT * WHERE { ?s ?p ?o }")


def test_slow_query_times_out(graph):
    # a triple cross product: far too many combinations to finish in one second
    slow = "SELECT * WHERE { ?a ?b ?c . ?d ?e ?f . ?g ?h ?i }"
    with pytest.raises(QueryTimeout):
        run_select(graph, slow, timeout_s=1, max_rows=10**9)


def test_graph_is_not_modified(graph):
    before = len(graph)
    with pytest.raises(QueryRejected):
        run_select(graph, "INSERT DATA { <http://a> <http://b> <http://c> }")
    assert len(graph) == before
