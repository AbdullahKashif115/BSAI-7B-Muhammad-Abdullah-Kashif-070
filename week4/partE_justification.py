from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from vizlib import PALETTE


BASE = Path(__file__).resolve().parent


def build():
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.text(0.06, 0.965, "Week 4 — written justification", fontsize=17,
             fontweight="bold")
    fig.text(0.06, 0.938, "Abdullah · Roll No. 070",
             fontsize=10, color=PALETTE["muted"])

    sections = [
        ("1. Panel questions and encoding",
         "Panel 1 asks whether daily traffic has a trend after weekly variation "
         "is removed; a line follows sequence and uses position (W2). Panel 2 asks "
         "which day/hour combinations are busiest; a heatmap uses position and "
         "ordered colour (W2). Panel 3 asks where net-revenue mass sits; the "
         "treemap uses area/containment to show parent-child mass. Panel 4 asks "
         "how much sub-categories differ; sorted horizontal bars use position "
         "rather than the treemap's weaker area channel."),
        ("2. Time decisions",
         "The mixed timestamp was parsed by route: ISO rows with YYYY-MM-DD and "
         "slash rows as DD/MM/YYYY, never with pandas' mixed guess. The resolution "
         "is hourly, matching flow collection. Hourly flows are summed to sessions "
         "per day. The 7-day centred mean was fixed before plotting to cancel the "
         "weekly cycle (32.2% of raw variation removed); a 28-day appendix would "
         "not be used to choose the conclusion. A live dashboard must use a "
         "31-day trailing mean, captioned '31-day trailing mean (live)' because "
         "it has no future values; the 31-day centred mean gives a 16-day lag "
         "versus the 15-day half-window."),
        ("3. Rows removed and changes",
         "290 rows with sessions=-1 were removed as collector sentinels. 283 "
         "duplicate-hour rows were removed after sentinel removal, keeping the "
         "first reading. 598 hourly periods were missing before resampling; "
         "reindexing preserves them as gaps rather than filling them. 255 rows "
         "in the partial September 2025 extract were excluded from the complete "
         "monthly comparison. Device labels were harmonised, not removed: 883 "
         "'mobile', 318 'desktop', and 246 'MOBILE ' labels became 1,447 normal "
         "case/whitespace values. The cleaned series has 12,097 hourly rows "
         "before the partial month is omitted."),
        ("4. Hierarchy and negatives",
         "The hierarchy is category -> sub-category. No Other bucket was needed "
         "in the eight-sub-category figure. Eight sub-categories remain; no depth "
         "was cut below sub-category. Seven SKU rows with negative net revenue "
         "were kept out of area and shown separately in the source note. The "
         "duplicate SKU was removed once, keeping the first row. All eight shares "
         "match the supplied reference within 0.3 percentage points."),
        ("5. Window-choice ethics",
         "The 7-day window was fixed before plotting because it cancels weekly "
         "seasonality, not because it strengthened a conclusion. The first "
         "recorded day is the start; no start date was selected after seeing "
         "results. The start/window sensitivity produced 40 rising and 20 falling "
         "combinations, so the choice is disclosed rather than hidden."),
    ]

    y = 0.895
    for heading, body in sections:
        fig.text(0.06, y, heading, fontsize=11, fontweight="bold")
        fig.text(0.06, y - 0.025, body, fontsize=8.6, va="top",
                 linespacing=1.35, wrap=True)
        y -= 0.155

    fig.text(0.06, 0.034,
             "Source: synthetic CDB601220 course data. Abdullah (070). "
             "One-page justification.",
             fontsize=8, color=PALETTE["muted"])
    fig.savefig(BASE / "partE_justification.pdf", dpi=300,
                bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    build()
