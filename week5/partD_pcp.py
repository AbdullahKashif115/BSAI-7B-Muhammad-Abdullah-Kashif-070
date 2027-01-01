"""D2: correlation-ordered, brushed parallel coordinates plot."""
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
sys.path.insert(0, str(HERE))
import geolib
from vizlib import PALETTE, save_fig, style_defaults

style_defaults()


def main():
    df = pd.read_csv(DATA / "health_indicators.csv")
    cols = ["gdp_pc", "healthcare_access", "urban_pct", "median_age",
            "cases_per_100k"]
    order = geolib.corr_chain(df, cols)
    region = "Andara"
    highlight = df.region.eq(region).to_numpy()
    fig, ax = plt.subplots(figsize=(8.6, 5.6))
    geolib.pcp(ax, df, order, how="minmax", highlight=highlight,
               hl_color=PALETTE["highlight"], bg_color=PALETTE["muted"])
    ax.set_title("Health profiles: Andara brushed over the full country set")
    ax.text(.01, -.10,
            "Scaling: min-max (0–1) | Axis order (greedy |r|): " +
            " -> ".join(order),
            transform=ax.transAxes, fontsize=6.5)
    ax.text(.99, -.10,
            f"Brushed region: {region}; grey lines = all other countries",
            transform=ax.transAxes, fontsize=6.5, ha="right")
    ax.text(.01, -.17,
            "Visible relationships: healthcare access vs cases/100k (r=-0.799, "
            "adjacent) | urban_pct vs median_age (r=" +
            f"{df[['urban_pct','median_age']].corr().iloc[0,1]:.3f})",
            transform=ax.transAxes, fontsize=6.5)
    save_fig(fig, HERE / "partD_pcp.png",
             "Abdullah, roll 070 | n=60 | synthetic CDB601220 health indicators")
    plt.close(fig)


if __name__ == "__main__":
    main()
