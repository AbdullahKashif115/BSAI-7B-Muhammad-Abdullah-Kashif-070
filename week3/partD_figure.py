from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from vizlib import PALETTE, style_defaults

style_defaults()


def clean(df):
    mapping = {
        "general medicine": "General Medicine", "gen medicine": "General Medicine",
        "cardiology": "Cardiology", "cardio": "Cardiology",
        "day surgery": "Day Surgery", "day-surgery": "Day Surgery",
        "intensive care": "ICU", "icu": "ICU", "i.c.u": "ICU", "i.c.u.": "ICU",
    }
    df["ward_clean"] = (df.ward.str.strip().str.lower()
                         .str.replace(r"\s+", " ", regex=True).map(mapping))
    assert df.ward_clean.notna().all() and df.ward_clean.nunique() == 4

    parsed = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
    for fmt in ["%Y-%m-%d", "%d-%b-%Y", "%d/%m/%Y"]:
        parsed = parsed.fillna(pd.to_datetime(df.admit_date, format=fmt, errors="coerce"))
    df["admit_dt"] = parsed
    assert df.admit_dt.notna().all()

    bmi_bad = df.bmi.eq(999)
    hr_bad = df.heart_rate.gt(250) | df.heart_rate.le(0)
    df.loc[bmi_bad, "bmi"] = np.nan
    df.loc[hr_bad, "heart_rate"] = np.nan
    return df, bmi_bad.sum(), hr_bad.sum()


def build(df):
    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    a, b, c, d = axes.flat

    edges = np.arange(90, 205, 5)
    a.hist(df.systolic, bins=edges, color=PALETTE["series"][0], edgecolor="white")
    a.set(xlabel="Systolic BP (mmHg)", ylabel="Patients / 5 mmHg",
          title="Systolic readings show two pressure groups")
    a.text(.03, .94, f"Bin width = 5 mmHg | n = {len(df):,}",
           transform=a.transAxes, va="top", fontsize=8)

    order = df.groupby("ward_clean").los_days.median().sort_values().index
    sns.boxplot(data=df, x="ward_clean", y="los_days", order=order, ax=b,
                color=PALETTE["series"][0], showfliers=True,
                flierprops={"markersize": 1.2, "alpha": .12})
    b.set_yscale("log")
    b.set(xlabel="Ward", ylabel="Length of stay (days, log scale)",
          title="Median stay differs across wards")
    b.tick_params(axis="x", rotation=15)

    cols = ["age", "systolic", "diastolic", "heart_rate", "spo2", "bmi",
            "chol_mmol_l", "glucose_mmol_l", "los_days"]
    co = df[cols].corr()
    pair = co.loc["age", "chol_mmol_l"]
    sample = df[["age", "chol_mmol_l"]].dropna().sample(2500, random_state=70)
    c.scatter(sample.age, sample.chol_mmol_l, s=8, alpha=.22,
              color=PALETTE["series"][0], rasterized=True)
    c.set(xlabel="Age (years)", ylabel="Total cholesterol (mmol/L)",
          title=f"Age and cholesterol have the strongest non-BP association (r={pair:.2f})")
    c.text(.03, .94, "Random sample = 2,500 / 10,000",
           transform=c.transAxes, va="top", fontsize=8)

    mask = np.triu(np.ones_like(co, dtype=bool), k=1)
    sns.heatmap(co, mask=mask, cmap="RdBu_r", vmin=-1, vmax=1, center=0,
                annot=True, fmt=".2f", annot_kws={"size": 7}, square=True, ax=d,
                cbar_kws={"shrink": .7})
    d.set_title("Signed lower-triangle screening matrix")

    for ax in axes.flat:
        ax.grid(axis="y", alpha=.25)
        for spine in ax.spines.values():
            spine.set_visible(False)
    fig.suptitle("Clinical screening: BP subgroups, skewed stays, and age-related cholesterol",
                 fontsize=14)
    fig.tight_layout(rect=[0, .06, 1, .96])
    return fig


def main():
    raw = pd.read_csv(ROOT / "data/vitals_10k.csv")
    df, bmi_n, hr_n = clean(raw)
    fig = build(df)
    note = (f"Source: Abdullah | synthetic CDB601220 vitals_10k.csv | n={len(df):,}; "
            f"BMI 999 to NA ({bmi_n}); HR <=0 or >250 to NA ({hr_n}); "
            "0 rows dropped; 5-mmHg bins; log LOS; 2,500-point scatter (seed 70); "
            "MAP omitted as derived; risk_score omitted from pooled heatmap.")
    fig.text(.01, .005, note, fontsize=7, color=PALETTE["ink_soft"], wrap=True)
    fig.savefig(ROOT / "partD_figure.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    appendix, ax = plt.subplots(1, 2, figsize=(10, 3))
    ax[0].hist(raw.heart_rate, bins=np.arange(0, 451, 10), color=PALETTE["series"][0])
    ax[1].hist(df.heart_rate.dropna(), bins=np.arange(0, 451, 10), color=PALETTE["series"][1])
    ax[0].set_title("Unfiltered: includes monitor faults")
    ax[1].set_title("Filtered: HR 1–250 bpm only")
    for a in ax:
        a.set(xlabel="Heart rate (bpm)", ylabel="Records")
        for spine in a.spines.values(): spine.set_visible(False)
    appendix.tight_layout()
    appendix.savefig(ROOT / "figures/D_heart_rate_unfiltered_appendix.png",
                     dpi=300, bbox_inches="tight")
    plt.close(appendix)
    print("Saved partD_figure.png")


if __name__ == "__main__":
    main()
