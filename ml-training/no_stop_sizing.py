#!/usr/bin/env python3
"""No stop, small size — pre-declared in docs/research/no-stop-sizing.md. Read that first.

    python3 no_stop_sizing.py check   # harness check (S reproduces r_SHORT_5R) + W levels; no comparison
    python3 no_stop_sizing.py run     # the pre-declared test

Every arm goes through `_payoff.simulate`. "No stop" is stop_atr = 1e4 ATR (never reachable); its R is
in units of 10,000 ATR and converts back to percent of price exactly: ret% = oppR * stop_atr * atrPct.
RU = return per unit of worst-case risk at the same budget: S -> R; N -> ret% / W%, where W is the
trailing-365d 99th percentile of the symbol's adverse excursion over the same horizon, from windows
that had ENDED before the signal's decision time.
"""
import glob, os, sys
import numpy as np
import pandas as pd
from _payoff import simulate, PayoffParams

MODE = sys.argv[1] if len(sys.argv) > 1 else 'check'
HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, 'vision_backfill', 'klines_long')
FEAT = os.path.join(HERE, 'csv_exports_v14')
CACHE = os.path.join(HERE, 'flow_data', 'no_stop_cache')
FEE, NOSTOP, Q = 0.171, 1e4, 0.99
MIN_W = 1080                                   # 180 days of 4H decision times
DRAWS, SEED = 2000, 11
BOT4 = {'BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'XRPUSDT'}
HOLDS = {'S': 72, 'N72': 72, 'N720': 720}
P2_GEOM = {'LONG': (4.0, 6.0), 'SHORT': (2.0, 3.0)}   # (stop ATR, target ATR): 4A @ 1.5R, 2A @ 1.5R
P1_GEOM = (1.0, 5.0)                                   # the bot: 1 ATR stop, 5R


def load_path(sym):
    return pd.read_csv(os.path.join(PATH, f'{sym}.csv')).sort_values('ts').reset_index(drop=True)


def worst_table(p, H, side):
    """W (99th pct) and Wmax per availability time, from every 4H decision time of the symbol."""
    ts = p['ts'].to_numpy(np.int64)
    hi, lo, cl = (p[c].to_numpy(float) for c in ('high', 'low', 'close'))
    n = len(ts)
    i = np.where(ts % 14400 == 0)[0]
    i = i[(i >= 1) & (i + H - 1 < n)]
    i = i[(ts[i] - ts[i - 1] == 3600) & (ts[i + H - 1] - ts[i] == (H - 1) * 3600)]   # no hole, no dup
    e = cl[i - 1]                                                                       # the 4H close
    if side == 'SHORT':
        ae = pd.Series(hi).rolling(H).max().to_numpy()[i + H - 1] / e - 1
    else:
        ae = 1 - pd.Series(lo).rolling(H).min().to_numpy()[i + H - 1] / e
    avail = ts[i] + H * 3600
    s = pd.Series(ae * 100, index=pd.to_datetime(avail, unit='s'))
    r = s.rolling('365D', min_periods=MIN_W)
    return pd.DataFrame({'avail': avail, 'W': r.quantile(Q).to_numpy(), 'Wmax': r.max().to_numpy()})


def attach_w(rows, p, side):
    out = rows.copy()
    out['dec'] = out['timestamp'] + 14400
    out = out.sort_values('dec').reset_index(drop=True)
    for H in (72, 720):
        w = worst_table(p, H, side).dropna()
        m = pd.merge_asof(out[['dec']], w, left_on='dec', right_on='avail', direction='backward')
        out[f'W{H}'], out[f'W{H}max'] = m['W'].to_numpy(), m['Wmax'].to_numpy()
    return out


def run_arms(feat, p, sym, side, stop, tp):
    """S, N72, N720 on the same rows. Net % of price, S's R (net and gross) and its stop flag."""
    res = None
    for name, hold in HOLDS.items():
        st = stop if name == 'S' else NOSTOP
        o, _ = simulate(feat, p, symbol=sym, depth_atr=0.0, side=side, anchor='bar_close',
                        entry_mode='market',
                        params=PayoffParams(wait_h=0, hold_h=hold, stop_atr=st, tp_atr=tp,
                                            fee_pct=FEE, bar_hours=4))
        if not len(o):
            continue
        o = o[['timestamp', 'atrPct', 'oppR']].copy()
        o[f'{name}_ret'] = o['oppR'] * st * o['atrPct']            # net, % of price
        if name == 'S':
            fee_r = FEE / np.clip(o['atrPct'] * st, 0.05, None)
            o['S_R'], o['S_gR'] = o['oppR'], o['oppR'] + fee_r
            o['stop_pct'] = st * o['atrPct']
            keep = ['timestamp', 'atrPct', 'S_R', 'S_gR', 'S_ret', 'stop_pct']
        else:
            keep = ['timestamp', f'{name}_ret']
        o = o[keep]
        res = o if res is None else res.merge(o, on='timestamp', how='left')
    return res


def build_p1():
    f = os.path.join(CACHE, 'p1.pkl')
    if os.path.exists(f):
        return pd.read_pickle(f)
    prop = pd.read_pickle(os.path.join(HERE, 'llm_selection', 'proposals.pkl.gz'))
    parts = []
    for sym, g in prop.groupby('symbol'):
        p = load_path(sym)
        feat = pd.DataFrame({'timestamp': g['timestamp'].to_numpy(np.int64),
                             'price': g['entry'].to_numpy(float),
                             'atrPercent': (g['atr'] / g['entry'] * 100).to_numpy(float)}
                            ).sort_values('timestamp').reset_index(drop=True)
        a = run_arms(feat, p, sym, 'SHORT', *P1_GEOM)
        if a is None:
            continue
        a = a.merge(g[['timestamp', 'r_SHORT_5R']], on='timestamp', how='left')
        a = attach_w(a, p, 'SHORT')
        a['symbol'], a['side'] = sym, 'SHORT'
        parts.append(a)
        print(f'  P1 {sym}: {len(a):,}', file=sys.stderr, flush=True)
    d = pd.concat(parts, ignore_index=True)
    os.makedirs(CACHE, exist_ok=True); d.to_pickle(f)
    return d


def build_p2():
    f = os.path.join(CACHE, 'p2.pkl')
    if os.path.exists(f):
        return pd.read_pickle(f)
    env = pd.concat([pd.read_csv(x, usecols=['symbol', 'timestamp', 'maxAllowed', 'alignedDirection'])
                     for x in glob.glob(os.path.join(HERE, 'envelope_exports_ml', '*.csv'))],
                    ignore_index=True)
    env = env[(env['maxAllowed'] != 'FLAT') & env['alignedDirection'].isin(['LONG', 'SHORT'])]
    parts = []
    for sym, g in env.groupby('symbol'):
        fp = os.path.join(FEAT, f'{sym}.csv')
        if not os.path.exists(fp) or not os.path.exists(os.path.join(PATH, f'{sym}.csv')):
            continue
        ft = pd.read_csv(fp, usecols=['timestamp', 'price', 'atrPercent'])
        ft['timestamp'] = np.where(ft['timestamp'] > 1e12, ft['timestamp'] // 1000, ft['timestamp'])
        p = load_path(sym)
        for side, (stop, tp) in P2_GEOM.items():
            ts = set(g.loc[g.alignedDirection == side, 'timestamp'])
            feat = ft[ft['timestamp'].isin(ts)].drop_duplicates('timestamp') \
                     .sort_values('timestamp').reset_index(drop=True)
            if not len(feat):
                continue
            a = run_arms(feat, p, sym, side, stop, tp)
            if a is None:
                continue
            a = attach_w(a, p, side)
            a['symbol'], a['side'] = sym, side
            parts.append(a)
        print(f'  P2 {sym}', file=sys.stderr, flush=True)
    d = pd.concat(parts, ignore_index=True)
    os.makedirs(CACHE, exist_ok=True); d.to_pickle(f)
    return d


def half(dec):
    t = pd.to_datetime(pd.Series(np.asarray(dec)), unit='s')
    return (t.dt.year.astype(str) + np.where(t.dt.month <= 6, 'H1', 'H2')).to_numpy()


def boot_ci(x, wk, seed=SEED):
    g = pd.DataFrame({'x': x, 'w': wk}).groupby('w')['x']
    s, c = g.sum().to_numpy(), g.count().to_numpy()
    idx = np.random.default_rng(seed).integers(0, len(s), (DRAWS, len(s)))
    m = s[idx].sum(1) / c[idx].sum(1)
    return np.percentile(m, [2.5, 97.5]), len(s)


def compare(D, narm, label, wcol, slip=0.0):
    """ΔRU = RU(narm) − RU(S), net and gross, with the verdict rule. Returns the verdict string."""
    d = D.dropna(subset=['S_R', f'{narm}_ret', wcol]).copy()
    stopped = np.isclose(d['S_gR'], -1.0)
    ru_s = d['S_R'] - slip * stopped
    ru_n = d[f'{narm}_ret'] / d[wcol]
    ru_s_g, ru_n_g = d['S_gR'] - slip * stopped, (d[f'{narm}_ret'] + FEE) / d[wcol]
    wk = (d['dec'] // (7 * 86400)).to_numpy(); hy = half(d['dec'])
    dl, dg = (ru_n - ru_s).to_numpy(), (ru_n_g - ru_s_g).to_numpy()
    (lo, hi), nw = boot_ci(dl, wk); (glo, ghi), _ = boot_ci(dg, wk)
    hs = pd.Series(dl).groupby(hy).mean(); pos, nh = int((hs > 0).sum()), len(hs)
    p11 = float((ru_n < -1.1).mean()); p2 = float((ru_n < -2).mean())
    sup = lo > 0 and pos >= 2 * nh / 3 and p11 <= 0.02
    verdict = 'SUPPORTED' if sup else 'NOT SUPPORTED' if hi < 0 else 'INCONCLUSIVE'
    dilution = np.sign(dl.mean()) != np.sign(dg.mean())
    print(f'  {label}: {len(d):,} rows, {nw} weeks')
    print(f'    RU  S {ru_s.mean():+.4f}   {narm} {ru_n.mean():+.4f}   Δ {dl.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]'
          f'   half-years Δ>0 {pos}/{nh}')
    print(f'    gross RU  S {ru_s_g.mean():+.4f}   {narm} {ru_n_g.mean():+.4f}   Δ {dg.mean():+.4f} [{glo:+.4f}, {ghi:+.4f}]'
          + ('   <- net and gross disagree: FEE DILUTION' if dilution else ''))
    print(f'    {narm} tails: P(RU<-1.1) {p11:.2%}  P(RU<-2) {p2:.2%}  worst {ru_n.min():+.2f} RU'
          f'   | S worst {ru_s.min():+.2f} R')
    wS = pd.Series(ru_s.to_numpy()).groupby(wk).mean().min(); wN = pd.Series(ru_n.to_numpy()).groupby(wk).mean().min()
    print(f'    worst week (mean RU of its trades): S {wS:+.3f}   {narm} {wN:+.3f}')
    print(f'    → {verdict}' + ('  (read as fee dilution, not support)' if dilution and verdict == 'SUPPORTED' else ''))
    return verdict


def describe(D, label):
    d = D.dropna(subset=['W72'])
    print(f'  {label}: rows {len(D):,}, with W72 {len(d):,}, with W720 {D["W720"].notna().sum():,}')
    btc = d['symbol'] == 'BTCUSDT'
    print(f'    W72 median: BTC {d.loc[btc, "W72"].median():.1f}%  others {d.loc[~btc, "W72"].median():.1f}%'
          f'   W720 median {d["W720"].median():.1f}%   stop median {d["stop_pct"].median():.2f}%')
    print(f'    W72 / stop distance median {np.median(d["W72"] / d["stop_pct"]):.1f}x   ->  position per 1% risk:'
          f' S {np.median(100 / d["stop_pct"]):.0f}% of equity, N72 {np.median(100 / d["W72"]):.1f}%,'
          f' N720 {np.nanmedian(100 / d["W720"]):.1f}%')


def main():
    print('building P1 (scanner / bot shorts)...', file=sys.stderr)
    P1 = build_p1()
    ok = P1.dropna(subset=['S_gR', 'r_SHORT_5R'])
    corr = np.corrcoef(ok['S_gR'], ok['r_SHORT_5R'])[0, 1]
    md = ok['S_gR'].mean() - ok['r_SHORT_5R'].mean()
    print(f'\n== HARNESS CHECK: S arm vs the population\'s own r_SHORT_5R: corr {corr:.4f}, '
          f'mean diff {md:+.4f}R on {len(ok):,} rows (need ≥ 0.99, |diff| ≤ 0.01)')
    if not (corr >= 0.99 and abs(md) <= 0.01):
        print('HARNESS CHECK FAILED — stopping before any comparison'); sys.exit(1)
    print('building P2 (app setups)...', file=sys.stderr)
    P2 = build_p2()
    print('\n== W levels and position sizes')
    describe(P1, 'P1 SHORT')
    for side in ('LONG', 'SHORT'):
        describe(P2[P2.side == side], f'P2 {side}')
    if MODE != 'run':
        print('\ncheck only — no comparison read'); return

    for D in (P1, P2):
        D.dropna(subset=['W72'], inplace=True)        # rows without W leave every arm

    print('\n== PRIMARY: N72 vs S (per unit of worst-case risk)')
    v = {}
    v['P1'] = compare(P1, 'N72', 'P1 SHORT (bot)', 'W72')
    for side in ('LONG', 'SHORT'):
        v[f'P2 {side}'] = compare(P2[P2.side == side], 'N72', f'P2 {side} (app)', 'W72')
    print('\n== N720 (hold up to 30 days) vs S')
    compare(P1, 'N720', 'P1 SHORT (bot)', 'W720')
    for side in ('LONG', 'SHORT'):
        compare(P2[P2.side == side], 'N720', f'P2 {side} (app)', 'W720')

    print('\n== REPORTED: per trade in % of price, no sizing (mean net %)')
    for lab, D in (('P1 SHORT', P1), ('P2 LONG', P2[P2.side == 'LONG']), ('P2 SHORT', P2[P2.side == 'SHORT'])):
        d = D.dropna(subset=['N72_ret'])
        x = (d['N72_ret'] - d['S_ret']).to_numpy(); (lo, hi), _ = boot_ci(x, (d['dec'] // 604800).to_numpy())
        n720 = D['N720_ret'].mean()
        print(f'  {lab}: S {d["S_ret"].mean():+.3f}%  N72 {d["N72_ret"].mean():+.3f}%  Δ {x.mean():+.3f}% [{lo:+.3f}, {hi:+.3f}]'
              f'   N720 {n720:+.3f}%   S stopped {np.isclose(d["S_gR"], -1).mean():.0%}')

    print('\n== ROBUSTNESS')
    compare(P1, 'N72', 'P1, W = trailing MAX', 'W72max')
    compare(P1, 'N72', 'P1, S with 0.05R slippage on stops', 'W72', slip=0.05)
    compare(P1[P1.symbol.isin(BOT4)], 'N72', 'P1, the bot\'s four coins', 'W72')
    for side in ('LONG', 'SHORT'):
        compare(P2[P2.side == side], 'N72', f'P2 {side}, W = trailing MAX', 'W72max')
    print('\nverdicts (primary): ' + ', '.join(f'{k} {x}' for k, x in v.items()))


if __name__ == '__main__':
    main()
