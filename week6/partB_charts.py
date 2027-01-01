from __future__ import annotations

import os
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from vizlib import PALETTE, save_fig, style_defaults


HERE = Path(__file__).resolve().parent
CLEAN = HERE / "clean"


def caption(ax, text: str) -> None:
    ax.text(
        0, -0.22, text, transform=ax.transAxes, fontsize=8,
        color=PALETTE["ink_soft"], va="top", wrap=True,
    )


def main() -> None:
    style_defaults()
    daily = pd.read_csv(CLEAN / "grid_daily.csv", parse_dates=["date"])
    generation = pd.read_csv(CLEAN / "generation_mix.csv", parse_dates=["month"])

    # Chart 1: trend of energy delivered, a daily change in a cumulative meter.
    p1 = daily.loc[daily["zone"].eq("P1")].sort_values("date").copy()
    p1["energy_delivered_mwh"] = p1["cumulative_mwh"].diff()
    june = p1.loc[p1["date"].between("2026-06-01", "2026-06-30")].copy()

    fig, ax = plt.subplots(figsize=(9.2, 4.6))
    ax.plot(
        june["date"], june["energy_delivered_mwh"],
        color=PALETTE["series"][0], marker="o", markersize=2.5,
    )
    ax.set_title(
        "P1 delivered less energy near the end of June 2026",
        loc="left",
    )
    ax.set_xlabel("Reporting date")
    ax.set_ylabel("Energy delivered (MWh/day)")
    ax.axhline(0, color=PALETTE["grid"], linewidth=0.8)
    ax.set_ylim(bottom=0)
    caption(ax, "Decision supported: plan P1 maintenance from the daily delivery trend.")
    note = (
        "Source: cleaned grid_daily.csv. P1, 2026-06-01 to 2026-06-30; "
        "daily energy is the difference between consecutive cumulative meter readings."
    )
    save_fig(fig, HERE / "partB_1.png", note)
    plt.close(fig)

    # Chart 2: comparison of June mean peak demand by zone.
    june_all = daily.loc[daily["date"].between("2026-06-01", "2026-06-30")]
    means = (
        june_all.groupby("zone", observed=True)["peak_load_mw"]
        .mean().sort_values()
    )
    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    bars = ax.bar(means.index, means.values, color=PALETTE["series"][0])
    ax.bar_label(bars, fmt="{:,.0f}", padding=3, fontsize=8)
    ax.set_title("P6 had the highest mean peak load in June 2026", loc="left")
    ax.set_xlabel("Supply zone")
    ax.set_ylabel("Mean peak load (MW)")
    ax.set_ylim(bottom=0)
    caption(ax, "Decision supported: compare zone-scale capacity needs before allocating upgrades.")
    note = (
        "Source: cleaned grid_daily.csv. Mean of daily peak_load_mw for all six "
        "zones, 2026-06-01 to 2026-06-30; -1 readings excluded."
    )
    save_fig(fig, HERE / "partB_2.png", note)
    plt.close(fig)

    # Chart 3: composition of monthly generation by source.
    mix = (
        generation.pivot_table(
            index="month", columns="source", values="mwh", aggfunc="sum"
        )
        .sort_index()
    )
    shares = mix.div(mix.sum(axis=1), axis=0) * 100
    colors = [
        PALETTE["series"][0], PALETTE["series"][1],
        PALETTE["series"][2], PALETTE["muted"],
    ]
    fig, ax = plt.subplots(figsize=(9.2, 5.0))
    ax.stackplot(
        shares.index, *[shares[c] for c in shares.columns],
        labels=shares.columns, colors=colors, alpha=0.95,
    )
    ax.set_title("Renewables grew, but fossil remained the largest share", loc="left")
    ax.set_xlabel("Month")
    ax.set_ylabel("Share of monthly generation (%)")
    ax.set_ylim(0, 100)
    ax.legend(loc="upper left", ncols=2, bbox_to_anchor=(0, 1.01))
    caption(ax, "Decision supported: distinguish a real renewable shift from a change in total output.")
    note = (
        "Source: cleaned generation_mix.csv. Monthly source shares, "
        "2025-04 to 2026-09; eight mutually exclusive parts; no final partial month."
    )
    save_fig(fig, HERE / "partB_3.png", note)
    plt.close(fig)


if __name__ == "__main__":
    main()
