from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.backends.backend_pdf import PdfPages

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from vizlib import PALETTE, style_defaults

style_defaults()
OUT = ROOT / "figures"
OUT.mkdir(exist_ok=True)


def save(fig, name, note):
    fig.savefig(OUT / name, dpi=300, bbox_inches="tight")
    fig.text(0.01, -0.035, note, fontsize=7, color=PALETTE["ink_soft"])
    fig.savefig(OUT / name, dpi=300, bbox_inches="tight")
    plt.close(fig)


def case1():
    df = pd.read_csv(ROOT / "data/case01_helmet_rickshaw.csv")
    pub = df.groupby("helmet_grade")[["head_injuries", "trips"]].sum()
    pub["rate"] = pub.head_injuries / pub.trips * 1000
    fig, ax = plt.subplots()
    ax.bar(pub.index, pub.rate, color=[PALETTE["series"][0], PALETTE["series"][1]])
    ax.set(ylabel="Head injuries / 1,000 trips", title="Premium helmets have 2.5x the injury rate")
    save(fig, "A01_published.png", "Source: synthetic CDB601220 rider data.")

    road = df.groupby(["road_type", "helmet_grade"])[["head_injuries", "trips"]].sum()
    road["rate"] = road.head_injuries / road.trips * 1000
    road = road.reset_index()
    fig, ax = plt.subplots()
    sns.barplot(data=road, x="road_type", y="rate", hue="helmet_grade", ax=ax,
                palette=PALETTE["series"][:2])
    ax.set(xlabel="Road type", ylabel="Injuries / 1,000 trips",
           title="Road mix explains the unadjusted helmet comparison")
    save(fig, "A01_honest.png", "Source: synthetic CDB601220 rider data; stratified by road type.")
    return ("Claim: premium helmets have 2.5x the injury rate. Decoy: the result is not caused by "
            "a bad axis; the y-axis begins at zero. Mechanism: road mix confounds the comparison "
            "(premium riders are concentrated on high-risk motorway trips). Redesign: stratify by road type.")


def case2():
    df = pd.read_csv(ROOT / "data/case02_chai_quizzes.csv")
    fig, ax = plt.subplots()
    ax.scatter(df.cups_doodh_patti_sold, df.quiz_failures,
               color=PALETTE["series"][0])
    x = df.cups_doodh_patti_sold
    m, b = np.polyfit(x, df.quiz_failures, 1)
    ax.plot(x, m*x+b, color=PALETTE["series"][1])
    r = df.cups_doodh_patti_sold.corr(df.quiz_failures)
    ax.set(xlabel="Cups sold / month", ylabel="Quiz failures / month",
           title=f"Monthly chai sales track failure counts (r={r:.2f})")
    save(fig, "A02_published.png", "Source: synthetic CDB601220 monthly canteen and exam data.")

    df["cups_per_student"] = df.cups_doodh_patti_sold / df.students_enrolled
    df["failures_per_100"] = df.quiz_failures / df.students_enrolled * 100
    fig, ax = plt.subplots()
    sns.scatterplot(data=df, x="cups_per_student", y="failures_per_100",
                    hue="is_exam_month", style="is_exam_month", ax=ax)
    ax.set(xlabel="Cups / enrolled student", ylabel="Failures / 100 enrolled students",
           title="Normalize the shared student-count denominator")
    save(fig, "A02_honest.png", "Source: synthetic CDB601220 data; rates normalized by enrollment.")
    return ("Claim: chai sales predict quiz failures. Decoy: correlation alone is not enough, "
            "but this comparison also uses raw counts with a shared denominator. Mechanism: "
            "exam months and enrollment inflate both totals. Redesign: use failures and cups per enrolled student.")


def case3():
    df = pd.read_csv(ROOT / "data/case03_aqi_monitors.csv")
    daily = df.groupby("date")["aqi"].mean()
    fig, ax = plt.subplots()
    ax.plot(daily.index, daily.values, color=PALETTE["series"][0])
    ax.axvline(60, color=PALETTE["ink_soft"], ls="--")
    ax.set(xlabel="Day", ylabel="AQI", ylim=(0, None),
           title="Changing-network mean falls 32%")
    save(fig, "A03_published.png", "Source: synthetic CDB601220 AQI monitoring network.")

    daily_all = df.groupby("date")["aqi"].mean()
    common = df.pivot(index="date", columns="station_id", values="aqi")
    common = common.dropna(axis=1, thresh=len(common))
    daily_common = common.mean(axis=1)
    fig, ax = plt.subplots()
    ax.plot(daily_all.index, daily_all.values, label="All reporting stations",
            color=PALETTE["series"][0])
    ax.plot(daily_common.index, daily_common.values, label=f"Same {common.shape[1]} stations",
            color=PALETTE["series"][1])
    ax.axvline(60, color=PALETTE["ink_soft"], ls="--")
    ax.set(xlabel="Day", ylabel="AQI", title="AQI at consistent stations does not show the claimed drop")
    ax.legend()
    save(fig, "A03_honest.png", "Source: synthetic CDB601220 AQI data; common stations only.")
    return ("Claim: the AQI fell by 32%. Decoy: the axis is not truncated. Mechanism: "
            "the reporting network changes and the all-station mean mixes stations whose identities change "
            "across day 61. Redesign: retain only stations present throughout.")


def case4():
    df = pd.read_csv(ROOT / "data/case04_quartet_depts.csv")
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex=True, sharey=True)
    for ax, (name, g) in zip(axes.flat, df.groupby("department")):
        ax.scatter(g.study_hours_per_week, g.final_score_out_of_20)
        m, b = np.polyfit(g.study_hours_per_week, g.final_score_out_of_20, 1)
        xx = np.array([g.study_hours_per_week.min(), g.study_hours_per_week.max()])
        ax.plot(xx, m*xx+b, color=PALETTE["series"][1])
        ax.set_title(name)
    fig.supxlabel("Study hours per week")
    fig.supylabel("Final score / 20")
    fig.suptitle("Same r, markedly different patterns")
    save(fig, "A04_honest.png", "Source: synthetic CDB601220 department data.")
    rows = []
    for name, g in df.groupby("department"):
        rows.append([name, len(g), g.study_hours_per_week.mean(),
                     g.final_score_out_of_20.mean(), g.study_hours_per_week.std(ddof=0),
                     g.final_score_out_of_20.std(ddof=0),
                     g.study_hours_per_week.corr(g.final_score_out_of_20),
                     np.polyfit(g.study_hours_per_week, g.final_score_out_of_20, 1)[0]])
    pd.DataFrame(rows, columns=["department", "n", "mean_x", "mean_y", "sd_x", "sd_y", "r", "slope"]).to_csv(
        OUT / "A04_summary.csv", index=False)
    fig, ax = plt.subplots()
    ax.axis("off")
    ax.table(cellText=np.round(pd.DataFrame(rows).iloc[:, 1:].values, 3),
             colLabels=["n", "mean_x", "mean_y", "sd_x", "sd_y", "r", "slope"],
             rowLabels=[r[0] for r in rows], loc="center")
    ax.set_title("Identical summary statistics hide unlike point clouds")
    save(fig, "A04_published.png", "Source: synthetic CDB601220 department data.")
    return ("Claim: departments are identical. Decoy: the matching summary statistics are arithmetically correct. "
            "Mechanism: summary moments omit geometry; one department is nearly vertical and one contains a "
            "high-leverage point. Redesign: plot the four point clouds.")


def case5():
    df = pd.read_csv(ROOT / "data/case05_same_stats_shapes.csv")
    fig, axes = plt.subplots(1, 5, figsize=(15, 3), sharex=True, sharey=True)
    for ax, (name, g) in zip(axes, df.groupby("shape_name")):
        ax.scatter(g.hours_on_platform, g.assessment_score, s=10, alpha=.7)
        ax.set_title(name)
    fig.supxlabel("Hours")
    fig.supylabel("Assessment score")
    fig.suptitle("Five different geometries despite matched summary statistics")
    save(fig, "A05_honest.png", "Source: synthetic CDB601220 learning-platform cohorts.")

    rows = []
    for name, g in df.groupby("shape_name"):
        rows.append([name, len(g), g.hours_on_platform.mean(), g.assessment_score.mean(),
                     g.hours_on_platform.std(ddof=0), g.assessment_score.std(ddof=0),
                     g.hours_on_platform.corr(g.assessment_score),
                     np.polyfit(g.hours_on_platform, g.assessment_score, 1)[0]])
    pd.DataFrame(rows, columns=["shape", "n", "mean_x", "mean_y", "sd_x", "sd_y", "r", "slope"]).to_csv(
        OUT / "A05_summary.csv", index=False)
    fig, ax = plt.subplots()
    ax.axis("off")
    ax.table(cellText=np.round(pd.DataFrame(rows).iloc[:, 1:].values, 3),
             colLabels=["n", "mean_x", "mean_y", "sd_x", "sd_y", "r", "slope"],
             rowLabels=[r[0] for r in rows], loc="center")
    ax.set_title("Matching moments do not determine the joint distribution")
    save(fig, "A05_published.png", "Source: synthetic CDB601220 learning-platform cohorts.")
    return ("Claim: the cohorts have one joint distribution. Decoy: all moments match exactly. "
            "Mechanism: means, SDs and r do not constrain shape. Redesign: plot each cohort as a scatter.")


def case6():
    df = pd.read_csv(ROOT / "data/case06_sensor_matrix.csv")
    nums = df.select_dtypes("number")
    co = nums.corr()
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(co, cmap="Reds", annot=True, fmt=".2f", ax=ax)
    ax.set_title("Naive: red heatmap conflates signs and derived measures")
    save(fig, "A06_published.png", "Source: synthetic CDB601220 sensor cohort.")

    keep = ["systolic", "diastolic", "resting_hr", "vo2max", "sleep_hours",
            "step_count", "hydration_index", "cortisol_pm", "hba1c",
            "creatinine", "age_years"]
    co = df[keep].corr()
    mask = np.triu(np.ones_like(co, dtype=bool), k=1)
    fig, ax = plt.subplots(figsize=(9, 7))
    sns.heatmap(co, mask=mask, cmap="RdBu_r", vmin=-1, vmax=1, center=0,
                annot=True, fmt=".2f", ax=ax)
    ax.set_title("Signed lower-triangle correlations; MAP and probes omitted")
    save(fig, "A06_honest.png", "Source: synthetic CDB601220 sensor cohort.")
    r_all = df.creatinine.corr(df.hba1c)
    sens = df.loc[df.creatinine < 500]
    r_sens = sens.creatinine.corr(sens.hba1c)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].scatter(df.creatinine, df.hba1c)
    axes[0].scatter(df.loc[df.creatinine >= 500, "creatinine"],
                    df.loc[df.creatinine >= 500, "hba1c"], color=PALETTE["series"][1],
                    label="Influential observation")
    axes[0].legend()
    axes[0].set(xlabel="Creatinine", ylabel="HbA1c",
                title=f"All observations: r = {r_all:.3f}")
    axes[1].scatter(sens.creatinine, sens.hba1c, alpha=.6)
    axes[1].set(xlabel="Creatinine", ylabel="HbA1c",
                title=f"Sensitivity analysis: r = {r_sens:.3f}")
    fig.suptitle("One extreme observation drives the apparent association")
    save(fig, "A06_influence_sensitivity.png", "Source: synthetic CDB601220 sensor cohort.")
    return (f"Claim: creatinine tracks HbA1c. Decoy: the 0.77 correlation is real for the full file, "
            f"but one extreme observation drives it (r changes from {r_all:.3f} to {r_sens:.3f} after "
            "removal). Mechanism: an influential point plus an indiscriminate all-numeric heatmap. "
            "Redesign: sensitivity plot and signed lower-triangle correlation matrix.")


def case7():
    df = pd.read_csv(ROOT / "data/case07_dual_axis_series.csv")
    fig, ax = plt.subplots()
    ax2 = ax.twinx()
    ax.plot(df.month, df.revenue_pkr_m, color=PALETTE["series"][0], marker="o")
    ax2.plot(df.month, df.cost_pkr_m, color=PALETTE["series"][1], marker="s")
    ax.set_ylim(50, 80); ax2.set_ylim(40, 56)
    ax.set(ylabel="Revenue (PKR m)", title="ShaheenGo ran at a loss until May")
    ax2.set(ylabel="Cost (PKR m)")
    save(fig, "A07_published.png", "Source: synthetic CDB601220 revenue/cost series.")

    fig, ax = plt.subplots()
    ax.plot(df.month, df.revenue_pkr_m, color=PALETTE["series"][0], marker="o", label="Revenue")
    ax.plot(df.month, df.cost_pkr_m, color=PALETTE["series"][1], marker="s", label="Cost")
    ax.set(ylabel="PKR million, common scale", title="Revenue exceeds cost in all six months")
    ax.set_ylim(0)
    ax.legend()
    save(fig, "A07_honest.png", "Source: synthetic CDB601220 revenue/cost series; common scale.")
    return ("Claim: ShaheenGo ran at a loss until May. Decoy: the plotted values are not wrong. "
            "Mechanism: two independent axes magnify visual separation despite a common unit. "
            "Redesign: use one common scale; revenue exceeds cost in all six months.")


def case8():
    df = pd.read_csv(ROOT / "data/vitals_10k.csv")
    fig, axes = plt.subplots(1, 3, figsize=(12, 3))
    for ax, bins in zip(axes, [3, 45, 400]):
        ax.hist(df.systolic, bins=bins)
        ax.set_title(f"{bins} bins")
        ax.set(xlabel="Systolic BP (mmHg)", ylabel="Patients")
    fig.suptitle("Same 10,000 systolic readings, three bin widths")
    save(fig, "A08_published.png", "Source: synthetic CDB601220 vitals; n=10,000.")

    fig, ax = plt.subplots()
    ax.hist(df.systolic, bins=np.arange(90, 205, 5), color=PALETTE["series"][0])
    ax.set(xlabel="Systolic BP (mmHg)", ylabel="Patients / 5 mmHg",
           title="A declared 5-mmHg bin width reveals two pressure groups")
    save(fig, "A08_honest.png", "Source: synthetic CDB601220 vitals; 5-mmHg bins.")
    return ("Claim: three bin widths reveal three distributions. Decoy: sample size is identical "
            "(n=10,000). Mechanism: bin count controls which structure is visible and 400 bins amplifies "
            "sampling noise. Redesign: declare a 5-mmHg bin width and test sensitivity.")


def case9():
    df = pd.read_csv(ROOT / "data/vitals_10k.csv")
    fig, ax = plt.subplots()
    ax.hist(df.spo2, bins=np.arange(80, 102, 1), color=PALETTE["series"][0])
    ax.axvline(100, color=PALETTE["highlight"], ls="--")
    ax.set(xlabel="Measured SpO2 (%)", ylabel="Patients",
           title="No recorded saturation exceeds 100%")
    save(fig, "A09_honest.png", "Source: synthetic CDB601220 vitals; n=10,000.")

    fig, ax = plt.subplots()
    sns.kdeplot(df.spo2, ax=ax, bw_adjust=1, cut=3)
    ax.axvline(100, color=PALETTE["highlight"], ls="--")
    ax.set(xlim=(80, 108), xlabel="Oxygen saturation (%)",
           title="Gaussian KDE leaks beyond the physical ceiling")
    save(fig, "A09_published.png", "Source: synthetic CDB601220 vitals; default bandwidth, cut=3.")
    return ("Claim: 4.4% of density sits above 100%. Decoy: the data maximum is 100, so no observed "
            "value exceeds the ceiling. Mechanism: Gaussian KDE has infinite support and leaks beyond "
            "the physical boundary. Redesign: use a bounded histogram or bounded density estimate.")


def main():
    findings = [case1(), case2(), case3(), case4(), case5(), case6(), case7(), case8(), case9()]
    pages = [("1", findings[0]), ("2", findings[1]), ("3", findings[2]), ("4", findings[3]),
             ("5", findings[4]), ("6", findings[5]), ("7", findings[6]), ("8", findings[7]),
             ("9", findings[8])]
    with PdfPages(ROOT / "partA_diagnosis.pdf") as pdf:
        for i, (n, finding) in enumerate(pages, 1):
            fig, axes = plt.subplots(1, 2, figsize=(11, 4))
            pub = OUT / f"A{i:02d}_published.png"
            hon = OUT / f"A{i:02d}_honest.png"
            for ax, path in zip(axes, [pub, hon]):
                ax.imshow(plt.imread(path))
                ax.axis("off")
            fig.suptitle(f"Case {n}: Abdullah's diagnosis", fontsize=14)
            fig.text(0.02, 0.03, finding, fontsize=9, wrap=True)
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)
    print("Part A outputs saved.")


if __name__ == "__main__":
    main()
