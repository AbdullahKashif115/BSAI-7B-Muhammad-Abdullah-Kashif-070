from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.tsa.seasonal import seasonal_decompose

import tslib
from partD_figure import clean_sessions


BASE = Path(__file__).resolve().parent


def main():
    _, s = clean_sessions()
    s = s.dropna()
    print("Abdullah (070) — Part B")
    print("Window report")
    print(tslib.window_report(s, (7, 28, 91), center=True).to_string(index=False))

    print("\nThree smoothers on 2024-11-29")
    point = pd.Timestamp("2024-11-29")
    window = s.loc[:point].tail(14)
    print("raw", s.loc[point], "fortnight median", window.median())
    print("centred mean", s.rolling(14, center=True).mean().loc[point])
    print("centred median", s.rolling(14, center=True).median().loc[point])
    print("EWMA", s.ewm(span=14, adjust=False).mean().loc[point])

    print("\nDecomposition period=7")
    dec7 = seasonal_decompose(s, model="additive", period=7, extrapolate_trend="freq")
    amp7 = float(dec7.seasonal.max() - dec7.seasonal.min())
    print("weekly seasonal peak-to-trough", amp7)
    print("largest residual", dec7.resid.abs().idxmax(), dec7.resid.abs().max())
    try:
        dec365 = seasonal_decompose(
            s, model="additive", period=365, extrapolate_trend="period"
        )
        print("period=365 largest residual", dec365.resid.abs().idxmax())
        print("period=365 seasonal range", dec365.seasonal.max() - dec365.seasonal.min())
    except ValueError as exc:
        print("period=365 cannot run:", exc)
        print("The cleaned series has", len(s), "observations; 730 are required.")

    print("\nTrailing lag")
    print(tslib.lag_at_turn(s, 31, how="min"))

    print("\nWindow/start-month sensitivity")
    rises = falls = 0
    months = pd.date_range(s.index.min().to_period("M").to_timestamp(),
                           periods=12, freq="MS")
    for start in months:
        subset = s.loc[s.index >= start]
        if len(subset) < 91:
            continue
        for wnd in (7, 14, 28, 56, 91):
            smooth = subset.rolling(wnd, center=True, min_periods=max(2, wnd // 2)).mean().dropna()
            x = np.arange(len(smooth))
            slope = np.polyfit(x, smooth.to_numpy(), 1)[0]
            rises += slope > 0
            falls += slope < 0
    print("rising", rises, "falling", falls)


if __name__ == "__main__":
    main()
