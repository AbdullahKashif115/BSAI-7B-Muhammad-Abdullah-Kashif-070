"""Compute all five Part B decisions and print auditable numbers."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
sys.path.insert(0, str(HERE))
import geolib


def main():
    health = pd.read_csv(DATA / "health_indicators.csv")
    dense = pd.read_csv(DATA / "scatter_dense.csv")
    small = pd.read_csv(DATA / "smallarea_cases.csv")
    district = pd.read_csv(DATA / "district_health.csv")
    feats = geolib.read_geojson(DATA / "districts.geojson")

    print("Abdullah (070)")
    print("\nB1 size range")
    lo, hi = 8.0, 353.4
    diameter_ratio = np.sqrt(hi / lo)
    print(f"selected sizes=(lo={lo}, hi={hi}) million; diameter ratio={diameter_ratio:.2f}")
    print("area scaling: s = max_pt * pop_m / pop_m.max(); radius is sqrt(s)")

    print("\nB2 overplotting")
    import matplotlib.pyplot as plt
    from scipy.stats import gaussian_kde
    fig, axes = plt.subplots(2, 2, figsize=(10, 8))
    alpha = .08
    gridsize = 45
    axes[0, 0].scatter(dense.x, dense.y, s=8, alpha=1)
    axes[0, 1].scatter(dense.x, dense.y, s=8, alpha=alpha)
    axes[1, 0].hexbin(dense.x, dense.y, gridsize=gridsize, cmap="Blues")
    kde = gaussian_kde(np.vstack([dense.x, dense.y]))
    grid = np.linspace(dense[["x", "y"]].min().min(),
                       dense[["x", "y"]].max().max(), 120)
    xx, yy = np.meshgrid(grid, grid)
    axes[1, 1].contourf(xx, yy, kde(np.vstack([xx.ravel(), yy.ravel()])).reshape(xx.shape),
                        levels=12, cmap="Blues")
    labels = ["opaque", f"transparent alpha={alpha}", f"hexbin gridsize={gridsize}",
              f"KDE-style hexbin gridsize={gridsize}"]
    for ax, label in zip(axes.ravel(), labels):
        ax.set_title(label)
    fig.suptitle("Abdullah (070) | 800-point cluster at (3.1,3.0)")
    fig.savefig(HERE / "partB_overplotting.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("opaque=no; transparent=no; hexbin=yes; 2-D KDE=yes")
    print("publish=hexbin because it preserves density and declares gridsize")

    print("\nB3 scaling and PCA")
    cols = ["gdp_pc", "healthcare_access", "urban_pct", "median_age",
            "cases_per_100k"]
    for how in ("minmax", "zscore", "rank"):
        scaled = geolib.scale_frame(health, cols, how)
        print(how, "gdp_pc:",
              f"min={scaled.gdp_pc.min():.3f}",
              f"median={scaled.gdp_pc.median():.3f}",
              f"max={scaled.gdp_pc.max():.3f}")
    std = geolib.scale_frame(health, cols, "zscore")
    pca = PCA(n_components=2).fit(std)
    print("PCA explained variance ratio:", pca.explained_variance_ratio_)
    print("two-axis information retained:",
          f"{pca.explained_variance_ratio_.sum():.4f}; missing="
          f"{1-pca.explained_variance_ratio_.sum():.4f}")

    print("\nB4 area and projection")
    spherical = np.array([geolib.polygon_area_km2(f["ring"]) for f in feats])
    raw = np.array([abs(np.trapz([p[1] for p in f["ring"]],
                                 [p[0] for p in f["ring"]])) for f in feats])
    northern = np.argsort([f["ring"][0][1] for f in feats])[-4:]
    print("four northernmost share spherical:",
          f"{spherical[northern].sum()/spherical.sum():.6f}")
    print("four northernmost share raw lon/lat:",
          f"{raw[northern].sum()/raw.sum():.6f}")
    distortion = np.abs(spherical / spherical.sum() -
                        raw / raw.sum())
    print("most distorted district:", feats[int(distortion.argmax())]["code"],
          f"absolute share difference={distortion.max():.6f}")
    merc = np.array([
        abs(np.trapz(
            geolib.mercator_xy(
                [p[0] for p in f["ring"]], [p[1] for p in f["ring"]]
            )[1],
            geolib.mercator_xy(
                [p[0] for p in f["ring"]], [p[1] for p in f["ring"]]
            )[0]
        ))
        for f in feats
    ])
    print("Mercator area inflation factor:",
          f"{merc.sum()/spherical.sum():.3f}")

    print("\nB5 small-area stability")
    small["rate"] = small.cases / small.population * 100000
    pooled = small.cases.sum() / small.population.sum() * 100000
    pop = small.population.to_numpy(dtype=float)
    lam = pooled / 100000 * pop
    lo = np.maximum(lam - 1.96 * np.sqrt(lam), 0) / pop * 100000
    hi = (lam + 1.96 * np.sqrt(lam)) / pop * 100000
    merged = small.assign(lo=lo, hi=hi)
    outside = ((merged.rate < merged.lo) | (merged.rate > merged.hi)).sum()
    print("pooled rate:", pooled)
    print("units outside 95% Poisson limits:", outside)
    print("U32:", merged.loc[merged.unit == "U32", ["cases", "population", "rate"]].to_dict("records"))
    # Lower population needed for 9 vs 18 rate discrimination, solving 95% limits.
    candidates = np.arange(1000, 5000001, 1000)
    l = geolib.funnel_limits(candidates, 9)
    h = geolib.funnel_limits(candidates, 18)
    feasible = np.where(h.lo.to_numpy() > l.hi.to_numpy())[0]
    minimum = int(candidates[feasible[0]]) if len(feasible) else None
    print("minimum population to distinguish 9 vs 18 at all:", minimum)

    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    lim = geolib.funnel_limits(small.population, pooled)
    ax.scatter(small.population, small.rate, color="#0072B2", s=18)
    ax.plot(lim.population, lim.lo, color="#9AA7B4", ls="--")
    ax.plot(lim.population, lim.hi, color="#9AA7B4", ls="--")
    ax.axhline(pooled, color="#D55E00", ls="--")
    ax.set(xscale="log", xlabel="Population", ylabel="Cases per 100,000",
           title="Abdullah (070) | 95% Poisson funnel")
    fig.savefig(HERE / "partB_funnel.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
