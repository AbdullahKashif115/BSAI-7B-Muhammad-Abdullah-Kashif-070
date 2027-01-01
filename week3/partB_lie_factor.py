from pathlib import Path

import pandas as pd

from vizlib import lie_factor, lie_verdict

ROOT = Path(__file__).resolve().parent


def main():
    df = pd.read_csv(ROOT / "data/case07_lie_factor.csv")
    rows = []
    for _, r in df.iterrows():
        lf, data_effect, graphic_effect = lie_factor(
            r.value_start, r.value_end, r.ink_start, r.ink_end,
            int(r.ink_dimension))
        rows.append([r.chart_id, r.subject, data_effect, graphic_effect, lf,
                     lie_verdict(lf), r.ink_dimension])
    audit = pd.DataFrame(rows, columns=["chart", "subject", "data_effect",
                                        "graphic_effect", "lie_factor", "verdict",
                                        "ink_dimension"])
    audit.to_csv(ROOT / "partB_audit.csv", index=False)
    print(audit.to_string(index=False))
    print("\nExactly one honest chart: C.")
    print("A exaggerates by a truncated baseline; B and E square/cube length into area; "
          "D understates a 50% rise by encoding only 12.5% ink.")
    print("A is area? No; A uses length. B and E need ink_dimension=2.")
    print("D is below 1, understating the change; the publisher benefits by making the change look smaller.")
    print("\nChart F: Lie Factor cannot be computed from a dual-axis chart because the formula "
          "requires a common, meaningful visual scale and a single encoding. The common-scale data "
          "shows revenue exceeds cost in every month.")


if __name__ == "__main__":
    main()
