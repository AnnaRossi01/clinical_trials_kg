"""Download recruiting studies with a site in Italy from ClinicalTrials.gov (API v2)."""
import json
import time
from pathlib import Path

import requests

URL = "https://clinicaltrials.gov/api/v2/studies"
PARAMS = {
    "query.locn": "Italy",
    "filter.overallStatus": "RECRUITING",
    "pageSize": 200,
    "countTotal": "true",
}
HEADERS = {"User-Agent": "clinical-trials-kg (learning project)"}
OUT = Path("data/raw/studies.json")


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    studies, token, total = [], None, None
    while True:
        params = dict(PARAMS)
        if token:
            params["pageToken"] = token
        # connect to the server and search using the parameters
        response = requests.get(URL, params=params, headers=HEADERS, timeout=60)
        response.raise_for_status()
        # convert the response in a json file
        data = response.json()
        # count the total 
        total = data.get("totalCount", total)
        studies.extend(data.get("studies", []))
        print(f"{len(studies)} / {total}")
        
        token = data.get("nextPageToken")
        if not token:
            break
        time.sleep(0.5)
    OUT.write_text(json.dumps(studies, indent=2))
    print(f"Saved {len(studies)} studies to {OUT}")


if __name__ == "__main__":
    main()