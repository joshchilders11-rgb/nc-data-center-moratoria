from datetime import date

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
from shapely.geometry import box

import clock
import clustering
import hazard
import records

CUT = date(2026, 12, 2)


def row(**k):
    base = dict(jurisdiction="X", level="county", county="X", status="adopted", adopted_date="2026-01-01",
                effective_date=None, expiration_date=None, expiration_is_inferred=None, duration_days=None,
                scheduled_end=None, actual_end=None, end_type=None, extension_count=None)
    return pd.Series({**base, **k})


def test_running_moratorium_is_censored_at_the_cutoff():
    s = records.spell(row(expiration_date="2027-01-01"), CUT)
    assert (s["observed"], s["end"], s["days"]) == (False, CUT, (CUT - date(2026, 1, 1)).days)


def test_sourced_end_is_an_event():
    s = records.spell(row(actual_end="2026-05-01", end_type="repealed"), CUT)
    assert s["observed"] and s["end"] == date(2026, 5, 1) and s["days"] == 120


def test_extension_is_not_an_end():
    s = records.spell(row(end_type="extended", extension_count="1", expiration_date="2027-06-01"), CUT)
    assert not s["observed"] and s["end"] == CUT


def test_a_dated_extension_is_still_not_an_end():
    s = records.spell(row(actual_end="2026-06-01", end_type="extended", expiration_date="2027-06-01"), CUT)
    assert not s["observed"] and s["end"] == CUT


def test_unknown_outcome_is_censored_at_the_scheduled_end_not_the_cutoff():
    s = records.spell(row(expiration_date="2026-06-01"), CUT)
    assert not s["observed"] and s["end"] == date(2026, 6, 1) and s["outcome_unknown"]


def test_stated_term_without_a_printed_end_is_censored_when_the_term_runs_out():
    s = records.spell(row(status="expired_unverified", adopted_date="2026-05-11", duration_days="60"), CUT)
    assert not s["observed"] and s["end"] == date(2026, 7, 10) and s["outcome_unknown"]


def test_effective_date_starts_the_spell_when_known():
    s = records.spell(row(adopted_date="2026-01-01", effective_date="2026-01-11", expiration_date="2027-01-01"), CUT)
    assert s["start"] == date(2026, 1, 11)


def test_undated_record_has_no_spell():
    assert records.spell(row(adopted_date=None), CUT) is None


def test_county_moratorium_excludes_municipal_land():
    county = gpd.GeoDataFrame({"key": ["c"]}, geometry=[box(0, 0, 10, 10)], crs="EPSG:5070")
    towns = gpd.GeoDataFrame({"key": ["t"]}, geometry=[box(0, 0, 2, 2)], crs="EPSG:5070")
    out = clock.unincorporated(county, towns)
    assert out.area.iloc[0] == pytest.approx(96)


def test_overlapping_moratoria_count_land_once():
    shapes = gpd.GeoSeries([box(0, 0, 2, 2), box(1, 0, 3, 2)], crs="EPSG:5070")
    assert clock.union_area(shapes) == pytest.approx(6)


def test_join_count_finds_an_obvious_cluster_and_not_a_checkerboard():
    grid = gpd.GeoDataFrame(geometry=[box(x, y, x + 1, y + 1) for y in range(6) for x in range(6)])
    block = np.array([1 if (i % 6) < 3 else 0 for i in range(36)])
    checker = np.array([(i % 6 + i // 6) % 2 for i in range(36)])
    assert clustering.join_count(grid, block)["p"] < 0.01
    assert clustering.join_count(grid, checker, rook=True)["p"] > 0.9


def test_neighbour_share_uses_the_previous_month_only():
    neighbours = {"a": ["b", "c"], "b": ["a"], "c": ["a"]}
    adopted = {"b": pd.Period("2026-02"), "a": pd.Period("2026-03")}
    p = hazard.county_months(neighbours, adopted, {}, pd.period_range("2026-02", "2026-04", freq="M"))
    a = p[p["county"] == "a"].set_index("month")
    assert a.loc[pd.Period("2026-02"), "neighbour_share"] == 0      # b adopts this month: not counted yet
    assert a.loc[pd.Period("2026-03"), "neighbour_share"] == 0.5
    assert a.loc[pd.Period("2026-03"), "event"] == 1
    assert pd.Period("2026-04") not in a.index                       # out of the risk set after adopting


def test_hazard_risk_set_stops_at_a_ban():
    p = hazard.county_months({"a": []}, {}, {"a": pd.Period("2026-03")}, pd.period_range("2026-02", "2026-04", freq="M"))
    assert list(p["month"]) == [pd.Period("2026-02")] and p["event"].sum() == 0


def test_every_spell_in_the_real_data_is_consistent():
    s = records.spells()
    assert (s["days"] >= 0).all() and (s["end"] <= records.CUTOFF).all()
    assert len(s) == len(records.moratoria(records.load())) - 1     # Whitakers has no adoption date
    assert "Clay County" not in set(s["jurisdiction"])


def test_unincorporated_union_never_exceeds_the_state():
    m, _, _ = clock.monthly(records.load())
    assert m["pct_of_state"].between(0, 100).all() and (m["moratoria"] == m["county"] + m["municipal"] + m["tribal"]).all()


def test_replaced_pauses_are_events_on_the_date_the_permanent_rule_took_effect():
    s = records.spells().set_index("jurisdiction")
    for name, end in {"City of Brevard": date(2026, 5, 18), "Gates County": date(2026, 10, 21)}.items():
        assert s.loc[name, "observed"] and s.loc[name, "end"] == end, name
    assert s["observed"].sum() == 2


def test_unconfirmed_ends_stay_censored():
    s = records.spells().set_index("jurisdiction")
    assert not s.loc[["Vance County", "City of Dunn", "Town of Mayodan", "City of Mount Airy"], "observed"].any()


def test_mount_airy_is_followed_only_to_the_last_day_it_is_known_in_effect():
    s = records.spells().set_index("jurisdiction")
    assert s.loc["City of Mount Airy", "end"] == date(2026, 11, 5)
    assert not clock.in_force(s.loc["City of Mount Airy"], date(2026, 11, 30))


def test_choosing_rules_instead_of_a_pause_is_not_a_spell():
    df = records.load()
    chose = set(df.loc[df["status"] == "regulated_no_moratorium", "jurisdiction"])
    assert len(chose) == 7 and not chose & set(records.spells()["jurisdiction"])


def test_every_sourced_end_says_which_date_it_is():
    df = records.load()
    ended = df[df["actual_end"].notna()]
    assert len(ended) and ended["actual_end_basis"].notna().all()


def test_unconfirmed_outcome_with_no_known_last_day_is_refused():
    with pytest.raises(ValueError):
        records.spell(row(status="expired_unverified", expiration_date="2027-06-01"), CUT)
