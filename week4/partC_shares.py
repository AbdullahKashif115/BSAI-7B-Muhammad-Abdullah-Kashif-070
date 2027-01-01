from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import time

import tslib
from vizlib import PALETTE, style_defaults


BASE = Path(__file__).resolve().parent
DATA = BASE / "data"


def stimuli():
    style_defaults()
    shares = pd.read_csv(DATA / "shares_eight.csv")
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.pie(shares["share_pct"], labels=shares["slice"], startangle=90,
           counterclock=False, colors=[PALETTE["series"][i % len(PALETTE["series"])]
                                      for i in range(len(shares))])
    ax.set_title("Eight sub-category shares: rank from largest to smallest")
    fig.savefig(BASE / "pie_ranking_pie.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    sorted_df = shares.sort_values("share_pct", ascending=True)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(sorted_df["slice"], sorted_df["share_pct"],
            color=PALETTE["series"][0])
    ax.set_xlabel("Share of eight-category total (%)")
    ax.set_title("Eight sub-category shares: largest at the top")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(BASE / "pie_ranking_bars.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    return shares


def legality():
    channel = pd.read_csv(DATA / "case08_channel_attrib.csv")
    flags = ["touch_search", "touch_social", "touch_email", "touch_direct"]
    print("Channel attribution:", tslib.exclusivity_check(channel, flags))
    print("Verdict: neither pie nor treemap; overlapping shares are not a whole.")

    shares = pd.read_csv(DATA / "shares_eight.csv")
    print("shares_eight sum", shares["share_pct"].sum())
    print("Verdict: pie/bar both legal; bar is better for ranking.")

    premium = pd.read_csv(DATA / "case09_premium_share.csv")
    row = premium.loc[premium["quarter"] == "2025Q4"].iloc[0]
    share = row["premium_revenue_pkr_m"] / row["total_revenue_pkr_m"]
    print("Premium vs other 2025Q4", share * 100, (1-share) * 100)
    print("Verdict: pie legal if share and complement are the question.")


def collect_real_results(shares):
    reader = input("Reader name [Abdullah]: ").strip() or "Abdullah"
    true_order = shares.sort_values("share_pct", ascending=False)["slice"].tolist()
    rows = []

    for stimulus, image in (
        ("pie", BASE / "pie_ranking_pie.png"),
        ("bars", BASE / "pie_ranking_bars.png"),
    ):
        input(f"\nOpen {image.name}, then press Enter to begin the {stimulus} task.")
        print("Write A-H in rank order, largest first.")
        started = time.perf_counter()
        response = input(f"{stimulus.capitalize()} ranking (A-H): ").strip().upper()
        elapsed = time.perf_counter() - started
        response_letters = "".join(response.split())
        if sorted(response_letters) != sorted(shares["slice"]):
            raise ValueError("Enter each letter A-H exactly once.")
        rows.append({
            "stimulus": stimulus,
            "reader": reader,
            "order": response_letters,
            "seconds": round(elapsed, 3),
            "true_order": "".join(true_order),
        })

    pd.DataFrame(rows).to_csv(BASE / "pie_ranking_results.csv", index=False)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    shares = stimuli()
    legality()
    results = collect_real_results(shares)
    print("\nGenuine reader results:")
    print(results.to_string(index=False))
