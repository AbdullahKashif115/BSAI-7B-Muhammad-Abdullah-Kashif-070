from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA

from edalib import loading_table, pca_fit, scale_sensitivity, scree
from vizlib import PALETTE, save_fig

ROOT = Path(__file__).resolve().parent
df = pd.read_csv(ROOT / "clean" / "screening_panel.csv")

five = pd.read_csv(ROOT / "data" / "pca_five.csv")[["bmi", "sbp_mmhg"]]
scores, comps, evr, _, _ = pca_fit(five, True)
sk = PCA().fit(five)
check = pd.DataFrame({
    "edalib_PC1": scores[:, 0],
    "sklearn_PC1": sk.transform(five)[:, 0],
})
check.to_csv(ROOT / "partD_pca_check.csv", index=False)

numeric31 = [
    "age_years", "activity_score", "bmi", "sbp_mmhg", "dbp_mmhg",
    "pulse_bpm", "glucose_mgdl", "glucose_mmol", "hba1c_pct",
    "chol_total_mgdl", "hdl_mgdl", "trig_mgdl", "ldl_calc_mgdl",
    "creatinine_mgdl", "egfr", "hb_gdl", "wbc_k", "platelets_k",
    "alt_u", "ast_u", "tsh_miu", "crp_mgl", "vitd_ngml", "ferritin_ngml",
    "albumin_gdl", "sodium_mmol", "potassium_mmol", "plate_well_noise",
    "machine_drift_units", "assay_counts_raw", "income_household_pkr",
]
X31 = df[numeric31].apply(pd.to_numeric, errors="coerce").fillna(
    df[numeric31].apply(pd.to_numeric, errors="coerce").median())
sensitivity = scale_sensitivity(df[numeric31].apply(pd.to_numeric, errors="coerce").fillna(
    df[numeric31].apply(pd.to_numeric, errors="coerce").median()), numeric31)

core24 = [c for c in numeric31 if c not in {
    "glucose_mmol", "ldl_calc_mgdl", "egfr", "plate_well_noise",
    "machine_drift_units", "assay_counts_raw", "income_household_pkr",
}]
X = df[core24].apply(pd.to_numeric, errors="coerce").fillna(
    df[core24].apply(pd.to_numeric, errors="coerce").median())
scores, comps, evr, _, _ = pca_fit(X, True)

fig, ax = plt.subplots(figsize=(9, 5))
k_elbow, k_target = scree(ax, evr, target=.95)
ax.set_title("PCA scree: elbow and 95% variance choose different k")
ax.text(.99, .01,
        f"Chosen k={k_elbow} (elbow rule); k={k_target} would be required for 95%.",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=8)
save_fig(fig, ROOT / "partD_scree.png", "Source: Abdullah (roll no. 070), 24 core columns.")
plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 6))
ax.scatter(scores[:, 0], scores[:, 1], s=11, alpha=.25, color=PALETTE["series"][0])
ax.axhline(0, color=PALETTE["muted"], lw=.5)
ax.axvline(0, color=PALETTE["muted"], lw=.5)
ax.set(xlabel="PC1", ylabel="PC2", title="PC1-PC2 score plot")
ax.text(.99, .01, "Caption: axes are orthogonal variance directions, not patient clusters.",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=8)
save_fig(fig, ROOT / "partD_scores.png", "Source: Abdullah (roll no. 070), 24 core columns.")
plt.close(fig)

loads = loading_table(comps, core24, k=4)
loads.to_markdown(ROOT / "partD_loadings.md")
names = {
    "PC1": "metabolic balance, HDL opposite",
    "PC2": "blood and nutrient status",
    "PC3": "liver and kidney stress",
    "PC4": "blood pressure and pulse",
}
lines = ["# Task D: PCA loadings", "", "## Abdullah (roll no. 070)", ""]
lines.append(loads.to_markdown())
lines.append("")
lines.append("Five-word component names:")
for pc, name in names.items():
    lines.append(f"- {pc}: {name}")
lines.append("")
lines.append("The 31-column scale-sensitive run is summarized below:")
lines.append(str(sensitivity))
(ROOT / "partD_loadings.md").write_text("\n".join(lines), encoding="utf-8")
print("Wrote PCA outputs.")
