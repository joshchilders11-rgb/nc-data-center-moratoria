"""Run the analysis and write results/ and figures/.  python analysis/run.py"""
import math
from pathlib import Path

import pandas as pd

import clock
import clustering
import figures
import hazard
import records
from population import county_population

RES = Path(__file__).resolve().parent / "results"


def hazard_table(df, include_flagged, columns):
    pop = county_population()
    p = hazard.panel(df, pop, include_flagged)
    # The neighbour share runs 0 to 1. Dividing by 0.2 makes the odds ratio one per 20-point rise.
    p["neighbour_share_per_20_points"] = p["neighbour_share"] / 0.2
    f = hazard.fit(p, ["neighbour_share_per_20_points" if c == "neighbour_share" else c for c in columns])
    out = pd.DataFrame({"term": f.params.index, "odds_ratio": f.params.map(math.exp).values,
                        "ci_low": f.conf_int()[0].map(math.exp).values,
                        "ci_high": f.conf_int()[1].map(math.exp).values, "p": f.pvalues.values})
    out.insert(0, "records", "all" if include_flagged else "leave out records needing confirmation")
    out["events"], out["county_months"], out["counties_at_risk"] = int(p["event"].sum()), len(p), p["county"].nunique()
    return out


def main():
    RES.mkdir(exist_ok=True)
    df = records.load()
    clustering.run(df).to_csv(RES / "a_join_counts.csv", index=False)
    figures.clustering_maps(*clustering.outcomes(df))

    m, shapes, s = clock.monthly(df)
    m.to_csv(RES / "b_paused_territory_by_month.csv", index=False)
    figures.paused_curve(m)
    figures.paused_maps(m, shapes, s, records.bans(df))
    sp = s.reset_index()
    sp.to_csv(RES / "b_spells.csv", index=False)
    km = clock.kaplan_meier(sp)
    acts = clock.kaplan_meier(sp, records.ENDED_BY_ACT)
    for fit, name in ((km, "b_kaplan_meier.csv"), (acts, "b_kaplan_meier_ended_by_act_only.csv")):
        fit.survival_function_.assign(at_risk=fit.event_table["at_risk"], ended=fit.event_table["observed"]).to_csv(RES / name)
    figures.survival(km, acts, sp)
    figures.durations(sp)
    sd = sp[sp["scheduled_days"].notna()]
    pd.DataFrame([{"spells": len(sp), "events": int(sp["observed"].sum()), "censored": int((~sp["observed"]).sum()),
                   "events_ended_by_act_only": int(acts.event_table["observed"].sum()),
                   **{f"ended_{k}": int((sp["end_type"] == k).sum()) for k in sorted(records.EVENT_TYPES)},
                   "censored_unknown_outcome": int(sp["outcome_unknown"].sum()),
                   "longest_days": int(sp["days"].max()), "longest_reaches_24_months": bool(sp["days"].max() > 730),
                   "with_scheduled_days": len(sd), "scheduled_days_median": sd["scheduled_days"].median(),
                   "median_days_so_far": sp["days"].median(),
                   "scheduled_over_24_months": int((sd["scheduled_days"] > 730).sum()),
                   "ended_days": "; ".join(f"{r.jurisdiction} {r.days}" for r in sp[sp.observed].itertuples()),
                   }]).T.to_csv(RES / "b_spell_summary.csv", header=False)

    h = pd.concat([hazard_table(df, True, ("neighbour_share", "t")),
                   hazard_table(df, True, ("neighbour_share", "t", "log_population")),
                   hazard_table(df, False, ("neighbour_share", "t", "log_population"))],
                  keys=["neighbour + time", "with log population", "with log population, no flagged"],
                  names=["model"]).reset_index(level=0)
    h.to_csv(RES / "c_hazard.csv", index=False)
    print("ok")


if __name__ == "__main__":
    main()
