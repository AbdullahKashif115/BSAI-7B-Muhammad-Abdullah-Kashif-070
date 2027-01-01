"""Part A: audit the design matrix before fitting."""
from pathlib import Path
import numpy as np
import pandas as pd

import mylib
from reglib import design_matrix, dependent_sets

HERE = Path(__file__).resolve().parent
DATA = HERE/"data"
OUT = HERE

df = pd.read_csv(DATA/"clinic_costs.csv")
measured = ["age_years","bmi","severity_index","chronic_conditions","visits_year",
            "days_inpatient","distance_km","insured","income_household_pkr"]
matrices = {}
for label, drop in [("matrix1", True), ("matrix2", False)]:
    X,names = design_matrix(df, measured, ["region"], True, drop)
    matrices[label] = (X,names)
    audit=mylib.audit_design(X,names)
    print(label, audit)
    print("dependent:", dependent_sets(X,names))

X3,n3=design_matrix(df,["cost_outpatient_pkr","cost_inpatient_pkr","cost_pharmacy_pkr"],
                    [],True,False)
print("matrix3", mylib.audit_design(X3,n3))

X1,n1=matrices["matrix1"]
X2,n2=matrices["matrix2"]
np.linalg.inv(X2.T@X2)
print("inverse of singular normal matrix did not raise")

lines=["Abdullah, roll 070",
       "A1 design-matrix audit",
       f"matrix1 shape/rank {X1.shape}/{np.linalg.matrix_rank(X1)}",
       f"matrix2 shape/rank/rank_deficiency {X2.shape}/{np.linalg.matrix_rank(X2)}/{X2.shape[1]-np.linalg.matrix_rank(X2)}",
       f"matrix3 shape/rank {X3.shape}/{np.linalg.matrix_rank(X3)}",
       "A2 dummy trap: intercept - region=East - region=North - region=South - region=West = 0",
       "np.linalg.inv(X.T@X) does not raise; it returns a numerically large, unstable inverse.",
       "The SVD sees the exact four-way dummy dependency; pairwise correlations cannot.",
       "A3 rule: exclude target parts, their arithmetic components, and post-outcome columns.",
       "Use measured/pre-outcome columns only; if kind is absent, inspect provenance and time of recording.",
       f"income sd={df.income_household_pkr.std(ddof=0):.2f}; bmi sd={df.bmi.std(ddof=0):.4f}",
       f"scale ratio={df.income_household_pkr.std(ddof=0)/df.bmi.std(ddof=0):.0f}x"]
(OUT/"partA_audit.txt").write_text("\n".join(lines)+"\n",encoding="utf-8")
(OUT/"partA_rules.md").write_text(
    "# Abdullah — roll 070: Design rules\n\n"
    "1. A column that is part of or equal to the target cannot enter X.\n"
    "2. A derived column already represented by components in X creates dependence and is excluded.\n"
    "3. A post-outcome column is leakage and must be excluded, even when it improves validation scores.\n"
    "4. If `kind` is absent, use the column's provenance, timing and algebraic relationship to establish eligibility.\n",
    encoding="utf-8")
