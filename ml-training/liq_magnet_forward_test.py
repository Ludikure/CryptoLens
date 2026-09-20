#!/usr/bin/env python3
"""
Are PROJECTED liquidation clusters magnets? Same question as liq_magnet_test.py, but the labels come
from the OI-derived forward map (the Coinglass-style projection) instead of the observed archive —
the version of the claim that has a mechanism behind it (those are future involuntary orders).

Pre-declared in docs/research/liquidation-magnet.md (addendum, committed BEFORE this ran).

Run:  python3 liq_magnet_forward_test.py [data_dir]
"""
import os
import sys
import numpy as np
import pandas as pd

import liq_heatmap as LH                      # cluster_states(): the forward map
import liq_magnet_test as LM                  # report_all(): identical scoring, strata, CIs, bars

DIR = LH.DIR
CACHE = '/private/tmp/claude-501/-Volumes-External-CryptoLens/7f388274-5c30-4497-8aec-1dbdce36cf85/scratchpad/magnet_fwd_cands.csv'
BUCKET = LM.BUCKET
NEAR, FAR = LM.NEAR, LM.FAR
LOOKBACK_H, STEP_H, WINDOWS = LM.LOOKBACK_H, LM.STEP_H, LM.WINDOWS


def main():
    if os.path.exists(CACHE):
        D = pd.read_csv(CACHE)
        print(f'candidate frame loaded from cache: {len(D):,} rows')
        return LM.report_all(D)

    oi = pd.read_csv(f'{DIR}/oi.csv').sort_values(['symbol', 'timestamp'])
    lq = pd.read_csv(f'{DIR}/liq.csv'); k = pd.read_csv(f'{DIR}/k1h.csv')
    lq['t'] = lq['ts'] // 1000; k['t'] = k['timestamp'] // 1000
    k = k.sort_values(['symbol', 't'])
    t0, t1 = int(lq['t'].min()), int(lq['t'].max())      # same window as the observed test
    print(f"window {pd.to_datetime(t0, unit='s'):%Y-%m-%d} → {pd.to_datetime(t1, unit='s'):%Y-%m-%d}  "
          f"{oi.symbol.nunique()} symbols, labels from the OI-derived forward map")

    lo_b = int(np.ceil(np.log(1 + NEAR) / BUCKET))
    hi_b = int(np.floor(np.log(1 + FAR) / BUCKET))
    grid = [b for b in range(-hi_b, hi_b + 1) if lo_b <= abs(b) <= hi_b]   # every bucket in the band
    stamps = list(range(t0 + LOOKBACK_H * 3600, t1 - max(WINDOWS) * 3600, STEP_H * 3600))

    rows = []
    for sym in sorted(oi.symbol.unique()):
        o = oi[oi.symbol == sym].reset_index(drop=True)
        K = k[k.symbol == sym]
        kt = K['t'].to_numpy(); kh = K['high'].to_numpy(float); kl = K['low'].to_numpy(float)
        states = LH.cluster_states(o, stamps)            # projected clusters live at each stamp
        for T in stamps:
            if T not in states:
                continue
            P, N, ref = states[T]
            if not len(P):
                continue
            # occupancy over the trailing week (0 for a bucket price has not traded — kept as a stratum)
            m = (kt >= T - LOOKBACK_H * 3600) & (kt < T)
            if m.sum() < 100:
                continue
            occ = {}
            for h_, l_ in zip(kh[m], kl[m]):
                b0, b1 = int(LM.bidx(l_, ref)), int(LM.bidx(h_, ref))
                if b1 < b0:
                    continue
                share = 1.0 / (b1 - b0 + 1)
                for b in range(b0, b1 + 1):
                    occ[b] = occ.get(b, 0.0) + share
            est = {}
            for b, v in zip(LM.bidx(P, ref), N):
                est[int(b)] = est.get(int(b), 0.0) + float(v)
            u = np.array([est.get(b, 0.0) for b in grid])
            if not (u > 0).any():
                continue
            r = pd.Series(u).rank(pct=True, method='average').to_numpy()
            hot = np.where(r >= 0.9, 1, np.where(r <= 0.5, 0, -1))
            fut = {w: (kt >= T) & (kt < T + w * 3600) for w in WINDOWS}
            for b, uu, hh in zip(grid, u, hot):
                if hh < 0:
                    continue
                rec = dict(symbol=sym, T=T, bucket=b, dist=abs(b) * BUCKET, above=int(b > 0),
                           hot=int(hh), usd=uu, hours=occ.get(b, 0.0),
                           day=pd.to_datetime(T, unit='s').date(),
                           week=pd.to_datetime(T, unit='s').strftime('%G-W%V'))
                for w in WINDOWS:
                    f = fut[w]
                    rec[f'reach{w}'] = int(LM.touched(kh[f], kl[f], b, ref)) if f.any() else np.nan
                rows.append(rec)
        print(f'  {sym}', file=sys.stderr, flush=True)

    D = pd.DataFrame(rows).dropna(subset=[f'reach{w}' for w in WINDOWS])
    D.to_csv(CACHE, index=False)
    return LM.report_all(D)


if __name__ == '__main__':
    main()
