The medical areas are the 18 MeSH categories of first level (excluded "Pathological Conditions, SIgns and Symptoms because is too generic). 

I take only the italian centers with a name, which recive an ID from the script

The ages are modified in years and the absence of a max age means no limit 

After the graph build and test the check node counts phase reported a perfect match for all the filed except for Intervention (less of 100 or near)

Condition and intervention nodes are identified by their lowercase name without punctuation, so spelling variants of the same name merge into one node

## Condition and Intervention nodes are merged by lowercase slug

The mapping step produces 5306 distinct condition strings and 4391 distinct intervention strings. In the graph there are 5178 Condition and 4230 Intervention nodes, because the node URI is built from a lowercase slug of the name: "Breast Cancer" and "breast cancer" become the same node. The trade-off is that real synonyms ("heart attack" vs "myocardial infarction") are still separate nodes. MeSH terms are used for that purpose (see condition_mesh_terms).

## Known limitation: site names are not harmonised

Sites are identified by a slug of facility name and city, so the same hospital registered under different names (e.g. "IRCCS Ospedale San Raffaele" and "Ospedale San Raffaele") becomes two Site nodes. Q2 therefore underestimates the ranking of such hospitals. A possible improvement is a manual mapping table for the top sites.

## Intervention MeSH terms

Interventions are linked to MeSH terms from `interventionBrowseModule.meshes`, which exist for 1544 of the 4035 studies (38%). The other studies only have the raw intervention names. Queries that use intervention terms (such as Q8) therefore cover only those 1544 studies. Some terms are not drugs (for example "Surveys and Questionnaires").