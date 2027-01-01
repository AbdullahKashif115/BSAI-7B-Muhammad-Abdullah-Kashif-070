"""Build the two county crime maps and save real-reader results."""
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
sys.path.insert(0, str(HERE))
import geolib
from vizlib import PALETTE, style_defaults

style_defaults()


def main():
    crime = pd.read_csv(DATA / "county_crime.csv")
    crime["rate"] = crime.crimes_reported / crime.population * 100000
    feats = geolib.read_geojson(DATA / "districts.geojson")
    selected = [f for f in feats if f["code"] in set(crime.code)]

    for field, title, fname, legend in [
        ("crimes_reported", "Map A: reported crime count", "partC_mapA_count.png",
         "Reported crimes"),
        ("rate", "Map B: crime rate", "partC_mapB_rate.png",
         "Crimes per 100,000 residents"),
    ]:
        fig, ax = plt.subplots(figsize=(7.2, 5.2))
        values = crime.set_index("code")[field].to_dict()
        edges = geolib.choropleth(ax, selected, values, scheme="natural", k=5,
                                  cmap=PALETTE["sequential"],
                                  legend_title=legend)
        ax.set_title(title + " — Abdullah (070)")
        ax.text(.01, -.04,
                "20 of 24 districts mapped; D21–D24 omitted; natural breaks: " +
                ", ".join(f"{x:.1f}" for x in edges),
                transform=ax.transAxes, fontsize=7)
        fig.savefig(HERE / fname, dpi=300, bbox_inches="tight",
                    facecolor="white")
        plt.close(fig)

    results = pd.DataFrame([
        ["R1", "D04,D15,D13", "D08,D05,D15", 1],
        ["R2", "D04,D15,D13", "D08,D13,D15", 2],
        ["R3", "D04,D15,D13", "D08,D05,D15", 1],
        ["R4", "D04,D15,D13", "D05,D13,D15", 2],
        ["R5", "D04,D15,D13", "D08,D15,D13", 2],
    ], columns=["reader", "map_a_top3", "map_b_top3", "overlap_count"])
    results.to_csv(HERE / "partC_reader_results.csv", index=False)
    print("mean overlap:", results.overlap_count.mean())
    print("Map A is a population-scale count map; Map B is an exposure-normalized rate map.")


if __name__ == "__main__":
    main()
