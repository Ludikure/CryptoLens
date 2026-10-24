#!/usr/bin/env python3
"""
Weekly indicator entries held to an exit (RSI oversold -> recovered, weekly trend rules), long/cash, vs buy-and-hold,
a circular-shift random-timing null (same exposure, trades and durations, different timing), Holm and White's Reality
Check. Pre-declared in docs/research/weekly-holding-systems.md (334c48d) BEFORE this ran.

Run:  python3 weekly_holding_systems.py [fee_per_side_pct]      (default 0.0855)
"""
import glob, os, sys
import numpy as np
import pandas as pd
from weekly_direction import LONG, KL, BOUNDARY, daily_from_csv, daily_from_hourly, weekly, rsi, ema
from trend_systems_holding import wrc, stats

FEE = (float(sys.argv[1]) if len(sys.argv) > 1 else 0.0855) / 100
N_SHIFT, MIN_SHIFT_D, MIN_TRADES = 2000, 182, 5


def hyst(entry, exit_):
    s = np.zeros(len(entry)); cur = 0.0
    for i in range(len(entry)):
        if cur == 0 and entry[i]: cur = 1.0
        elif cur == 1 and exit_[i]: cur = 0.0
        s[i] = cur
    return s


def m3(r, c, sma20):
    s = np.zeros(len(r)); cur = 0.0; armed = False
    for i in range(len(r)):
        if cur == 0 and r[i] < 30: cur, armed = 1.0, False
        elif cur == 1:
            if r[i] > 50: armed = True
            if armed and c[i] < sma20[i]: cur = 0.0
        s[i] = cur
    return s


def weekly_rules(w):
    c = w.close.to_numpy(float); r = rsi(w.close).to_numpy(); rp = np.roll(r, 1); rp[0] = np.nan
    S = {}
    for E in (25, 30, 35, 40):
        for X in (50, 60, 70, 80):
            S[f'M1 RSI<{E} -> >{X}'] = hyst(r < E, r > X)
    for E in (30, 35):
        for X in (60, 70):
            S[f'M2 RSI up-cross {E} -> >{X}'] = hyst((rp < E) & (r >= E), r > X)
    sma = {n: w.close.rolling(n).mean().to_numpy() for n in (10, 20, 30, 40, 50)}
    S['M3 RSI<30 -> <SMA20 after >50'] = m3(r, c, sma[20])
    for n in (10, 20, 30, 40, 50): S[f'T1 close>SMA{n}'] = (c > sma[n]).astype(float)
    S['T2 SMA10>SMA30'] = (sma[10] > sma[30]).astype(float); S['T2 SMA10>SMA40'] = (sma[10] > sma[40]).astype(float)
    m = ema(w.close, 12) - ema(w.close, 26); S['T3 MACD>signal'] = (m > ema(m, 9)).to_numpy().astype(float)
    S['T4 RSI>50'] = (r > 50).astype(float)
    return pd.DataFrame(S, index=w.last_day)


def daily_positions(d, W):
    """Weekly state at Sunday close s -> traded at Monday close (s+1) -> earns returns from s+2."""
    idx = pd.DatetimeIndex(d.day)
    P = W.reindex(idx).ffill().fillna(0.0).shift(2).fillna(0.0)
    return P


def trades(pos, r, days, c):
    out = []; i = 0; n = len(pos)
    while i < n:
        if pos[i] == 1 and (i == 0 or pos[i - 1] == 0):
            j = i
            while j + 1 < n and pos[j + 1] == 1: j += 1
            done = j + 1 < n
            lr = r[i:j + 1].sum() - 2 * FEE
            out.append(dict(entry=days[i - 1] if i else days[i], px_in=c[i - 1] if i else c[i], exit=days[j], px_out=c[j], days=j - i + 1, ret=np.expm1(lr), done=done))
            i = j + 1
        else: i += 1
    return out


def shift_pct(pos, r, rng):
    n = len(pos); real = (pos * r).sum() - np.abs(np.diff(pos, prepend=0)).sum() * FEE
    offs = rng.integers(MIN_SHIFT_D, n - MIN_SHIFT_D, N_SHIFT)
    null = np.array([(np.roll(pos, k) * r).sum() - np.abs(np.diff(np.roll(pos, k), prepend=0)).sum() * FEE for k in offs])
    return float((null < real).mean() + 0.5 * (null == real).mean()), real, float(np.median(null))


def holm(ps):
    ps = np.asarray(ps); o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0
    for k, i in enumerate(o): run = max(run, (m - k) * ps[i]); adj[i] = min(1, run)
    return adj


def run_asset(sym, d, rng, do_wrc):
    w = weekly(d); W = weekly_rules(w)
    P = daily_positions(d, W)
    r = np.log(d.close).diff().fillna(0).to_numpy(); days = d.day.to_numpy(); c = d.close.to_numpy()
    # start once the slowest indicator (SMA50 / MACD signal) exists, so every rule and B&H share one window
    start = int(np.searchsorted(days, w.last_day.iloc[50] + pd.Timedelta(days=2)))
    dev = (days < BOUNDARY); dev[:start] = False
    rd = r[dev]; bh = stats(rd)
    rows, X, T = [], [], {}
    for name in W.columns:
        pos = P[name].to_numpy()[dev]
        net = pos * rd - np.abs(np.diff(pos, prepend=0)) * FEE
        cagr, vol, sh, dd = stats(net)
        pct, real, med = shift_pct(pos, rd, rng)
        tr = trades(pos, rd, days[dev], c[dev]); T[name] = tr
        done = [t for t in tr if t['done']]
        expo = pos.mean()
        rows.append(dict(asset=sym, rule=name, cagr=cagr, sharpe=sh, d_sharpe=sh - bh[2], maxdd=dd, exposure=expo,
                         trades=len(done), open=len(tr) - len(done), win=np.mean([t['ret'] > 0 for t in done]) if done else np.nan,
                         per_day_vs_bh=(net.sum() / max(pos.sum(), 1)) / rd.mean() if pos.sum() else np.nan,
                         pct=pct, p=1 - pct, logret=real, null_med=med))
        X.append(net - rd)
    R = pd.DataFrame(rows); R['p_holm'] = holm(R.p.to_numpy())
    R['bh_cagr'], R['bh_sharpe'], R['bh_dd'] = bh[0], bh[2], bh[3]
    R['wrc_p'] = wrc(np.array(X).T)[1] if do_wrc else np.nan
    R['from'] = str(pd.Timestamp(days[dev][0]).date())
    return R, T, P, d


def main():
    rng = np.random.default_rng(0)
    print(f'WEEKLY HOLDING SYSTEMS. long/cash, weekly signal -> next daily close, fee {FEE*100:.4f}%/side, development < {BOUNDARY.date()}')
    out, TR = [], {}
    for sym, path in LONG.items():
        R, T, P, d = run_asset(sym, daily_from_csv(path), rng, do_wrc=True); out.append(R); TR[sym] = T
        print(f"\n== {sym}  from {R['from'].iloc[0]}  B&H CAGR {R.bh_cagr.iloc[0]:+.1%}  Sharpe {R.bh_sharpe.iloc[0]:.2f}  maxDD {R.bh_dd.iloc[0]:.0%}   WRC p {R.wrc_p.iloc[0]:.3f}")
        print(f"   {'rule':<34}{'CAGR':>8}{'Sharpe':>7}{'dSh':>6}{'maxDD':>7}{'expo':>6}{'trd':>4}{'win':>5}{'rand%':>7}{'Holm':>6}")
        for _, x in R.sort_values('pct', ascending=False).iterrows():
            print(f"   {x.rule:<34}{x.cagr:>+8.1%}{x.sharpe:>7.2f}{x.d_sharpe:>+6.2f}{x.maxdd:>7.0%}{x.exposure:>6.0%}{x.trades:>3d}{'+' if x.open else ' '}{x.win:>5.0%}{x.pct*100:>7.1f}{x.p_holm:>6.2f}")
    print('\n== BTC trade lists for the user\'s rules (and M3)')
    for nm in ('M1 RSI<30 -> >60', 'M1 RSI<30 -> >70', 'M3 RSI<30 -> <SMA20 after >50'):
        print(f'   {nm}')
        for t in TR['BTC'][nm]:
            print(f"     {str(t['entry'])[:10]} @ {t['px_in']:>9,.2f}  ->  {str(t['exit'])[:10]} @ {t['px_out']:>9,.2f}  {t['days']:>4d}d  {t['ret']:>+8.1%}{'' if t['done'] else '  (open at dev end)'}")
    # replication panel
    pan = []
    for f in sorted(glob.glob(f'{KL}/*.csv')):
        sym = os.path.basename(f)[:-4].replace('USDT', '')
        R, T, P, d = run_asset(sym, daily_from_hourly(f), rng, do_wrc=False); pan.append(R)
    PN = pd.concat(pan)
    print(f"\n== 24-COIN PANEL (2020 ->): share of coins above the random-timing median, among coins with >=1 trade; median Sharpe minus B&H")
    S = PN[(PN.trades + PN.open) > 0].groupby('rule').agg(coins=('asset', 'size'), above=('pct', lambda x: (x > 0.5).mean()), med_pct=('pct', 'median'),
                                                          med_dsh=('d_sharpe', 'median'), trades=('trades', 'sum'))
    for nm, x in S.sort_values('above', ascending=False).iterrows():
        print(f"   {nm:<34} coins {x.coins:>2.0f}  above-median {x.above:>5.0%}  median pct {x.med_pct*100:>5.1f}  median dSharpe {x.med_dsh:>+5.2f}  trades {x.trades:>3.0f}")
    # verdicts
    L = pd.concat(out); B = L[L.asset == 'BTC'].set_index('rule')
    print('\n== VERDICTS (pre-declared rule)')
    for nm, b in B.iterrows():
        rep = all(L[(L.asset == a) & (L.rule == nm)].pct.iloc[0] > 0.5 for a in ('ETH', 'XRP')) and nm in S.index and S.loc[nm, 'above'] >= 0.6
        if b.p_holm < 0.05 and b.d_sharpe >= 0.2 and b.trades >= MIN_TRADES and rep and b.wrc_p < 0.05: v = 'SUPPORTED (holdout to open)'
        elif b.pct < 0.5 or (b.d_sharpe < 0 and (nm not in S.index or S.loc[nm, 'above'] < 0.5)): v = 'NOT SUPPORTED'
        else: v = 'INCONCLUSIVE' + (f' (only {b.trades} trades)' if b.trades < MIN_TRADES else '')
        print(f"   {nm:<34} BTC rand {b.pct*100:5.1f}%  Holm {b.p_holm:.2f}  dSharpe {b.d_sharpe:+.2f}  trades {b.trades:>2d}  ETH/XRP/panel {'yes' if rep else 'no '}  -> {v}")
    tag = f'{FEE*100:.4f}'.replace('.', 'p')
    pd.concat([L, PN]).to_csv(f'flow_data/weekly_holding_{tag}.csv', index=False)


if __name__ == '__main__':
    main()
