"""Safe execution of SPARQL queries written by someone else (for example a language model).

Rules enforced before and during execution:
  1. the text must be a valid SPARQL query (updates such as INSERT or DELETE do not parse);
  2. it must be a SELECT (no ASK, CONSTRUCT, DESCRIBE);
  3. it must not contain SERVICE (a federated query would call an external endpoint);
  4. it runs with a time limit;
  5. at most `max_rows` rows are returned.

Usage:
    from sparql_guard import run_select
    result = run_select(graph, query_text)
    result["rows"], result["truncated"]
"""
import signal
from itertools import islice

from rdflib import Graph
from rdflib.plugins.sparql import prepareQuery
from rdflib.plugins.sparql.algebra import traverse
from rdflib.plugins.sparql.parserutils import CompValue

DEFAULT_TIMEOUT_S = 20
DEFAULT_MAX_ROWS = 100


class QueryRejected(Exception):
    """The query is not allowed (syntax error, not a SELECT, uses SERVICE)."""


class QueryTimeout(Exception):
    """The query ran longer than the time limit."""


def check_select(query_text: str):
    """Return the prepared query if it is an allowed SELECT, otherwise raise QueryRejected."""
    try:
        prepared = prepareQuery(query_text)
    except Exception as exc:  # rdflib raises several parser exception types
        raise QueryRejected(f"not a valid SPARQL query: {exc}") from exc

    if prepared.algebra.name != "SelectQuery":
        raise QueryRejected(f"only SELECT queries are allowed, got {prepared.algebra.name}")

    uses_service = []
    traverse(
        prepared.algebra,
        visitPost=lambda node: uses_service.append(1)
        if isinstance(node, CompValue) and node.name == "ServiceGraphPattern"
        else None,
    )
    if uses_service:
        raise QueryRejected("SERVICE (federated queries) is not allowed")
    return prepared


def _on_alarm(signum, frame):
    raise QueryTimeout("query exceeded the time limit")


def run_select(graph: Graph, query_text: str,
               timeout_s: int = DEFAULT_TIMEOUT_S, max_rows: int = DEFAULT_MAX_ROWS) -> dict:
    """Validate and run a SELECT query. Returns {"vars": [...], "rows": [...], "truncated": bool}.

    The time limit uses SIGALRM, so it works on Linux and macOS in the main thread only.
    """
    prepared = check_select(query_text)

    old_handler = signal.signal(signal.SIGALRM, _on_alarm)
    signal.alarm(timeout_s)
    try:
        result = graph.query(prepared)
        variables = [str(v) for v in result.vars]
        # take one more row than allowed to know whether the result was cut
        rows = list(islice(result, max_rows + 1))
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old_handler)

    truncated = len(rows) > max_rows
    rows = rows[:max_rows]
    return {
        "vars": variables,
        "rows": [[None if v is None else str(v) for v in row] for row in rows],
        "truncated": truncated,
    }
