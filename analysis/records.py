"""Merged moratorium records (research table plus updates) and their spells."""
import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import build_layer as bl  # noqa: E402

CUTOFF = bl.STATUS_AS_OF
ENDED_BY_ACT = {"terminated", "replaced_by_ban"}
EVENT_TYPES = ENDED_BY_ACT | {"expired"}
MORATORIUM_STATUSES = {"adopted", "adopted_unverified", "expired", "expired_superseded", "expired_unverified",
                       "replaced_by_ban"}

# Records whose outcome is unconfirmed but whose printed end has not passed. Each is followed only to
# the last day a government record shows it in effect. Mount Airy: the agenda of that day's meeting
# lists permanent rules, news says the moratorium was lifted, and the minutes are not posted.
LAST_KNOWN_IN_EFFECT = {"City of Mount Airy": date(2026, 11, 5)}


def load():
    df = bl.load_records()
    df["flagged"] = [bl.confirmation_note(r) is not None for _, r in df.iterrows()]
    return df


def moratoria(df):
    """Records that are, or were, a moratorium. Clay County's permanent ban is not a pause."""
    return df[df["status"].isin(MORATORIUM_STATUSES)].copy()


def bans(df):
    """Permanent bans and the day each took effect. A ban is not a pause and has no spell."""
    b = df[df["status"].isin(bl.BANS)].copy()
    replaced = b["status"] == "replaced_by_ban"
    b["start"] = [bl.parse_date(r["actual_end"]) if rep else bl.parse_date(r["effective_date"]) or bl.parse_date(r["adopted_date"])
                  for rep, (_, r) in zip(replaced, b.iterrows())]
    if b["start"].isna().any():
        raise ValueError("a ban has no dated start")
    return b


def parse_search_date(r):
    """When the search for an extension was made, or None unless what was searched is recorded too."""
    return None if pd.isna(r.get("extension_search")) else bl.parse_date(r.get("extension_searched_on"))


def spell(r, cutoff):
    """One continuous pause. Extensions stay in the same spell.

    A pause ends in one of three ways, recorded in end_type: expired (the scheduled end passed and a
    recorded search found no extension), terminated (ended by a council act) or replaced_by_ban.
    Adopting permanent rules does not end a pause by itself. A pause whose last known end date has
    passed but whose extension cannot be ruled out is censored at that date, because it was in effect
    until then and nothing is known after.
    """
    start = bl.parse_date(r["effective_date"]) or bl.parse_date(r["adopted_date"])
    if start is None or start > cutoff:
        return None
    actual, scheduled = bl.parse_date(r["actual_end"]), bl.parse_date(r["expiration_date"])
    if scheduled is None and not pd.isna(r["duration_days"]):
        # Used here only to know when a stated term ran out; it is never written to the data.
        scheduled = start + timedelta(days=int(float(r["duration_days"])))
    if str(r["end_type"]) == "expired":
        searched = parse_search_date(r)
        if actual is None or actual != scheduled or searched is None or searched <= actual:
            raise ValueError(f"{r['jurisdiction']}: recorded as expired without its scheduled end and a later extension search")
    observed = actual is not None and actual <= cutoff and r["end_type"] in EVENT_TYPES
    last_known = LAST_KNOWN_IN_EFFECT.get(r["jurisdiction"]) or scheduled
    unknown = not observed and last_known is not None and last_known < cutoff
    if r["status"] == "expired_unverified" and not (observed or unknown):
        raise ValueError(f"{r['jurisdiction']}: outcome unconfirmed, but no last known day in effect")
    end = actual if observed else last_known if unknown else cutoff
    return {"jurisdiction": r["jurisdiction"], "level": r["level"], "county": r["county"], "start": start,
            "end": end, "days": (end - start).days, "observed": observed, "outcome_unknown": unknown,
            "end_type": r["end_type"] if observed else None, "scheduled_end": scheduled,
            "scheduled_days": None if pd.isna(r["duration_days"]) else int(float(r["duration_days"])),
            "extension_count": 0 if pd.isna(r["extension_count"]) else int(float(r["extension_count"]))}


def spells(df=None, cutoff=CUTOFF):
    df = moratoria(load()) if df is None else df
    out = pd.DataFrame([s for _, r in df.iterrows() if (s := spell(r, cutoff))])
    return out.sort_values(["start", "jurisdiction"]).reset_index(drop=True)


def counties():
    """NC counties, Census 2021 cartographic boundaries (1:500,000)."""
    bl.CENSUS["county500k"] = "https://www2.census.gov/geo/tiger/GENZ2021/shp/cb_2021_us_county_500k.zip"
    c = bl.boundaries("county500k")
    return c[c["STATEFP"] == bl.NC_FIPS].sort_values("NAME").reset_index(drop=True)


def places():
    """Incorporated places (cities, towns, villages) in NC."""
    p = bl.boundaries("place")
    return p[p["LSAD"].isin(bl.INCORPORATED_LSAD)].reset_index(drop=True)


QUALLA_COUNTIES = {"Cherokee", "Graham", "Haywood", "Jackson", "Swain"}
