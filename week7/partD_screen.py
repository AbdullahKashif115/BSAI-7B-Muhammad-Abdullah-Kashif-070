"""Build Abdullah's one-screen dashboard (roll no. 070)."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

import dashlib
import geolib
import vizlib

HERE = Path(__file__).resolve().parent
CLEAN = HERE / "clean"
MODES = ["Metro", "BRT", "Bus", "Ferry"]
COLORS = {
    "Metro": vizlib.PALETTE["series"][0],
    "BRT": vizlib.PALETTE["series"][1],
    "Bus": vizlib.PALETTE["series"][2],
    "Ferry": vizlib.PALETTE["series_4th"],
}


def main() -> None:
    vizlib.style_defaults()
    daily = pd.read_csv(CLEAN / "ridership_daily.csv", parse_dates=["date"])
    district = pd.read_csv(CLEAN / "district_transit.csv")
    fare = pd.read_csv(CLEAN / "fare_revenue.csv", parse_dates=["month"])
    feats = geolib.read_geojson(HERE / "data" / "regions.geojson")

    before = daily[daily.date.between("2025-04-01", "2025-06-30")]
    after = daily[daily.date.between("2026-04-01", "2026-06-30")]
    dec = dashlib.rate_decomposition(before, after, "mode",
                                     "trips_on_time", "trips_operated")

    fig = plt.figure(figsize=(15, 9))
    axd = dashlib.dashboard_grid(
        fig,
        [["kpi", "kpi", "reversal", "reversal"],
         ["map", "map", "fare", "fare"]],
        headline="Network punctuality rose 1.73 points while every mode fell",
        standfirst=("2025 Q2 vs 2026 Q2 | punctuality = trips_on_time / "
                    "trips_operated; boardings are not journeys"),
        height_ratios=[0.9, 2.2],
    )

    dashlib.kpi_tile(axd["kpi"], "network on-time", dec["rate_after"],
                     delta=dec["change"], good="up", fmt="{:.2f}%",
                     delta_fmt="{:+.2f} pts",
                     note="2025 Q2 78.87% -> 2026 Q2 80.60%")

    grp = dec["groups"].loc[MODES]
    ax = axd["reversal"]
    ax.axvline(0, color=vizlib.PALETTE["ink_soft"], lw=0.8)
    ax.barh(grp.index[::-1], grp.delta.iloc[::-1],
            color=[COLORS[m] for m in grp.index[::-1]])
    ax.set_xlabel("change in mode punctuality (percentage points)")
    ax.set_title("The headline is mix, not better operations", loc="left",
                 fontsize=11, fontweight="bold")
    ax.grid(axis="x")
    ax.text(0.98, 0.02,
            f"within {dec['within']:+.2f} pts | mix {dec['mix']:+.2f} pts",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=8)

    district["per_1000"] = district.boardings_annual / district.population * 1000
    vals = district.set_index("code").per_1000.to_dict()
    edges = geolib.choropleth(axd["map"], feats, vals, scheme="natural", k=5,
                              legend_title="boardings per 1,000 residents")
    axd["map"].set_title("Where to site the next corridor", loc="left",
                         fontsize=11, fontweight="bold")
    axd["map"].set_axis_off()

    complete = fare[(fare["month"] >= "2025-04-01") &
                    (fare["month"] <= "2026-08-01") &
                    (fare["ticket_type"] != "All tickets")]
    agg = complete.groupby(["month", "mode"]).trips.sum().unstack()
    agg = agg.reindex(columns=MODES)
    for mode in MODES:
        axd["fare"].plot(agg.index, agg[mode] / 1e6, label=mode,
                         color=COLORS[mode], marker="o", ms=2)
    axd["fare"].set_title("Fare box: journeys recovered, not boardings",
                          loc="left", fontsize=11, fontweight="bold")
    axd["fare"].set_ylabel("journeys (millions)")
    axd["fare"].grid(axis="y")
    axd["fare"].legend(frameon=False, ncol=4, fontsize=8)

    vizlib.save_fig(
        fig, HERE / "partD_screen.png",
        note=("Abdullah | roll no. 070. Source: cleaned daily, district, fare "
              "and GeoJSON files. Punctuality: 2025 Q2 and 2026 Q2; "
              "fare: complete months 2025-04 to 2026-08; map: "
              "boardings per 1,000 residents; Jenks breaks "
              f"{', '.join(f'{e:.0f}' for e in edges)}."),
    )
    plt.close(fig)


if __name__ == "__main__":
    main()
