# Competency questions

Scope: clinical studies that are recruiting and have at least one site in Italy.
Source: ClinicalTrials.gov API v2. Field names are to be verified on real data.

1. How many studies are currently recruiting in Italy?
   Rule: count distinct studies (`identificationModule.nctId`) where `statusModule.overallStatus` is RECRUITING and at least one entry in `contactsLocationsModule.locations[]` has `country` = "Italy".

2. Which sites host the most recruiting studies?
   Rule: count the recruiting studies linked to each site (`locations[].facility`) and rank sites by that count.

3. Which recruiting studies accept participants aged 75 or older?
   Rule: `eligibilityModule.minimumAge` is 75 years or less, and `maximumAge` is missing or 75 years or more. Ages are text (e.g. "18 Years") and must be parsed.

4. Which medical area has the most recruiting studies?
   Rule: for each top-level MeSH disease category (chosen from the data), count distinct studies where `derivedSection.conditionBrowseModule.meshes[].term` or `ancestors[].term` equals the category; rank.

5. How many recruiting studies are in phase 3?
   Rule: count distinct studies where `designModule.phases[]` contains "PHASE3".

6. How many recruiting studies include children?
   Rule: count distinct studies where `eligibilityModule.stdAges[]` contains "CHILD".

7. Which sponsors run studies in the most medical areas?
   Rule: for each lead sponsor (`sponsorCollaboratorsModule.leadSponsor.name`), count distinct medical areas (as in question 4) across its studies; rank.


8. Which interventions appear most often in phase 3 studies for a given condition, including its subcategories?
   Rule: keep studies whose condition is in `conditionBrowseModule.meshes[]` or `ancestors[]`, with phase 3; count `armsInterventionsModule.interventions[].name`.

9. For a given site, in which medical areas does it have recruiting studies?
   Rule: for a site (`locations[].facility`), list the distinct medical areas (as in question 4) of its studies.