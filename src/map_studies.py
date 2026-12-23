"""Map ClinicalTrials.gov studies (raw JSON) to the LinkML schema.

Usage:
    python src/map_studies.py [input.json] [output.json]
"""
import json
import re
import sys
from pathlib import Path

AREAS_FILE = Path("ontology/medical_areas.txt")
DEFAULT_IN = Path("data/raw/studies.json")
DEFAULT_OUT = Path("data/processed/studies_mapped.json")
COUNTRY = "Italy"

# How many years in one unit of time (used to read ages such as "6 Months")
UNIT_TO_YEARS = {"year": 1, "month": 1 / 12, "week": 1 / 52, "day": 1 / 365}


def parse_age(text):
    """'18 Years' -> 18.0, '6 Months' -> 0.5. Returns None if missing or unreadable."""
    if not text:
        return None
    match = re.match(r"^\s*(\d+(?:\.\d+)?)\s*([A-Za-z]+?)s?\s*$", text)
    if not match:
        return None
    factor = UNIT_TO_YEARS.get(match.group(2).lower())
    if factor is None:
        return None
    return round(float(match.group(1)) * factor, 4)


def slug(*parts):
    """Turn names into a stable id: 'Ospedale X', 'Bologna' -> 'ospedale-x-bologna'."""
    text = "-".join(p for p in parts if p)
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def unique(items):
    """Remove duplicates, keep the order."""
    return list(dict.fromkeys(items))


def map_study(raw, areas, entities, stats):
    """Convert one raw study into a Study record and register the entities it points to."""
    p = raw.get("protocolSection", {})
    cb = raw.get("derivedSection", {}).get("conditionBrowseModule", {})
    ib = raw.get("derivedSection", {}).get("interventionBrowseModule", {})
    sponsor = p.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {})
    elig = p.get("eligibilityModule", {})
    arms = p.get("armsInterventionsModule", {})

    # Sites: keep only those in Italy and with a facility name
    site_ids = []
    for loc in p.get("contactsLocationsModule", {}).get("locations", []):
        if loc.get("country") != COUNTRY:
            continue
        facility = loc.get("facility")
        if not facility:
            # Keep the site (the study still has a site in Italy), but mark the missing name
            stats["sites_without_facility"] += 1
            facility = "(not specified)"
            site_id = slug("unknown", loc.get("city"), loc.get("country"))
        else:
            site_id = slug(facility, loc.get("city"), loc.get("country"))
        entities["sites"][site_id] = {
            "site_id": site_id, "facility": facility,
            "city": loc.get("city"), "country": loc.get("country"),
        }
        site_ids.append(site_id)

    # MeSH terms of the conditions, and the top-level areas among them
    mesh = cb.get("meshes", []) + cb.get("ancestors", [])
    for term in mesh:
        entities["mesh_terms"][term["id"]] = {"mesh_id": term["id"], "term": term["term"]}
    study_areas = sorted({t["term"] for t in mesh} & areas)

    # MeSH terms of the interventions (kept apart from `mesh`, which is used for the areas)
    for term in ib.get("meshes", []):
        entities["mesh_terms"][term["id"]] = {"mesh_id": term["id"], "term": term["term"]}

    if sponsor.get("name"):
        entities["sponsors"][sponsor["name"]] = {
            "sponsor_name": sponsor["name"], "sponsor_class": sponsor.get("class"),
        }
    conditions = unique(c for c in p.get("conditionsModule", {}).get("conditions", []) if c)
    for name in conditions:
        entities["conditions"][name] = {"condition_name": name}
    interventions = unique(i["name"] for i in arms.get("interventions", []) if i.get("name"))
    for i in arms.get("interventions", []):
        if i.get("name"):
            entities["interventions"].setdefault(
                i["name"], {"intervention_name": i["name"], "intervention_type": i.get("type")})

    study = {
        "nct_id": p["identificationModule"]["nctId"],
        "brief_title": p["identificationModule"].get("briefTitle") or "(no title)",
        "overall_status": p.get("statusModule", {}).get("overallStatus"),
        "phases": p.get("designModule", {}).get("phases", []),
        "age_groups": elig.get("stdAges", []),
        "min_age_years": parse_age(elig.get("minimumAge")),
        "max_age_years": parse_age(elig.get("maximumAge")),
        "lead_sponsor": sponsor.get("name"),
        "conditions": conditions,
        "condition_mesh_terms": unique(t["id"] for t in cb.get("meshes", [])),
        "condition_ancestors": unique(t["id"] for t in cb.get("ancestors", [])),
        "intervention_mesh_terms": unique(t["id"] for t in ib.get("meshes", [])),
        "medical_areas": study_areas,
        "interventions": interventions,
        "sites": unique(site_ids),
    }
    for area in study_areas:
        entities["areas"][area] = {"area_name": area}
    # Remove empty fields: the schema treats missing values as "unknown"
    return {k: v for k, v in study.items() if v not in (None, [], "")}


def main():
    in_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_IN
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUT
    areas = set(AREAS_FILE.read_text().splitlines()) - {""}
    raw_studies = json.loads(in_path.read_text())

    entities = {k: {} for k in ("sites", "mesh_terms", "sponsors", "conditions", "interventions", "areas")}
    stats = {"sites_without_facility": 0, "studies_without_italian_site": 0}
    studies = []
    for raw in raw_studies:
        study = map_study(raw, areas, entities, stats)
        if "sites" not in study:
            stats["studies_without_italian_site"] += 1
            continue
        studies.append(study)

    collection = {
        "studies": studies,
        "sponsors": list(entities["sponsors"].values()),
        "condition_list": list(entities["conditions"].values()),
        "mesh_term_list": list(entities["mesh_terms"].values()),
        "area_list": list(entities["areas"].values()),
        "intervention_list": list(entities["interventions"].values()),
        "site_list": list(entities["sites"].values()),
    }
    # Drop empty optional values inside entities too
    for key, rows in collection.items():
        if key != "studies":
            collection[key] = [{k: v for k, v in r.items() if v not in (None, "")} for r in rows]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(collection, indent=1))

    print(f"Read {len(raw_studies)} studies, wrote {len(studies)} to {out_path}")
    for key in ("sponsors", "condition_list", "mesh_term_list", "area_list", "intervention_list", "site_list"):
        print(f"  {key}: {len(collection[key])}")
    print(f"  Italian sites skipped (no facility name): {stats['sites_without_facility']}")
    print(f"  Studies skipped (no usable Italian site): {stats['studies_without_italian_site']}")


if __name__ == "__main__":
    main()