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
    s = records.spell(row(actual_end="2026-05-01", end_type="terminated"), CUT)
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


def test_every_ended_pause_has_its_type_and_date():
    s = records.spells().set_index("jurisdiction")
    ended = s[s["observed"]]
    assert dict(zip(ended.index, zip(ended["end_type"], ended["end"]))) == {
        "Town of Mayodan": ("expired", date(2026, 7, 10)), "City of Brevard": ("expired", date(2026, 7, 2)),
        "Gates County": ("replaced_by_ban", date(2026, 10, 21))}


def test_adopting_permanent_rules_does_not_end_a_pause():
    s = records.spell(row(actual_end="2026-05-01", end_type="replaced by permanent rule", expiration_date="2027-01-01"), CUT)
    assert not s["observed"] and s["end"] == CUT


EXPIRED = dict(end_type="expired", actual_end="2026-06-01", scheduled_end="2026-06-01", expiration_date="2026-06-01",
               extension_searched_on="2026-12-02", extension_search="minutes of June to August")


def test_an_expired_pause_is_an_event_at_its_scheduled_end():
    s = records.spell(row(**EXPIRED), CUT)
    assert s["observed"] and s["end"] == date(2026, 6, 1) and s["end_type"] == "expired"


@pytest.mark.parametrize("bad", [dict(extension_searched_on=None), dict(extension_search=None),
                                 dict(actual_end="2026-05-30"), dict(extension_searched_on="2026-05-01")])
def test_an_expiration_without_a_recorded_search_after_its_end_is_refused(bad):
    with pytest.raises(ValueError):
        records.spell(row(**{**EXPIRED, **bad}), CUT)


def test_every_pause_scheduled_to_end_before_the_cutoff_has_a_recorded_extension_search():
    df = records.load().set_index("jurisdiction")
    s = records.spells()
    due = s[[d is not None and d < records.CUTOFF for d in s["scheduled_end"]]]["jurisdiction"]
    assert set(due) == {"City of Brevard", "Town of Mayodan", "City of Dunn", "Vance County"}
    assert df.loc[list(due), ["extension_searched_on", "extension_search"]].notna().all().all()


def test_survival_is_run_with_and_without_expirations():
    s = records.spells()
    every, acts = clock.kaplan_meier(s), clock.kaplan_meier(s, records.ENDED_BY_ACT)
    assert int(every.event_table["observed"].sum()) == 3 and int(acts.event_table["observed"].sum()) == 1
    assert every.event_table["removed"].sum() == acts.event_table["removed"].sum() == len(s)
    assert acts.predict(200 / 30.4375) == 1 and every.predict(200 / 30.4375) < 1


def test_unconfirmed_ends_stay_censored():
    s = records.spells().set_index("jurisdiction")
    assert not s.loc[["Vance County", "City of Dunn", "City of Mount Airy"], "observed"].any()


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


def test_bans_are_counted_from_the_day_they_took_effect_and_never_as_pauses():
    df = records.load()
    b = records.bans(df).set_index("jurisdiction")["start"]
    assert b.to_dict() == {"Clay County": date(2026, 1, 8), "Gates County": date(2026, 10, 21)}
    assert "Clay County" not in set(records.spells()["jurisdiction"])


def test_a_ban_with_no_dated_start_is_refused():
    with pytest.raises(ValueError):
        records.bans(pd.DataFrame([row(status="replaced_by_ban", actual_end=None)]))


def test_gates_is_paused_until_its_ban_and_banned_after():
    df = records.load()
    s = records.spells().set_index("jurisdiction").loc["Gates County"]
    start = records.bans(df).set_index("jurisdiction").loc["Gates County", "start"]
    assert (s["start"], s["end"], s["observed"], start) == (date(2025, 12, 17), date(2026, 10, 21), True, date(2026, 10, 21))
    for day in (date(2026, 10, 20), date(2026, 10, 21)):
        assert clock.in_force(s, day) != (start <= day)


def test_monthly_counts_bans_apart_from_pauses():
    m, shapes, s = clock.monthly(records.load())
    m = m.set_index("date")
    assert [m.loc[d, "bans"] for d in (date(2025, 12, 31), date(2026, 1, 31), date(2026, 9, 30), date(2026, 10, 31))] == [0, 1, 1, 2]
    assert m.loc[date(2026, 10, 31), "ban_sq_mi"] > m.loc[date(2026, 9, 30), "ban_sq_mi"] > 0
    assert "Clay County" not in s.index and shapes.loc["Clay County"].geometry.area > 0
    one = clock.union_area(shapes.loc[["Clay County"]].geometry) / clock.M2_PER_SQMI
    assert m.loc[date(2026, 9, 30), "ban_sq_mi"] == pytest.approx(one)


def test_the_map_puts_bans_in_their_own_category():
    bl = records.bl
    assert bl.category("permanent_ban", True) == bl.category("replaced_by_ban", True) == bl.BANNED != bl.IN_EFFECT
    assert bl.category("adopted", True) == bl.IN_EFFECT
    df = records.load()
    df["cat"] = [bl.category(r["status"], bl.in_effect(r, bl.STATUS_AS_OF)) for _, r in df.iterrows()]
    assert set(df.loc[df["cat"] == bl.BANNED, "jurisdiction"]) == {"Clay County", "Gates County"}


def test_odds_ratio_is_reported_per_20_points():
    import run
    df, pop = records.load(), run.county_population()
    t = run.hazard_table(df, True, ("neighbour_share", "t", "log_population")).set_index("term")
    raw = hazard.fit(hazard.panel(df, pop)).params["neighbour_share"]
    assert t.loc["neighbour_share_per_20_points", "odds_ratio"] == pytest.approx(np.exp(raw * 0.2), rel=1e-4)
    assert "neighbour_share" not in t.index
