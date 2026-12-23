# Baseline answers

Expected values computed with jq, independently of the knowledge graph (2026-12-23).
Each value must match the result of the corresponding SPARQL query.

| Question | Expected (jq) | SPARQL | Source file |
|----------|---------------|--------|-------------|
| Q1: recruiting studies with at least one site in Italy | 4035 | 4035 | data/raw/studies.json |
| Q2: site hosting the most recruiting studies | Azienda Ospedaliero-Universitaria di Bologna (Sant'Orsola), 147 | same | data/processed/studies_mapped.json |
| Q3: recruiting studies accepting participants aged 75 or older (missing min/max age = no limit) | 3236 | 3236 | data/processed/studies_mapped.json |
| Q4: medical area with the most recruiting studies | Neoplasms, 1247 (18 areas in total) | same | data/processed/studies_mapped.json |
| Q5: studies with PHASE3 in `phases` (includes PHASE2/PHASE3) | 670 | 670 | data/raw/studies.json |
| Q6: recruiting studies that accept children | 886 | 886 | data/raw/studies.json |
| Q7: sponsors with recruiting studies in the most medical areas | Fondazione Policlinico Universitario Agostino Gemelli IRCCS and IRCCS San Raffaele, 18 of 18 areas each | same | data/processed/studies_mapped.json |
| Q9: medical areas in whitch a goven site has recruiting studies. Site fixed to Sant'Orsola for test | Neoplasm, 18 | same | data/processed/studies_mapped.json |
| Q8: most frequent interventions in phase 3 studies for Cardiovascular Diseases (D002318, with subcategories) | top: Dexamethasone, 13 studi | same | data/processed/studies_mapped.json |


## Notes

- **Q2:** sites without a facility name are excluded from the ranking.
- **Q4:** a study can belong to several areas, so the counts add up to more than 4035. 811 studies belong to no area, either because they have no MeSH condition terms or because none of their terms falls in the 18 areas.
- **Q7:** many sponsors have the same number of areas, so ties are listed in alphabetical order.
