#!/usr/bin/env python3
"""Coverage of the large-transfer series against Coin Metrics' daily exchange flows (flows only; the
Coin Metrics price column is never read).  Inputs: daily_totals.csv (whale_events.py) and
cm_flows_btc.csv (Coin Metrics community API, FlowInExNtv / FlowOutExNtv / SplyExNtv).

Reports, per direction: Pearson correlation of daily levels, of log levels, of 7-day sums and of day-on-day
changes; and our share of Coin Metrics' total by year, for (a) every classified flow in the extract
(transactions moving >= 99 BTC, any output >= 0.1 BTC) and (b) events >= 100 / 500 / 1,000 BTC.
"""
import json, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "flow_data", "ext", "whale")


def corr(a, b):
    m = np.isfinite(a) & np.isfinite(b)
    return float(np.corrcoef(a[m], b[m])[0, 1]) if m.sum() > 30 else None


def main():
    ours = pd.read_csv(os.path.join(W, "daily_totals.csv"), parse_dates=["date"]).set_index("date")
    cm = pd.read_csv(os.path.join(W, "cm_flows_btc.csv"), usecols=["date", "FlowInExNtv", "FlowOutExNtv", "SplyExNtv"],
                     parse_dates=["date"]).set_index("date")
    df = cm.join(ours, how="left").fillna(0.0)
    df = df[(df.index >= "2020-01-01") & (df.index <= "2026-12-06")]
    res = {}
    for d, cmcol in (("in", "FlowInExNtv"), ("out", "FlowOutExNtv")):
        r = {}
        for mode in ("full", "pit"):
            for col in [f"{mode}_{d}_all"] + [f"{mode}_{d}_ge{t}" for t in (100, 500, 1000)]:
                x, y = df[col].to_numpy(), df[cmcol].to_numpy()
                lx, ly = np.log1p(x), np.log1p(y)
                x7, y7 = df[col].rolling(7).sum().to_numpy(), df[cmcol].rolling(7).sum().to_numpy()
                share = (df.groupby(df.index.year)[col].sum() / df.groupby(df.index.year)[cmcol].sum()).round(3).to_dict()
                r[col] = dict(corr_level=corr(x, y), corr_log=corr(lx, ly), corr_7d=corr(x7, y7),
                              corr_diff=corr(np.diff(x), np.diff(y)), share_of_cm_by_year=share,
                              share_of_cm_total=float(df[col].sum() / df[cmcol].sum()))
        res[d] = r
    # net flow comparison
    for mode in ("full", "pit"):
        on = (df[f"{mode}_in_all"] - df[f"{mode}_out_all"]).to_numpy()
        cn = (df.FlowInExNtv - df.FlowOutExNtv).to_numpy()
        res[f"net_{mode}"] = dict(corr_level=corr(on, cn), corr_7d=corr(pd.Series(on).rolling(7).sum().to_numpy(),
                                                                     pd.Series(cn).rolling(7).sum().to_numpy()))
    res["cm_year_totals"] = {d: df.groupby(df.index.year)[c].sum().round(0).to_dict() for d, c in (("in", "FlowInExNtv"), ("out", "FlowOutExNtv"))}
    res["internal_and_cross_by_year"] = {c: df.groupby(df.index.year)[c].sum().round(0).to_dict() for c in ("full_internal", "full_cross")}
    res["cm_supply_latest"] = {str(df.index[-1].date()): float(df.SplyExNtv.iloc[-1])}
    json.dump(res, open(os.path.join(W, "coverage_summary.json"), "w"), indent=1, default=str)
    for d in ("in", "out"):
        print(d)
        for col, v in res[d].items():
            print(f"  {col:<16} corr lvl {v['corr_level']:.3f} log {v['corr_log']:.3f} 7d {v['corr_7d']:.3f} diff {v['corr_diff']:.3f}"
                  f"  share {v['share_of_cm_total']:.3f}  by yr {v['share_of_cm_by_year']}")
    print({k: res[k] for k in ("net_full", "net_pit", "cm_year_totals", "internal_and_cross_by_year", "cm_supply_latest")})


if __name__ == "__main__":
    main()
