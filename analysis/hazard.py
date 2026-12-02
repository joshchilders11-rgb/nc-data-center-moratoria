"""Part C (exploratory): monthly chance that a county adopts, given its neighbours."""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from libpysal.weights import Queen

import records


def county_months(neighbours, adopted, left_risk, months):
    """One row per county per month until it adopts (or leaves the risk set)."""
    rows = []
    for c, near in neighbours.items():
        for i, m in enumerate(months):
            if c in adopted and m > adopted[c]:
                break
            if c in left_risk and m >= left_risk[c]:
                break
            had = sum(1 for n in near if n in adopted and adopted[n] < m)
            rows.append({"county": c, "month": m, "t": i, "event": int(adopted.get(c) == m),
                         "neighbour_share": had / len(near) if near else 0.0})
    return pd.DataFrame(rows)


def panel(df, population, include_flagged=True):
    c = records.counties()
    w = Queen.from_dataframe(c, use_index=False)
    names = c["NAME"].tolist()
    neighbours = {names[i]: [names[j] for j in w.neighbors[i]] for i in w.neighbors}
    m = records.moratoria(df)
    m = m[m["level"] == "county"]
    if not include_flagged:
        m = m[~m["flagged"]]
    adopted = {r["county"]: pd.Period(r["adopted_date"], "M") for _, r in m.iterrows() if not pd.isna(r["adopted_date"])}
    ban = df[df["status"] == "permanent_ban"]
    left = {r["county"]: pd.Period(r["adopted_date"], "M") for _, r in ban.iterrows()}
    months = pd.period_range(min(adopted.values()), pd.Period(records.CUTOFF, "M") - 1, freq="M")
    p = county_months(neighbours, adopted, left, months)
    p["log_population"] = np.log(p["county"].map(population))
    return p


def fit(p, columns=("neighbour_share", "t", "log_population")):
    x = sm.add_constant(p[list(columns)])
    return sm.Logit(p["event"], x).fit(disp=0, cov_type="cluster",
                                       cov_kwds={"groups": p["county"].astype("category").cat.codes})
