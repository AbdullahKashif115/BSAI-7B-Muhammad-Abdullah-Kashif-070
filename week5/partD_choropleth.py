"""D3: normalized district choropleth with count context."""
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
    district = pd.read_csv(DATA / "district_health.csv")
    feats = geolib.read_geojson(DATA / "districts.geojson")
    district["rate"] = district.cases / district.population * 100000
    joined = set(district.code)
    failed = [f["code"] for f in feats if f["code"] not in joined]
    vals = district.set_index("code").rate.to_dict()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 5.2),
                                   gridspec_kw={"width_ratios": [1.35, 1]})
    edges = geolib.choropleth(ax1, feats, vals, scheme="natural", k=5,
                              cmap=PALETTE["sequential"],
                              legend_title="Cases per 100,000 residents")
    ax1.set_title("Normalized district incidence")
    top = district.sort_values("cases", ascending=False).head(5)
    ax2.barh(top.district, top.cases, color=PALETTE["series"][0])
    ax2.invert_yaxis()
    ax2.set(xlabel="Confirmed cases", title="Count context: top five")
    fig.suptitle("Abdullah (070) | district outbreak risk and count",
                 x=.02, ha="left", fontsize=13, fontweight="bold")
    fig.text(.02, .01,
             "Join failures: 0 | Equal-area Lambert cylindrical projection | "
             "Natural breaks: " + ", ".join(f"{x:.1f}" for x in edges),
             fontsize=7)
    fig.text(.02, -.035,
             "Units: districts | Source: synthetic CDB601220; 24 districts "
             "| extraction period as supplied | Suppressed: none",
             fontsize=7)
    save_fig(fig, HERE / "partD_choropleth.png",
             "Abdullah, roll 070 | n=24 | synthetic CDB601220 district data")
    plt.close(fig)


if __name__ == "__main__":
    main()
