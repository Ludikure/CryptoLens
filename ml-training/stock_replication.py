#!/usr/bin/env python3
"""Stock replication of Bulkowski's patterns (A), Grimes' pullback template (B) and Nison's candlesticks incl. the gap
patterns (C) on US stocks, daily bars 2009-2025. Pre-declared in docs/research/stock-replication.md (7581e54).

Run:  python3 stock_replication.py
"""
import sqlite3, sys
import numpy as np
import pandas as pd
import channel_breakout_test as CB
import chart_patterns_objects as G4
import candlestick_battery as G5
from rally_precursors import wk_boot_mean
import _canon_common as CC

DB = '../marketscope-worker/marketscope.db'
ETF = {'GLD', 'IWM', 'QQQ', 'SPY', 'TLT', 'XLE', 'XLF', 'XLK', 'XLV', 'DIA', 'XLY', 'XLP', 'XLI', 'XLU', 'XLC', 'HYG', 'VXX'}
WEEK = 7 * 86400
DEV_END = int(pd.Timestamp('2025-12-29', tz='UTC').timestamp())
WIDE_START = int(pd.Timestamp('2019-01-02', tz='UTC').timestamp())
SPLIT = int(pd.Timestamp('2020-01-01', tz='UTC').timestamp())
FEE = 0.05; STOP = 2.0; TGT = 6.0
H_PAT, H_CDL = 20, 5
ULT_CAP = 250


def load():
    c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
    d = pd.read_sql("select symbol, timestamp, open, high, low, close from candles where interval='1d' and symbol not like '%USDT'", c)
    d['ts'] = (d['timestamp'] // 1000).astype(np.int64)
    d = d[~d.symbol.isin(ETF)].sort_values(['symbol', 'ts']).drop_duplicates(['symbol', 'ts'])
    first = d.groupby('symbol').ts.min()
    long_ = sorted(first[first < 1250000000].index); wide = sorted(first[(first >= 1250000000) & (first <= 1546500000)].index)
    return {s: g.reset_index(drop=True) for s, g in d.groupby('symbol')}, long_, wide


def wilder_atr(b):
    h, l, c = (b[k].to_numpy(float) for k in ('high', 'low', 'close'))
    pc = np.r_[c[0], c[:-1]]; tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    a = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().to_numpy(); return np.where(a > 0, a, c * 0.003)


def sim(b, a, idx, side, H):
    """Vectorised daily trade: entry next open, 2 ATR stop / 6 ATR target, gap fills, stop precedence, exit close of session H."""
    o, h, l, c = (b[k].to_numpy(float) for k in ('open', 'high', 'low', 'close')); n = len(c)
    idx = np.asarray(idx, int); side = np.broadcast_to(np.asarray(side, float), idx.shape).copy()
    out = np.full(len(idx), np.nan); ok = idx + H < n
    i = idx[ok]; s = side[ok]; e = o[i + 1]; R = STOP * a[i]; st = e - s * R; tg = e + s * TGT * a[i]
    ex = np.full(len(i), np.nan); live = np.ones(len(i), bool)
    for k in range(1, H + 1):
        j = i + k
        if k > 1:
            gs = live & (s * (o[j] - st) <= 0); ex[gs] = o[j][gs]; live &= ~gs
            gt = live & (s * (o[j] - tg) >= 0); ex[gt] = tg[gt]; live &= ~gt
        adv = np.where(s > 0, l[j], h[j]); fav = np.where(s > 0, h[j], l[j])
        hs = live & (s * (adv - st) <= 0); ex[hs] = st[hs]; live &= ~hs
        ht = live & (s * (fav - tg) >= 0); ex[ht] = tg[ht]; live &= ~ht
        if k == H: ex[live] = c[j][live]; live[:] = False
    out[ok] = s * (ex - e) / R - (FEE / 100 * e) / R
    return out


def sim_ref(b, a, i, s, H):
    o, h, l, c = (b[k].to_numpy(float) for k in ('open', 'high', 'low', 'close'))
    if i + H >= len(c): return np.nan
    e = o[i + 1]; R = STOP * a[i]; st = e - s * R; tg = e + s * TGT * a[i]; x = None
    for k in range(1, H + 1):
        j = i + k
        if k > 1:
            if (s > 0 and o[j] <= st) or (s < 0 and o[j] >= st): x = o[j]; break
            if (s > 0 and o[j] >= tg) or (s < 0 and o[j] <= tg): x = tg; break
        if (s > 0 and l[j] <= st) or (s < 0 and h[j] >= st): x = st; break
        if (s > 0 and h[j] >= tg) or (s < 0 and l[j] <= tg): x = tg; break
    if x is None: x = c[i + H]
    return s * (x - e) / R - FEE / 100 * e / R


def ultimate(b, idx, side, dev_n):
    """Bulkowski-style move from the signal close to the extreme reached before a 20% reversal (closing basis), capped."""
    h, l, c = (b[k].to_numpy(float) for k in ('high', 'low', 'close'))
    idx = np.asarray(idx, int); s = np.broadcast_to(np.asarray(side, float), idx.shape)
    ext = np.where(s > 0, -np.inf, np.inf); live = np.ones(len(idx), bool); c0 = c[idx]
    ext = np.where(s > 0, c0, c0)
    for k in range(1, ULT_CAP + 1):
        j = idx + k; inb = live & (j < dev_n)
        live &= inb
        if not live.any(): break
        jj = np.minimum(j, len(c) - 1)
        ext = np.where(live & (s > 0), np.maximum(ext, h[jj]), np.where(live & (s < 0), np.minimum(ext, l[jj]), ext))
        rev = live & (((s > 0) & (c[jj] <= ext * 0.8)) | ((s < 0) & (c[jj] >= ext * 1.2)))
        live &= ~rev
    return np.where(s > 0, ext / c0 - 1, 1 - ext / c0)


def gap_patterns(b):
    o, h, l, c = (b[k].to_numpy(float) for k in ('open', 'high', 'low', 'close')); n = len(c)
    a = wilder_atr(b); body = np.abs(c - o); rng = np.maximum(h - l, 1e-12)
    avgb = pd.Series(body).rolling(10).mean().shift(1).to_numpy(); long_ = body >= 1.5 * avgb; small = body <= 0.5 * avgb; doji = body <= 0.1 * rng
    up, dn = c > o, c < o; top, bot = np.maximum(o, c), np.minimum(o, c)
    def sh(x, k): y = np.roll(x, k); y[:k] = x[0] if x.dtype != bool else False; return y
    cs = pd.Series(c); A = pd.Series(a)
    leg = {k: ((cs.shift(k) - cs.shift(k + 10)) / A.shift(k)).to_numpy() for k in (1, 2, 3)}
    ev = []
    def add(mask, name, side, lg, kind):
        want = -side if kind == 'rev' else side
        for i in np.flatnonzero(mask & np.isfinite(lg)):
            if kind == 'rev' and np.sign(lg[i]) != want: continue
            ev.append((int(i), name, side, bool(lg[i] * want >= 2.0)))
    m1 = sh(dn & long_, 2) & sh(small, 1) & (sh(top, 1) < sh(c, 2)) & up & (bot > sh(top, 1)) & (c > sh((o + c) / 2, 2))
    add(m1, 'morning star (both gaps)', +1, leg[3], 'rev')
    e1 = sh(up & long_, 2) & sh(small, 1) & (sh(bot, 1) > sh(c, 2)) & dn & (top < sh(bot, 1)) & (c < sh((o + c) / 2, 2))
    add(e1, 'evening star (both gaps)', -1, leg[3], 'rev')
    add(sh(dn, 2) & sh(doji, 1) & (sh(h, 1) < sh(l, 2)) & (sh(h, 1) < l) & up, 'abandoned baby bottom', +1, leg[3], 'rev')
    add(sh(up, 2) & sh(doji, 1) & (sh(l, 1) > sh(h, 2)) & (sh(l, 1) > h) & dn, 'abandoned baby top', -1, leg[3], 'rev')
    add(l > sh(h, 1), 'rising window', +1, leg[1], 'cont')
    add(h < sh(l, 1), 'falling window', -1, leg[1], 'cont')
    add(sh(up, 2) & sh(up, 1) & (sh(l, 1) > sh(h, 2)) & dn & (o > sh(bot, 1)) & (o < sh(top, 1)) & (c > sh(h, 2)) & (c < sh(l, 1)), 'upside tasuki gap', +1, leg[2], 'cont')
    add(sh(dn, 2) & sh(dn, 1) & (sh(h, 1) < sh(l, 2)) & up & (o > sh(bot, 1)) & (o < sh(top, 1)) & (c < sh(l, 2)) & (c > sh(h, 1)), 'downside tasuki gap', -1, leg[2], 'cont')
    E = pd.DataFrame(ev, columns=['i', 'pattern', 'side', 'ctx']); E = E[E.i >= 15]
    return E


def events(sym, b):
    """All arms' events on one stock (index i = signal close)."""
    bb = b.copy(); bb['ts'] = np.arange(len(b), dtype=np.int64) * 86400       # sessions as contiguous bars for the detectors
    out = []
    for f in (G4.lmw_events, G4.flag_events):
        e = f(bb, 'D')
        if len(e): out.append(pd.DataFrame(dict(arm='A', i=e['i'].astype(int), pattern=e['pattern'], side=e['side'].astype(int), ctx=True)))
    e = G4.grimes_events(bb, 'D')
    if len(e): out.append(pd.DataFrame(dict(arm='B', i=e['i'].astype(int), pattern=e['pattern'], side=e['side'].astype(int), ctx=True)))
    e, _ = G5.detect(bb, 86400)
    if len(e):
        out.append(pd.DataFrame(dict(arm='C', i=e['i'].astype(int), pattern=e['pattern'], side=e['side'].astype(int), ctx=False, raw=True)))
        x = e[e.ctx]; out.append(pd.DataFrame(dict(arm='C', i=x['i'].astype(int), pattern=x['pattern'], side=x['side'].astype(int), ctx=True)))
    g = gap_patterns(b)
    if len(g):
        out.append(pd.DataFrame(dict(arm='C', i=g['i'].astype(int), pattern=g['pattern'], side=g['side'].astype(int), ctx=False)))
        x = g[g.ctx]; out.append(pd.DataFrame(dict(arm='C', i=x['i'].astype(int), pattern=x['pattern'], side=x['side'].astype(int), ctx=True)))
    E = pd.concat(out, ignore_index=True); E['ctx'] = E['ctx'].astype(bool)
    E.loc[E.arm != 'C', 'ctx'] = True
    E['context'] = np.where(E.arm == 'C', np.where(E.ctx, 'ctx', 'raw'), '-')
    return E.drop(columns=['ctx', 'raw'], errors='ignore')


def per_symbol(sym, b, start_ts):
    a = wilder_atr(b); c = b['close'].to_numpy(float); ts = b['ts'].to_numpy(np.int64); n = len(c)
    dev_n = int(np.searchsorted(ts, DEV_END))
    r1 = np.full(n, np.nan); r6 = np.full(n, np.nan); r1[1:] = (c[1:] - c[:-1]) / a[1:]; r6[6:] = (c[6:] - c[:-6]) / a[6:]
    fwd = {H: np.r_[c[H:] / c[:-H] - 1, np.full(H, np.nan)] for H in (1, 5, 10, 20)}
    valid = np.flatnonzero((ts >= start_ts) & (ts < DEV_END) & (np.arange(n) >= 40))
    pool = pd.DataFrame(dict(symbol=sym, i=valid, ts=ts[valid], r1=r1[valid], r6=r6[valid]))
    for H in (H_CDL, H_PAT):
        for sd, nm in ((1, 'L'), (-1, 'S')): pool[f'{nm}{H}'] = sim(b, a, valid, sd, H)
    for H in (5, 20): pool[f'f{H}'] = fwd[H][valid]
    for sd, nm in ((1, 'L'), (-1, 'S')): pool[f'u{nm}'] = ultimate(b, valid, sd, dev_n)
    hi20 = pd.Series(c).rolling(20).max().shift(1).to_numpy(); lo20 = pd.Series(c).rolling(20).min().shift(1).to_numpy()
    pool['brkL'] = c[valid] > hi20[valid]; pool['brkS'] = c[valid] < lo20[valid]
    E = events(sym, b); E = E[(E.i >= 40) & (ts[np.minimum(E.i, n - 1)] >= start_ts) & (ts[np.minimum(E.i, n - 1)] < DEV_END)].copy()
    E['symbol'] = sym; E['ts'] = ts[E.i]; E['r1'] = r1[E.i]; E['r6'] = r6[E.i]
    E['H'] = np.where(E.arm == 'C', H_CDL, H_PAT)
    E['oppR'] = np.nan
    for H in (H_CDL, H_PAT):
        m = (E.H == H).to_numpy()
        if m.any(): E.loc[m, 'oppR'] = sim(b, a, E.i[m].to_numpy(), E.side[m].to_numpy(), H)
    for H in (1, 5, 10, 20): E[f'f{H}'] = fwd[H][E.i]
    E['ult'] = np.nan
    mA = (E.arm == 'A').to_numpy()
    if mA.any(): E.loc[mA, 'ult'] = ultimate(b, E.i[mA].to_numpy(), E.side[mA].to_numpy(), dev_n)
    # pattern-free breakouts: no arm-A event within 10 sessions
    near = np.zeros(n, bool)
    for i in E.i[mA]: near[max(0, i - 10):i + 11] = True
    pool['free'] = ~near[valid]
    return pool, E, (b, a)


def ci(x, w, seed=0):
    bt = wk_boot_mean(np.asarray(x, float), np.asarray(w))
    return (np.nan, np.nan) if bt is None else tuple(np.percentile(bt, [2.5, 97.5]))


def attach(E, P):
    E = E.copy(); E['half'] = CB.half_year(E.ts.to_numpy()); E['week'] = E.ts // WEEK
    P = P.copy(); P['half'] = CB.half_year(P.ts.to_numpy())
    exp = np.full(len(E), np.nan); base = np.full(len(E), np.nan)
    for sd, nm in ((1, 'L'), (-1, 'S')):
        Q = P.assign(b1=pd.cut(sd * P.r1, CB.R1_EDGES, labels=False), b6=pd.cut(sd * P.r6, CB.R6_EDGES, labels=False))
        for H in (H_CDL, H_PAT):
            g = Q.groupby(['symbol', 'half', 'b1', 'b6'])[f'{nm}{H}'].agg(['mean', 'size']); g = g[g['size'] >= 5]['mean']
            m = ((E.side == sd) & (E.H == H)).to_numpy()
            if m.any():
                k = pd.MultiIndex.from_arrays([E.symbol[m], E.half[m], pd.cut(sd * E.r1[m], CB.R1_EDGES, labels=False), pd.cut(sd * E.r6[m], CB.R6_EDGES, labels=False)])
                exp[m] = g.reindex(k).to_numpy()
            fb = Q.assign(ok=(sd * Q[f'f{H}'] > 0).astype(float).where(Q[f'f{H}'].notna())).groupby(['symbol', 'half'])['ok'].mean()
            if m.any(): base[m] = fb.reindex(pd.MultiIndex.from_arrays([E.symbol[m], E.half[m]])).to_numpy()
    E['exp'] = exp; E['exR'] = E.oppR - exp; E['base'] = base
    E['fH'] = np.where(E.H == H_CDL, E.f5, E.f20); E['correct'] = (np.sign(E.fH) == E.side).astype(float).where(E.fH.notna())
    return E


def judge(E, keys):
    rows = []
    for k, g in E.groupby(keys):
        g = g.dropna(subset=['correct', 'base']); gg = g.dropna(subset=['exR'])
        r = dict(zip(keys, k)); r.update(n=len(g), weeks=g.week.nunique()); r['judged'] = r['n'] >= 50 and r['weeks'] >= 30
        if r['judged']:
            lo, hi = ci(g.correct, g.week); ex = (g.correct - g.base).to_numpy(); rlo, rhi = ci(gg.exR, gg.week)
            r.update(p=g.correct.mean(), lo=lo, hi=hi, ex_base=ex.mean(), pval=CC.p_two_sided(ex, g.week.to_numpy()),
                     oppR=gg.oppR.mean(), exR=gg.exR.mean(), rlo=rlo, rhi=rhi)
            for nm, m in (('09_19', g.ts < SPLIT), ('20_25', g.ts >= SPLIT)):
                q = gg[m.reindex(gg.index).fillna(False).to_numpy()]
                r[f'exR_{nm}'] = q.exR.mean() if len(q) >= 20 else np.nan
        rows.append(r)
    R = pd.DataFrame(rows); J = R[R.judged].copy()
    if len(J):
        J['holm'] = CC.holm(J.pval.fillna(1.0))
        J['verdict'] = np.where((J.lo > 0.55) & (J.rlo > 0), 'SUPPORTED', np.where((J.hi < 0.55) & (J.rhi < 0.02), 'NOT SUPPORTED', 'INCONCLUSIVE'))
    return R, J


def wrc(E, J, keys, B=2000, seed=0):
    E = E.dropna(subset=['exR']); weeks = np.array(sorted(E.week.unique())); wi = {w: i for i, w in enumerate(weeks)}
    S = np.zeros((len(weeks), len(J))); N = np.zeros_like(S)
    for j, (_, r) in enumerate(J.iterrows()):
        m = np.ones(len(E), bool)
        for kk in keys: m &= (E[kk] == r[kk]).to_numpy()
        g = E[m].groupby('week').exR.agg(['sum', 'size'])
        ii = [wi[w] for w in g.index]; S[ii, j] = g['sum'].to_numpy(); N[ii, j] = g['size'].to_numpy()
    fbar = S.sum(0) / np.maximum(N.sum(0), 1); V = fbar.max(); rng = np.random.default_rng(seed); mx = np.empty(B)
    for bi in range(B):
        ix = rng.integers(0, len(weeks), len(weeks)); mx[bi] = np.max(S[ix].sum(0) / np.maximum(N[ix].sum(0), 1) - fbar)
    return V, float((mx >= V).mean())


def show(J, keys, title):
    print(f"\n  {title}")
    print(f"  {' / '.join(keys):<52}{'n':>6}{'wks':>5}  {'P':>6} {'CI':<15}{'vs base':>8}{'Holm':>6} {'netR':>7}{'exR':>8} {'CI':<17}{'09-19':>7}{'20-25':>7}  verdict")
    for _, r in J.iterrows():
        lab = ' / '.join(str(r[k]) for k in keys)
        print(f"  {lab:<52}{r.n:>6}{r.weeks:>5}  {r.p:>6.3f} [{r.lo:.3f},{r.hi:.3f}]{r.ex_base:>+8.3f}{r.holm:>6.2f} {r.oppR:>+7.3f}{r.exR:>+8.3f} [{r.rlo:+.3f},{r.rhi:+.3f}]{r.exR_09_19:>+7.3f}{r.exR_20_25:>+7.3f}  {r.verdict}")


def main():
    D, LONG, WIDE = load()
    print(f'STOCK REPLICATION. long panel {len(LONG)} stocks from 2009-05, wide panel {len(WIDE)} stocks from 2019-01; development < 2025-12-29', flush=True)
    # simulator parity with the bar-by-bar reference
    rng = np.random.default_rng(1); b, a = D[LONG[0]], wilder_atr(D[LONG[0]]); bad = 0
    for sym in rng.choice(LONG, 10, replace=False):
        b = D[sym]; a = wilder_atr(b); ii = rng.integers(20, len(b) - 25, 500); ss = rng.choice([1, -1], 500)
        for H in (H_CDL, H_PAT):
            v = sim(b, a, ii, ss, H); r = np.array([sim_ref(b, a, i, s, H) for i, s in zip(ii, ss)])
            bad += int(np.sum(~np.isclose(v, r, atol=1e-12, equal_nan=True)))
    assert bad == 0, f'simulator parity failed on {bad} rows'
    print('  simulator == bar-by-bar reference on 10,000 rows', flush=True)
    res = {}
    for panel, syms, start in (('long', LONG, 0), ('wide', WIDE, WIDE_START)):
        P, EV = [], []
        for s in syms:
            p, e, _ = per_symbol(s, D[s], start); P.append(p); EV.append(e)
        P = pd.concat(P, ignore_index=True); E = attach(pd.concat(EV, ignore_index=True), P)
        res[panel] = (P, E); print(f'  {panel}: {len(E):,} events, {len(P):,} pool bars', flush=True)
    P, E = res['long']; Pw, Ew = res['wide']
    keys = ['arm', 'pattern', 'side', 'context']
    allJ = []
    for arm, title in (('A', 'A2 BULKOWSKI PATTERNS: direction at 20 sessions vs base; trade vs matched cell'),
                       ('B', 'B GRIMES TEMPLATE, THE ANTI, STREAKS: 20 sessions'), ('C', 'C NISON CANDLESTICKS (+gap patterns): 5 sessions')):
        R, J = judge(E[E.arm == arm], keys); _, Jw = judge(Ew[Ew.arm == arm], keys)
        J = J.merge(Jw[keys + ['exR', 'p', 'n']].rename(columns={'exR': 'exR_wide', 'p': 'p_wide', 'n': 'n_wide'}), on=keys, how='left')
        J.loc[(J.verdict == 'SUPPORTED') & ~(np.sign(J.exR_wide) == np.sign(J.exR)), 'verdict'] = 'SUPPORTED-unreplicated'
        show(J.sort_values(['side', 'pattern', 'context']), keys, title)
        print('  wide panel, same cells (n / P / exR): ' + '; '.join(f"{r.pattern[:22]}{'/' + r.context if r.context != '-' else ''}{r.side:+d} {int(r.n_wide) if r.n_wide == r.n_wide else 0}/{r.p_wide:.3f}/{r.exR_wide:+.3f}" for _, r in J.iterrows() if r.n_wide == r.n_wide))
        sm = R[~R.judged]; print('  too few to judge: ' + ', '.join(f"{p}/{c}{s:+d}({n})" for p, c, s, n in zip(sm.pattern, sm.context, sm.side, sm.n)))
        V, pw = wrc(E[E.arm == arm], J, keys); print(f"  WRC across {len(J)} cells: best exR {V:+.4f}, p {pw:.3f}; verdicts {J.verdict.value_counts().to_dict()}; Holm min {J.holm.min():.3f}")
        allJ.append(J)
    # A1: Bulkowski's kind of number with and without a control
    print('\n  A1 MOVE TO THE ULTIMATE HIGH / LOW (20% reversal, <=250 sessions) and the 5% FAILURE RATE: pattern vs controls (long panel)')
    P_ = P.copy(); P_['half'] = CB.half_year(P_.ts.to_numpy())
    print(f"  {'pattern':<30}{'side':>5}{'n':>6}  {'mean move':>9} {'median':>7} {'fail<5%':>8} | {'matched day':>11} {'fail':>6} | {'free 20d brk':>12} {'fail':>6} | ratio vs matched / brk")
    A = E[E.arm == 'A'].dropna(subset=['ult'])
    rows = []
    for (pat, sd), g in A.groupby(['pattern', 'side']):
        nm = 'L' if sd > 0 else 'S'
        Q = P_.assign(b1=pd.cut(sd * P_.r1, CB.R1_EDGES, labels=False), b6=pd.cut(sd * P_.r6, CB.R6_EDGES, labels=False))
        cm = Q.groupby(['symbol', 'half', 'b1', 'b6'])[f'u{nm}'].agg(['mean', 'size']); cf = Q.assign(fl=Q[f'u{nm}'] < 0.05).groupby(['symbol', 'half', 'b1', 'b6'])['fl'].mean()
        k = pd.MultiIndex.from_arrays([g.symbol, g.half, pd.cut(sd * g.r1, CB.R1_EDGES, labels=False), pd.cut(sd * g.r6, CB.R6_EDGES, labels=False)])
        cmv = cm[cm['size'] >= 5]['mean'].reindex(k).to_numpy(); cfv = cf[cm['size'] >= 5].reindex(k).to_numpy()
        F = Q[Q[f'brk{nm}'] & Q.free]; fm = F.groupby(['symbol', 'half'])[f'u{nm}'].mean(); ff = F.assign(fl=F[f'u{nm}'] < 0.05).groupby(['symbol', 'half'])['fl'].mean()
        k2 = pd.MultiIndex.from_arrays([g.symbol, g.half]); fmv = fm.reindex(k2).to_numpy(); ffv = ff.reindex(k2).to_numpy()
        u = g.ult.to_numpy()
        r = dict(pattern=pat, side=sd, n=len(g), mean=u.mean(), median=np.median(u), fail=(u < 0.05).mean(), m_mean=np.nanmean(cmv), m_fail=np.nanmean(cfv), b_mean=np.nanmean(fmv), b_fail=np.nanmean(ffv))
        rows.append(r)
        print(f"  {pat:<30}{sd:>+5}{len(g):>6}  {r['mean']:>9.1%} {r['median']:>7.1%} {r['fail']:>8.1%} | {r['m_mean']:>11.1%} {r['m_fail']:>6.1%} | {r['b_mean']:>12.1%} {r['b_fail']:>6.1%} | {r['mean'] / r['m_mean']:>5.2f} / {r['mean'] / r['b_mean']:>5.2f}")
    J = pd.concat(allJ, ignore_index=True)
    sup = J[J.verdict == 'SUPPORTED']
    print('\n  ' + ('holdout not opened (no replicated SUPPORTED cell).' if sup.empty else 'HOLDOUT to open for: ' + ', '.join(sup.pattern)))
    J.to_csv('flow_data/stock_replication_cells.csv', index=False); pd.DataFrame(rows).to_csv('flow_data/stock_replication_ultimate.csv', index=False)
    E.to_csv('flow_data/stock_replication_events.csv.gz', index=False)


if __name__ == '__main__' and '--holdout' not in sys.argv:
    main()


def holdout(pattern='broadening bottom', side=+1, arm='A'):
    """Opened once, for the development SUPPORTED cell(s). Same simulator, controls rebuilt on holdout bars."""
    global DEV_END
    D, LONG, WIDE = load(); dev = DEV_END; END = 10 ** 12
    for panel, syms in (('long', LONG), ('wide', WIDE)):
        P, EV = [], []
        DEV_END = END
        for s in syms:
            p, e, _ = per_symbol(s, D[s], dev); P.append(p); EV.append(e)
        DEV_END = dev
        P = pd.concat(P, ignore_index=True); E = attach(pd.concat(EV, ignore_index=True), P)
        g = E[(E.arm == arm) & (E.pattern == pattern) & (E.side == side)].dropna(subset=['correct'])
        gg = g.dropna(subset=['exR'])
        lo, hi = ci(g.correct, g.week) if g.week.nunique() >= 5 else (np.nan, np.nan)
        rlo, rhi = ci(gg.exR, gg.week) if gg.week.nunique() >= 5 else (np.nan, np.nan)
        print(f"  HOLDOUT {panel}: {pattern} {side:+d}  n {len(g)} in {g.week.nunique()} weeks  P {g.correct.mean():.3f} [{lo:.3f},{hi:.3f}]  base {g.base.mean():.3f}  "
              f"netR {gg.oppR.mean():+.3f}  exR {gg.exR.mean():+.3f} [{rlo:+.3f},{rhi:+.3f}]  ({g.ts.min() and pd.to_datetime(g.ts.min(), unit='s').date()} -> {pd.to_datetime(g.ts.max(), unit='s').date()})")


if __name__ == '__main__' and '--holdout' in sys.argv:
    holdout()
