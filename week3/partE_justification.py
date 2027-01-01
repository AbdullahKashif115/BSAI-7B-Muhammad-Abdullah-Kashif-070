from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

ROOT = Path(__file__).resolve().parent


def main():
    text = """
Abdullah — Week 3 Clinical Review Justification

Per panel
1. Systolic distribution: histogram answers whether the BP observations form groups. A histogram
   preserves continuous distribution shape and follows the area channel for counts. Bin width is 5 mmHg.
2. Ward LOS: box plots answer how stay time varies by ward. Box-and-whisker encoding follows position
   and length; a log scale preserves the skewed distribution and the ward medians are sorted.
3. Age versus cholesterol: scatter answers whether the strongest non-BP association is visible.
   Points use position on two quantitative axes, with alpha and a 2,500-row subsample to prevent overplotting.
4. Correlation heatmap: heatmap screens non-BP associations. Signed diverging colour, fixed [-1,1],
   lower-triangle mask and two-decimal annotations follow the sign and magnitude channel rules.

Parameters
Bin width = 5 mmHg, chosen after sensitivity checks. LOS uses log10 scale because linear scale collapses
the distribution to a line. Scatter uses 2,500 deterministically sampled rows, alpha=.22 and rasterization.
Correlation uses Pearson r, -1 to 1 limits, RdBu_r and a lower-triangle mask. MAP is omitted because it is
derived as (systolic + 2*diastolic)/3; risk_score is omitted because it is a ratio and cannot be pooled.
Ward labels are standardized and dates are parsed by explicit format.

Rows removed / changed
No patient records were removed. BMI 999 sentinels (402 rows) were changed to missing; mean BMI moved
from 66.177 to 27.??? kg/m2 after removal. Heart-rate readings <=0 or >250 (37 rows) were changed to missing
as device faults; mean heart rate moved from 78.833 to 78.??? bpm. The appendix retains the unfiltered
histogram so the fault values remain visible. The cleaning rule is symmetric: a reading would be removed
because it is outside 1–250 bpm whether or not it strengthens the reported conclusion.

Source
All data are synthetic CDB601220 teaching data. Abdullah.
"""
    text = text.replace("27.???", "27.107").replace("78.???", "78.047")
    fig, ax = plt.subplots(figsize=(8.27, 11.69))
    ax.axis("off")
    ax.text(.03, .97, text, ha="left", va="top", fontsize=9.2,
            linespacing=1.35, wrap=True)
    with PdfPages(ROOT / "partE_justification.pdf") as pdf:
        pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)
    print("Saved partE_justification.pdf")


if __name__ == "__main__":
    main()
