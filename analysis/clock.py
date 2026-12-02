"""Part B: how much land is paused each month, and how long pauses last."""
from datetime import date

import geopandas as gpd
import pandas as pd
from lifelines import KaplanMeierFitter

import records

bl = records.bl

EQUAL_AREA = "EPSG:5070"
M2_PER_SQMI = 1609.344 ** 2


def unincorporated(counties, towns):
    """County land outside every incorporated place."""
    return gpd.GeoDataFrame(counties.drop(columns="geometry"),
                            geometry=counties.geometry.difference(towns.union_all()), crs=counties.crs)


def union_area(shapes):
    return float(shapes.union_all().area) if len(shapes) else 0.0


def footprints(df):
    """One shape per moratorium or ban, in an equal-area projection, with no land counted twice."""
    m = df[df["status"].isin(records.MORATORIUM_STATUSES | bl.BANS)].copy()
    towns = records.places().to_crs(EQUAL_AREA)
    m["geometry"] = bl.match_geometry(m).to_crs(EQUAL_AREA)
    g = gpd.GeoDataFrame(m, geometry="geometry", crs=EQUAL_AREA)
    is_county = g["level"] == "county"
    g.loc[is_county, "geometry"] = unincorporated(g[is_county], towns).geometry
    tribe = g.loc[g["level"] == "tribal", "geometry"]
    if len(tribe):
        g.loc[is_county, "geometry"] = g.loc[is_county, "geometry"].difference(tribe.union_all())
    return g


def month_ends(first=date(2025, 12, 31), last=records.CUTOFF):
    ends = [d.date() for d in pd.date_range(first, last, freq="ME")]
    return ends if ends[-1] == last else [*ends, last]


def in_force(s, day):
    """A pause covers its start day up to, but not including, its sourced or last known end."""
    still = s["end"] == records.CUTOFF and not s["observed"] and not s["outcome_unknown"]
    return s["start"] <= day and (still or day < s["end"])


def monthly(df):
    shapes = footprints(df).set_index("jurisdiction")
    s = records.spells(records.moratoria(df)).set_index("jurisdiction")
    banned = records.bans(df).set_index("jurisdiction")["start"]
    state = union_area(records.counties().to_crs(EQUAL_AREA).geometry)
    rows = []
    for day in month_ends():
        on = [j for j, r in s.iterrows() if in_force(r, day)]
        g = shapes.loc[on]
        ban = shapes.loc[[j for j, start in banned.items() if start <= day]]
        rows.append({"date": day, "moratoria": len(on), "county": int((g["level"] == "county").sum()),
                     "municipal": int((g["level"] == "municipal").sum()),
                     "tribal": int((g["level"] == "tribal").sum()),
                     "sq_mi": union_area(g.geometry) / M2_PER_SQMI,
                     "pct_of_state": 100 * union_area(g.geometry) / state,
                     "bans": len(ban), "ban_sq_mi": union_area(ban.geometry) / M2_PER_SQMI,
                     "ban_pct_of_state": 100 * union_area(ban.geometry) / state})
    return pd.DataFrame(rows), shapes, s


def kaplan_meier(s, end_types=records.EVENT_TYPES):
    """Survival of pauses. An end whose type is not in end_types is censored on its date."""
    return KaplanMeierFitter().fit(s["days"] / 30.4375, s["observed"] & s["end_type"].isin(end_types),
                                   label="Share of pauses still in effect")
