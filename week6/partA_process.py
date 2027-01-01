from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd

import geolib
from tslib import audit_index


HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
CLEAN = HERE / "clean"


def show(name: str, text: str) -> None:
    print(f"\n{name}\n{text}")


def audit_daily(df: pd.DataFrame) -> dict:
    indexed = df.set_index("date").sort_index()
    return audit_index(indexed, "D")


def main() -> None:
    CLEAN.mkdir(exist_ok=True)
    district = pd.read_csv(DATA / "district_grid.csv")
    daily = pd.read_csv(DATA / "grid_daily.csv")
    generation = pd.read_csv(DATA / "generation_mix.csv")
    features = geolib.read_geojson(DATA / "regions.geojson")

    print("WEEK 6 PART A AUDIT")
    print("Prepared by Abdullah | Roll no. 070")
    show("district_grid.csv dtypes", district.dtypes.to_string())
    show("district_grid.csv keys", (
        f"rows={len(district)}, codes={district.code.nunique()}, "
        f"duplicate codes={district.code.duplicated().sum()}"
    ))
    show("district_grid.csv sentinels/ranges", (
        f"electrification blank={district.electrification_pct.isna().sum()}, "
        f"outage_minutes=-1={(district.outage_minutes == -1).sum()}, "
        f"households range={district.households.min():,.0f}–"
        f"{district.households.max():,.0f}"
    ))

    show("grid_daily.csv dtypes", daily.dtypes.to_string())
    show("grid_daily.csv keys", (
        f"rows={len(daily)}, exact duplicates={daily.duplicated().sum()}, "
        f"duplicate date-zone keys={daily.duplicated(['date', 'zone']).sum()}"
    ))
    show("grid_daily.csv sentinels/ranges", (
        f"peak_load_mw=-1={(daily.peak_load_mw == -1).sum()}, "
        f"cumulative_mwh range={daily.cumulative_mwh.min():,.1f}–"
        f"{daily.cumulative_mwh.max():,.1f}, "
        f"peak_load_mw range={daily.peak_load_mw.replace(-1, pd.NA).min():.1f}–"
        f"{daily.peak_load_mw.replace(-1, pd.NA).max():.1f}"
    ))
    show("grid_daily.csv date/calendar audit", str(audit_daily(daily)))
    parsed_daily = daily.assign(
        date=pd.to_datetime(daily["date"], format="mixed", dayfirst=True)
    )
    show("grid_daily.csv parsed calendar audit",
         str(audit_daily(parsed_daily)))

    show("generation_mix.csv dtypes", generation.dtypes.to_string())
    show("generation_mix.csv keys", (
        f"rows={len(generation)}, months={generation.month.nunique()}, "
        f"duplicate month/source/subsource="
        f"{generation.duplicated(['month', 'source', 'subsource']).sum()}, "
        f"rows per month={generation.groupby('month').size().min()}–"
        f"{generation.groupby('month').size().max()}"
    ))

    geo_codes = {str(f["code"]) for f in features}
    district_codes = set(district["code"].astype(str))
    show("GeoJSON join audit", (
        f"features={len(features)}, district codes={len(district_codes)}, "
        f"district-only={sorted(district_codes - geo_codes)}, "
        f"GeoJSON-only={sorted(geo_codes - district_codes)}"
    ))

    # District register decisions.
    district = district.drop_duplicates("code", keep="first").copy()
    district["electrification_pct"] = (
        district["electrification_pct"].astype("string")
        .str.rstrip("%").replace("", pd.NA).astype(float)
    )
    district.loc[district["code"].eq("D21"), "households"] = 182000
    district.loc[district["outage_minutes"].eq(-1), "outage_minutes"] = pd.NA
    district["outage_minutes"] = pd.to_numeric(
        district["outage_minutes"], errors="coerce"
    )

    # Daily decisions. Slash dates are DD/MM/YYYY; ISO dates are YYYY-MM-DD.
    parsed = pd.to_datetime(daily["date"], format="mixed", dayfirst=True)
    daily["date"] = parsed
    daily = daily.drop_duplicates(["date", "zone"], keep="first").copy()
    daily["peak_load_mw"] = daily["peak_load_mw"].replace(-1, pd.NA)
    daily = daily.sort_values(["zone", "date"]).copy()

    # P4 was reset on 2026-02-17. Offset all readings from that reset onward
    # so the meter remains a continuous cumulative counter.
    reset = (daily["zone"].eq("P4") & daily["date"].eq("2026-02-17"))
    reset_rows = daily.loc[reset]
    if len(reset_rows) == 1:
        prior = daily.loc[
            daily["zone"].eq("P4") & daily["date"].eq("2026-02-16"),
            "cumulative_mwh",
        ].iloc[0]
        offset = prior - float(reset_rows["cumulative_mwh"].iloc[0])
        mask = daily["zone"].eq("P4") & daily["date"].ge("2026-02-17")
        daily.loc[mask, "cumulative_mwh"] += offset

    # The published Total row is a control total, not an exclusive source part.
    generation = generation.loc[
        ~generation["source"].eq("All sources")
    ].copy()
    generation["month"] = pd.to_datetime(
        generation["month"] + "-01", format="%Y-%m-%d"
    )

    district.to_csv(CLEAN / "district_grid.csv", index=False)
    daily.to_csv(CLEAN / "grid_daily.csv", index=False, date_format="%Y-%m-%d")
    generation.to_csv(CLEAN / "generation_mix.csv", index=False,
                      date_format="%Y-%m")

    with open(CLEAN / "district_join.json", "w", encoding="utf-8") as fh:
        json.dump({
            "districts": int(district["code"].nunique()),
            "geojson_features": len(features),
            "matched": int(len(district_codes & geo_codes)),
            "unmatched": int(len(district_codes - geo_codes)),
        }, fh, indent=2)

    print("\nCLEAN OUTPUT")
    print(f"district_grid.csv: {len(district)} rows")
    print(f"grid_daily.csv: {len(daily)} rows")
    print(f"generation_mix.csv: {len(generation)} rows")


if __name__ == "__main__":
    main()
