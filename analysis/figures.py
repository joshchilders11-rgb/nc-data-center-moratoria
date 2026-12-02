from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import clock
import records

FIG = Path(__file__).resolve().parent / "figures"
INK, MUTED, GRID = "#1a1a1a", "#5f6368", "#e3e3e0"
BLUE, ORANGE, BAN, LAND = "#0072B2", "#D55E00", "#1a1a1a", "#f1f1ee"
plt.rcParams.update({"font.size": 9, "text.color": INK, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "figure.facecolor": "white"})


def _save(fig, name):
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / name, dpi=200, bbox_inches="tight")
    plt.close(fig)


def _clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def clustering_maps(county, any_):
    c = records.counties().to_crs("EPSG:32119")
    fig, axes = plt.subplots(2, 1, figsize=(8, 7.2))
    for ax, chosen, title in ((axes[0], county, "County government adopted a moratorium"),
                              (axes[1], any_, "Any jurisdiction in the county adopted one")):
        yes = c["NAME"].isin(chosen)
        c.plot(ax=ax, color=[BLUE if y else LAND for y in yes], edgecolor="white", lw=0.6)
        c.dissolve().boundary.plot(ax=ax, color=MUTED, lw=0.6)
        ax.set_title(f"{title}: {int(yes.sum())} of 100", loc="left", weight="bold")
        ax.set_axis_off()
    axes[0].legend(handles=[Patch(color=BLUE, label="Yes"), Patch(facecolor=LAND, edgecolor=MUTED, label="No")],
                   loc="lower left", frameon=False)
    fig.text(0.12, 0.06, f"Through {records.CUTOFF}. Includes moratoria that have ended. Clay County's permanent ban "
             "is not counted.\nBoundaries: U.S. Census Bureau 2021 cartographic files. NC State Plane (EPSG:32119).",
             color=MUTED, fontsize=8)
    _save(fig, "a_clustering_maps.png")


def paused_curve(m):
    m = m[m["date"] != records.CUTOFF]                        # whole months only
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(8, 6.4), sharex=True, gridspec_kw={"height_ratios": [1.3, 1]})
    x = pd.to_datetime(m["date"])
    ax.plot(x, m["pct_of_state"], color=BLUE, lw=2, marker="o", ms=4)
    ax.set_ylabel("Share of NC area (%)")
    ax.set_ylim(0, 28)
    ax.plot(x, m["ban_pct_of_state"], color=BAN, lw=2, ls="--", marker="^", ms=4)
    ax.set_title("Area under a moratorium or a permanent ban, month end", loc="left", weight="bold")
    last = m.iloc[-1]
    ax.annotate(f"{last.pct_of_state:.0f}%  ({last.sq_mi:,.0f} sq mi)", (x.iloc[-1], last.pct_of_state),
                textcoords="offset points", xytext=(-4, 8), ha="right", weight="bold")
    ax2.plot(x, m["county"], color=BLUE, lw=2, marker="o", ms=4)
    ax2.plot(x, m["municipal"], color=ORANGE, lw=2, marker="s", ms=4)
    ax2.plot(x, m["bans"], color=BAN, lw=2, ls="--", marker="^", ms=4)
    ax.annotate(f"Bans: {last.ban_pct_of_state:.1f}%  ({last.ban_sq_mi:,.0f} sq mi)", (x.iloc[-1], last.ban_pct_of_state),
                textcoords="offset points", xytext=(-4, 8), ha="right")
    ax2.set_ylim(0)
    ax2.set_ylabel("Number in effect")
    ax2.legend(handles=[Line2D([], [], color=BLUE, marker="o", label="County moratoria"),
                        Line2D([], [], color=ORANGE, marker="s", label="Municipal moratoria"),
                        Line2D([], [], color=BAN, ls="--", marker="^", label="Permanent bans (Clay and Gates counties)")], frameon=False, loc="upper left")
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    for a in (ax, ax2):
        _clean(a)
    fig.text(0.12, 0.0, "Bans are not in the moratorium lines. County land leaves out incorporated places.\n"
             "Overlapping pauses count land once. Extraterritorial jurisdictions are left out. Undated records are left out.", color=MUTED, fontsize=8)
    _save(fig, "b_paused_curve.png")


def paused_maps(m, shapes, s, bans):
    days = [d for d in m["date"] if d != records.CUTOFF]      # whole months only
    cols = 4
    rows = -(-len(days) // cols)
    c = records.counties().to_crs(clock.EQUAL_AREA)
    fig, axes = plt.subplots(rows, cols, figsize=(12, 1.75 * rows + 0.9))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.9, bottom=0.07, wspace=0.02, hspace=0.12)
    for ax in axes.flat:
        ax.set_axis_off()
    for ax, day in zip(axes.flat, days):
        on = [j for j, r in s.iterrows() if clock.in_force(r, day)]
        c.plot(ax=ax, color=LAND, edgecolor="white", lw=0.3)
        if on:
            g = shapes.loc[on]
            g[g["level"] != "municipal"].plot(ax=ax, color=BLUE, lw=0)
            t = g[g["level"] == "municipal"]
            if len(t):
                t.plot(ax=ax, color=ORANGE, lw=0)
        ban = list(bans.loc[bans["start"] <= day, "jurisdiction"])
        if ban:
            shapes.loc[ban].plot(ax=ax, color=BAN, lw=0)
        ax.set_title(f"{day:%b %-d, %Y}  ({len(on)})", fontsize=9)
    fig.legend(handles=[Patch(color=BLUE, label="County or tribal land paused"),
                        Patch(color=ORANGE, label="Municipality paused"),
                        Patch(color=BAN, label="Permanently banned (not counted as paused)"),
                        Patch(facecolor=LAND, edgecolor=MUTED, label="Neither")],
               loc="lower center", ncol=4, frameon=False)
    fig.suptitle("Where new data centers were paused, by month (number of moratoria in effect)", weight="bold", y=0.99)
    _save(fig, "b_paused_maps.png")


def survival(km, acts, s):
    fig, ax = plt.subplots(figsize=(8, 5))
    km.plot_survival_function(ax=ax, color=BLUE, lw=2, ci_alpha=0.15, legend=False)
    acts.plot_survival_function(ax=ax, color=INK, lw=1.5, ls="--", ci_show=False, legend=False)
    how = {"expired": "expired", "replaced_by_ban": "replaced by a ban", "terminated": "terminated"}
    ended = s[s["observed"]].sort_values("days")
    for i, r in enumerate(ended.itertuples(), 1):
        months = r.days / 30.4375
        left = int(km.event_table["at_risk"].loc[:months + 1e-9].iloc[-1])
        y = float(km.predict(months - 0.01))                  # the level the curve steps down from
        ax.plot(months, y, "o", color="white", mec=BLUE, ms=12, zorder=5, clip_on=False)
        ax.text(months, y, str(i), ha="center", va="center", fontsize=8, zorder=6)
        ax.text(10.8, 0.8 - 0.1 * i, f"{i}  {r.jurisdiction}, {r.days} days, {how[r.end_type]}\n    ({left} followed this long)",
                va="center", fontsize=8)
    ax.axvline(24, color=ORANGE, lw=1.5, ls="--")
    ax.text(24.3, 0.02, "24 months", color=INK, va="bottom")
    ax.set_xlim(0, 30)
    ax.set_ylim(0, 1.02)
    ax.set_xlabel("Months since the pause took effect")
    ax.set_ylabel("Share of pauses still in effect")
    ax.set_title(f"How long pauses last: {int(s['observed'].sum())} ended, {int((~s['observed']).sum())} censored",
                 loc="left", weight="bold")
    ax.legend(handles=[Line2D([], [], color=BLUE, lw=2, label=f"All ends ({int(km.event_table['observed'].sum())}), with 95% interval"),
                       Line2D([], [], color=INK, lw=1.5, ls="--",
                              label=f"Ended by act or ban only ({int(acts.event_table['observed'].sum())})")],
              loc="center left", bbox_to_anchor=(0.36, 0.28), facecolor="white", edgecolor="white", framealpha=1)
    _clean(ax)
    longest = s["days"].max() / 30.4375
    fig.text(0.12, 0.005, f"Longest pause followed: {longest:.1f} months, so nothing is known about 24 months. "
             "Both curves drop to 0 only\nbecause one pause, Gates County, was still being followed at that point.", color=MUTED, fontsize=8, va="top")
    _save(fig, "b_kaplan_meier.png")


def durations(t):
    t = t[t["scheduled_days"].notna()].sort_values("start")
    fig, ax = plt.subplots(figsize=(8, 0.2 * len(t) + 1.6))
    for i, r in enumerate(t.itertuples()):
        ax.plot([0, r.scheduled_days / 30.4375], [i, i], color="#c9c9c5", lw=5, solid_capstyle="butt")
        ax.plot([0, r.days / 30.4375], [i, i], color=BLUE if not r.observed else ORANGE, lw=2, solid_capstyle="butt")
    ax.axvline(24, color=INK, lw=1, ls="--")
    ax.set_yticks(range(len(t)), t["jurisdiction"], fontsize=7)
    ax.set_xlabel("Months")
    ax.set_title("Scheduled length (gray) against time in effect so far", loc="left", weight="bold")
    ax.legend(handles=[Line2D([], [], color="#c9c9c5", lw=5, label="Scheduled, including extensions"),
                       Line2D([], [], color=BLUE, lw=2, label="In effect so far (censored)"),
                       Line2D([], [], color=ORANGE, lw=2, label="Ended")], loc="lower right", facecolor="white",
              edgecolor="white", framealpha=1)
    _clean(ax)
    ax.grid(axis="x", color=GRID)
    _save(fig, "b_scheduled_vs_realized.png")
