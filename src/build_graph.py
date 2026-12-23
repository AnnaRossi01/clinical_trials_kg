"""Build an RDF knowledge graph from the mapped studies (output of map_studies.py).

Usage:
    python src/build_graph.py [mapped.json] [graph.ttl]
"""

### URI -> NODO CON UN INDIRIZZO 


import json
import re
import sys
from pathlib import Path

from rdflib import RDF, RDFS, XSD, Graph, Literal, Namespace

CTKG = Namespace("https://w3id.org/annarossi01/clinical-trials-kg/")
MESH = Namespace("http://id.nlm.nih.gov/mesh/")  # official URIs of MeSH terms

DEFAULT_IN = Path("data/processed/studies_mapped.json")
DEFAULT_OUT = Path("kg/clinical_trials.ttl")


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


# One function per kind of node: it builds the URI that identifies it in the graph.
def study_uri(nct_id):
    return CTKG[f"study/{nct_id}"]


def sponsor_uri(name):
    return CTKG[f"sponsor/{slug(name)}"]


def condition_uri(name):
    return CTKG[f"condition/{slug(name)}"]


def intervention_uri(name):
    return CTKG[f"intervention/{slug(name)}"]


def site_uri(site_id):
    return CTKG[f"site/{site_id}"]


def area_uri(name):
    return CTKG[f"area/{slug(name)}"]


def add_node(g, uri, rdf_class, **literals):
    """Add a node with its class and its simple (text or number) properties."""
    g.add((uri, RDF.type, CTKG[rdf_class]))
    for prop, value in literals.items():
        if value is not None:
            g.add((uri, CTKG[prop], value if isinstance(value, Literal) else Literal(value)))


def build(data):
    g = Graph()
    g.bind("ctkg", CTKG)
    g.bind("mesh", MESH)

    for s in data.get("sponsors", []):
        add_node(g, sponsor_uri(s["sponsor_name"]), "Sponsor",
                 sponsor_name=s["sponsor_name"], sponsor_class=s.get("sponsor_class"))
    for c in data.get("condition_list", []):
        add_node(g, condition_uri(c["condition_name"]), "Condition", condition_name=c["condition_name"])
    for m in data.get("mesh_term_list", []):
        uri = MESH[m["mesh_id"]]
        add_node(g, uri, "MeshTerm", mesh_id=m["mesh_id"], term=m["term"])
        g.add((uri, RDFS.label, Literal(m["term"])))
    for a in data.get("area_list", []):
        add_node(g, area_uri(a["area_name"]), "MedicalArea", area_name=a["area_name"])
    for i in data.get("intervention_list", []):
        add_node(g, intervention_uri(i["intervention_name"]), "Intervention",
                 intervention_name=i["intervention_name"], intervention_type=i.get("intervention_type"))
    for site in data.get("site_list", []):
        add_node(g, site_uri(site["site_id"]), "Site", site_id=site["site_id"],
                 facility=site.get("facility"), city=site.get("city"), country=site.get("country"))

    for st in data["studies"]:
        uri = study_uri(st["nct_id"])
        add_node(g, uri, "Study", nct_id=st["nct_id"], brief_title=st["brief_title"],
                 overall_status=st.get("overall_status"))
        for key in ("min_age_years", "max_age_years"):
            if key in st:
                g.add((uri, CTKG[key], Literal(st[key], datatype=XSD.decimal)))
        # Lists of plain values: one triple for each value
        for key in ("phases", "age_groups"):
            for value in st.get(key, []):
                g.add((uri, CTKG[key], Literal(value)))
        # Links to other nodes: one triple for each link
        if "lead_sponsor" in st:
            g.add((uri, CTKG.lead_sponsor, sponsor_uri(st["lead_sponsor"])))
        links = {
            "conditions": condition_uri,
            "condition_mesh_terms": lambda x: MESH[x],
            "condition_ancestors": lambda x: MESH[x],
            "intervention_mesh_terms": lambda x: MESH[x],
            "medical_areas": area_uri,
            "interventions": intervention_uri,
            "sites": site_uri,
        }
        for key, to_uri in links.items():
            for value in st.get(key, []):
                g.add((uri, CTKG[key], to_uri(value)))
    return g


def main():
    in_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_IN
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUT
    g = build(json.loads(in_path.read_text()))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    g.serialize(destination=out_path, format="turtle")
    print(f"Wrote {len(g)} triples to {out_path}")


if __name__ == "__main__":
    main()