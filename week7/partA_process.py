"""Clean and audit the four raw Week 7 CSV files."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

import dashlib
import geolib
import vizlib

HERE = Path(__file__).resolve().parent
RAW = HERE / "data"
CLEAN = HERE / "clean"
MODES = ["Metro", "BRT", "Bus", "Ferry"]


def audit(title: str, lines: list[str], df: pd.DataFrame) -> None:
    lines.append(f"\n[{title}]")
    lines.append(f"dtypes: {df.dtypes.astype(str).to_dict()}")
    lines.append(f"rows={len(df)}; duplicate rows={int(df.duplicated().sum())}")
    for key in ("code", "route_id"):
        if key in df:
            lines.append(f"{key} unique={df[key].nunique()} of {len(df)}")


def clean_district(lines: list[str]) -> pd.DataFrame:
    df = pd.read_csv(RAW / "district_transit.csv")
    audit("district_transit.csv (raw)", lines, df)
    lines.append(f"GeoJSON join misses before repair: "
                 f"{len(set(df.code) - {f['code'] for f in geolib.read_geojson(RAW / 'regions.geojson')})}")

    # D00 is a capital-territory row, not D01-D24; it would inflate the federation.
    df = df[df.code.str.strip().str.upper() != "D00"].copy()
    df["code"] = df["code"].str.strip().str.upper()
    df.loc[df.code == "D13", "code"] = "D13"
    df.loc[df.code == "D13", "code"] = "D13"
    df["code"] = df["code"].replace({"D13": "D13", "D 20": "D20"})
    df.loc[df.code == "D13", "code"] = "D13"
    # Repair malformed labels before checking uniqueness.
    df["code"] = df["code"].str.replace(r"\s+", "", regex=True)
    df["code"] = df["code"].str.replace("d", "D", regex=False)
    df["code"] = df["code"].str.replace("D20", "D20", regex=False)

    # Four concession percentages were stored as a fraction (0.327, ...).
    small = df["fare_concession_pct"].between(0, 1)
    df.loc[small, "fare_concession_pct"] *= 100

    # Three boardings values are three orders of magnitude too small.
    df["boardings_annual"] = pd.to_numeric(df["boardings_annual"])
    low = df["boardings_annual"] < 100000
    df.loc[low, "boardings_annual"] *= 1000

    df["road_km"] = df["road_km"].where(df["road_km"] >= 0)
    df["code"] = df["code"].str.upper()
    feats = geolib.read_geojson(RAW / "regions.geojson")
    geo = {f["code"] for f in feats}
    lines.append(f"district join misses after repair: {sorted(set(df.code) - geo)}")
    lines.append(f"district population={df.population.sum():,}; households={df.households.sum():,}")
    lines.append(f"district boardings={df.boardings_annual.sum():,}; "
                 f"boardings/1000={((df.boardings_annual / df.population) * 1000).min():.0f}-"
                 f"{((df.boardings_annual / df.population) * 1000).max():.0f}")
    lines.append(f"concession pct range={df.fare_concession_pct.min():.1f}-{df.fare_concession_pct.max():.1f}")
    lines.append(f"road_km usable={df.road_km.notna().sum()} of {len(df)}")
    return df


def clean_routes(lines: list[str]) -> pd.DataFrame:
    df = pd.read_csv(RAW / "routes.csv")
    audit("routes.csv (raw)", lines, df)
    df["mode"] = df["mode"].replace({"brt": "BRT", "Bus Rapid Transit": "BRT"})
    df["punctuality_pct"] = df["punctuality_pct"].where(df["punctuality_pct"].between(0, 100))
    df["cost_recovery_pct"] = df["cost_recovery_pct"].where(df["cost_recovery_pct"] > 0)
    lines.append(f"routes modes after repair: {df['mode'].value_counts().to_dict()}")
    lines.append(f"punctuality usable={df.punctuality_pct.notna().sum()} "
                 f"range={df.punctuality_pct.min():.1f}-{df.punctuality_pct.max():.1f}")
    lines.append(f"cost_recovery codes (0)={int((pd.read_csv(RAW/'routes.csv')['cost_recovery_pct']==0).sum())}")
    lines.append(f"route boardings={df.boardings_annual.sum():,}")
    overlap = dashlib.overlap_factor(df, "route_id", "districts_served", "boardings_annual")
    lines.append(f"district attribution overlap factor={overlap['factor']:.3f}; "
                 f"units_multi={overlap['units_multi']}; max_parts={overlap['max_parts']}")
    return df


def clean_daily(lines: list[str]) -> pd.DataFrame:
    raw = pd.read_csv(RAW / "ridership_daily.csv")
    audit("ridership_daily.csv (raw)", lines, raw)
    s = raw["date"].astype(str)
    main = s.str.fullmatch(r"\d{4}-\d{2}-\d{2}")
    parsed = pd.to_datetime(s.where(main), format="%Y-%m-%d", errors="coerce")
    slash = pd.to_datetime(s.where(~main), format="%d/%m/%Y", errors="coerce")
    raw["date"] = parsed.fillna(slash)
    lines.append(f"dates: main={int(main.sum())}; non-main={int((~main).sum())}; "
                 f"day-first parsed={int(slash.notna().sum())}; parse failures={int(raw.date.isna().sum())}")
    raw["date"] = pd.to_datetime(raw["date"])
    raw_slots = pd.MultiIndex.from_product(
        [pd.date_range(raw.date.min(), raw.date.max(), freq="D"), MODES],
        names=["date", "mode"])
    raw_got = pd.MultiIndex.from_frame(raw[["date", "mode"]])
    lines.append(f"slots nobody ever filed in raw file={len(raw_slots.difference(raw_got))}")
    impossible = (
        (raw.trips_operated < 0) | (raw.trips_on_time < 0) |
        (raw.trips_on_time > raw.trips_operated) |
        (raw.trips_operated > raw.trips_scheduled)
    )
    lines.append(f"impossible rows={int(impossible.sum())}")
    raw = raw.loc[~impossible].copy()
    before = len(raw)
    raw = raw.drop_duplicates()
    lines.append(f"exact resubmissions removed={before-len(raw)}")
    raw = raw.sort_values(["date", "mode"]).reset_index(drop=True)
    slots = pd.MultiIndex.from_product(
        [pd.date_range(raw.date.min(), raw.date.max(), freq="D"), MODES],
        names=["date", "mode"])
    got = pd.MultiIndex.from_frame(raw[["date", "mode"]])
    missing = slots.difference(got)
    lines.append(f"reporting span={raw.date.min().date()} -> {raw.date.max().date()}; "
                 f"slots missing after cleaning={len(missing)}")
    lines.append(f"daily rows after cleaning={len(raw)}")
    return raw


def clean_fare(lines: list[str]) -> pd.DataFrame:
    df = pd.read_csv(RAW / "fare_revenue.csv")
    audit("fare_revenue.csv (raw)", lines, df)
    check = dashlib.drilldown_check(df, "ticket_type", "trips",
                                    within=("month", "mode"),
                                    total_label="All tickets")
    lines.append(f"fare rows={len(df)}; total rows={check['total_rows']}; "
                 f"sum-all pct={check['sum_all_pct']:.1f}; reconciles={check['reconciles']}")
    lines.append(f"fare journeys={df.loc[df.ticket_type!='All tickets','trips'].sum():,}; "
                 f"revenue={df.loc[df.ticket_type!='All tickets','revenue_pkr'].sum():,}")
    return df


def main() -> None:
    CLEAN.mkdir(exist_ok=True)
    lines = ["Week 7 Task A audit", "Abdullah | Roll no. 070"]
    district = clean_district(lines)
    routes = clean_routes(lines)
    daily = clean_daily(lines)
    fare = clean_fare(lines)

    district.to_csv(CLEAN / "district_transit.csv", index=False)
    routes.to_csv(CLEAN / "routes.csv", index=False)
    daily.to_csv(CLEAN / "ridership_daily.csv", index=False)
    fare.to_csv(CLEAN / "fare_revenue.csv", index=False)

    # Required cross-file audit.
    palette = list(vizlib.PALETTE["series"]) + [
        vizlib.PALETTE["series_4th"], vizlib.PALETTE["highlight"],
        vizlib.PALETTE["muted"]]
    lines.append("\n[channel_conflicts]")
    plan = [
        {"panel": "punctuality", "x": "date", "y": "punctuality", "hue": "mode"},
        {"panel": "map", "x": "longitude", "y": "latitude", "lightness": "boardings_per_1000"},
        {"panel": "fare", "x": "month", "y": "journeys", "hue": "mode"},
        {"panel": "reversal", "x": "mode", "y": "punctuality"},
    ]
    lines.append(json.dumps(dashlib.channel_conflicts(plan), indent=2))
    lines.append("\n[cvd_report]")
    old = sys.stdout
    from io import StringIO
    buf = StringIO()
    sys.stdout = buf
    vizlib.cvd_report(palette)
    sys.stdout = old
    lines.append(buf.getvalue())
    (HERE / "partA_audit.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
