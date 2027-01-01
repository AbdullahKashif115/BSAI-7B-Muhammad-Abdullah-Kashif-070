from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from edalib import pooled_vs_within
from geolib import choropleth, read_geojson
from vizlib import PALETTE, cvd_report, save_fig

ROOT = Path(__file__).resolve().parent
df = pd.read_csv(ROOT / "clean" / "screening_panel.csv")
district = pd.read_csv(ROOT / "clean" / "district_health.csv")
district["positive_rate"] = district["diagnosed"] / district["screened"]
features = read_geojson(ROOT / "clean" / "geojson.json")
cvd_report(PALETTE["series"])

# Distribution
fig, ax = plt.subplots(figsize=(8, 5))
ax.hist(df["crp_mgl"].dropna(), bins=35, color=PALETTE["series"][0], edgecolor="white")
ax.axvline(df["crp_mgl"].median(), color=PALETTE["highlight"], lw=2, label="median")
ax.set(title="CRP is right-skewed; the median is the useful centre",
       xlabel="C-reactive protein (mg/L)", ylabel="patients")
ax.legend(frameon=False)
ax.text(.99, .01, "Caption: 35-bin histogram; median/IQR describe the typical patient.",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=8)
save_fig(fig, ROOT / "partC_1.png", "Source: Abdullah (roll no. 070), screening_panel.csv.")
plt.close(fig)

# Reversal
reversal = pooled_vs_within(df, "activity_score", "chol_total_mgdl", "urban_rural")
fig, ax = plt.subplots(figsize=(8, 5))
palette = dict(zip(["Rural", "Peri-urban", "Urban"], PALETTE["series"]))
for group, g in df.dropna(subset=["activity_score", "chol_total_mgdl"]).groupby("urban_rural"):
    ax.scatter(g["activity_score"], g["chol_total_mgdl"], s=12, alpha=.28,
               color=palette[group], label=group)
    z = np.polyfit(g["activity_score"], g["chol_total_mgdl"], 1)
    xs = np.linspace(g["activity_score"].min(), g["activity_score"].max(), 50)
    ax.plot(xs, np.polyval(z, xs), color=palette[group], lw=2)
z = np.polyfit(df.dropna(subset=["activity_score", "chol_total_mgdl"])["activity_score"],
               df.dropna(subset=["activity_score", "chol_total_mgdl"])["chol_total_mgdl"], 1)
xs = np.linspace(df["activity_score"].min(), df["activity_score"].max(), 50)
ax.plot(xs, np.polyval(z, xs), color="black", lw=2.2, ls="--", label="pooled")
ax.set(title="Activity and cholesterol reverse when residence is ignored",
       xlabel="activity score", ylabel="total cholesterol (mg/dL)")
ax.legend(frameon=False, ncol=2)
ax.text(.99, .01, "Caption: 8,570 rows with both values; pooled r=+0.252, within r=-0.740.",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=8)
save_fig(fig, ROOT / "partC_2.png", "Source: Abdullah (roll no. 070), screening_panel.csv.")
plt.close(fig)

# Heatmap: measured-only core, excluding derived twins and after/admin columns.
core = [
    "age_years", "activity_score", "bmi", "sbp_mmhg", "dbp_mmhg",
    "pulse_bpm", "glucose_mgdl", "hba1c_pct", "chol_total_mgdl",
    "hdl_mgdl", "trig_mgdl", "creatinine_mgdl", "hb_gdl", "wbc_k",
    "platelets_k", "alt_u", "ast_u", "tsh_miu", "crp_mgl", "vitd_ngml",
    "ferritin_ngml", "albumin_gdl", "sodium_mmol", "potassium_mmol",
]
corr = df[core].corr()
fig, ax = plt.subplots(figsize=(11, 9))
sns.heatmap(corr, cmap="vlag", center=0, vmin=-1, vmax=1, square=True,
            cbar_kws={"label": "Pearson r"}, ax=ax)
ax.set(title="Correlation structure: 24 measured core columns")
ax.text(.99, -.08, "Caption: derived twins and meds_dispensed are excluded; pairwise-complete r.",
        transform=ax.transAxes, ha="right", va="top", fontsize=8)
save_fig(fig, ROOT / "partC_3.png", "Source: Abdullah (roll no. 070), screening_panel.csv.")
plt.close(fig)

# Normalized map
fig, ax = plt.subplots(figsize=(9, 6))
edges = choropleth(ax, features, district.set_index("code")["positive_rate"].to_dict(),
                   scheme="natural", k=5, cmap=PALETTE["sequential"],
                   legend_title="Positive rate\n(diagnosed / screened)")
ax.set_title("District positive rate is not a population map")
ax.text(.99, .01,
        "Caption: denominator is residents screened in the district; count map would select D17, D09, D24.",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=8)
save_fig(fig, ROOT / "partC_4.png", "Source: Abdullah (roll no. 070), district_health.csv.")
plt.close(fig)
