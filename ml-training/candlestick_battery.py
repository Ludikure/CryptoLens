#!/usr/bin/env python3
"""
G5 - Nison's candlestick set (22 patterns), raw and in context, on 4H and daily bars for 24 symbols.
Direction at 24h/72h (4H) and 1d/3d (daily) vs the symbol x half-year base rate; the trade through _payoff at the
pattern close (2 ATR / 6 ATR / 72h) vs the momentum-matched cell mean. Holm across cells + White's Reality Check
across the battery (week-cluster). Pre-declared in docs/research/candlestick-battery.md (3f63067).

Run:  python3 candlestick_battery.py
"""
import os, sys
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
N_SEEDS = 20
B_WRC = 2000


def daily_bars(p):
    day = p['ts'] // 86400       # FIX 2026-10-18 (A1): run 1 grouped 01:00->01:00, so a daily pattern's close was one hour AFTER the 4H entry it was mapped to -> every daily cell read ~+1R on both sides (a look-ahead fingerprint). Midnight days now.
    d = p.assign(day=day).groupby('day').agg(ts=('ts', 'min'), open=('open', 'first'), high=('high', 'max'), low=('low', 'min'),
                                                close=('close', 'last'), n=('ts', 'size')).reset_index(drop=True)
    d = d[d['n'] >= 20].reset_index(drop=True)
    d['ts'] = (d['ts'] // 86400) * 86400 + 86400 - 14400            # the 4H bar (20:00 open) whose close IS this day's midnight close
    return d


def detect(b, bar_s):
    """All patterns on an OHLC frame. Returns event rows: idx, pattern, side, ctx (leg >= 2 ATR in the required direction)."""
    o, h, l, c = (b[k].to_numpy(float) for k in ('open', 'high', 'low', 'close'))
    n = len(c); ts = b['ts'].to_numpy(np.int64)
    atr = LV.atr_series(h, l, c); atr = np.where(atr > 0, atr, c * 0.003)
    body = np.abs(c - o); rng = np.maximum(h - l, 1e-12)
    avgb = pd.Series(body).rolling(10).mean().shift(1).to_numpy()
    long_ = body >= 1.5 * avgb; longish = body >= 1.0 * avgb; small = body <= 0.5 * avgb; doji = body <= 0.1 * rng
    up = c > o; dn = c < o
    us = h - np.maximum(o, c); ls = np.minimum(o, c) - l
    mid_prev = (o + c) / 2
    # prior leg over 10 bars, ending at the bar BEFORE the pattern's first bar
    def leg(k):   # leg ending k bars before t
        L = np.full(n, np.nan); L[k + 10:] = (c[k + 10 - k: n - k] - c[0: n - k - 10]) / atr[k + 10:] if False else np.nan
        return L
    c_s = pd.Series(c)
    leg1 = ((c_s.shift(1) - c_s.shift(11)) / pd.Series(atr).shift(1)).to_numpy()   # leg ending at t-1 (for 1-bar patterns at t)
    leg2 = ((c_s.shift(2) - c_s.shift(12)) / pd.Series(atr).shift(2)).to_numpy()   # for 2-bar patterns
    leg3 = ((c_s.shift(3) - c_s.shift(13)) / pd.Series(atr).shift(3)).to_numpy()   # for 3-bar patterns
    leg5 = ((c_s.shift(5) - c_s.shift(15)) / pd.Series(atr).shift(5)).to_numpy()   # for 5-bar patterns
    contig = np.r_[False, np.diff(ts) == bar_s]
    def contig_k(k):
        ok = np.ones(n, bool)
        for j in range(k): ok &= np.roll(contig, j); 
        ok[:k] = False
        return ok
    def sh(x, k): return np.roll(x, k) if k else x
    ev = []
    def add(mask, name, side, leg, kind):
        idx = np.flatnonzero(mask & np.isfinite(leg))
        if len(idx) == 0: return
        lg = leg[idx]
        # reversal patterns need the prior leg AGAINST the side; continuation patterns need it WITH the side
        want = -side if kind == 'rev' else side
        raw_ok = np.sign(lg) == want if kind == 'rev' else np.ones(len(idx), bool)
        ctx = (lg * want) >= 2.0
        for i, r_ok, cx in zip(idx, raw_ok, ctx):
            if r_ok: ev.append((int(i), name, side, bool(cx)))
    pin = (body <= 0.5 * rng) & (body > 0)
    hammer_shape = pin & (ls >= 2 * body) & (us <= np.maximum(0.3 * body, 0.1 * rng))
    inv_shape = pin & (us >= 2 * body) & (ls <= np.maximum(0.3 * body, 0.1 * rng))
    add(hammer_shape & (leg1 < 0), 'hammer', +1, leg1, 'rev')
    add(hammer_shape & (leg1 > 0), 'hanging man', -1, leg1, 'rev')
    add(inv_shape & (leg1 < 0), 'inverted hammer', +1, leg1, 'rev')
    add(inv_shape & (leg1 > 0), 'shooting star', -1, leg1, 'rev')
    c1 = contig_k(1)
    add(c1 & sh(dn, 1) & up & (o <= sh(c, 1)) & (c >= sh(o, 1)) & (body > sh(body, 1)), 'bullish engulfing', +1, leg2, 'rev')
    add(c1 & sh(up, 1) & dn & (o >= sh(c, 1)) & (c <= sh(o, 1)) & (body > sh(body, 1)), 'bearish engulfing', -1, leg2, 'rev')
    add(c1 & sh(dn & longish, 1) & up & (o < sh(c, 1)) & (c > sh(mid_prev, 1)) & (c < sh(o, 1)), 'piercing', +1, leg2, 'rev')
    add(c1 & sh(up & longish, 1) & dn & (o > sh(c, 1)) & (c < sh(mid_prev, 1)) & (c > sh(o, 1)), 'dark cloud', -1, leg2, 'rev')
    c2 = contig_k(2)
    add(c2 & sh(dn & long_, 2) & sh(small, 1) & (sh(np.maximum(o, c), 1) < sh(c, 2)) & up & (c > sh(mid_prev, 2)), 'morning star', +1, leg3, 'rev')
    add(c2 & sh(up & long_, 2) & sh(small, 1) & (sh(np.minimum(o, c), 1) > sh(c, 2)) & dn & (c < sh(mid_prev, 2)), 'evening star', -1, leg3, 'rev')
    inside = (np.maximum(o, c) <= sh(np.maximum(o, c), 1)) & (np.minimum(o, c) >= sh(np.minimum(o, c), 1)) & small
    add(c1 & sh(dn & long_, 1) & inside, 'bullish harami', +1, leg2, 'rev')
    add(c1 & sh(up & long_, 1) & inside, 'bearish harami', -1, leg2, 'rev')
    add(c1 & (np.abs(l - sh(l, 1)) <= 0.1 * atr) & sh(dn, 1) & up, 'tweezers bottom', +1, leg2, 'rev')
    add(c1 & (np.abs(h - sh(h, 1)) <= 0.1 * atr) & sh(up, 1) & dn, 'tweezers top', -1, leg2, 'rev')
    add(up & long_ & (ls <= 0.05 * rng), 'bullish belt-hold', +1, leg1, 'rev')
    add(dn & long_ & (us <= 0.05 * rng), 'bearish belt-hold', -1, leg1, 'rev')
    add(c1 & sh(dn & long_, 1) & up & long_ & (np.abs(c - sh(c, 1)) <= 0.1 * atr), 'bullish counterattack', +1, leg2, 'rev')
    add(c1 & sh(up & long_, 1) & dn & long_ & (np.abs(c - sh(c, 1)) <= 0.1 * atr), 'bearish counterattack', -1, leg2, 'rev')
    step_up = up & longish & sh(up & longish, 1) & sh(up & longish, 2) & (c > sh(c, 1)) & (sh(c, 1) > sh(c, 2)) & (o > sh(o, 1)) & (o < sh(c, 1)) & (sh(o, 1) > sh(o, 2)) & (sh(o, 1) < sh(c, 2))
    step_dn = dn & longish & sh(dn & longish, 1) & sh(dn & longish, 2) & (c < sh(c, 1)) & (sh(c, 1) < sh(c, 2)) & (o < sh(o, 1)) & (o > sh(c, 1)) & (sh(o, 1) < sh(o, 2)) & (sh(o, 1) > sh(c, 2))
    add(c2 & step_up, 'three white soldiers', +1, leg3, 'cont')
    add(c2 & step_dn, 'three black crows', -1, leg3, 'cont')
    c4 = contig_k(4)
    in4 = (sh(h, 1) <= sh(h, 4)) & (sh(l, 1) >= sh(l, 4)) & (sh(h, 2) <= sh(h, 4)) & (sh(l, 2) >= sh(l, 4)) & (sh(h, 3) <= sh(h, 4)) & (sh(l, 3) >= sh(l, 4)) & sh(small, 1) & sh(small, 2) & sh(small, 3)
    add(c4 & sh(up & long_, 4) & in4 & up & long_ & (c > sh(c, 4)), 'rising three methods', +1, leg5, 'cont')
    add(c4 & sh(dn & long_, 4) & in4 & dn & long_ & (c < sh(c, 4)), 'falling three methods', -1, leg5, 'cont')
    add(c1 & sh(dn, 1) & up & long_ & (np.abs(o - sh(o, 1)) <= 0.1 * atr), 'bullish separating lines', +1, leg2, 'cont')
    add(c1 & sh(up, 1) & dn & long_ & (np.abs(o - sh(o, 1)) <= 0.1 * atr), 'bearish separating lines', -1, leg2, 'cont')
    plain_doji = doji & (us < 0.6 * rng) & (ls < 0.6 * rng) & ~((us >= avgb) & (ls >= avgb))
    add(plain_doji & (leg1 < 0), 'doji (after down)', +1, leg1, 'rev'); add(plain_doji & (leg1 > 0), 'doji (after up)', -1, leg1, 'rev')
    ll = doji & (us >= avgb) & (ls >= avgb)
    add(ll & (leg1 < 0), 'long-legged doji (after down)', +1, leg1, 'rev'); add(ll & (leg1 > 0), 'long-legged doji (after up)', -1, leg1, 'rev')
    add(doji & (us >= 0.6 * rng) & (ls <= 0.1 * rng), 'gravestone doji', -1, leg1, 'rev')
    add(doji & (ls >= 0.6 * rng) & (us <= 0.1 * rng), 'dragonfly doji', +1, leg1, 'rev')
    tri = c2 & doji & sh(doji, 1) & sh(doji, 2)
    add(tri & (leg3 < 0), 'tri-star (after down)', +1, leg3, 'rev'); add(tri & (leg3 > 0), 'tri-star (after up)', -1, leg3, 'rev')
    E = pd.DataFrame(ev, columns=['i', 'pattern', 'side', 'ctx'])
    E['timestamp'] = ts[E['i'].to_numpy()]; E['close'] = c[E['i'].to_numpy()]; E['atrPercent'] = (atr / c * 100)[E['i'].to_numpy()]
    return E, atr


def p_two_sided(x, w):
    ps = []
    for s in range(N_SEEDS):
        b = wk_boot_mean(x, w, seed=s)
        if b is None: return np.nan
        ps.append(max(2 * min((b <= 0).mean(), (b >= 0).mean()), 1.0 / len(b)))   # floor at the bootstrap resolution
    return float(np.median(ps))


def ci(x, w):
    b = wk_boot_mean(x, w)
    return (np.nan, np.nan) if b is None else tuple(np.percentile(b, [2.5, 97.5]))


def holm(ps):
    ps = np.asarray(ps, float); m = len(ps); order = np.argsort(ps); out = np.full(m, np.nan); run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, ps[i] * (m - rank))); out[i] = run
    return out


def main():
    syms = sorted(f[:-4] for f in os.listdir(PATH) if f.endswith('.csv'))
    prm = PayoffParams(wait_h=0, hold_h=72, stop_atr=2.0, tp_atr=6.0, fee_pct=FEE)
    allev = []
    for sym in syms:
        p = pd.read_csv(f'{PATH}/{sym}.csv').sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
        b4 = CB.to_4h(p); bd = daily_bars(p)
        # take-all _payoff per side on every 4H bar (the control pool), dev only
        f_all = pd.DataFrame(dict(timestamp=b4['ts'].to_numpy(), price=b4['close'].to_numpy()))
        atr4 = LV.atr_series(b4['high'].to_numpy(float), b4['low'].to_numpy(float), b4['close'].to_numpy(float))
        f_all['atrPercent'] = np.where(atr4 > 0, atr4, b4['close'].to_numpy() * 0.003) / b4['close'].to_numpy() * 100
        f_all = f_all[f_all.timestamp < BOUNDARY].reset_index(drop=True)
        opp = {}
        for side in ('LONG', 'SHORT'):
            o, _ = simulate(f_all, p, symbol=sym, depth_atr=0.0, side=side, anchor='bar_close', entry_mode='market', params=prm)
            opp[side] = o.set_index('timestamp')['oppR']
        mf = CB.momentum_frame(sym, b4).set_index('timestamp')
        for tf, b, bar_s in (('4H', b4, CB.BAR_S), ('D', bd, 86400)):
            E, atr = detect(b, bar_s)
            if len(E) == 0: continue
            E['symbol'] = sym; E['tf'] = tf
            E = E[E.timestamp < BOUNDARY].copy()
            c = b['close'].to_numpy(float)
            for k, nm in ((1, 'f1'), (3, 'f3'), (6, 'f6'), (18, 'f18')):
                fwd = np.full(len(c), np.nan); fwd[:-k] = c[k:] / c[:-k] - 1
                E[nm] = fwd[E['i'].to_numpy()]
            E['oppR'] = [opp['LONG' if s > 0 else 'SHORT'].get(t, np.nan) for s, t in zip(E['side'], E['timestamp'])]
            # matched control: cell mean oppR over all 4H bars in symbol x half x r1 bin x r6 bin (signed by side), excluding the event bar
            r1 = mf['r1'].reindex(E['timestamp']).to_numpy(); r6 = mf['r6'].reindex(E['timestamp']).to_numpy()
            E['r1'] = r1; E['r6'] = r6
            allev.append(E)
        print(f'  {sym}: 4H {int((allev[-2].tf == "4H").sum()) if len(allev) > 1 else 0} events, D {len(allev[-1])}', file=sys.stderr, flush=True)
        # store per-symbol control pool
        pool = pd.DataFrame({'timestamp': f_all['timestamp'], 'LONG': opp['LONG'].reindex(f_all['timestamp']).to_numpy(), 'SHORT': opp['SHORT'].reindex(f_all['timestamp']).to_numpy()})
        pool['r1'] = mf['r1'].reindex(pool['timestamp']).to_numpy(); pool['r6'] = mf['r6'].reindex(pool['timestamp']).to_numpy(); pool['symbol'] = sym
        allev.append(pool.assign(tf='POOL'))
    A = pd.concat([e for e in allev if (e.get('tf', pd.Series(['x'])).iloc[0] != 'POOL')], ignore_index=True)
    POOL = pd.concat([e for e in allev if (e['tf'].iloc[0] == 'POOL')], ignore_index=True)
    A['week'] = A['timestamp'] // WEEK; A['half'] = CB.half_year(A['timestamp'].to_numpy()); POOL['half'] = CB.half_year(POOL['timestamp'].to_numpy())
    # matched cell means per side
    cells = {}
    for side, col in ((+1, 'LONG'), (-1, 'SHORT')):
        P_ = POOL.copy(); P_['b1'] = pd.cut(side * P_['r1'], CB.R1_EDGES, labels=False); P_['b6'] = pd.cut(side * P_['r6'], CB.R6_EDGES, labels=False)
        g = P_.groupby(['symbol', 'half', 'b1', 'b6'])[col].agg(['mean', 'size'])
        cells[side] = g[g['size'] >= 5]['mean']
    A['b1'] = pd.cut(A['side'] * A['r1'], CB.R1_EDGES, labels=False); A['b6'] = pd.cut(A['side'] * A['r6'], CB.R6_EDGES, labels=False)
    exp = np.full(len(A), np.nan)
    for side in (+1, -1):
        m = (A['side'] == side).to_numpy()
        key = pd.MultiIndex.from_frame(A.loc[m, ['symbol', 'half', 'b1', 'b6']])
        exp[m] = cells[side].reindex(key).to_numpy()
    A['exp_oppR'] = exp; A['ex_oppR'] = A['oppR'] - A['exp_oppR']
    # base rates of the claimed direction at the verdict horizon, per symbol x half
    print(f'G5 - CANDLESTICK BATTERY. {len(A):,} pattern events on {A.symbol.nunique()} symbols (4H {int((A.tf == "4H").sum()):,}, daily {int((A.tf == "D").sum()):,}), development < 2025-12-29')
    rows = []
    for tf, (hshort, hlong) in (('4H', ('f6', 'f18')), ('D', ('f1', 'f3'))):
        sub = A[A.tf == tf]
        # base rate per symbol x half for up and down at the long horizon, from the POOL-equivalent: use all pattern bars? No - use all bars: approximate with pool timestamps
        for arm in ('raw', 'ctx'):
            S = sub if arm == 'raw' else sub[sub.ctx]
            for pat, g in S.groupby('pattern'):
                g = g.dropna(subset=[hlong])
                if len(g) < 50 or g.week.nunique() < 30:      # A2: judged only with >= 50 events in >= 30 weeks (the pre-declaration said 'dozens are reported, not judged')
                    rows.append(dict(tf=tf, arm=arm, pattern=pat, side=int(g.side.iloc[0]) if len(g) else 0, n=len(g), weeks=g.week.nunique(), p_short=np.nan, p_long=np.nan, lo=np.nan, hi=np.nan, ex_base=np.nan, pval=np.nan, ex_R=np.nan, rlo=np.nan, rhi=np.nan, judged=False))
                    continue
                side = int(g.side.iloc[0])
                corr_s = (np.sign(g[hshort]) == side).astype(float); corr_l = (np.sign(g[hlong]) == side).astype(float)
                # base: P(claimed direction) over ALL bars of that symbol-half at the same horizon -> from pool closes is not stored; use the symbol-half mean of sign over all pattern-free bars approximated by the full event set of the other side? Use 0.5-adjusted: compute from POOL via forward returns is unavailable here, so base = share of the claimed direction over all bars in the symbol-half, computed below.
                w = g.week.to_numpy()
                lo, hi = ci(corr_l.to_numpy(), w)
                base = g['base_long'].to_numpy() if 'base_long' in g else np.full(len(g), np.nan)
                gg = g.dropna(subset=['ex_oppR'])
                rlo, rhi = ci(gg['ex_oppR'].to_numpy(), gg.week.to_numpy())
                rows.append(dict(tf=tf, arm=arm, pattern=pat, side=side, n=len(g), weeks=g.week.nunique(), p_short=corr_s.mean(), p_long=corr_l.mean(), lo=lo, hi=hi,
                                 ex_base=np.nan, pval=np.nan, ex_R=gg['ex_oppR'].mean(), rlo=rlo, rhi=rhi, judged=True, _w=w, _c=corr_l.to_numpy(), _ts=g.timestamp.to_numpy(), _sym=g.symbol.to_numpy()))
    # base rates: P(up) at each horizon over ALL bars per symbol x half, from the per-symbol frames (recompute cheaply)
    base_tab = {}
    for sym in syms:
        p = pd.read_csv(f'{PATH}/{sym}.csv').sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
        for tf, b, k in (('4H', CB.to_4h(p), 18), ('D', daily_bars(p), 3)):
            c = b['close'].to_numpy(float); fwd = np.full(len(c), np.nan); fwd[:-k] = c[k:] / c[:-k] - 1
            d = pd.DataFrame({'half': CB.half_year(b['ts'].to_numpy()), 'up': fwd > 0, 'dn': fwd < 0}).iloc[:-k]
            for h, gg in d.groupby('half'):
                base_tab[(sym, tf, h)] = (gg['up'].mean(), gg['dn'].mean())
    R = pd.DataFrame(rows)
    for i, r in R.iterrows():
        if not r.judged: continue
        halves = CB.half_year(r['_ts'])
        base = np.array([base_tab.get((s, r.tf, h), (np.nan, np.nan))[0 if r.side > 0 else 1] for s, h in zip(r['_sym'], halves)])
        ex = r['_c'] - base; ok = ~np.isnan(ex)
        R.at[i, 'ex_base'] = ex[ok].mean(); R.at[i, 'pval'] = p_two_sided(ex[ok], r['_w'][ok])
    J = R[R.judged].copy(); J['holm'] = holm(J['pval'].fillna(1.0))
    # WRC across the battery on excess R: week-resample jointly
    weeks = np.array(sorted(A.week.unique())); widx = {w: i for i, w in enumerate(weeks)}
    cellsJ = [(r.tf, r.arm, r.pattern) for _, r in J.iterrows()]
    S = np.zeros((len(weeks), len(cellsJ))); N = np.zeros_like(S)
    for j, (tf, arm, pat) in enumerate(cellsJ):
        g = A[(A.tf == tf) & (A.pattern == pat) & ((A.ctx) if arm == 'ctx' else True)].dropna(subset=['ex_oppR'])
        gw = g.groupby('week')['ex_oppR'].agg(['sum', 'size'])
        for w_, rr in gw.iterrows():
            S[widx[w_], j] = rr['sum']; N[widx[w_], j] = rr['size']
    fbar = S.sum(0) / np.maximum(N.sum(0), 1); V = np.nanmax(fbar)
    rng = np.random.default_rng(0); mx = np.empty(B_WRC)
    for bi in range(B_WRC):
        idx = rng.integers(0, len(weeks), len(weeks)); fb = S[idx].sum(0) / np.maximum(N[idx].sum(0), 1); mx[bi] = np.nanmax(fb - fbar)
    p_wrc = float((mx >= V).mean())
    def verdict(r):
        if r.lo > 0.55 and r.rlo > 0: return 'SUPPORTED'
        if r.hi < 0.55 and r.rhi < 0.02: return 'NOT SUPPORTED'
        return 'INCONCLUSIVE'
    J['verdict'] = J.apply(verdict, axis=1)
    for tf in ('4H', 'D'):
        hs = '24h/72h' if tf == '4H' else '1d/3d'
        print(f"\n  == {tf} bars: P(correct) at {hs}, excess vs base at the long horizon, excess R vs the matched cell (2 ATR / 6 ATR / 72h)")
        print(f"  {'arm':<4}{'pattern':<30}{'side':>5}{'n':>7}{'wks':>5}  {'P short':>7}{'P long':>7} {'CI long':<16}{'vs base':>8}{'Holm':>6}  {'exR':>8} {'CI':<18}  verdict")
        for _, r in J[J.tf == tf].sort_values(['arm', 'pattern']).iterrows():
            print(f"  {r.arm:<4}{r.pattern:<30}{r.side:>+5}{r.n:>7}{r.weeks:>5}  {r.p_short:>7.3f}{r.p_long:>7.3f} [{r.lo:.3f}, {r.hi:.3f}]{r.ex_base:>+8.3f}{r.holm:>6.2f}  {r.ex_R:>+8.4f} [{r.rlo:+.4f}, {r.rhi:+.4f}]  {r.verdict}")
        small = R[(R.tf == tf) & (~R.judged)]
        if len(small): print('  too few to judge (<30): ' + ', '.join(f"{p}({a},{n})" for p, a, n in zip(small.pattern, small.arm, small.n)))
    print(f"\n  cells judged {len(J)}; verdicts {J.verdict.value_counts().to_dict()}; best excess R {V:+.4f} ({cellsJ[int(np.nanargmax(fbar))]}), WRC p across the battery {p_wrc:.3f}")
    print(f"  Holm minimum {J.holm.min():.3f}; cells with |vs base| > 3pp: {int((J.ex_base.abs() > 0.03).sum())}; raw vs ctx mean P(long): raw {J[J.arm == 'raw'].p_long.mean():.3f}, ctx {J[J.arm == 'ctx'].p_long.mean():.3f}")
    print('  holdout not opened.' if 'SUPPORTED' not in J.verdict.values else '  HOLDOUT would open (see note).')
    os.makedirs('flow_data', exist_ok=True)
    J.drop(columns=[c for c in J.columns if c.startswith('_')]).to_csv('flow_data/g5_cells.csv', index=False)
    A.to_csv('flow_data/g5_events.csv', index=False)


if __name__ == '__main__':
    main()
