# Clinical Trials Knowledge Graph

A knowledge graph of recruiting clinical trials with at least one site in Italy, built from [ClinicalTrials.gov](https://clinicaltrials.gov/) and queried with SPARQL. The next step is a natural-language assistant on top of the graph.

**Status: work in progress.** The graph and the nine SPARQL queries work, and every answer is checked against the data files. The assistant is planned, not built yet (see [Roadmap](#roadmap)).

## Why this project

Clinical trial registries are easy to read one study at a time and hard to query across studies. Questions such as "which hospitals run the most recruiting trials?" or "how many recruiting studies accept people aged 75 or older?" need data about sites, ages, conditions and sponsors to be connected. A graph makes those connections explicit, and SPARQL lets you ask these questions directly.

The goal is a graph that a language model can query reliably, so the questions come first and the data model follows from them.

## Status

| Part | State |
|------|-------|
| Download of recruiting studies with a site in Italy (API v2) | Done |
| Mapping of raw JSON to a LinkML schema | Done |
| RDF graph (Turtle) built with rdflib | Done |
| SPARQL queries for the nine competency questions | Done |
| Tests | Planned |
| Natural-language assistant (question to SPARQL) | Planned |

## Pipeline

```
ClinicalTrials.gov API v2
        |  src/fetch_trials.py
        v
data/raw/studies.json
        |  src/map_studies.py
        v
data/processed/studies_mapped.json   (follows schema/clinical_trials.yaml)
        |  src/build_graph.py
        v
kg/clinical_trials.ttl
        |  src/run_query.py kg/queries/<query>.rq
        v
results
```

The schema is written in [LinkML](https://linkml.io/) (`schema/clinical_trials.yaml`). Main classes: Study, Sponsor, Condition, MeshTerm, MedicalArea, Intervention, Site. A study is linked to its sponsor, conditions, interventions, sites and medical areas, and to the MeSH terms of its conditions and interventions. The graph has 4035 studies and about 191,000 triples.

## Competency questions and validation

The graph is designed around nine questions (see [`docs/competency_questions.md`](docs/competency_questions.md)). For each query I compute the expected answer with `jq` on the data files, independently of the graph, and check that the SPARQL result matches. The full table is in [`docs/baseline_answers.md`](docs/baseline_answers.md).

| Question | Answer (jq and SPARQL match) |
|----------|------------------------------|
| Q1. Recruiting studies with at least one site in Italy | 4035 |
| Q2. Site with the most recruiting studies | Azienda Ospedaliero-Universitaria di Bologna (Sant'Orsola), 147 |
| Q3. Recruiting studies open to participants aged 75 or older | 3236 |
| Q4. Medical area with the most recruiting studies | Neoplasms, 1247 |
| Q5. Studies with a phase 3 arm | 670 |
| Q6. Recruiting studies that include children | 886 |
| Q7. Sponsors with studies in the most medical areas | two hospitals (Gemelli, San Raffaele), 18 of 18 areas each |
| Q8. Most frequent interventions in phase 3 studies for cardiovascular diseases, with subcategories | Dexamethasone, 13 studies |
| Q9. Medical areas of a given site (Sant'Orsola in the test) | Neoplasms, 18 studies |

## How to run

Tested on Linux Mint with Python 3.

```bash
git clone https://github.com/AnnaRossi01/clinical_trials_kg.git
cd clinical_trials_kg
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python src/fetch_trials.py      # downloads data/raw/studies.json
python src/map_studies.py       # writes data/processed/studies_mapped.json
python src/build_graph.py       # writes kg/clinical_trials.ttl
python src/run_query.py kg/queries/q01_recruiting_in_italy.rq
```

The other queries are in `kg/queries/`. Some queries take several seconds. rdflib is slow with text values inside triple patterns, so the queries put them in `FILTER` clauses.

Raw and processed data and the full graph are not committed. A small sample is in `data/sample/` and `kg/sample.ttl`.

## Design decisions

The full list is in [`docs/design_decision.md`](docs/design_decision.md). The main ones:

- **Medical areas** are the 18 top-level MeSH disease categories. A study can belong to more than one area, so counts per area add up to more than the number of studies. 811 studies belong to no area.
- **Ages** are converted to years. A missing maximum age means no upper limit, and a missing minimum age means no lower limit.
- **Sites** without a facility name are kept as "(not specified)" and left out of site rankings.
- **Conditions and interventions** are merged by a lowercase slug of the name, so spelling variants of the same name become one node. Real synonyms are not merged.
- **Intervention MeSH terms** exist for 1544 of the 4035 studies (38%), so queries that use them (Q8) cover only those studies.

Known limitation: the same hospital registered under different names (for example two spellings of San Raffaele) becomes two Site nodes, so site rankings can underestimate it.

## Roadmap

- Add tests for the mapping and the graph.
- Build an assistant that translates a question into SPARQL, runs it on the graph and answers from the result. It will be evaluated on questions with known answers, such as the ones above.
- Harmonise site names for the largest hospitals.

## Related work

Chen et al., "CTKG: a knowledge graph of clinical trials", *Scientific Reports* 12, 2022 ([link](https://www.nature.com/articles/s41598-022-08454-z)), builds a much larger graph from the whole registry. This project is smaller and has a narrower scope (recruiting studies in Italy), and it is built around verified answers to concrete questions and a future question-answering assistant.

## Use of AI tools

I used an AI assistant (Claude) to learn the tools, review my code and debug errors. Every result is checked against the data files. A log of how AI was used is in [`docs/ai_log.md`](docs/ai_log.md).

## Data source

Data come from the public ClinicalTrials.gov API v2. Please check the [terms and conditions](https://clinicaltrials.gov/about-site/terms-conditions) before reusing them.
