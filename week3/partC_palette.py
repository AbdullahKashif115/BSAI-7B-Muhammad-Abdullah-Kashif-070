from pathlib import Path

import matplotlib.pyplot as plt

from vizlib import PALETTE, simulate_cvd, style_defaults, verdict, worst_pair

ROOT = Path(__file__).resolve().parent
style_defaults()
MY = ["#1F77B4", "#FF7F0E", "#2CA02C", "#D62728"]
COURSE = PALETTE["series"] + [PALETTE["series_4th"]]
KINDS = ["normal", "deutan", "protan", "tritan"]


def main():
    fig, axes = plt.subplots(2, 4, figsize=(12, 4))
    for row, (pal, label) in enumerate([(MY, "Matplotlib tab10, first four"),
                                         (COURSE, "Course palette + fourth slot")]):
        for col, kind in enumerate(KINDS):
            shown = pal if kind == "normal" else simulate_cvd(pal, kind)
            ax = axes[row, col]
            for i, c in enumerate(shown):
                ax.add_patch(plt.Rectangle((i, 0), .92, 1, color=c))
            ax.set(xlim=(-.1, len(pal)), ylim=(-.1, 1.2), title=kind)
            ax.axis("off")
        axes[row, 0].text(-.2, 1.35, label, transform=axes[row, 0].transAxes,
                          fontsize=10, fontweight="bold")
    fig.suptitle("Abdullah: palette CVD audit")
    fig.savefig(ROOT / "partC_palette.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    for label, pal in [("My palette", MY), ("Course palette", COURSE)]:
        print(label)
        for kind in KINDS:
            i, j, a, b, d = worst_pair(pal, kind)
            print(kind, i, j, a, b, f"delta E={d:.2f}", verdict(d))
    print("\nRule: at most three categories should be encoded by hue; with more categories "
          "add direct labels or facets and repeat a small number of shapes.")


if __name__ == "__main__":
    main()
