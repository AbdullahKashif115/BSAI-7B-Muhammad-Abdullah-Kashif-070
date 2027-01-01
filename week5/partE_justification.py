"""Create Abdullah's one-page written justification."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

HERE = Path(__file__).resolve().parent


def main():
    text = """
ABDULLAH — ROLL 070
Week 5: Multivariate and Geospatial Visualization

Channel choices
The bubble chart assigns GDP per capita to x position, healthcare access to y
position, population to area, and region to hue. Position is reserved for the
variables requiring the most precise comparison; area follows population
because area is a lower-precision channel, and hue identifies region rather
than encoding amount. Population sizes use area proportional to the observed
population, with a real-value size legend. Aldonia's $120,219 outlier remains
visible and is labeled; the log x-axis prevents it from flattening the rest.

Parallel coordinates
The parallel coordinates use min-max scaling so all axes have a declared common
0–1 range, and the axis order is the greedy absolute-correlation chain rather
than file order. That reveals the strong healthcare-access/cases-per-100k
relationship as an adjacent X-shaped waist; a pairwise scatter matrix would
require the reader to search every panel and could miss the ordered sequence.
The 60 lines are grey, and the Andara region is brushed in orange.

Spatial decisions
The choropleth normalizes confirmed cases by residents, making cases per
100,000 the legend quantity instead of publishing a population map. Five
natural-break (Jenks) classes are printed in the legend, so the map does not
invent a gradient from noise. An equal-area Lambert cylindrical projection is
used before colouring, because area is the encoding channel and a degree or
Mercator display would distort it. The 24-district join has zero failures.

Counterfactual
A raw-count map would instead point at the largest-population districts:
D17, D13 and D09. It would tell readers that population-rich places were the
highest-risk places, despite their counts being partly exposure and partly
size. It could stigmatize those districts and direct resources toward
population rather than incidence. The reader experiment also shows why:
respondents' choices differ substantially between count and rate views.
No units were suppressed or merged, so no suppression rule applies.
"""
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.text(.07, .95, text, fontsize=10, va="top", ha="left",
             linespacing=1.35)
    fig.savefig(HERE / "partE_justification.pdf", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
