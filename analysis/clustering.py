"""Part A: are counties with moratoria next to each other more often than chance? (join counts)"""
import warnings

import esda
import numpy as np
import pandas as pd
from libpysal.weights import Queen, Rook

import records

PERMUTATIONS, SEED = 9999, 20261202


def join_count(gdf, y, rook=False):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        w = (Rook if rook else Queen).from_dataframe(gdf, use_index=False)
        w.transform = "b"
        np.random.seed(SEED)
        jc = esda.Join_Counts(np.asarray(y, float), w, permutations=PERMUTATIONS)
    return {"n": len(y), "yes": int(np.sum(y)), "pairs": int(w.s0 / 2), "islands": len(w.islands),
            "yes_yes": float(jc.bb), "expected": float(jc.mean_bb), "p": float(jc.p_sim_bb)}


def outcomes(df, include_flagged=True, include_ban=False, tribal=True):
    m = records.moratoria(df)
    if include_ban:
        m = pd.concat([m, df[df["status"] == "permanent_ban"]])
    if not include_flagged:
        m = m[~m["flagged"]]
    county = set(m.loc[m["level"] == "county", "county"])
    any_ = county | set(m.loc[m["level"] == "municipal", "county"])
    if tribal and (m["level"] == "tribal").any():
        any_ |= records.QUALLA_COUNTIES
    return county, any_


def run(df):
    c = records.counties()
    rows = []
    variants = [("main", {}), ("leave out records needing confirmation", {"include_flagged": False}),
                ("count Clay County's permanent ban", {"include_ban": True}),
                ("leave out the Qualla Boundary", {"tribal": False})]
    for label, kw in variants:
        county, any_ = outcomes(df, **kw)
        for name, chosen in (("county government", county), ("any jurisdiction in the county", any_)):
            if label == "leave out the Qualla Boundary" and name == "county government":
                continue
            y = c["NAME"].isin(chosen).astype(int)
            rows.append({"outcome": name, "variant": label, "weights": "queen", **join_count(c, y)})
            if label == "main":
                rows.append({"outcome": name, "variant": "rook contiguity", "weights": "rook",
                             **join_count(c, y, rook=True)})
    return pd.DataFrame(rows)
