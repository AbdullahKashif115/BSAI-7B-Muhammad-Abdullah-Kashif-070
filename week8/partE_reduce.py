from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from edalib import honest_vs_leaked

ROOT = Path(__file__).resolve().parent
df = pd.read_csv(ROOT / "clean" / "screening_panel.csv")

core24 = [
    "age_years", "activity_score", "bmi", "sbp_mmhg", "dbp_mmhg",
    "pulse_bpm", "glucose_mgdl", "hba1c_pct", "chol_total_mgdl",
    "hdl_mgdl", "trig_mgdl", "creatinine_mgdl", "hb_gdl", "wbc_k",
    "platelets_k", "alt_u", "ast_u", "tsh_miu", "crp_mgl", "vitd_ngml",
    "ferritin_ngml", "albumin_gdl", "sodium_mmol", "potassium_mmol",
]
X = df[core24].apply(pd.to_numeric, errors="coerce").fillna(
    df[core24].apply(pd.to_numeric, errors="coerce").median())
y = df["diagnosis"].astype(int)
cv = StratifiedKFold(5, shuffle=True, random_state=0)

def cv_scores(model, features=X):
    acc = cross_val_score(model, features, y, cv=cv, scoring="accuracy").mean()
    auc = cross_val_score(model, features, y, cv=cv, scoring="roc_auc").mean()
    return float(acc), float(auc)

logit = Pipeline([("scale", StandardScaler()),
                  ("model", LogisticRegression(max_iter=5000))])
full_acc, full_auc = cv_scores(logit)
after_acc, after_auc = cv_scores(logit, pd.concat([X, df[["meds_dispensed"]]], axis=1))
single_acc, single_auc = cv_scores(logit, df[["meds_dispensed"]])

select = Pipeline([("scale", StandardScaler()), ("select", SelectKBest(f_classif, k=10)),
                   ("model", LogisticRegression(max_iter=5000))])
select_acc, select_auc = cv_scores(select)

lda_acc, lda_auc = cv_scores(Pipeline([
    ("scale", StandardScaler()), ("lda", LinearDiscriminantAnalysis())]))

from sklearn.decomposition import PCA
pca_results = {}
for k in [1, 2, 4, 6, 10, 19, 24]:
    model = Pipeline([("scale", StandardScaler()), ("pca", PCA(n_components=k)),
                      ("model", LogisticRegression(max_iter=5000))])
    pca_results[k] = cv_scores(model)

panel31 = [
    "age_years", "activity_score", "bmi", "sbp_mmhg", "dbp_mmhg",
    "pulse_bpm", "glucose_mgdl", "glucose_mmol", "hba1c_pct",
    "chol_total_mgdl", "hdl_mgdl", "trig_mgdl", "ldl_calc_mgdl",
    "creatinine_mgdl", "egfr", "hb_gdl", "wbc_k", "platelets_k",
    "alt_u", "ast_u", "tsh_miu", "crp_mgl", "vitd_ngml", "ferritin_ngml",
    "albumin_gdl", "sodium_mmol", "potassium_mmol", "plate_well_noise",
    "machine_drift_units", "assay_counts_raw", "income_household_pkr",
]
pilot = df[df["cohort"].eq("pilot")].copy()
Xp = pilot[panel31].apply(pd.to_numeric, errors="coerce").fillna(
    pilot[panel31].apply(pd.to_numeric, errors="coerce").median())
yp = pilot["questionnaire_arm"].astype(int)
honest = honest_vs_leaked(Xp, yp, k=10, seeds=range(10), interactions=True)

report = [
    "# Task E: reduce, select and report an honest number",
    "",
    "## Abdullah (roll no. 070)",
    "",
    "## E1: the after column",
    f"`meds_dispensed` alone scored accuracy {single_acc:.4f} and AUC {single_auc:.4f}.",
    f"The 24 core columns scored {full_acc:.4f}/{full_auc:.4f}; adding",
    f"`meds_dispensed` rose to {after_acc:.4f}/{after_auc:.4f}.",
    "This column is recorded after the decision, so it is not a screening",
    "feature. A high AUC is evidence of leakage, not predictive usefulness.",
    "",
    "## E2: selection against extraction",
    f"All 24: {full_acc:.4f}/{full_auc:.4f}; SelectKBest(10):",
    f"{select_acc:.4f}/{select_auc:.4f}; LDA(1): {lda_acc:.4f}/{lda_auc:.4f}.",
    "PCA results: " + ", ".join(f"k={k}: {a:.4f}/{u:.4f}" for k, (a, u) in pca_results.items()),
    "",
    "Recommendation: use SelectKBest or the 24 interpretable columns for",
    "this Ministry task. Extraction (PCA) is preferable when the measured",
    "features are highly redundant, nonlinear, or not actionable individually;",
    "here the clinical structure is nearly linear and the selected real",
    "columns are interpretable.",
    "",
    "## E3: questionnaire-arm leak",
    str(honest),
    "",
    "The 13-point gap came from fitting the 496-column expansion and",
    "SelectKBest on all 200 labelled rows. The selector picked the ten",
    "noise columns that happened to perform best on those same rows, which",
    "guarantees an optimistic score even though the arm was random.",
    "",
    "As n grows, the chance that a noise feature survives into the top ten",
    "falls and the train/test selection gap shrinks. It remains uncomfortable",
    "that leakage is largest in the smallest studies, exactly where estimates",
    "are most likely to be believed.",
    "",
    "To catch this in a colleague's script, look for scaling, feature",
    "expansion or selection before the cross-validation split. Put every",
    "learner step inside an sklearn Pipeline so preprocessing is fitted",
    "inside each training fold.",
    "",
    "## Honest note for Tasks B-D",
    "The descriptive fills, scales and PCA fits in Tasks B-D are valid for",
    "their descriptive purpose, but were fitted on all 9,000 rows. To predict",
    "`diagnosis` tomorrow, imputation, scaling, derived-column exclusion and",
    "PCA/selection would all have to be fitted inside each training fold.",
    "Descriptive statistics and the raw screening audit need not move inside",
    "a model pipeline because they are not used to predict an outcome.",
]
(ROOT / "partE_note.md").write_text("\n".join(report), encoding="utf-8")
print("Wrote Task E report.")
