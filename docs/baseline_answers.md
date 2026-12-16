# Baseline answers

Expected values computed with jq, independently of the knowledge graph (2026-12-16).
Each value must match the result of the corresponding SPARQL query.

| Question | Expected (jq) | SPARQL | Source file |
|----------|---------------|--------|-------------|
| Q1: recruiting studies with at least one site in Italy | 4035 | 4035 | data/raw/studies.json |
| Q3: recruiting studies accepting participants aged 75 or older (missing min/max age = no limit) | 3236 | 3236 | data/processed/studies_mapped.json |
| Q5: studies with PHASE3 in `phases` (includes PHASE2/PHASE3) | 670 | 670 | data/raw/studies.json |
| Q6: recruiting studies that accept children | 886 | 886 | data/raw/studies.json |
| Q2: sites with more studies | Sant'Orsola 147 | Sant'Orsola 147 | data/raw/studies_mapped.json |