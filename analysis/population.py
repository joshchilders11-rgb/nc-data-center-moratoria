"""2020 Census county population (PL 94-171, P1_001N). Cached in analysis/data/."""
import os
from pathlib import Path

import pandas as pd
import requests

CACHE = Path(__file__).resolve().parent / "data" / "county_population_2020.csv"
URL = "https://api.census.gov/data/2020/dec/pl"


def county_population():
    if not CACHE.exists():
        key = os.environ.get("CENSUS_API_KEY")
        if not key:
            raise RuntimeError("Set CENSUS_API_KEY (free from census.gov) to download county population")
        try:
            r = requests.get(URL, timeout=60, params={"get": "NAME,P1_001N", "for": "county:*",
                                                      "in": "state:37", "key": key})
            rows = r.json() if r.status_code == 200 else None
        except (requests.RequestException, ValueError) as e:
            kind = type(e).__name__          # the message holds the key, so drop it
            raise RuntimeError(f"Census API unreachable: {kind}") from None
        if rows is None:
            raise RuntimeError(f"Census API answered {r.status_code}")
        d = pd.DataFrame(rows[1:], columns=rows[0])
        d["county"] = d["NAME"].str.replace(" County, North Carolina", "", regex=False)
        d = d.rename(columns={"P1_001N": "population"}).sort_values("county")
        CACHE.parent.mkdir(exist_ok=True)
        d[["county", "population"]].to_csv(CACHE, index=False)
    return pd.read_csv(CACHE).set_index("county")["population"]
