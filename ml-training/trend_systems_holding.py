#!/usr/bin/env python3
"""
G3 - 33 trend rules as long/cash HOLDING systems on daily closes, BTC/ETH/SOL/XRP and an equal-weight basket,
with White's Reality Check across the universe. Pre-declared in docs/research/trend-systems-holding.md (3f63067).

Run:  python3 trend_systems_holding.py
"""
import os
import numpy as np
import pandas as pd

PATH = 'vision_backfill/klines_long'
FEE_SWITCH = 0.0855 / 100
DEV_END = int(pd.Timestamp('2025-12-29', tz='UTC').timestamp())
ASSETS = ['BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'XRPUSDT']
B_WRC = 2000
BLOCK = 10


def daily(sym):
    p = pd.read_csv(f'{PATH}/{sym}.csv').sort_values('ts').drop_duplicates('ts')
    day = p['ts'] // 86400                                     # FIX 2026-10-18 (labelled A1): hours 00:00..23:00 of day D; the day closes at midnight. Run 1 grouped 01:00->01:00 (no look-ahead there, but not the declared midnight close)
    d = p.assign(day=day).groupby('day').agg(open=('open', 'first'), high=('high', 'max'), low=('low', 'min'),
                                                close=('close', 'last'), n=('ts', 'size'))
    d = d[d['n'] >= 20]
    full = np.arange(d.index.min(), d.index.max() + 1)
    d = d.reindex(full)
    d[['close', 'high', 'low', 'open']] = d[['close', 'high', 'low', 'open']].ffill(limit=2)
    d['ts'] = (d.index.to_numpy() + 1) * 86400                 # the midnight the day closes at
    return d.dropna(subset=['close'])


def kama(c, n=10, fast=2, slow=30):
    c = np.asarray(c, float); k = np.full(len(c), np.nan)
    sc_f, sc_s = 2 / (fast + 1), 2 / (slow + 1)
    for i in range(n, len(c)):
        change = abs(c[i] - c[i - n]); vol = np.abs(np.diff(c[i - n:i + 1])).sum()
        er = change / vol if vol > 0 else 0.0
        sc = (er * (sc_f - sc_s) + sc_s) ** 2
        k[i] = c[i] if np.isnan(k[i - 1]) else k[i - 1] + sc * (c[i] - k[i - 1])
    return k


def er_series(c, n=10):
    c = pd.Series(c); change = (c - c.shift(n)).abs(); vol = c.diff().abs().rolling(n).sum()
    return (change / vol.replace(0, np.nan)).to_numpy()


def hysteresis(long_sig, flat_sig):
    pos = np.zeros(len(long_sig)); cur = 0.0
    for i in range(len(pos)):
        if long_sig[i]: cur = 1.0
        elif flat_sig[i]: cur = 0.0
        pos[i] = cur
    return pos


def filter_rule(c, x):
    pos = np.zeros(len(c)); cur = 0.0; peak = c[0]; trough = c[0]
    for i in range(1, len(c)):
        if cur == 0.0:
            trough = min(trough, c[i])
            if c[i] >= trough * (1 + x): cur = 1.0; peak = c[i]
        else:
            peak = max(peak, c[i])
            if c[i] <= peak * (1 - x): cur = 0.0; trough = c[i]
        pos[i] = cur
    return pos


def rules(d):
    c = d['close'].to_numpy(float); h = d['high'].to_numpy(float); l = d['low'].to_numpy(float)
    C = pd.Series(c); R = {}
    sma = {n: C.rolling(n).mean().to_numpy() for n in (1, 2, 4, 5, 10, 18, 20, 50, 100, 150, 200)}
    for n in (5, 10, 20, 50, 100, 200):
        R[f'price>SMA{n}'] = (c > sma[n]).astype(float)
    for f, s in [(1, 50), (1, 150), (5, 150), (1, 200), (2, 200), (5, 200), (5, 20), (4, 18), (10, 50), (20, 100), (50, 200)]:
        R[f'MA{f}/{s}'] = (sma[f] > sma[s]).astype(float)
    for s in (50, 200):
        R[f'MA1/{s} band1%'] = hysteresis(c > sma[s] * 1.01, c < sma[s] * 0.99)
    H = pd.Series(h); L = pd.Series(l)
    for n in (20, 50, 55, 100, 150, 200):
        hi_n = H.rolling(n).max().shift(1).to_numpy(); lo_n = L.rolling(n).min().shift(1).to_numpy()
        R[f'TRB{n}'] = hysteresis(c > hi_n, c < lo_n)
    for x in (0.01, 0.02, 0.05, 0.10):
        R[f'filter{int(x * 100)}%'] = filter_rule(c, x)
    k = kama(c); R['price>KAMA'] = (c > k).astype(float)
    er = er_series(c); er_med = pd.Series(er).rolling(365, min_periods=120).median().shift(1).to_numpy()
    gate = (er > er_med).astype(float)
    R['SMA50 if ER high'] = R['price>SMA50'] * gate
    R['MA1/200 if ER high'] = R['MA1/200'] * gate
    ema = C.ewm(span=200, adjust=False).mean(); slope = ema - ema.shift(20)
    R['regime-hold (EMA200+slope)'] = ((c > ema.to_numpy()) & (slope.to_numpy() > 0)).astype(float)
    P = pd.DataFrame(R, index=d.index)
    P[np.isnan(c)[:, None].repeat(P.shape[1], 1)] = np.nan
    return P


def evaluate(d, P, mask):
    """Net daily log returns of each rule, signal at close t executed at close t+1 (position earns from t+1 -> t+2)."""
    r = np.log(d['close']).diff().to_numpy()
    out = {}
    for name in P.columns:
        pos = P[name].shift(2).fillna(0).to_numpy()
        sw = np.abs(np.diff(pos, prepend=0.0))
        out[name] = pos * r - sw * FEE_SWITCH
    E = pd.DataFrame(out, index=d.index); E['B&H'] = r
    return E[mask].dropna()


def stats(x, pos=None):
    x = np.asarray(x, float); n = len(x)
    cagr = np.exp(x.sum() * 365 / n) - 1; vol = x.std() * np.sqrt(365); sharpe = x.mean() / x.std() * np.sqrt(365) if x.std() > 0 else np.nan
    cum = np.exp(np.cumsum(x)); dd = (cum / np.maximum.accumulate(cum) - 1).min()
    return cagr, vol, sharpe, dd


def wrc(X, b=B_WRC, block=BLOCK, seed=0):
    """White's Reality Check: X = daily excess returns (days x rules). Stationary bootstrap, statistic max_k mean."""
    X = np.asarray(X, float); n, k = X.shape; fbar = X.mean(0); V = fbar.max()
    rng = np.random.default_rng(seed); p = 1.0 / block; cnt = 0; maxes = np.empty(b)
    for bi in range(b):
        idx = np.empty(n, int); i = rng.integers(0, n)
        for t in range(n):
            if t > 0 and rng.random() >= p: i = (i + 1) % n
            else: i = rng.integers(0, n)
            idx[t] = i
        fb = X[idx].mean(0)
        maxes[bi] = (fb - fbar).max()
    return V, float((maxes >= V).mean())


def report(asset, E, sharpe_bh, dd_bh):
    rows = []
    for name in E.columns:
        if name == 'B&H': continue
        cagr, vol, sh, dd = stats(E[name])
        rows.append(dict(rule=name, cagr=cagr, vol=vol, sharpe=sh, maxdd=dd, d_sharpe=sh - sharpe_bh))
    T = pd.DataFrame(rows).sort_values('sharpe', ascending=False).reset_index(drop=True)
    return T


def main():
    results = {}
    frames = {s: daily(s) for s in sorted(f[:-4] for f in os.listdir(PATH) if f.endswith('.csv'))}
    # equal-weight basket index
    R = pd.DataFrame({s: np.log(d['close']).diff() for s, d in frames.items()}).dropna(how='all')
    idx = R.mean(axis=1).fillna(0).cumsum()
    basket = pd.DataFrame({'close': np.exp(idx)}, index=R.index)
    basket['high'] = basket['close']; basket['low'] = basket['close']; basket['open'] = basket['close']; basket['ts'] = (basket.index.to_numpy() + 1) * 86400
    frames['BASKET24'] = basket
    print('G3 - TREND RULES AS HOLDING SYSTEMS. long/cash on spot, signal at close t -> executed at close t+1, fee 0.0855%/switch; development < 2025-12-29, holdout 2025-12-29 -> 2026-07-31')
    for asset in ASSETS + ['BASKET24']:
        d = frames[asset]; P = rules(d)
        dev = (d['ts'].to_numpy() <= DEV_END); hold = ~dev
        E = evaluate(d, P, dev)
        cagr_bh, vol_bh, sh_bh, dd_bh = stats(E['B&H'])
        T = report(asset, E, sh_bh, dd_bh)
        X = (E.drop(columns=['B&H']).to_numpy() - E['B&H'].to_numpy()[:, None])
        V, p_wrc = wrc(X)
        best = T.iloc[0]
        n_beat = int((T.sharpe > sh_bh).sum()); n_dd = int((T.maxdd > dd_bh).sum())
        print(f"\n== {asset}: {len(E):,} development days.  B&H CAGR {cagr_bh:+.1%}  vol {vol_bh:.0%}  Sharpe {sh_bh:.2f}  maxDD {dd_bh:.0%}")
        print(f"   rules beating B&H on Sharpe: {n_beat}/33   with a smaller drawdown: {n_dd}/33   WRC on the best mean excess (p, universe-wide): {p_wrc:.3f}")
        print(f"   {'rule':<28}{'CAGR':>8}{'vol':>7}{'Sharpe':>8}{'dSharpe':>9}{'maxDD':>8}")
        for _, r in T.head(8).iterrows():
            print(f"   {r.rule:<28}{r.cagr:>+8.1%}{r.vol:>7.0%}{r.sharpe:>8.2f}{r.d_sharpe:>+9.2f}{r.maxdd:>8.0%}")
        print('   ...')
        for _, r in T.tail(3).iterrows():
            print(f"   {r.rule:<28}{r.cagr:>+8.1%}{r.vol:>7.0%}{r.sharpe:>8.2f}{r.d_sharpe:>+9.2f}{r.maxdd:>8.0%}")
        for nm in ('MA50/200', 'regime-hold (EMA200+slope)', 'price>SMA200', 'TRB55'):
            r = T[T.rule == nm].iloc[0]; print(f"   named: {nm:<28} Sharpe {r.sharpe:.2f} ({r.d_sharpe:+.2f}) maxDD {r.maxdd:.0%} CAGR {r.cagr:+.1%}")
        # long/short gross-of-funding, descriptive
        r_ = np.log(d['close']).diff().to_numpy(); pos_ls = (2 * P[best.rule].shift(2).fillna(0).to_numpy() - 1)
        ls = (pos_ls * r_ - np.abs(np.diff(pos_ls, prepend=0.0)) * FEE_SWITCH)[dev]; ls = ls[~np.isnan(ls)]
        print(f"   best rule long/short, gross of funding (descriptive): Sharpe {stats(ls)[2]:.2f}  CAGR {stats(ls)[0]:+.1%}  maxDD {stats(ls)[3]:.0%}")
        if best.d_sharpe >= 0.3 and p_wrc < 0.05 and best.maxdd > dd_bh:
            Eh = evaluate(d, P, hold); shh = stats(Eh[best.rule])[2]; shb = stats(Eh['B&H'])[2]
            v = 'SUPPORTED' if shh > shb else 'FAILED ON HOLDOUT'
            print(f"   HOLDOUT (opened once): {best.rule} Sharpe {shh:.2f} vs B&H {shb:.2f} -> {v}")
        elif n_beat == 0 or p_wrc > 0.5:
            v = 'NOT SUPPORTED'
        else:
            v = 'INCONCLUSIVE'
        print(f"   VERDICT {asset}: {v}   (best {best.rule}: dSharpe {best.d_sharpe:+.2f}, WRC p {p_wrc:.3f}, maxDD {best.maxdd:.0%} vs B&H {dd_bh:.0%})")
        T['asset'] = asset; T['wrc_p'] = p_wrc; T['bh_sharpe'] = sh_bh; T['bh_dd'] = dd_bh; T['bh_cagr'] = cagr_bh
        results[asset] = T
    os.makedirs('flow_data', exist_ok=True)
    pd.concat(results.values()).to_csv('flow_data/g3_trend_rules.csv', index=False)


if __name__ == '__main__':
    main()
