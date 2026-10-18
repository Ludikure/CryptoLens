#!/usr/bin/env python3
"""
Arm 1 follow-up on the one development survivor, S3 (a 4H bar closing >= +3 ATR -> DOWN).
Pre-declared stopping rule: a PREDICTABLE state gets artifact checks and a _payoff measurement at the
app's geometry before anything else. Nothing here re-opens the holdout for a different state.

Run:  python3 cond_direction_s3_followup.py
"""
import glob, os, sys
import numpy as np
import pandas as pd

from cond_direction_states import load, build_states, HOLDOUT_MONTHS, FEE, HORIZONS
from _payoff import simulate, PayoffParams
import channel_breakout_test as CB

PATH = CB.PATH
GEOMS = {'APP SHORT (2 ATR / 1.5R)': (2.0, 3.0), 'G1 (2 ATR / 3R)': (2.0, 6.0)}
WEEK = 7 * 86400


def wk_ci(d, col):
    (lo, hi), by = CB.wider(d, None, col)
    return lo, hi, by


def half_years(d, col, min_n=20):
    pos = tot = 0
    for p, x in d.groupby('period'):
        if len(x) < min_n:
            continue
        tot += 1; pos += x[col].mean() > 0
    return pos, tot


def main():
    F = load()
    boundary = F['timestamp'].max() - HOLDOUT_MONTHS * 30.44 * 86400
    F['hold'] = F['timestamp'] >= boundary
    S = build_states(F)
    m, _ = S['S3 squeeze (r1>=+3)']
    E = F[m].copy()
    allr = F
    print(f'S3 events: {len(E):,} ({(~E.hold).sum():,} dev, {E.hold.sum():,} holdout) of {len(F):,} rows')

    print('\n1. ARTIFACT CHECKS')
    print(f"   atrPercent at the event: median {E.atrPercent.median():.2f}%  (all rows {allr.atrPercent.median():.2f}%); "
          f"share of events with atrPercent < 0.5%: {(E.atrPercent < 0.5).mean():.1%}  (all rows {(allr.atrPercent < 0.5).mean():.1%})")
    print(f"   r1 at the event: median {E.r1.median():.2f} ATR, 90th pct {E.r1.quantile(.9):.2f}, max {E.r1.max():.1f}; "
          f"the bar's raw return: median {(E.r1 * E.atrPercent).median():.1f}%, 90th pct {(E.r1 * E.atrPercent).quantile(.9):.1f}%")
    top = E.groupby('symbol').size().sort_values(ascending=False)
    print(f"   symbol concentration: {len(top)} symbols; top 5 {dict(top.head(5))} = {top.head(5).sum() / len(E):.1%} of events")
    print(f"   by year: {dict(pd.to_datetime(E.timestamp, unit='s').dt.year.value_counts().sort_index())}")
    wk = E.groupby('week').size(); print(f"   events per active week: median {wk.median():.0f}, max {wk.max()} (in {len(wk)} weeks)")

    print('\n2. DIRECTION vs MEAN RETURN (the skew), development and holdout')
    for name, D in (('dev', E[~E.hold]), ('holdout', E[E.hold])):
        base = F[F.hold == (name == 'holdout')]
        for h, c in HORIZONS.items():
            r = D[c].dropna()
            print(f"   {name:<8}{h:<4} n {len(r):>5}  P(down) {(r < 0).mean():.3f}  (unconditional P(down) {(base[c] < 0).mean():.3f}) "
                  f" mean {r.mean():+.2f}%  median {r.median():+.2f}%  P(r > +10%) {(r > 10).mean():.1%}  P(r < -10%) {(r < -10).mean():.1%}"
                  f"  SHORT net (no stop) {(-r.mean() - FEE):+.2f}%")
    d24 = E[~E.hold]['fwdReturn24H'].dropna()
    print(f"   dev 24h, winsorised at +-15%: SHORT net {(-d24.clip(-15, 15).mean() - FEE):+.2f}%   (the tail is doing the damage if this flips sign)")
    ex = E[~E.hold & ~E.symbol.isin(top.head(3).index)]
    print(f"   dev 24h excluding the top-3 symbols: n {ex.fwdReturn24H.notna().sum()}  P(down) {(ex.fwdReturn24H < 0).mean():.3f}  mean {ex.fwdReturn24H.mean():+.2f}%")
    byy = E[~E.hold].assign(y=pd.to_datetime(E[~E.hold].timestamp, unit='s').dt.year).groupby('y')['fwdReturn24H'].agg(
        n='size', p_down=lambda s: (s < 0).mean(), mean='mean')
    print('   dev 24h by year:\n' + byy.round(3).to_string())

    print('\n3. _payoff: SHORT at market on the squeeze bar close, 24 path symbols, 72h, net of fees (oppR; stop caps the tail)')
    syms = sorted({os.path.basename(x)[:-4] for x in glob.glob(f'{PATH}/*.csv')} & set(E.symbol))
    rows = []
    for s in syms:
        p = pd.read_csv(f'{PATH}/{s}.csv').sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
        b = CB.to_4h(p)
        f = F[F.symbol == s][['timestamp', 'price', 'atrPercent', 'period', 'week', 'hold']].reset_index(drop=True)
        mm = f.merge(b[['ts', 'close']], left_on='timestamp', right_on='ts')
        good = set(mm.loc[(mm['close'] - mm['price']).abs() / mm['price'] <= 0.01, 'timestamp'])
        f = f[f.timestamp.isin(good)].reset_index(drop=True)
        ev = f[f.timestamp.isin(E[E.symbol == s].timestamp)]
        for gname, (st, tp) in GEOMS.items():
            o_all, _ = simulate(f[['timestamp', 'price', 'atrPercent']], p, symbol=s, depth_atr=0.0, side='SHORT', anchor='bar_close',
                                entry_mode='market', params=PayoffParams(wait_h=0, hold_h=72, stop_atr=st, tp_atr=tp, fee_pct=FEE))
            o = o_all.merge(f[['timestamp', 'period', 'week', 'hold']], on='timestamp')
            o['is_event'] = o.timestamp.isin(ev.timestamp); o['symbol'] = s; o['geom'] = gname
            rows.append(o[['symbol', 'timestamp', 'period', 'week', 'hold', 'is_event', 'geom', 'oppR']])
        print(f'  {s}', file=sys.stderr, flush=True)
    D = pd.concat(rows, ignore_index=True)
    for gname in GEOMS:
        for name, hold in (('dev', False), ('holdout', True)):
            d = D[(D.geom == gname) & (D.hold == hold)]
            e, a = d[d.is_event], d
            if len(e) < 20:
                print(f"   {gname:<26}{name:<8} n {len(e)} too few"); continue
            lo, hi, by = wk_ci(e, 'oppR'); pos, tot = half_years(e, 'oppR')
            print(f"   {gname:<26}{name:<8} n {len(e):>4}  net R {e.oppR.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] {by}  half-yrs+ {pos}/{tot}"
                  f"   win rate {(e.oppR > 0).mean():.3f}   take-all SHORT same period {a.oppR.mean():+.4f} (n {len(a):,})")
    os.makedirs('flow_data', exist_ok=True)
    D[D.is_event].to_pickle('flow_data/cond_direction_s3_payoff.pkl')


if __name__ == '__main__':
    main()
