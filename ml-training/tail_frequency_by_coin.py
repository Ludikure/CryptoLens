#!/usr/bin/env python3
"""
Descriptive tables for the book (chapters 24 and 27): how often big moves happen on BTC, ETH, SOL, XRP, and what
follows a >= 3-ATR 4H up bar. No hypothesis is tested here; nothing is judged. Development period only (<= 2025-12-28).

  A. hourly klines (vision_backfill/klines_long), 2020-01 -> 2025-12, BTC/ETH/SOL/XRP: calendar weeks (Mon-Sun UTC, from
     daily closes) with a return beyond each threshold, per year; rolling 3-day moves on daily closes collapsed into episodes
     (consecutive qualifying days = one); mean ATR(14) on 4H bars as % of the close.
  B. after a 4H close >= +3 ATR on the 77-symbol csv_exports_v14 universe (the conditional-direction-search S3 state,
     reproduced from price and atrPercent): distribution of fwdReturn24H / fwdReturn72H, with the >= +30% / <= -30% tails.
  C. the same event on the 24 hourly symbols, per coin (descriptive).
"""
import glob, os
import numpy as np, pandas as pd

KL = 'vision_backfill/klines_long'; END = pd.Timestamp('2025-12-28')
COINS = ['BTC', 'ETH', 'SOL', 'XRP']


def hourly(sym):
    p = pd.read_csv(f'{KL}/{sym}USDT.csv').sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
    p['t'] = pd.to_datetime(p.ts, unit='s'); return p[p.t <= END + pd.Timedelta(days=7)].reset_index(drop=True)


def bars4h(p):
    g = p.groupby(p.ts // 14400).agg(ts=('ts', 'min'), open=('open', 'first'), high=('high', 'max'), low=('low', 'min'), close=('close', 'last'), n=('ts', 'size'))
    return g[g.n == 4].reset_index(drop=True)


def atr14(b):
    tr = pd.concat([b.high - b.low, (b.high - b.close.shift()).abs(), (b.low - b.close.shift()).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()


def episodes(mask):
    m = mask.to_numpy(bool); return int((m[1:] & ~m[:-1]).sum() + m[0])


def main():
    print('TAIL FREQUENCY BY COIN — descriptive, 2020-01 -> 2025-12 (development only)')
    rows = {}
    for c in COINS:
        p = hourly(c)
        d = p.groupby(p.ts // 86400).agg(close=('close', 'last'), n=('ts', 'size')); d = d[d.n >= 20]
        d.index = pd.to_datetime(d.index * 86400, unit='s'); d = d[d.index <= END]
        years = (d.index.max() - d.index.min()).days / 365.25
        wr = d.close.resample('W-SUN').last().dropna().pct_change().dropna(); r3 = d.close.pct_change(3)
        r = {f'weeks >= +{int(t * 100)}%': (wr >= t).sum() / years for t in (0.10, 0.20, 0.30, 0.50)}
        r['weeks <= -30%'] = (wr <= -0.30).sum() / years
        r['3-day >= +30% (episodes)'] = episodes(r3 >= 0.30) / years; r['3-day <= -30% (episodes)'] = episodes(r3 <= -0.30) / years
        r['best week %'] = wr.max() * 100; r['worst week %'] = wr.min() * 100
        b = bars4h(p); b['atr'] = atr14(b); bd = b[pd.to_datetime(b.ts, unit='s') <= END]
        r['ATR(14) 4H, % of price'] = (bd.atr / bd.close).mean() * 100
        r['weeks'] = len(wr); r['years'] = years; rows[c] = r
    print('\n  A. calendar weeks per year beyond each threshold (Mon-Sun UTC, daily closes); 3-day moves as episodes per year')
    print(pd.DataFrame(rows).round(2).to_string())
    print('\n  B. after a 4H close >= +3 ATR, 77-symbol csv_exports_v14 universe (S3 reproduced from price and atrPercent)')
    ev = []
    for f in sorted(glob.glob('csv_exports_v14/*.csv')):
        x = pd.read_csv(f, usecols=['timestamp', 'price', 'atrPercent', 'fwdReturn72H', 'fwdReturn24H']).sort_values('timestamp')
        x = x[pd.to_datetime(x.timestamp) <= END]; r1 = (x.price / x.price.shift(1) - 1) * 100
        e = x[(r1 >= 3 * x.atrPercent.shift(1)) & x.fwdReturn72H.notna()]; ev.append(e)
    X = pd.concat(ev, ignore_index=True)
    for h in ('fwdReturn24H', 'fwdReturn72H'):
        r = X[h].dropna(); up, dn = r[r >= 30], r[r <= -30]
        print(f"    {h}: n {len(r):,}  P(down) {(r < 0).mean():.3f}  mean {r.mean():+.2f}%  median {r.median():+.2f}%  P(>= +10%) {(r >= 10).mean():.3f}"
              f"  P(>= +30%) {(r >= 30).mean():.4f} (tail mean {up.mean():+.1f}%, max {r.max():+.0f}%)  P(<= -30%) {(r <= -30).mean():.4f} (tail mean {dn.mean():+.1f}%)")
    print('    (conditional-direction-search.md, same state from the export\'s own ATR units: 72h P(down) 0.579, mean +0.76%, median -2.06%, P(r>+10%) 17.5%)')
    print('\n  C. the same event on the 24 hourly symbols: forward 72h return from the bar close')
    ev = []
    for f in sorted(glob.glob(f'{KL}/*.csv')):
        sym = os.path.basename(f)[:-4].replace('USDT', ''); p = hourly(sym); b = bars4h(p); b['atr'] = atr14(b)
        b['chg'] = b.close.diff(); b['f72'] = (b.close.shift(-18) / b.close - 1) * 100
        e = b[(b.chg >= 3 * b.atr.shift()) & (pd.to_datetime(b.ts, unit='s') <= END) & b.f72.notna()]; e = e.assign(symbol=sym); ev.append(e[['symbol', 'ts', 'f72']])
    E = pd.concat(ev, ignore_index=True)
    for lab, d in (('24 symbols', E), ('BTC, ETH, SOL, XRP', E[E.symbol.isin(COINS)])):
        up, dn = d.f72[d.f72 >= 30], d.f72[d.f72 <= -30]
        print(f"    {lab}: n {len(d):,}  P(down) {(d.f72 < 0).mean():.3f}  mean {d.f72.mean():+.2f}%  median {d.f72.median():+.2f}%  P(>= +30%) {(d.f72 >= 30).mean():.4f} (mean of that tail {up.mean():+.1f}%, max {d.f72.max():+.0f}%)  P(<= -30%) {(d.f72 <= -30).mean():.4f} (mean {dn.mean():+.1f}%)  P(>= +10%) {(d.f72 >= 10).mean():.3f}")
    for c in COINS:
        d = E[E.symbol == c]; print(f"      {c}: n {len(d):,} P(down) {(d.f72 < 0).mean():.3f} mean {d.f72.mean():+.2f}% median {d.f72.median():+.2f}% max {d.f72.max():+.0f}% min {d.f72.min():+.0f}%")


if __name__ == '__main__':
    main()
