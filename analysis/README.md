# Where the moratoria are, and how long they last

Three analyses of the records in [`../data`](../data), dated **December 2, 2026**. **The December
refresh was partial:** the last full search of every county was September 20, 2026, and the list of
what was not re-checked is in the [main README](../README.md#what-the-december-refresh-did-not-cover).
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
three whose outcome is unknown. **A permanent ban is not a pause.** Clay County's ordinance was a prohibition from
the start (January 8, 2026), so it has no pause and is left out of the pause lengths and the paused area. Gates County is a pause
until October 21, 2026 and a ban after that. Bans are counted separately. Votes known only from news (Beaufort, Chowan and Avery
counties, for example) are not counted, so the totals are low if those reports are right.

## A. Are counties with moratoria next to each other?

![Counties with a moratorium](figures/a_clustering_maps.png)

A join-count test: how many pairs of neighboring counties both have a moratorium, compared with
9,999 random shuffles of the same number of counties over the map. Neighbors share an edge or a
corner (queen contiguity, 245 pairs, no county without a neighbor).

| Outcome | Counties | Pairs with both | Expected by chance | p |
|---|---:|---:|---:|---:|
| County government adopted one | 27 | 22 | 17.3 | 0.12 |
| Any jurisdiction in the county adopted one | 48 | 71 | 55.8 | 0.006 |

- For **county governments the result is inconclusive**. There are more neighboring pairs than
  chance would give, but a gap that size comes up in about one shuffle in eight.
- For **any jurisdiction in the county** the pattern is clustered. It stays that way (p between 0.003
  and 0.013) with rook neighbors, without the records that need confirmation, with Clay County's ban
  counted, and without the Qualla Boundary. The county result stays between 0.10 and 0.21. Every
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

On November 30, 2026, 61 dated moratoria covered about 12,300 square miles, **25% of the state's
area**. On December 31, 2025 there was one. **Two permanent bans were also in effect** on November 30 (Clay and Gates counties),
over 565 square miles, 1.1% of the state. They are drawn separately and are not in the 61 or the 25%.

- A county's moratorium usually covers only land outside towns, so each county's area is its
  boundary minus every incorporated place in the Census file. Towns and the Qualla Boundary are
  added separately. Land under two moratoria is counted once.
- **Extraterritorial jurisdictions (ETJs) are left out.** The Census has no ETJ boundaries. Land in a
  town's ETJ is counted as county land: paused if the county has a moratorium, not paused if only
  the town does, even where the town's ordinance covers its ETJ. The total can be off in both directions.
- The Town of Whitakers is left out because no adoption date is known. The map published in this
  repository counts 62 moratoria in effect; the difference is Whitakers.

### How long do pauses last?

![Kaplan-Meier](figures/b_kaplan_meier.png)

**There is very little to go on.** Of 67 dated pauses, **three have ended and 64 are censored** (still
running, or lost track of). Nothing can be said about 24 months: the longest pause still running has lasted 9.7 months.

A pause ends in one of three ways, recorded in `end_type`:

- **expired**: the scheduled end passed, and a recorded search found no extension. The end is the scheduled end.
- **terminated**: a council formally repealed or ended it. None found.
- **replaced_by_ban**: a permanent ban took effect.

Adopting permanent rules during a pause does not end it by itself.

| Ended | In effect | Days | Scheduled days | How it ended |
|---|---|---:|---:|---|
| Town of Mayodan | May 11 to July 10, 2026 | 60 | 60 | Expired; no extension found |
| City of Brevard | March 16 to July 2, 2026 | 108 | 108 | Expired; no extension found |
| Gates County | December 17, 2025 to October 21, 2026 | 308 | 365 | Replaced by a permanent ban |

| Survival estimate | Ended | Censored | Share still in effect after 108 days | After 308 days |
|---|---:|---:|---:|---:|
| **All three kinds of end (main result)** | 3 | 64 | 0.96 | 0 |
| Ended by an act or a ban only | 1 | 66 | 1.00 | 0 |

- All three kinds are the main result because every expiration has a recorded search. What was searched is in
  `extension_search`, and when in `extension_searched_on`, in [`../data/research_updates.csv`](../data/research_updates.csv).
- In the second version Mayodan and Brevard are censored on the day they ran out.
- **Both curves fall to zero at 308 days only because Gates County's was the one pause followed that long.** It does
  not mean pauses end at ten months. After 108 days, 38 pauses were still being followed.
- **Four pauses were scheduled to end before December 2.** For two (Dunn, November 22; Vance County, November 13) an
  extension cannot be ruled out: the minutes of Dunn's November 10 hearing and Vance's November 13 meeting are not posted. They are
  censored on those days. News reports Vance's was extended to December 13.
- Mount Airy is censored on November 5, the date news says it was lifted; the minutes of that meeting are not posted.
  The other 61 were still in effect on December 2.
- Mayodan's end date is counted: the ordinance says sixty days from adoption and prints no calendar date. Permanent rules
  passed on June 8. Brevard's end date is printed; permanent rules passed on May 18.
- Gates County's minutes mention its moratorium but do not say in words that it ended.
- **The seven jurisdictions that chose permanent regulation** are recorded as never having paused first, so they
  have no pause to end and are not in this analysis. For Sanford and Macon that rests on news. Their dates are in the [December log](../data/research_log_2026-12.md).
- An extension continues the same pause. Seven pauses have been extended.
- Surry County's pause is counted from July 21, 2026. A 60-day pause began in June, on a day the
  sources do not give, so its time so far is understated.

### Scheduled against actual

![Scheduled against time so far](figures/b_scheduled_vs_realized.png)

Three pauses have ended. Mayodan's and Brevard's ran their full scheduled length, 60 and 108 days (Brevard's was presented as
90 days), and Gates County's ended after 308 of 365. Three cases say nothing about pauses in general. For the rest, the
chart shows time so far against scheduled length. Among the 63 pauses with a stated length, the
median schedule is 12 months. Five are scheduled for 24 months or longer. The longest is Northampton
County's, at 32 months, ending January 4, 2029.
The scheduled length includes extensions and is the length stated in the source.

## C. Exploratory: does a county adopt sooner if its neighbors have?

**Exploratory, and not causal.** 27 county governments adopted a moratorium. That is 27 events in
1,080 county-months (100 counties, December 2025 through November 2026), which is thin for any model.

A discrete-time logit on county-months. A county leaves the data after it adopts, and Clay County leaves at its
ban. Covariates: share of neighboring counties that adopted one
in an earlier month, a straight time trend, and log 2020 population as the one extra. Gates County is the only county whose
pause has ended, on October 21, so this is also the share with one at any time in the previous month. **Standard errors are
clustered by county.**

| | Odds ratio | 95% interval | p |
|---|---:|---|---:|
| Share of neighbors with one, per 20-point rise | 1.61 | 1.07 to 2.41 | 0.02 |
| Month | 1.11 | 0.99 to 1.24 | 0.08 |
| Log population | 1.06 | 0.77 to 1.46 | 0.70 |

A 20-point rise is one neighbor in five. **The wide interval reflects 27 events.** It runs from a 7% increase in the
monthly odds to 2.4 times.
Dropping population, or the records that need confirmation, gives about the same estimate
([`results/c_hazard.csv`](results/c_hazard.csv)). It sits awkwardly beside part A, where the county
test was inconclusive. The two test different things, and neither is strong. The same shared
conditions that make a map look clustered would produce this too. So would the
common rise over 2026 that a straight line does not capture. Records with no adoption date are left out.
