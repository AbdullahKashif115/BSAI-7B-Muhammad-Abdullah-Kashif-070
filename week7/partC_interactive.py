"""Interactive linked brush for Abdullah (roll no. 070)."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.widgets import Button
import pandas as pd

import dashlib
import vizlib

HERE = Path(__file__).resolve().parent
routes = pd.read_csv(HERE / "clean" / "routes.csv")
routes = routes[routes["punctuality_pct"].notna()].copy()


def main() -> None:
    vizlib.style_defaults()
    fig, (ax_scatter, ax_bar) = plt.subplots(1, 2, figsize=(11, 5))
    colors = routes["mode"].map({
        "Metro": vizlib.PALETTE["series"][0],
        "BRT": vizlib.PALETTE["series"][1],
        "Bus": vizlib.PALETTE["series"][2],
        "Ferry": vizlib.PALETTE["series_4th"],
    })
    ax_scatter.scatter(routes.crowding_index, routes.punctuality_pct,
                       c=colors, s=35, alpha=0.75, edgecolor="white", linewidth=0.5)
    ax_scatter.set(xlabel="crowding index (passengers / capacity)",
                   ylabel="route punctuality (%)",
                   title="Brush routes by crowding and punctuality")
    ax_scatter.grid(axis="y")

    def repaint(mask):
        ax_bar.clear()
        selected = routes.loc[mask]
        totals = selected.groupby("mode").boardings_annual.sum().reindex(
            ["Metro", "BRT", "Bus", "Ferry"], fill_value=0)
        ax_bar.bar(totals.index, totals.values / 1e6,
                   color=[vizlib.PALETTE["series"][0], vizlib.PALETTE["series"][1],
                          vizlib.PALETTE["series"][2], vizlib.PALETTE["series_4th"]])
        ax_bar.set_ylabel("selected boardings (millions)")
        ax_bar.set_title(f"{int(mask.sum())} routes selected")
        ax_bar.grid(axis="y")
        fig.canvas.draw_idle()

    brush = dashlib.LinkedBrush(ax_scatter, routes, "crowding_index",
                                "punctuality_pct", on_select=repaint)
    repaint(pd.Series(True, index=routes.index))
    fig.suptitle("Route selection: punctuality, crowding and boardings",
                 fontsize=14, fontweight="bold")
    fig.text(0.01, -0.035,
             "Abdullah | roll no. 070. Source: cleaned routes.csv; "
             "33 routes with usable punctuality; 999 operator codes excluded.",
             fontsize=7, color=vizlib.PALETTE["ink_soft"])
    fig.subplots_adjust(bottom=0.18)
    vizlib.save_fig(fig, HERE / "partC_default.png",
                    note="Abdullah | roll no. 070. Default state: all 33 usable routes.")
    reset_ax = fig.add_axes([0.82, 0.01, 0.14, 0.045])
    reset = Button(reset_ax, "Reset selection")
    reset.on_clicked(lambda event: brush.clear())
    plt.show()


if __name__ == "__main__":
    main()
