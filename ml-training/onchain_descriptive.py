#!/usr/bin/env python3
"""G10 - hash ribbons and MVRV, descriptive only (Coin Metrics community data). Pre-declared in
docs/research/canon-remainder.md (ba10911)."""
import numpy as np
import pandas as pd

d = pd.read_csv('flow_data/ext/cm_btc_daily.csv'); d['time'] = pd.to_datetime(d.time, utc=True).dt.tz_localize(None)
d = d.dropna(subset=['PriceUSD']).reset_index(drop=True)
d['hr30'] = d.HashRate.rolling(30).mean(); d['hr60'] = d.HashRate.rolling(60).mean()
below = d.hr30 < d.hr60
d['ribbon_buy'] = (~below) & below.shift(1).fillna(False) & (below.rolling(60).sum() >= 5)   # 30D recrosses above 60D after a capitulation of >= 5 days
for k in (30, 90, 180, 365):
    d[f'f{k}'] = (d.PriceUSD.shift(-k) / d.PriceUSD - 1) * 100
print('G10 - ON-CHAIN CYCLE INDICATORS (descriptive; counted, not judged). Coin Metrics community daily, BTC')
print(f"  data {d.time.min().date()} -> {d.time.max().date()}, {len(d):,} days")
sig = d[d.ribbon_buy & (d.time >= '2017-01-01')]
print(f"\n  HASH RIBBONS buy (30D hash-rate SMA recrosses above 60D after >= 5 days below): {len(sig)} signals since 2017")
print(f"  {'date':<12}{'price':>10}{'+30d':>8}{'+90d':>8}{'+180d':>8}{'+365d':>8}")
for _, r in sig.iterrows(): print(f"  {r.time.date()!s:<12}{r.PriceUSD:>10.0f}{r.f30:>+8.1f}{r.f90:>+8.1f}{r.f180:>+8.1f}{r.f365:>+8.1f}")
base = d[(d.time >= '2017-01-01')]
print(f"  mean after a signal: +30d {sig.f30.mean():+.1f}%  +90d {sig.f90.mean():+.1f}%  +180d {sig.f180.mean():+.1f}%  +365d {sig.f365.mean():+.1f}%   | all days since 2017: {base.f30.mean():+.1f} / {base.f90.mean():+.1f} / {base.f180.mean():+.1f} / {base.f365.mean():+.1f}%")
print(f"  P(+180d > 0) after a signal {(sig.f180 > 0).mean():.2f} (n {sig.f180.notna().sum()}) vs all days {(base.f180 > 0).mean():.2f}")
m = d.dropna(subset=['CapMVRVCur'])
for lab, mask in (('MVRV < 1 (undervalued)', m.CapMVRVCur < 1), ('MVRV > 3 (overheated)', m.CapMVRVCur > 3)):
    g = m[mask & (m.time >= '2017-01-01')]
    mk = mask.to_numpy(); eps = int(((mk[1:]) & (~mk[:-1])).sum())        # episode starts
    print(f"\n  {lab}: {len(g):,} days in ~{int(eps)} episodes since 2017; forward returns mean +30d {g.f30.mean():+.1f}%  +90d {g.f90.mean():+.1f}%  +180d {g.f180.mean():+.1f}%  +365d {g.f365.mean():+.1f}%;  P(+180d>0) {(g.f180 > 0).mean():.2f}")
cur = d.iloc[-1]; print(f"\n  latest: {cur.time.date()} MVRV {cur.CapMVRVCur:.2f}, hash 30D/60D {cur.hr30 / cur.hr60:.3f}")
