"""Build the nine published charts and their honest redesigns (Abdullah, 070)."""
from __future__ import annotations

from pathlib import Path
import sys

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Polygon
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
sys.path.insert(0, str(HERE))

import geolib
from vizlib import PALETTE, MARKERS, save_fig, style_defaults

style_defaults()


def load():
    health = pd.read_csv(DATA / "health_indicators.csv")
    district = pd.read_csv(DATA / "district_health.csv")
    flat = pd.read_csv(DATA / "case05_flat_rates.csv")
    small = pd.read_csv(DATA / "smallarea_cases.csv")
    profiles = pd.read_csv(DATA / "region_profiles.csv")
    feats = geolib.read_geojson(DATA / "districts.geojson")
    return health, district, flat, small, profiles, feats


def save(name, fig):
    save_fig(fig, HERE / name,
             "Abdullah, roll 070 | synthetic CDB601220 data")


def case1(health):
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    ax.scatter(health.gdp_pc, health.healthcare_access,
               s=health.pop_m ** 2, color=PALETTE["series"][0], alpha=.55,
               edgecolor="white")
    ax.set_xscale("log")
    ax.set(xlim=(200, 150000), xlabel="GDP per capita (USD/person/year)",
           ylabel="Healthcare access", title="Published: large countries look dominant")
    save("partA_case1_published.png", fig)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    sizes = np.sqrt(health.pop_m / health.pop_m.max()) * 420
    ax.scatter(health.gdp_pc, health.healthcare_access, s=sizes,
               color=PALETTE["series"][0], alpha=.65, edgecolor="white")
    ax.set_xscale("log")
    ax.set(xlim=(200, 150000), xlabel="GDP per capita (USD/person/year)",
           ylabel="Healthcare access", title="Redesign: population encoded by area")
    geolib.size_legend(ax, health.pop_m, max_pt=420, title="Population (million)",
                       loc="upper left", bbox_to_anchor=(1.01, 1))
    save("partA_case1_redesign.png", fig)
    plt.close(fig)


def case2(district, feats):
    vals = district.set_index("code").cases.to_dict()
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    geolib.choropleth(ax, feats, vals, scheme="natural", k=5,
                      cmap=PALETTE["sequential"],
                      legend_title="Confirmed cases")
    ax.set_title("Published: raw counts concentrate where people live")
    save("partA_case2_published.png", fig)
    plt.close(fig)

    district["rate"] = district.cases / district.population * 100000
    vals = district.set_index("code").rate.to_dict()
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    edges = geolib.choropleth(ax, feats, vals, scheme="natural", k=5,
                              cmap=PALETTE["sequential"],
                              legend_title="Cases per 100,000 residents")
    ax.set_title("Redesign: incidence normalized by population")
    ax.text(.01, -.04, "Natural breaks: " + ", ".join(f"{x:.1f}" for x in edges),
            transform=ax.transAxes, fontsize=7)
    save("partA_case2_redesign.png", fig)
    plt.close(fig)


def case3(health):
    cols = ["gdp_pc", "healthcare_access", "urban_pct", "median_age",
            "cases_per_100k"]
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    geolib.pcp(ax, health, cols, how="minmax")
    ax.set_title("Published: min-max scaling makes GDP look flat")
    ax.text(.01, -.04, "Axes min-max scaled", transform=ax.transAxes, fontsize=8)
    save("partA_case3_published.png", fig)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    geolib.pcp(ax, health, cols, how="rank")
    ax.set_title("Redesign: percentile rank reveals GDP's ordering")
    ax.text(.01, -.04, "Axes percentile-ranked; outliers retained as ranks",
            transform=ax.transAxes, fontsize=8)
    save("partA_case3_redesign.png", fig)
    plt.close(fig)


def case4(health):
    cols = list(health.columns[2:])
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    geolib.pcp(ax, health, cols, how="minmax")
    ax.set_title("Published: file-order axes hide the crossing")
    ax.text(.01, -.04, "Axes min-max scaled; order: file order",
            transform=ax.transAxes, fontsize=8)
    save("partA_case4_published.png", fig)
    plt.close(fig)

    order = geolib.corr_chain(health, cols)
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    geolib.pcp(ax, health, order, how="minmax")
    ax.set_title("Redesign: greedy absolute-correlation chain")
    ax.text(.01, -.04, "Axes min-max scaled; order: " + " -> ".join(order),
            transform=ax.transAxes, fontsize=7)
    save("partA_case4_redesign.png", fig)
    plt.close(fig)


def case5(flat, feats):
    flat["rate"] = flat.cases / flat.population * 100000
    vals = flat.set_index("code").rate.to_dict()
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    geolib.choropleth(ax, feats, vals, scheme="quantile", k=5,
                      cmap=PALETTE["sequential"],
                      legend_title="Cases per 100,000 residents")
    ax.set_title("Published: quantiles manufacture a five-level gradient")
    save("partA_case5_published.png", fig)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    ax.scatter(range(len(flat)), flat.rate.sort_values(),
               color=PALETTE["series"][0])
    ax.axhline(flat.rate.mean(), color=PALETTE["highlight"], ls="--")
    ax.set(xlabel="District rank", ylabel="Cases per 100,000",
           title="Redesign: dot plot shows the 31.07–33.40 range")
    save("partA_case5_redesign.png", fig)
    plt.close(fig)


def case6(small):
    small["rate"] = small.cases / small.population * 100000
    pooled = small.cases.sum() / small.population.sum() * 100000
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    ax.bar(small.unit, small.rate, color=PALETTE["muted"])
    ax.axhline(pooled, color=PALETTE["highlight"], ls="--")
    ax.tick_params(axis="x", labelrotation=90)
    ax.set(ylabel="Cases per 100,000", title="Published: U32 looks almost five times national")
    save("partA_case6_published.png", fig)
    plt.close(fig)

    lim = geolib.funnel_limits(small.population, pooled)
    vals = small.set_index("population").rate
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    ax.scatter(small.population, small.rate, color=PALETTE["series"][0])
    ax.plot(lim.population, lim.lo, color=PALETTE["muted"], ls="--")
    ax.plot(lim.population, lim.hi, color=PALETTE["muted"], ls="--")
    ax.axhline(pooled, color=PALETTE["highlight"], ls="--")
    ax.set(xscale="log", xlabel="Population", ylabel="Cases per 100,000",
           title="Redesign: 95% Poisson funnel tests small-area stability")
    save("partA_case6_redesign.png", fig)
    plt.close(fig)


def case7(district):
    district["rate"] = district.cases / district.population * 100000
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    ax.scatter(district.income_pc_usd, district.rate,
               color=PALETTE["series"][0])
    ax.set(xlabel="Income per capita (USD)", ylabel="Cases per 100,000",
           title="Published: district correlation r = -0.308")
    save("partA_case7_published.png", fig)
    plt.close(fig)

    zone = district.groupby("zone").agg(cases=("cases", "sum"),
                                        population=("population", "sum"),
                                        income=("income_pc_usd", "mean"))
    zone["rate"] = zone.cases / zone.population * 100000
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    ax.scatter(zone.income, zone.rate, color=PALETTE["highlight"])
    for z, row in zone.iterrows():
        ax.annotate(z, (row.income, row.rate), xytext=(4, 4),
                    textcoords="offset points", fontsize=8)
    ax.set(xlabel="Zone mean income (USD)", ylabel="Cases per 100,000",
           title="Redesign: aggregate districts to six coarse zones")
    save("partA_case7_redesign.png", fig)
    plt.close(fig)


def case8(district, feats):
    district["rate"] = district.cases / district.population * 100000
    vals = district.set_index("code").rate.to_dict()
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    geolib.choropleth(ax, feats, vals, scheme="natural", k=5,
                      cmap=PALETTE["sequential"],
                      legend_title="Cases per 100,000 residents")
    ax.set_title("Published: map darkness invites a rural-outbreak story")
    save("partA_case8_published.png", fig)
    plt.close(fig)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.8),
                                   gridspec_kw={"width_ratios": [1.4, 1]})
    geolib.choropleth(ax1, feats, vals, scheme="natural", k=5,
                      cmap=PALETTE["sequential"],
                      legend_title="Cases per 100,000")
    top = district.sort_values("cases", ascending=False).head(5)
    ax2.barh(top.district, top.cases, color=PALETTE["series"][0])
    ax2.invert_yaxis()
    ax2.set(xlabel="Confirmed cases", title="Five largest count districts")
    fig.suptitle("Redesign: rate map plus population-weighted count context",
                 x=.02, ha="left", fontsize=12, fontweight="bold")
    save("partA_case8_redesign.png", fig)
    plt.close(fig)


def case9(profiles):
    labels = profiles.indicator.tolist()
    a = profiles.region_a.to_numpy()
    b = profiles.region_b.to_numpy()
    theta = np.linspace(0, 2 * np.pi, len(labels), endpoint=False)
    fig = plt.figure(figsize=(7.2, 5.2))
    ax = fig.add_subplot(111, polar=True)
    ax.plot(theta, a, marker="o", label="Region A")
    ax.fill(theta, a, alpha=.25)
    ax.plot(theta, b, marker="s", label="Region B")
    ax.fill(theta, b, alpha=.25)
    ax.set_xticks(theta)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 100)
    ax.set_title("Published: radar chart compares enclosed area")
    ax.legend(loc="upper right", bbox_to_anchor=(1.25, 1.1))
    save("partA_case9_published.png", fig)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    x = np.arange(len(labels))
    ax.bar(x - .18, a, .36, label="Region A", color=PALETTE["series"][0])
    ax.bar(x + .18, b, .36, label="Region B", color=PALETTE["highlight"])
    ax.set_xticks(x, labels)
    ax.set(ylim=(0, 100), ylabel="Score (0–100)",
           title="Redesign: aligned bars avoid radar-angle distortion")
    ax.legend(frameon=False)
    save("partA_case9_redesign.png", fig)
    plt.close(fig)


def diagnosis_pdf():
    health, district, flat, small, profiles, feats = load()
    entries = [
        ("1", "Conclusion: population and access are unrelated.",
         "Decoy: many low-GDP countries are also visible.",
         "Mechanism: s=pop_m**2 uses population twice; 589x area range.",
         "Redesign: area is proportional to population with a real size legend."),
        ("2", "Conclusion: the outbreak is concentrated around the capital.",
         "Decoy: D17, D13, D09 are the largest counts.",
         "Mechanism: raw count mixes incidence with 23x population variation.",
         "Redesign: cases per 100,000 residents."),
        ("3", "Conclusion: GDP barely varies.",
         "Decoy: the 60 points really do sit near the bottom.",
         "Mechanism: one $120,219 outlier flattens 58 of 60 values below 0.10.",
         "Redesign: percentile rank preserves ordering without suppressing the outlier."),
        ("4", "Conclusion: access and incidence are unrelated.",
         "Decoy: axes are adjacent in visual position only.",
         "Mechanism: healthcare_access and cases_per_100k are three axes apart.",
         "Redesign: greedy absolute-correlation chain places related axes together."),
        ("5", "Conclusion: incidence has a clear five-level gradient.",
         "Decoy: five quantile colours make the map look detailed.",
         "Mechanism: rates span only 31.07–33.40, a 7.2% spread around the mean.",
         "Redesign: direct dot plot shows the narrow range."),
        ("6", "Conclusion: U32 is a hotspot at 4.7x national.",
         "Decoy: 9 cases looks dramatic beside 22,000 people.",
         "Mechanism: 9/22,000 is unstable and Poisson noise widens for small populations.",
         "Redesign: funnel plot checks the observed rate against 95% limits."),
        ("7", "Conclusion: district income and incidence are weakly related.",
         "Decoy: r=-0.308 is correctly reported.",
         "Mechanism: arbitrary district boundaries create the ecological/MAUP result.",
         "Redesign: compare six coarse zones and inspect the aggregation sensitivity."),
        ("8", "Conclusion: the outbreak is rural because much of the map is dark.",
         "Decoy: the top two classes cover broad-looking regions.",
         "Mechanism: 59.9% of population occupies 12.6% of land.",
         "Redesign: rate map plus count context; don't equate map area with population."),
        ("9", "Conclusion: Region A encloses more area.",
         "Decoy: the plotted areas are visibly different.",
         "Mechanism: radar area depends on arbitrary axis order and angle; means differ only 0.33.",
         "Redesign: aligned 0–100 bars make each indicator comparable."),
    ]
    with PdfPages(HERE / "partA_diagnosis.pdf") as pdf:
        for (num, c, d, m, r), prefix in zip(entries,
              ["case1", "case2", "case3", "case4", "case5",
               "case6", "case7", "case8", "case9"]):
            fig = plt.figure(figsize=(11.7, 8.3))
            fig.patch.set_facecolor("white")
            fig.text(.04, .95, f"Case {num} — Abdullah (070)",
                     fontsize=16, fontweight="bold", ha="left")
            fig.text(.04, .88, c + "\n" + d + "\n" + m + "\n" + r,
                     fontsize=9, va="top", wrap=True)
            for j, kind in enumerate(("published", "redesign")):
                path = HERE / f"partA_{prefix}_{kind}.png"
                img = plt.imread(path)
                ax = fig.add_axes([.05 + j * .47, .08, .43, .68])
                ax.imshow(img)
                ax.set_axis_off()
                ax.set_title(kind.title(), fontsize=10)
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)


def main():
    health, district, flat, small, profiles, feats = load()
    case1(health)
    case2(district, feats)
    case3(health)
    case4(health)
    case5(flat, feats)
    case6(small)
    case7(district)
    case8(district, feats)
    case9(profiles)
    diagnosis_pdf()
    print("Part A complete: 18 PNGs plus partA_diagnosis.pdf")


if __name__ == "__main__":
    main()
