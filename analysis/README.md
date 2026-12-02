# Where the moratoria are, and how long they last

Three analyses of the records in [`../data`](../data), dated **December 2, 2026**. **The December
refresh was partial:** the last full search of every county was September 20, 2026, and the lists of
what was not searched or re-checked are in the [main README](../README.md#what-the-december-refresh-did-not-cover).
Moratoria adopted or ended since then may be missing from every result below. The code
reads the same tables as the map, so it changes when they do.

```bash
python3.12 -m venv .venv && .venv/bin/pip install -r analysis/requirements.txt
.venv/bin/python analysis/run.py
.venv/bin/python -m pytest analysis/tests
```

2020 county population is already saved in `analysis/data`. To download it again, delete that file
and set `CENSUS_API_KEY`.

**What counts as a moratorium here.** Records adopted by a government, with a source. That includes
four whose outcome is unknown. **A permanent ban is not a pause.** Clay County's ordinance was a prohibition from
the start (January 8, 2026), so it has no pause and is left out of the pause lengths and the paused area. Gates County is a pause
until October 21, 2026 and a ban after that. Bans are counted separately. Votes known only from news (Beaufort, Chowan, Pitt and Avery
counties, for example) are not counted, so the totals are low if those reports are right.

## A. Are counties with moratoria next to each other?

![Counties with a moratorium](figures/a_clustering_maps.png)

A join-count test: how many pairs of neighboring counties both have a moratorium, compared with
9,999 random shuffles of the same number of counties over the map. Neighbors share an edge or a
corner (queen contiguity, 245 pairs, no county without a neighbor).

| Outcome | Counties | Pairs with both | Expected by chance | p |
|---|---:|---:|---:|---:|
| County government adopted one | 26 | 21 | 16.0 | 0.10 |
| Any jurisdiction in the county adopted one | 47 | 67 | 53.4 | 0.01 |

- For **county governments the result is inconclusive**. There are more neighboring pairs than
  chance would give, but a gap that size comes up in about one shuffle in ten.
- For **any jurisdiction in the county** the pattern is clustered. It stays that way (p between 0.008
  and 0.024) with rook neighbors, without the records that need confirmation, with Clay County's ban
  counted, and without the Qualla Boundary. The county result stays between 0.09 and 0.18. Every
  version is in [`results/a_join_counts.csv`](results/a_join_counts.csv).
- The any-jurisdiction result partly reflects **where urban counties with many municipalities sit**. A county with more
  towns has more chances to count as a yes, and such counties tend to be next to each other. The shuffles
  treat every county alike, so they do not allow for that.
- Two outcomes were tested. Nothing is adjusted for that. The second result would still pass a
  halved threshold (0.025), and the first fails either way.

**Clustering does not show that counties influence each other.** Neighboring counties tend to share
utilities, land prices, project proposals, newspapers and lawyers, and any of those would produce
the same map.

## B. How much land is paused, and for how long?

![Area paused by month](figures/b_paused_curve.png)
![Maps by month](figures/b_paused_maps.png)

On November 30, 2026, 59 dated moratoria covered about 11,700 square miles, **24% of the state's
area**. On December 31, 2025 there was one. **Two permanent bans were also in effect** on November 30 (Clay and Gates counties),
over 565 square miles, 1.1% of the state. They are drawn separately and are not in the 59 or the 24%.

- A county's moratorium usually covers only land outside towns, so each county's area is its
  boundary minus every incorporated place in the Census file. Towns and the Qualla Boundary are
  added separately. Land under two moratoria is counted once.
- **Extraterritorial jurisdictions (ETJs) are left out.** The Census has no ETJ boundaries. Land in a
  town's ETJ is counted as county land: paused if the county has a moratorium, not paused if only
  the town does, even where the town's ordinance covers its ETJ. The total can be off in both directions.
- The Town of Whitakers is left out because no adoption date is known. The map published in this
  repository counts 60 moratoria in effect; the difference is Whitakers.

### How long do pauses last?

![Kaplan-Meier](figures/b_kaplan_meier.png)

**There is very little to go on.** Of 65 dated pauses, **two have ended and 63 are censored** (still
running, or lost track of). Nothing can be said about 24 months: the longest pause still running has lasted 9.7 months.

| Ended | In effect | Days | Scheduled days | How it ended |
|---|---|---:|---:|---|
| City of Brevard | March 16 to May 18, 2026 | 63 | 108 | Permanent rule, adopted and effective the same day |
| Gates County | December 17, 2025 to October 21, 2026 | 308 | 365 | Permanent prohibition, adopted and effective the same day |

- A pause replaced by a permanent rule or prohibition counts as ended, on the date its source gives:
  adoption or effective date. `actual_end_basis` in the data says which. For both, they are the same day.
- **The curve falls to zero at 308 days only because Gates County's was the one pause followed that long.** It does
  not mean pauses end at ten months. Before that day the curve is 0.98, after one end among the 57 pauses followed for 63 days.
- 59 were still in effect on December 2. The other four are censored because no minutes say what happened. Dunn, Mayodan
  and Vance County are censored on the day their last known term ended. Mount Airy is censored on
  November 5, the date news says it was lifted; the minutes of that meeting are not posted.
- **Mayodan stays censored.** Its ordinance, as printed unsigned in the May 2026 packet, lasts 60 days unless repealed earlier or extended. It has
  no clause ending it when rules are adopted. Permanent rules passed on June 8, during the pause, but the minutes record no
  repeal and do not say it ended.
- **Brevard and Gates are the weak points of that test.** Brevard's moratorium ordinance says it runs to July 2 "unless earlier
  ended by act of City Council". The May 18 ordinance that replaced it does not mention the moratorium; it says only that its provisions
  control where they conflict with existing ordinances. For Gates, the minutes mention the moratorium but do not say it ended. Both are counted as ended
  because a permanent rule or prohibition replaced them. Without Brevard there would be one event, Gates, and the curve would stay
  at 1.00 until day 308.
- **The seven jurisdictions that chose permanent regulation** are recorded as never having paused first, so they
  have no pause to end and are not in this analysis. For Sanford, Macon and Randolph that rests on news. Their dates are in the [December log](../data/research_log_2026-12.md).
- An extension continues the same pause. Seven pauses have been extended.
- Surry County's pause is counted from July 21, 2026. A 60-day pause began in June, on a day the
  sources do not give, so its time so far is understated.

### Scheduled against actual

![Scheduled against time so far](figures/b_scheduled_vs_realized.png)

Two pauses have a sourced end, and both ended early: Brevard's after 63 of 108 days (its printed dates; it was presented as
90 days) and Gates County's after 308 of 365. Two cases say nothing about pauses in general. For the rest, the
chart shows time so far against scheduled length. Among the 61 pauses with a stated length, the
median schedule is 12 months. Four are scheduled for 24 months or longer. The longest is Northampton
County's, at 32 months, ending January 4, 2029.
The scheduled length includes extensions and is the length stated in the source.

## C. Exploratory: does a county adopt sooner if its neighbors have?

**Exploratory, and not causal.** 26 county governments adopted a moratorium. That is 26 events in
1,080 county-months (100 counties, December 2025 through November 2026), which is thin for any model.

A discrete-time logit on county-months. A county leaves the data after it adopts, and Clay County leaves at its
ban. Covariates: share of neighboring counties that adopted one
in an earlier month, a straight time trend, and log 2020 population as the one extra. Gates County is the only county whose
pause has ended, on October 21, so this is also the share with one at any time in the previous month. **Standard errors are
clustered by county.**

| | Odds ratio | 95% interval | p |
|---|---:|---|---:|
| Share of neighbors with one, per 20-point rise | 1.66 | 1.10 to 2.50 | 0.02 |
| Month | 1.09 | 0.97 to 1.22 | 0.16 |
| Log population | 1.03 | 0.75 to 1.43 | 0.84 |

A 20-point rise is one neighbor in five. The estimate is the same as the one first reported per 100 points (1.66 to the
fifth power is about 12.7); only the unit changed. **The wide interval reflects 26 events.** It runs from a 10% increase in the
monthly odds to two and a half times.
Dropping population, or the records that need confirmation, gives about the same estimate
([`results/c_hazard.csv`](results/c_hazard.csv)). It sits awkwardly beside part A, where the county
test was inconclusive. The two test different things, and neither is strong. The same shared
conditions that make a map look clustered would produce this too. So would the
common rise over 2026 that a straight line does not capture. Records with no adoption date are left out.
