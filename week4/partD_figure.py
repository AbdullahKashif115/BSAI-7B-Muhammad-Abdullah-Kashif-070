from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statsmodels.tsa.seasonal import seasonal_decompose

import tslib
from vizlib import PALETTE, style_defaults


BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
OUTPUT = BASE / "partD_figure.png"


def clean_sessions():
    raw = pd.read_csv(DATA / "sessions_hourly.csv")
    raw["ts"] = raw["ts"].astype(str)
    iso = raw["ts"].str.match(r"^\d{4}-")
    parsed = pd.Series(pd.NaT, index=raw.index, dtype="datetime64[ns]")
    parsed.loc[iso] = pd.to_datetime(
        raw.loc[iso, "ts"], format="%Y-%m-%d %H:%M:%S", errors="raise"
    )
    parsed.loc[~iso] = pd.to_datetime(
        raw.loc[~iso, "ts"], format="%d/%m/%Y %H:%M", errors="raise"
    )
    raw["ts"] = parsed
    raw = raw.drop(columns=["ts"], errors="ignore")
    raw.index = parsed

    removed = {}
    removed["invalid_sessions_sentinel"] = int((raw["sessions"] < 0).sum())
    raw = raw.loc[raw["sessions"] >= 0].copy()
    removed["duplicate_hour_rows"] = int(raw.index.duplicated(keep="first").sum())
    raw = raw[~raw.index.duplicated(keep="first")].sort_index()
    removed["missing_hours"] = int(
        len(pd.date_range(raw.index.min(), raw.index.max(), freq="h").difference(raw.index))
    )
    raw["device"] = raw["device"].astype(str).str.strip().str.lower()
    raw["device"] = raw["device"].replace({"mobile": "Mobile", "desktop": "Desktop", "tablet": "Tablet"})
    removed["final_partial_month_hours"] = int(raw.loc[raw.index.to_period("M") == raw.index[-1].to_period("M")].shape[0])

    hourly = raw[["sessions", "orders", "revenue_pkr"]].astype(float)
    daily = hourly.resample("D").sum(min_count=1)
    daily["sessions"] = daily["sessions"].where(daily["sessions"].notna())
    complete = tslib.reindex_full(daily["sessions"], "D")
    complete = complete.loc[complete.index < complete.index.to_period("M").max().to_timestamp()]
    complete.name = "sessions"
    raw.attrs["removed"] = removed
    complete.attrs["removed"] = removed
    complete.attrs["daily_gap_count"] = int(complete.isna().sum())
    return raw, complete


def hierarchy():
    cat = pd.read_csv(DATA / "revenue_catalogue.csv")
    duplicate_count = int(cat.duplicated("sku", keep="first").sum())
    cat = cat.drop_duplicates("sku", keep="first").copy()
    cat["net_revenue_pkr_m"] = (
        cat["revenue_pkr_m"] - cat["returns_pkr_m"]
    )
    negative = cat.loc[cat["net_revenue_pkr_m"] < 0].copy()
    positive = cat.loc[cat["net_revenue_pkr_m"] >= 0].copy()
    sub = positive.groupby(["category", "subcategory"], as_index=False)["net_revenue_pkr_m"].sum()
    sub = sub.sort_values("net_revenue_pkr_m", ascending=False)
    shares = sub.assign(
        share_pct=sub["net_revenue_pkr_m"] / sub["net_revenue_pkr_m"].sum() * 100
    )
    return cat, sub, shares, negative, duplicate_count


def build_figure():
    style_defaults()
    raw, daily = clean_sessions()
    cat, sub, shares, negative, duplicate_count = hierarchy()

    window = 7
    smoothed = daily.rolling(window, center=True, min_periods=4).mean()
    fig, axs = plt.subplots(2, 2, figsize=(13.5, 9))
    ax = axs[0, 0]
    ax.plot(daily.index, daily, color=PALETTE["muted"], alpha=0.45,
            linewidth=0.7, label="Raw daily sessions")
    ax.plot(daily.index, smoothed, color=PALETTE["series"][0],
            linewidth=2.2, label=f"{window}-day centred mean")
    ax.set_title("Daily sessions: weekly cycle removed by a 7-day mean")
    ax.set_xlabel("Date")
    ax.set_ylabel("Sessions per day (sum)")
    ax.legend(frameon=False, loc="upper left")

    ax = axs[0, 1]
    heat = raw.assign(
        day=raw.index.day_name(),
        hour=raw.index.hour,
    ).pivot_table(index="day", columns="hour", values="sessions", aggfunc="mean")
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    heat = heat.reindex(order)
    im = ax.imshow(heat, aspect="auto", cmap="Blues")
    ax.set_xticks(range(0, 24, 3), [str(x) for x in range(0, 24, 3)])
    ax.set_yticks(range(7), [d[:3] for d in order])
    ax.set_xlabel("Hour of day")
    ax.set_ylabel("Day of week")
    ax.set_title("Mean sessions peak on weekend evenings")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="Mean sessions/hour")

    ax = axs[1, 0]
    parent_colors = {p: PALETTE["series"][i % len(PALETTE["series"])]
                     for i, p in enumerate(sub["category"].drop_duplicates())}
    colors = [parent_colors[p] for p in sub["category"]]
    tslib.treemap(ax, sub["net_revenue_pkr_m"], sub["subcategory"],
                  sub["net_revenue_pkr_m"], colors=colors)
    ax.set_title("Net revenue mass is concentrated in eight sub-categories")

    ax = axs[1, 1]
    y = np.arange(len(sub))
    ax.barh(y, sub["net_revenue_pkr_m"], color=[parent_colors[p] for p in sub["category"]])
    ax.set_yticks(y, sub["subcategory"])
    ax.invert_yaxis()
    ax.set_xlabel("Net revenue (PKR millions, sum)")
    ax.set_title("Net revenue comparison: bars show the size gap")
    for i, v in enumerate(sub["net_revenue_pkr_m"]):
        ax.text(v, i, f" {v:.1f}", va="center", fontsize=8)

    for ax in axs.flat:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.15)
    fig.suptitle(
        "Abdullah (070): e-commerce traffic and net-revenue hierarchy",
        fontsize=15, fontweight="bold", y=0.995
    )
    fig.text(
        0.01, 0.01,
        "Source: synthetic CDB601220 course data. Negatives shown separately: "
        f"{len(negative)} SKU(s). Duplicate SKU rows removed: {duplicate_count}.",
        fontsize=8, color=PALETTE["muted"]
    )
    fig.tight_layout(rect=[0, 0.035, 1, 0.97])
    fig.savefig(OUTPUT, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return raw, daily, sub, negative


if __name__ == "__main__":
    raw, daily, sub, negative = build_figure()
    print("audit", tslib.audit_index(raw, "h"))
    print("removed", raw.attrs)
    print("daily rows", len(daily), "gaps", int(daily.isna().sum()))
    print("hierarchy shares")
    print(sub[["category", "subcategory", "net_revenue_pkr_m"]].to_string(index=False))
    print("negative rows", len(negative))
