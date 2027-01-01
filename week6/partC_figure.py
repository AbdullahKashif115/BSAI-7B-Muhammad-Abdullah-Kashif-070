from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

import geolib
from vizlib import PALETTE, save_fig, style_defaults


HERE = Path(__file__).resolve().parent
CLEAN = HERE / "clean"


def main() -> None:
    style_defaults()
    district = pd.read_csv(CLEAN / "district_grid.csv")
    features = geolib.read_geojson(HERE / "data" / "regions.geojson")
    district["rate_per_1000"] = (
        district["outages"] / district["households"] * 1000
    )
    rate = district.set_index("code")["rate_per_1000"].to_dict()
    top_rate = district.nlargest(3, "rate_per_1000")
    top_count = district.nlargest(3, "outages")

    fig, ax = plt.subplots(figsize=(10.5, 7.2))
    edges = geolib.choropleth(
        ax, features, rate, scheme="natural", k=5,
        cmap=PALETTE["sequential"],
        legend_title="Interruptions per 1,000 households",
        fmt="{:,.1f}", legend_loc="upper left",
    )

    # Direct labels make the three budget priorities unambiguous.
    for code in top_rate["code"]:
        feature = next(f for f in features if f["code"] == code)
        point = geolib.representative_point(feature["ring"])
        lat_ts = geolib._collection_lat_ts(features)
        x, y = geolib.equal_area_xy([point[0]], [point[1]], lat_ts)
        ax.text(
            x[0], y[0], code, ha="center", va="center", fontsize=8,
            fontweight="bold", color="white",
        )

    ax.set_title(
        "D12, D11 and D13 need the reliability budget first",
        loc="left", pad=18,
    )
    ax.text(
        0, 1.015,
        "District outage rate, normalized by billed households",
        transform=ax.transAxes, fontsize=9, color=PALETTE["ink_soft"],
    )
    ax.text(
        0, -0.025,
        "Top rate: " + ", ".join(
            f"{r.code} ({r.rate_per_1000:.1f})"
            for r in top_rate.itertuples()
        ),
        transform=ax.transAxes, fontsize=8,
    )
    ax.text(
        0.99, -0.025,
        "Raw-count leaders: " + ", ".join(top_count["code"]),
        transform=ax.transAxes, fontsize=8, ha="right",
    )
    note = (
        "Source: cleaned district_grid.csv and regions.geojson; 24 districts; "
        "outages per 1,000 billed households. Prepared by Abdullah | Roll no. 070."
    )
    save_fig(fig, HERE / "partC_figure.png", note)
    plt.close(fig)
    print("Jenks edges:", [round(float(v), 2) for v in edges])


if __name__ == "__main__":
    main()
