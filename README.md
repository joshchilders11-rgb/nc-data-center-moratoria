# North Carolina Data Center Moratoria

A map of where North Carolina's counties, cities, towns and tribal governments have
paused or banned new data centers. Every action links to its source, and the records
that are not yet confirmed are marked that way.

**[Open the interactive map](https://joshchilders11-rgb.github.io/nc-data-center-moratoria/)**
and click any shape for its details.

[![Map of North Carolina data center moratoria by category](data/map.png)](https://joshchilders11-rgb.github.io/nc-data-center-moratoria/)

<!-- stats:start -->
| Partial update 2026-12-02; last full search 2026-09-20 | |
|---|---:|
| **Moratoria in effect** | **62** |
| &nbsp;&nbsp;of which still need confirmation | 1 |
| &nbsp;&nbsp;county / municipal / tribal | 25 / 36 / 1 |
| Counties containing one | 44 of 100 |
| **Permanent bans in effect** (not moratoria, counted separately) | **2** |
| Adopted in August 2026 alone | 17 |
| Adopted after 2026-08-29 | 15 |
| Under consideration | 11 |
| Ended, declined, or replaced | 15 |
| &nbsp;&nbsp;of which chose permanent regulation instead | 7 |
| Checked, no action found | 59 |
| Records needing confirmation | 12 |
| Expiration dates estimated vs. printed in source | 27 vs. 34 |
| Records changed by research after 2026-08-29 | 56 |
<!-- stats:end -->

## Reading the map

| | Category |
|---|---|
| ![](https://img.shields.io/badge/%20-%20-B2182B?style=flat-square) | Moratorium in effect |
| ![](https://img.shields.io/badge/%20-%20-08306B?style=flat-square) | Permanent ban in effect |
| ![](https://img.shields.io/badge/%20-%20-F0B400?style=flat-square) | Under consideration: proposed, scheduled for a vote, or requested by residents |
| ![](https://img.shields.io/badge/%20-%20-3FA399?style=flat-square) | Ended, declined, or replaced by permanent regulation |
| ![](https://img.shields.io/badge/%20-%20-FFFFFF?style=flat-square) | Checked, no action found |

Filled shapes are county actions. Heavy outlines are city, town or tribal actions. A
county with no moratorium can still contain towns that have one: Buncombe County has
none, while Asheville and Woodfin both do.

Black outlines mark records that still need confirmation. Their popups say what is
missing. Records that later research changed carry an "Updated" line in their popup
saying what changed and when.

GitHub's own preview of the GeoJSON file draws every shape in one color and has no
popups. Use the interactive map or the picture above instead.

## Before you quote a number

- **The December refresh is partial.** The last full search, of every county, was on
  **September 20, 2026**, with a second look at uncertain entries on September 24. The
  December 2 pass re-checked the records due to change and looked for new ones, using
  government records. The nine searches first left out were run on December 2, but more than 20 records
  were not re-checked and several votes have no posted minutes; see
  [What the December refresh did not cover](#what-the-december-refresh-did-not-cover).
  Do not describe these numbers as complete through December 2.
- **The table has a date too.** The research table is a snapshot as of August 29, 2026. Each
  later change is recorded with its source in [`data/research_updates.csv`](data/research_updates.csv).
  Moratoria are adopted, extended and allowed to lapse within weeks, so check the source
  before relying on any single record.
- **One of the 62 still needs confirmation.** Whitakers has no known adoption date. Quote 62
  with that qualifier, or leave it out and quote 61. Mount Airy is not counted: news says its
  moratorium was lifted on November 5, and the minutes are not posted.
- **The total may be low.** Votes reported in the news but not found in a government
  record are not counted, such as Beaufort County's. The December log lists them.
- **Some records are known only from news.** Halifax and Forsyth counties still show as pending
  or proposed, although news reports say both were voted down, and Beaufort County shows as
  pending although news reports say it was adopted. All three are outlined in black, and their
  popups say what was reported and when.
- **A permanent ban is not a moratorium.** Two are in effect, in unincorporated Clay and Gates
  counties. They have their own color and are not in the 62. Clay County's was a prohibition from
  the start, on January 8, 2026. Gates County had a moratorium from December 17, 2025, which a ban
  replaced on October 21, 2026.
- **Many expiration dates are estimates.** Where a board said "twelve months", the
  calendar date is arithmetic, and the map labels those dates *(estimated)*. Even a
  printed date can move: some moratoria end as soon as the new rules are finished, and
  boards can vote to extend them.
- **44 counties counts land covered by a moratorium.** The Qualla Boundary spans five counties.
  Counting it as one jurisdiction gives 43.
- **The map shows decisions, not data centers.** A red county has paused new
  ones and a dark blue one has banned them. It says nothing about whether any data center exists or is planned there.

## What's here

| File | |
|---|---|
| [`data/nc_data_center_moratoriums.csv`](data/nc_data_center_moratoriums.csv) | The research table: one row per jurisdiction, with dates, terms, rationale, confidence, and a source for each action, as of August 29, 2026. **The source of truth.** |
| [`data/research_updates.csv`](data/research_updates.csv) | Later research. Each row is a complete record that replaces the table's row for that jurisdiction, or adds one, and says what changed and when. |
| [`data/research_log_2026-12.md`](data/research_log_2026-12.md) | What the December update found, what it could not confirm, and what it did not check. |
| [`data/research_log_2026-09.md`](data/research_log_2026-09.md) | What the September re-check found, record by record, with sources. |
| [`data/nc_datacenter_moratoria.geojson`](data/nc_datacenter_moratoria.geojson) | The map layer, built from the two tables (WGS 84). |
| [`data/summary.json`](data/summary.json) | The counts above, recomputed on every build. |
| [`data/map.png`](data/map.png) | The picture above, redrawn on every build. |
| [`index.html`](index.html) | The interactive map, served by GitHub Pages. |
| [`build/build_layer.py`](build/build_layer.py) | Joins the tables to Census boundaries and writes the layer. |
| [`build/render_map.py`](build/render_map.py) | Draws the picture from the layer. |
| [`analysis/`](analysis/) | Three analyses: clustering, how long pauses last, and an exploratory model of adoption. |

Both CSVs also have `scheduled_end`, `actual_end`, `end_type`, `actual_end_basis`,
`extension_count`, `early_end_provision` (y or n) and `early_end_text`. A blank means the source
is silent. In the updates, `end_type` says how a moratorium ended: `expired` (its scheduled end passed and a search found no
extension), `terminated` (ended by a council act; none so far) or `replaced_by_ban`. Adopting
permanent rules does not end a moratorium by itself. The updates also have `extension_searched_on`
and `extension_search`, which say when an extension was looked for and where. In the base
table, Brevard's `end_type` still reads "replaced by permanent rule", an earlier December entry; the
update overrides it. `actual_end` is filled for Mayodan, Brevard and Gates County.

## Rebuilding

```bash
pip install -r build/requirements.txt
python build/build_layer.py
python build/render_map.py
```

Boundaries download from the U.S. Census Bureau on first run. Pushing a change to
either CSV rebuilds the layer, the summary, the picture and the table at the top of
this README automatically.

Status is judged as of `STATUS_AS_OF` in `build/build_layer.py`, not the day the build
runs, and the build refuses to run if any row in `research_updates.csv` was researched
after that date. When you add newer research, move the date forward in the same change.
The notes under *Before you quote a number* are written by hand and need updating too.

## How the records were built

Records were checked against agenda portals, adopted ordinances and local news,
preferring government records where they could be retrieved. The work corrected the
list it started from, which had attributed actions by identically named counties in
Georgia, Florida, Texas and Arkansas to North Carolina, and had labeled several city
actions as county actions.

Every row carries a `confidence` rating for how well its dates are sourced, and a
`status` for whether the action happened at all. They measure different things: a
well-dated record can still be unconfirmed.

The September 2026 update re-checked every county for news published through
September 24, along with every jurisdiction that had a vote, hearing or expiration
pending. It found eleven more moratoria in effect, five jurisdictions newly weighing
one, and two extensions that kept moratoria from lapsing, including Mount Airy's,
which the arithmetic would otherwise have shown as expired. A second pass went after
government records for every uncertain entry and confirmed most of them. Where the
evidence is still a single newsletter or a passing mention in a news story, the record
says so and is outlined in black.

The December 2026 update was a partial refresh. It required a government record for every new
or changed status. It found twelve more moratoria in effect (four of them, and Lincolnton's,
adopted before September 24 and missed or recorded as deferred) and two extensions, recorded three
moratoria as ended (Brevard's and Mayodan's expired, Gates County's was replaced by a permanent ban), and corrected dates for several more. Votes known only
from news stay pending and outlined in black.

### What the December refresh did not cover

**Last full search:** September 20, 2026.

**Nine searches, run on December 2.** Five regions (Wilkes to Cabarrus towns, Brunswick to Craven, Robeson to Lee, Wilson
to Halifax, Bertie to Beaufort) and Brevard, Camden, Dunn and Wake County. They led to government records for Pitt County and
Randleman (adopted), Elizabeth City and Edenton (votes not posted) and Lee County (a moratorium motion failed). They were web
searches, not a check of every county's records, so this is still not a full search and the partial label stays.

**Meetings whose minutes were not posted on December 2:** Mount Airy (November 5), Elizabeth City and Henderson (November 9),
Dunn and Edenton (November 10), Vance County (November 13), Pasquotank County (November 16), Chowan County (November 23)
and Avery County (November 2). No government record that opened shows the votes reported in the news for Beaufort, Davidson, Forsyth and
Halifax counties, Garner or Hot Springs.

**Records not re-checked:** Alamance County, Apex, Asheville, Bailey, Boiling Spring Lakes, Clyde, the Eastern Band of Cherokee Indians, Edgecombe County, Farmville, Franklin, Harnett
County, Macon County, Nashville, Newport, Sanford, Spring Hope, Surry County, Swain County,
Waxhaw, Wilson and Woodfin. Cary was tried, but its ordinance would not open. Black
Mountain, Randolph County, Salisbury and Weaverville were checked only for the date of their permanent rule.
Canton, McDowell County, Statesville, Watauga County, Wendell and Whiteville were checked only in part.
Jurisdictions listed as "no action found" were not searched one by one.

## Sources

- Jurisdiction records: the `source_url` column of each CSV row.
- Boundaries: U.S. Census Bureau, 2021 cartographic boundary files (counties, places
  and American Indian areas).

## License

Data in [`data/`](data/) is licensed under [CC BY 4.0](data/LICENSE.md): reuse it
freely, with credit. Code in [`build/`](build/) and [`index.html`](index.html) is
licensed under [MIT](LICENSE). Census boundary files are U.S. government works in the
public domain.

**Suggested citation:** Childers, J. (2026). *North Carolina Data Center Moratoria*
[Data set]. https://github.com/joshchilders11-rgb/nc-data-center-moratoria

## Author

Josh Childers
