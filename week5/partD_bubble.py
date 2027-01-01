"""D1: four-variable health bubble chart (Abdullah, 070)."""
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
sys.path.insert(0, str(HERE))
import geolib
from vizlib import PALETTE, save_fig, style_defaults

style_defaults()


def main():
    df = pd.read_csv(DATA / "health_indicators.csv")
    fig, ax = plt.subplots(figsize=(8.2, 5.4))
    regions = df.region.unique()
    for i, region in enumerate(regions):
        sub = df[df.region == region]
        s = 420 * sub.pop_m / df.pop_m.max()
        ax.scatter(sub.gdp_pc, sub.healthcare_access, s=s,
                   color=PALETTE["series"][i % len(PALETTE["series"])],
                   label=region, alpha=.72, edgecolor="white", linewidth=.5)
    ax.set_xscale("log")
    ax.set(xlim=(200, 150000), ylim=(0, 100),
           xlabel="GDP per capita (USD/person/year)",
           ylabel="Healthcare access (0–100)",
           title="Health access rises with GDP, but population changes the view")
    ax.legend(title="Region", frameon=False, ncol=2, fontsize=8)
    geolib.size_legend(ax, df.pop_m, max_pt=420, title="Population (million)",
                       loc="upper left", bbox_to_anchor=(1.01, 1),
                       fmt="{:,.1f}")
    labels = set(df.nlargest(3, "pop_m").country) | {"Aldonia"}
    for _, row in df[df.country.isin(labels)].iterrows():
        ax.annotate(row.country, (row.gdp_pc, row.healthcare_access),
                    xytext=(5, 4), textcoords="offset points", fontsize=7)
    ax.text(.01, -.12,
            "Outlier Aldonia ($120,219) is retained and labeled; log x-axis "
            "prevents it from erasing the rest.",
            transform=ax.transAxes, fontsize=7)
    save_fig(fig, HERE / "partD_bubble.png",
             "Abdullah, roll 070 | n=60 | synthetic CDB601220 health indicators")
    plt.close(fig)


if __name__ == "__main__":
    main()
