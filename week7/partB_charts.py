"""Generate the four static charts for Abdullah (roll no. 070)."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

import geolib
import vizlib

HERE = Path(__file__).resolve().parent
CLEAN = HERE / "clean"
COLORS = {
    "Metro": vizlib.PALETTE["series"][0],
    "BRT": vizlib.PALETTE["series"][1],
    "Bus": vizlib.PALETTE["series"][2],
    "Ferry": vizlib.PALETTE["series_4th"],
}


def note(text: str) -> str:
    return f"Abdullah | roll no. 070. {text}"


def main() -> None:
    vizlib.style_defaults()
    daily = pd.read_csv(CLEAN / "ridership_daily.csv", parse_dates=["date"])
    routes = pd.read_csv(CLEAN / "routes.csv")
    fare = pd.read_csv(CLEAN / "fare_revenue.csv")
    district = pd.read_csv(CLEAN / "district_transit.csv")
    feats = geolib.read_geojson(HERE / "data" / "regions.geojson")

    # 1. Trend: complete 12-month daily boardings, monthly sums.
    monthly = (daily[daily.date.between("2025-09-01", "2026-08-31")]
               .assign(month=lambda x: x.date.dt.to_period("M").dt.to_timestamp())
               .groupby(["month", "mode"], as_index=False).boardings.sum())
    fig, ax = plt.subplots(figsize=(9, 5))
    for mode in ["Metro", "BRT", "Bus", "Ferry"]:
        part = monthly[monthly["mode"] == mode]
        ax.plot(part.month, part.boardings / 1e6, marker="o", ms=2.5,
                label=mode, color=COLORS[mode], lw=1.8)
    ax.set_title("Metro boardings accelerated while Bus fell", loc="left",
                 fontsize=13, fontweight="bold")
    ax.set_ylabel("boardings (millions)")
    ax.legend(ncol=4, frameon=False)
    ax.grid(axis="y")
    ax.set_xlabel("reporting month")
    vizlib.save_fig(fig, HERE / "partB_1.png",
                    note=note("Source: cleaned ridership_daily.csv; monthly sum of boardings; "
                              "2025-09-01 to 2026-08-31; missing filing days excluded, not zero."),
                    )
    plt.close(fig)

    # 2. Distribution: route punctuality, with 999 codes already missing.
    fig, ax = plt.subplots(figsize=(9, 5))
    data = [routes.loc[routes["mode"] == m, "punctuality_pct"].dropna() for m in ["Metro", "BRT", "Bus", "Ferry"]]
    parts = ax.violinplot(data, showmeans=True, showextrema=False)
    for body, mode in zip(parts["bodies"], ["Metro", "BRT", "Bus", "Ferry"]):
        body.set_facecolor(COLORS[mode])
        body.set_edgecolor(COLORS[mode])
        body.set_alpha(0.65)
    ax.set_xticks(range(1, 5), ["Metro", "BRT", "Bus", "Ferry"])
    ax.set_ylim(55, 100)
    ax.set_ylabel("route punctuality (%)")
    ax.set_title("Punctuality varies widely within each mode", loc="left",
                 fontsize=13, fontweight="bold")
    ax.grid(axis="y")
    vizlib.save_fig(fig, HERE / "partB_2.png",
                    note=note("Source: cleaned routes.csv; 33 usable route punctuality values; "
                              "999 operator codes excluded; route is the unit."),
                    )
    plt.close(fig)

    # 3. Hierarchy/composition: 2026-08 fare journeys by mode.
    fare["month"] = pd.to_datetime(fare["month"])
    parts = (fare[(fare["month"] == pd.Timestamp("2026-08-01")) &
                  (fare["ticket_type"] != "All tickets")]
             .groupby("mode", as_index=False).trips.sum()
             .set_index("mode").reindex(["Metro", "BRT", "Bus", "Ferry"]))
    shares = parts.trips / parts.trips.sum() * 100
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(shares.index[::-1], shares.iloc[::-1], color=[COLORS[m] for m in shares.index[::-1]])
    ax.set_xlim(0, 60)
    ax.set_xlabel("share of journeys (%)")
    ax.set_title("Metro supplied nearly half of August journeys", loc="left",
                 fontsize=13, fontweight="bold")
    ax.grid(axis="x")
    for y, value in enumerate(shares.iloc[::-1]):
        ax.text(value + 0.8, y, f"{value:.1f}%", va="center", fontsize=9)
    vizlib.save_fig(fig, HERE / "partB_3.png",
                    note=note("Source: cleaned fare_revenue.csv; journeys, not boardings; "
                              "2026-08; All tickets totals excluded; shares of 216 fare-part rows."),
                    )
    plt.close(fig)

    # 4. Map: normalized boardings per 1,000 residents.
    district["boardings_per_1000"] = district.boardings_annual / district.population * 1000
    values = district.set_index("code").boardings_per_1000.to_dict()
    fig, ax = plt.subplots(figsize=(9, 5))
    edges = geolib.choropleth(ax, feats, values, scheme="natural", k=5,
                              legend_title="boardings per 1,000 residents")
    ax.set_title("Boarding demand is highest in D12, D21 and D09", loc="left",
                 fontsize=13, fontweight="bold")
    ax.set_axis_off()
    vizlib.save_fig(fig, HERE / "partB_4.png",
                    note=note("Source: cleaned district_transit.csv and regions.geojson; "
                              f"2025-09-01 to 2026-08-31; Jenks breaks={', '.join(f'{x:.0f}' for x in edges)}."),
                    )
    plt.close(fig)


if __name__ == "__main__":
    main()
