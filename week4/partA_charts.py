from pathlib import Path
import glob

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.backends.backend_pdf as pdf_backend
import numpy as np
import pandas as pd

import tslib
from vizlib import PALETTE, style_defaults


BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
PDF = BASE / "partA_diagnosis.pdf"


def build_case(case):
    n = case
    path = glob.glob(str(DATA / f"case{n:02d}_*.csv"))[0]
    d = pd.read_csv(path)
    if n == 1:
        d["date"] = pd.PeriodIndex(d["month"].str.replace("-", "-"), freq="M")
        d["date"] = d["date"].dt.to_timestamp()
        d = d.sort_values("date")
    elif n == 2:
        d["date"] = pd.to_datetime(d["date"])
    elif n == 3:
        d["date"] = pd.to_datetime(d["ts"])
        d = d.set_index("date").sort_index()
    elif n == 4:
        d["date"] = pd.to_datetime(d["date"])
    elif n == 5:
        d["date"] = pd.to_datetime(d["month"])
    elif n == 6:
        d["date"] = pd.to_datetime(d["date"])
    elif n == 7:
        d["date"] = pd.to_datetime(d["month"])
    elif n == 8:
        pass
    elif n == 9:
        d["quarter_date"] = pd.PeriodIndex(d["quarter"], freq="Q").to_timestamp()
    return d


def published(case, d):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    if case == 1:
        ax.plot(d["month"], d["orders"], "o-", color=PALETTE["series"][0])
        ax.set_ylim(bottom=0)
    elif case == 2:
        x = np.arange(len(d))
        ax.plot(x, d["sales_pkr_k"], color=PALETTE["series"][0])
        coef = np.polyfit(x, d["sales_pkr_k"], 1)
        ax.plot(x, np.polyval(coef, x), "--", color=PALETTE["highlight"])
        ax.set_ylim(bottom=0)
    elif case == 3:
        s = d["concurrent_users"].resample("D").sum()
        ax.plot(s.index, s, color=PALETTE["series"][0])
        ax.set_ylim(bottom=0)
    elif case == 4:
        s = d.set_index("date")["conversion_pct"]
        ax.plot(s.index, s, color=PALETTE["muted"], alpha=0.5)
        r = s.rolling(31).mean()
        ax.plot(r.index, r, color=PALETTE["series"][0])
        turn = r.idxmin()
        ax.axvline(turn, color=PALETTE["highlight"], linestyle="--")
    elif case == 5:
        x = d.loc[d["date"].between("2025-05-01", "2025-11-30")]
        ax.plot(x["date"], x["revenue_pkr_m"], "o-", color=PALETTE["series"][0])
        ax.set_ylim(bottom=0)
    elif case == 6:
        s = d.set_index("date")["orders"].resample("MS").sum()
        ax.bar(s.index, s, width=18, color=PALETTE["series"][0])
        ax.set_ylim(bottom=0)
    elif case == 7:
        cols = ["product_a", "product_b", "product_c", "product_d"]
        ax.stackplot(d["date"], *[d[c] for c in cols], labels=cols)
    elif case == 8:
        cols = ["touch_search", "touch_social", "touch_email", "touch_direct"]
        shares = d[cols].astype(bool).sum() / len(d) * 100
        ax.pie(shares, labels=cols, startangle=90, counterclock=False)
    elif case == 9:
        s = d["premium_revenue_pkr_m"] / d["total_revenue_pkr_m"] * 100
        ax.plot(d["quarter_date"], s, "o-", color=PALETTE["series"][0])
        ax.set_ylim(bottom=0)
        ax.annotate(f"{s.iloc[-1]:.1f}%", (d["quarter_date"].iloc[-1], s.iloc[-1]))
    ax.set_title(f"Case {case}: published claim")
    ax.grid(axis="y", alpha=0.15)
    return fig


def redesign(case, d):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    if case == 1:
        ax.plot(d["date"], d["orders"], "o-", color=PALETTE["series"][0])
        ax.set_ylim(bottom=0)
        ax.set_title("Orders: parsing and sorting calendar dates removes the false cycle")
    elif case == 2:
        ax.plot(d["date"], d["sales_pkr_k"], color=PALETTE["muted"], alpha=0.6)
        ax.set_ylim(bottom=0)
        ax.set_title("Sales: only trading-day gaps explain the 22% rise")
    elif case == 3:
        s = d["concurrent_users"].resample("D").mean()
        ax.plot(s.index, s, color=PALETTE["series"][0])
        ax.set_ylim(bottom=0)
        ax.set_title("Concurrent users: daily mean avoids summing a stock")
    elif case == 4:
        s = d.set_index("date")["conversion_pct"]
        ax.plot(s.index, s, color=PALETTE["muted"], alpha=0.45)
        r = s.rolling(31, center=True).mean()
        ax.plot(r.index, r, color=PALETTE["series"][0])
        ax.axvline(r.idxmin(), color=PALETTE["highlight"], linestyle="--")
        ax.set_title("Conversion: centred 31-day mean identifies the turning point")
    elif case == 5:
        x = d.loc[d["date"].between("2025-05-01", "2025-11-30")]
        ax.plot(x["date"], x["revenue_pkr_m"], "o-", color=PALETTE["series"][0])
        ax.axhline(158.8, color=PALETTE["muted"], linestyle="--")
        ax.set_title("Revenue: 7 observations show a real window-bound decline")
    elif case == 6:
        s = d.set_index("date")["orders"].resample("MS").sum(min_count=1)
        partial = s.index[-1]
        ax.bar(s.index, s, width=18, color=PALETTE["series"][0])
        ax.axvspan(pd.Timestamp("2025-10-01"), pd.Timestamp("2025-11-01"), color=PALETTE["highlight"], alpha=0.12)
        ax.set_ylim(bottom=0)
        ax.set_title("October: partial month is 37% of September, not a collapse")
    elif case == 7:
        cols = ["product_a", "product_b", "product_c", "product_d"]
        ax.plot(d["date"], d["product_d"], color=PALETTE["highlight"], linewidth=2)
        ax.set_title("Product D: only its isolated series is interpretable")
    elif case == 8:
        cols = ["touch_search", "touch_social", "touch_email", "touch_direct"]
        shares = d[cols].astype(bool).sum() / len(d) * 100
        ax.barh(cols, shares, color=PALETTE["series"][0])
        ax.invert_yaxis()
        ax.set_xlabel("Customers touched (%)")
        ax.set_title("Channel attribution: overlapping flags require bars")
    elif case == 9:
        s = d["premium_revenue_pkr_m"] / d["total_revenue_pkr_m"] * 100
        ax.plot(d["quarter_date"], s, "o-", color=PALETTE["series"][0])
        ax.set_ylim(bottom=0)
        ax.set_title("Premium share: the 38% value is a ratio, not a record")
    ax.set_xlabel("Date")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.15)
    return fig


DIAGNOSES = {
    1: ("Invite: orders peak in Q1 and collapse annually.",
        "Decoy: the source is not missing and 24 points exist.",
        "Mechanism: lexical sorting places 2024-10 after 2024-1, producing the 958-point drop."),
    2: ("Invite: sales rose steadily by 22%.",
        "Decoy: the trend line is not the objection; the missing weekends are.",
        "Mechanism: row number replaces elapsed time, while 69 trading rows span 2025-01-01 to 2025-12-31."),
    3: ("Invite: peak load jumped 43% overnight.",
        "Decoy: the 43% number is arithmetically reproducible.",
        "Mechanism: a concurrent-user level was summed; June daily mean ~8,800 versus July ~12,500."),
    4: ("Invite: the flow started working on 7 September.",
        "Decoy: the 31-day mean is smooth and the minimum is clear.",
        "Mechanism: a trailing mean reports a lagged minimum on 7 September; the centred mean is the actual turning point."),
    5: ("Invite: revenue fell for six straight months.",
        "Decoy: axis truncation is not the cause and n=7 is adequate.",
        "Mechanism: the 7-row window starts in May and ends in November; 158.8 to 92.2 is a real -41.9% change."),
    6: ("Invite: orders collapsed in October.",
        "Decoy: the bar chart starts at zero.",
        "Mechanism: October is a partial month (only 10 days), so 4,041 is 37% of September's 10,805."),
    7: ("Invite: Product D became erratic.",
        "Decoy: the envelope looks jagged.",
        "Mechanism: Product D is top because it is stacked last, and the isolated line is not erratic; the envelope is 548-709."),
    8: ("Invite: paid search drives 43% of customers.",
        "Decoy: the pie is not misleading by angle alone.",
        "Mechanism: touch flags overlap: the shares sum to 131.0%, so the pie is not a valid whole."),
    9: ("Invite: premium is a record 38%.",
        "Decoy: the 38% is not a wrong ratio.",
        "Mechanism: the share is computed on a changing denominator; it rises 24.0% to 38.0%, but no pie/whole issue."),
}


def main():
    style_defaults()
    frames = {}
    for case in range(1, 10):
        frames[case] = build_case(case)

    with pdf_backend.PdfPages(PDF) as pdf:
        for case in range(1, 10):
            p = published(case, frames[case])
            r = redesign(case, frames[case])
            pdf.savefig(p, dpi=300)
            pdf.savefig(r, dpi=300)
            plt.close(p)
            plt.close(r)

            fig = plt.figure(figsize=(8.27, 11.69))
            fig.text(0.06, 0.94, f"Case {case} diagnosis", fontsize=18, fontweight="bold")
            y = 0.84
            for label, text in zip(["Conclusion / decoy", "Mechanism"], DIAGNOSES[case]):
                fig.text(0.06, y, label, fontsize=11, fontweight="bold")
                fig.text(0.06, y - 0.06, text, fontsize=10, wrap=True)
                y -= 0.20
            fig.text(0.06, 0.08,
                     "Synthetic CDB601220 course data; Abdullah (070).",
                     fontsize=9, color=PALETTE["muted"])
            pdf.savefig(fig, dpi=300)
            plt.close(fig)
    print(PDF)


if __name__ == "__main__":
    main()
