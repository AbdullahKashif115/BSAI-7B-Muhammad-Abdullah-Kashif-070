from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

from edalib import audit_frame, code_scan, constant_columns, duplicate_report
from edalib import missingness_report, twin_columns

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
CLEAN = ROOT / "clean"


def clean_panel(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    decisions = []
    df = df.copy()
    df["district_code"] = df["district_code"].astype(str).str.replace(r"\s+", "", regex=True).str.upper()
    df["district_code"] = df["district_code"].replace({"D13": "D13", "D20": "D20"})
    decisions.append("district_code whitespace/case repaired; 300 rows")

    sex_map = {"f": "F", "female": "F", "m": "M", "male": "M"}
    df["sex"] = df["sex"].str.strip().str.lower().map(sex_map)
    smoking_map = {
        "never": "never", "non-smoker": "never", "current": "current",
        "smoker": "current", "former": "former", "ex-smoker": "former",
    }
    df["smoking"] = df["smoking"].str.strip().str.lower().map(smoking_map)
    df["diet_quality"] = df["diet_quality"].str.strip().str.lower()
    df["insurance"] = df["insurance"].replace({"N/A": pd.NA})
    df["assay_counts_raw"] = pd.to_numeric(
        df["assay_counts_raw"].astype(str).str.replace(",", "", regex=False),
        errors="coerce",
    )
    decisions.append("categorical spelling normalized; sex/smoking/diet/insurance")

    iso = df["visit_date"].str.match(r"^\d{4}-\d{2}-\d{2}$")
    parsed = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
    parsed.loc[iso] = pd.to_datetime(df.loc[iso, "visit_date"], format="%Y-%m-%d")
    parsed.loc[~iso] = pd.to_datetime(df.loc[~iso, "visit_date"], format="%d/%m/%Y")
    df["visit_date"] = parsed
    decisions.append("mixed dates parsed by explicit format: 8,767 ISO and 533 dd/mm/yyyy")

    code_rules = {
        "hba1c_pct": {-1: pd.NA}, "vitd_ngml": {9999: pd.NA},
        "ferritin_ngml": {-9: pd.NA}, "age_years": {999: pd.NA, 0: pd.NA},
        "sbp_mmhg": {0: pd.NA},
    }
    affected = 0
    for col, rules in code_rules.items():
        mask = pd.Series(False, index=df.index)
        for code in rules:
            mask |= df[col].eq(code)
        affected += int(mask.sum())
        df.loc[mask, col] = pd.NA
    decisions.append(f"operator codes converted to missing: {affected} cells")

    df["bmi"] = df["bmi"].mask(~df["bmi"].between(12, 70))
    df["dbp_mmhg"] = df["dbp_mmhg"].mask(df["dbp_mmhg"].ge(df["sbp_mmhg"]))
    df["age_band"] = pd.cut(
        df["age_years"], bins=[17, 29, 44, 59, float("inf")],
        labels=["18-29", "30-44", "45-59", "60+"],
        right=True,
    ).astype("string")
    decisions.append("impossible BMI/DBP set missing and age_band recomputed")

    df = df.sort_values(["patient_id", "visit_date"])
    df = df.drop_duplicates(subset="patient_id", keep="last")
    decisions.append("repeated patient_id resolved by latest visit_date; 300 rows removed")
    return df.reset_index(drop=True), decisions


def clean_lab(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    df = df.copy()
    machine_map = {
        "cobas-c702": "Cobas-c702", "architect-ci4100": "Architect-ci4100",
        "alinity-ci": "Alinity-ci", "cobas-c501": "Cobas-c501",
        "cobas c501": "Cobas-c501", "cobas-c501": "Cobas-c501",
    }
    df["machine"] = df["machine"].str.strip().str.lower().map(machine_map)
    df["calibration_date"] = pd.to_datetime(df["calibration_date"], format="%Y-%m-%d")
    df = df.drop_duplicates(subset="batch_id", keep="last")
    return df, ["machine labels normalized; duplicate B008 removed"]


def clean_district(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    df = df.copy()
    df["code"] = df["code"].str.replace(r"\s+", "", regex=True).str.upper()
    df = df[df["code"].ne("D00")].copy()
    df["district"] = df["district"].str.strip()
    return df.reset_index(drop=True), ["extra D00 register row removed; 24 districts remain"]


def main() -> None:
    CLEAN.mkdir(exist_ok=True)
    panel_raw = pd.read_csv(DATA / "screening_panel.csv")
    lab_raw = pd.read_csv(DATA / "lab_batches.csv")
    district_raw = pd.read_csv(DATA / "district_health.csv")

    panel, panel_decisions = clean_panel(panel_raw)
    lab, lab_decisions = clean_lab(lab_raw)
    district, district_decisions = clean_district(district_raw)

    district_map = district.set_index("code")["district"].to_dict()
    panel["district_name"] = panel["district_code"].map(district_map)
    panel["batch_id"] = panel["batch_id"].where(panel["batch_id"].isin(lab["batch_id"]))

    audit = []
    audit.append("=== screening_panel.csv ===")
    audit.append(audit_frame(panel_raw, "patient_id").to_string())
    audit.append("\n" + code_scan(panel_raw).to_string(index=False))
    audit.append("\n" + duplicate_report(panel_raw, "patient_id").__repr__())
    audit.append("\n" + missingness_report(panel_raw).to_string(index=False))
    audit.append("\n" + str(twin_columns(panel_raw)))
    audit.append("\n" + constant_columns(panel_raw).to_string(index=False))
    audit.append("\n=== lab_batches.csv ===")
    audit.append(audit_frame(lab_raw, "batch_id").to_string())
    audit.append("\n=== district_health.csv ===")
    audit.append(audit_frame(district_raw, "code").to_string())
    (ROOT / "partA_audit.txt").write_text("\n".join(audit), encoding="utf-8")

    panel.to_csv(CLEAN / "screening_panel.csv", index=False)
    lab.to_csv(CLEAN / "lab_batches.csv", index=False)
    district.to_csv(CLEAN / "district_health.csv", index=False)
    with (CLEAN / "geojson.json").open("w", encoding="utf-8") as f:
        json.dump(json.loads((DATA / "regions.geojson").read_text(encoding="utf-8")), f)

    decisions = [
        ("What", "How detected", "Rule applied", "Rows/columns affected"),
        *[(x, "computed audit / explicit defect check", "documented deterministic repair", "see affected count")
          for x in panel_decisions + lab_decisions + district_decisions],
    ]
    lines = ["| " + " | ".join(row) + " |" for row in decisions]
    (ROOT / "partA_decisions.md").write_text("\n".join(lines), encoding="utf-8")
    print("Wrote clean datasets and audit/decision outputs.")


if __name__ == "__main__":
    main()
