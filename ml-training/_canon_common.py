"""Shared helpers for the 2026-10-18 canon batteries (G4, G8): bars, ATR, matched-cell controls, stats, WRC."""
import os
import numpy as np
import pandas as pd
import channel_breakout_test as CB
import level_validation as LV
from rally_precursors import wk_boot_mean
from _payoff import simulate, PayoffParams

PATH = 'vision_backfill/klines_long'
FEE = 0.171
WEEK = 7 * 86400
BOUNDARY = int(pd.Timestamp('2025-12-29', tz='UTC').timestamp())
PRM = PayoffParams(wait_h=0, hold_h=72, stop_atr=2.0, tp_atr=6.0, fee_pct=FEE)
PRM_LIMIT = PayoffParams(wait_h=40, hold_h=72, stop_atr=2.0, tp_atr=6.0, fee_pct=FEE)
SYMS = sorted(f[:-4] for f in os.listdir(PATH) if f.endswith('.csv'))


def hourly(sym):
    p = pd.read_csv(f'{PATH}/{sym}.csv').sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
    p['ts'] = p['ts'].astype(np.int64); return p


def bars4h(p):
    b = CB.to_4h(p)
    v = p.groupby(p['ts'] // CB.BAR_S)['volume'].sum()
    b['volume'] = v.reindex(b['ts'] // CB.BAR_S).to_numpy()
    return b


def daily(p):
    day = p['ts'] // 86400
    d = p.assign(day=day).groupby('day').agg(ts=('ts', 'min'), open=('open', 'first'), high=('high', 'max'), low=('low', 'min'),
                                                close=('close', 'last'), volume=('volume', 'sum'), n=('ts', 'size')).reset_index(drop=True)
    d = d[d['n'] >= 20].reset_index(drop=True)
    d['ts'] = (d['ts'] // 86400) * 86400 + 86400 - CB.BAR_S     # the 4H bar whose close IS this day's midnight close
    return d


def atr(b):
    a = LV.atr_series(b['high'].to_numpy(float), b['low'].to_numpy(float), b['close'].to_numpy(float))
    return np.where(a > 0, a, b['close'].to_numpy(float) * 0.003)


def pool(sym, p, b4, cache_dir='flow_data/pool_cache'):
    """Take-all _payoff oppR for every development 4H bar, LONG and SHORT, with r1/r6 — cached."""
    os.makedirs(cache_dir, exist_ok=True); f = f'{cache_dir}/{sym}.pkl'
    if os.path.exists(f):
        return pd.read_pickle(f)
    a = atr(b4)
    feat = pd.DataFrame(dict(timestamp=b4['ts'].to_numpy(), price=b4['close'].to_numpy(), atrPercent=a / b4['close'].to_numpy() * 100))
    feat = feat[feat.timestamp < BOUNDARY].reset_index(drop=True)
    out = pd.DataFrame({'timestamp': feat['timestamp']})
    for side in ('LONG', 'SHORT'):
        o, _ = simulate(feat, p, symbol=sym, depth_atr=0.0, side=side, anchor='bar_close', entry_mode='market', params=PRM)
        out[side] = o.set_index('timestamp')['oppR'].reindex(out['timestamp']).to_numpy()
    mf = CB.momentum_frame(sym, b4).set_index('timestamp')
    out['r1'] = mf['r1'].reindex(out['timestamp']).to_numpy(); out['r6'] = mf['r6'].reindex(out['timestamp']).to_numpy()
    out['symbol'] = sym; out['half'] = CB.half_year(out['timestamp'].to_numpy()); out['week'] = out['timestamp'] // WEEK
    c = b4.set_index('ts')['close'].reindex(out['timestamp']).to_numpy()
    for k, nm in ((6, 'f6'), (18, 'f18')):
        fwd = b4.set_index('ts')['close'].shift(-k).reindex(out['timestamp']).to_numpy() / c - 1
        out[nm] = fwd
    out.to_pickle(f); return out


def cell_means(POOL):
    """Matched-cell mean oppR per side, keyed (symbol, half, b1, b6) with the momentum bins signed by side."""
    cells = {}
    for side, col in ((+1, 'LONG'), (-1, 'SHORT')):
        P_ = POOL.copy(); P_['b1'] = pd.cut(side * P_['r1'], CB.R1_EDGES, labels=False); P_['b6'] = pd.cut(side * P_['r6'], CB.R6_EDGES, labels=False)
        g = P_.groupby(['symbol', 'half', 'b1', 'b6'])[col].agg(['mean', 'size']); cells[side] = g[g['size'] >= 5]['mean']
    return cells


def attach_controls(E, POOL, cells, side_col='side'):
    """E needs symbol, timestamp, side (+1/-1). Adds oppR, exp_oppR, ex_oppR, f6/f18 and base rates of the claimed direction."""
    key = POOL.set_index(['symbol', 'timestamp'])
    idx = pd.MultiIndex.from_frame(E[['symbol', 'timestamp']])
    L = key['LONG'].reindex(idx).to_numpy(); S = key['SHORT'].reindex(idx).to_numpy()
    E = E.copy(); s = E[side_col].to_numpy()
    E['oppR'] = np.where(s > 0, L, S)
    E['r1'] = key['r1'].reindex(idx).to_numpy(); E['r6'] = key['r6'].reindex(idx).to_numpy()
    E['f6'] = key['f6'].reindex(idx).to_numpy(); E['f18'] = key['f18'].reindex(idx).to_numpy()
    E['half'] = CB.half_year(E['timestamp'].to_numpy()); E['week'] = E['timestamp'] // WEEK
    E['b1'] = pd.cut(s * E['r1'], CB.R1_EDGES, labels=False); E['b6'] = pd.cut(s * E['r6'], CB.R6_EDGES, labels=False)
    exp = np.full(len(E), np.nan)
    for side in (+1, -1):
        m = (s == side)
        if m.any():
            k = pd.MultiIndex.from_frame(E.loc[m, ['symbol', 'half', 'b1', 'b6']]); exp[m] = cells[side].reindex(k).to_numpy()
    E['exp_oppR'] = exp; E['ex_oppR'] = E['oppR'] - exp
    base = POOL.assign(up=POOL['f18'] > 0, dn=POOL['f18'] < 0).groupby(['symbol', 'half'])[['up', 'dn']].mean()
    k = pd.MultiIndex.from_frame(E[['symbol', 'half']])
    E['base'] = np.where(s > 0, base['up'].reindex(k).to_numpy(), base['dn'].reindex(k).to_numpy())
    E['correct'] = (np.sign(E['f18']) == s).astype(float)
    return E


def ci(x, w, seed=0):
    b = wk_boot_mean(np.asarray(x, float), np.asarray(w), seed=seed)
    return (np.nan, np.nan) if b is None else tuple(np.percentile(b, [2.5, 97.5]))


def p_two_sided(x, w, n_seeds=20):
    ps = []
    for s in range(n_seeds):
        b = wk_boot_mean(np.asarray(x, float), np.asarray(w), seed=s)
        if b is None: return np.nan
        ps.append(max(2 * min((b <= 0).mean(), (b >= 0).mean()), 1.0 / len(b)))
    return float(np.median(ps))


def holm(ps):
    ps = np.asarray(ps, float); m = len(ps); order = np.argsort(ps); out = np.full(m, np.nan); run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, ps[i] * (m - rank))); out[i] = run
    return out


def judge_cells(E, keys, min_n=50, min_weeks=30):
    """Per cell: n, weeks, P(correct) + CI, excess vs base + seed-median p, excess R + CI; Holm; verdict."""
    rows = []
    for k, g in E.groupby(keys):
        g = g.dropna(subset=['correct', 'base'])
        gg = g.dropna(subset=['ex_oppR'])
        judged = len(g) >= min_n and g.week.nunique() >= min_weeks
        row = dict(zip(keys, k if isinstance(k, tuple) else (k,)))
        row.update(n=len(g), weeks=g.week.nunique(), judged=judged)
        if judged:
            lo, hi = ci(g['correct'], g['week']); ex = (g['correct'] - g['base']).to_numpy()
            rlo, rhi = ci(gg['ex_oppR'], gg['week']) if len(gg) >= 5 else (np.nan, np.nan)
            row.update(p=g['correct'].mean(), lo=lo, hi=hi, ex_base=ex.mean(), pval=p_two_sided(ex, g['week']),
                       ex_R=gg['ex_oppR'].mean(), rlo=rlo, rhi=rhi, oppR=gg['oppR'].mean())
        rows.append(row)
    R = pd.DataFrame(rows)
    J = R[R.judged].copy()
    if len(J):
        J['holm'] = holm(J['pval'].fillna(1.0))
        def v(r):
            if r.lo > 0.55 and r.rlo > 0: return 'SUPPORTED'
            if r.hi < 0.55 and r.rhi < 0.02: return 'NOT SUPPORTED'
            return 'INCONCLUSIVE'
        J['verdict'] = J.apply(v, axis=1)
    return R, J


def wrc_cells(E, J, keys, B=2000, seed=0):
    """White's Reality Check across cells on the mean excess R, weeks resampled jointly."""
    weeks = np.array(sorted(E.week.unique())); widx = {w: i for i, w in enumerate(weeks)}
    S = np.zeros((len(weeks), len(J))); N = np.zeros_like(S)
    for j, (_, r) in enumerate(J.iterrows()):
        m = np.ones(len(E), bool)
        for kk in keys: m &= (E[kk] == r[kk]).to_numpy()
        g = E[m].dropna(subset=['ex_oppR']).groupby('week')['ex_oppR'].agg(['sum', 'size'])
        for w_, rr in g.iterrows(): S[widx[w_], j] = rr['sum']; N[widx[w_], j] = rr['size']
    fbar = S.sum(0) / np.maximum(N.sum(0), 1); V = np.nanmax(fbar)
    rng = np.random.default_rng(seed); mx = np.empty(B)
    for bi in range(B):
        idx = rng.integers(0, len(weeks), len(weeks)); fb = S[idx].sum(0) / np.maximum(N[idx].sum(0), 1); mx[bi] = np.nanmax(fb - fbar)
    return V, float((mx >= V).mean())


def print_cells(J, keys, title):
    print(f"\n  {title}")
    print(f"  {' / '.join(keys):<46}{'n':>7}{'wks':>5}  {'P(72h)':>7} {'CI':<16}{'vs base':>8}{'Holm':>6}  {'oppR':>8}{'exR':>8} {'CI':<18}  verdict")
    for _, r in J.iterrows():
        lab = ' / '.join(str(r[k]) for k in keys)
        print(f"  {lab:<46}{r.n:>7}{r.weeks:>5}  {r.p:>7.3f} [{r.lo:.3f}, {r.hi:.3f}]{r.ex_base:>+8.3f}{r.holm:>6.2f}  {r.oppR:>+8.4f}{r.ex_R:>+8.4f} [{r.rlo:+.4f}, {r.rhi:+.4f}]  {r.verdict}")
