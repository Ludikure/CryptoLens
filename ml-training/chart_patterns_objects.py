#!/usr/bin/env python3
"""G4 - chart patterns as objects: LMW's ten kernel-smoothed patterns (breakout / throwback-retest / busted trades),
Bulkowski's flag, Grimes' pullback template and Anti, streaks. 4H and daily, 24 symbols. Pre-declared in
docs/research/canon-remainder.md (ba10911)."""
import sys
import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view
import _canon_common as CC
from _payoff import simulate

L = 35; TOL = 0.015; RTOL = 0.0075
H_BW = 0.3 * 1.06 * np.std(np.arange(L)) * L ** (-0.2)


def nw_matrix(n, h):
    x = np.arange(n); d = x[:, None] - x[None, :]; W = np.exp(-0.5 * (d / h) ** 2); return W / W.sum(1, keepdims=True)


W = nw_matrix(L, H_BW)


def lmw_events(b, tf):
    c = b['close'].to_numpy(float); n = len(c); ts = b['ts'].to_numpy(np.int64)
    if n < L + 5: return pd.DataFrame()
    win = sliding_window_view(c, L)                       # (n-L+1, L): window ending at t = i+L-1
    sm = win @ W.T
    d = np.diff(sm, axis=1); sgn = np.sign(d)
    ev = []; seen = set()
    for i in range(sm.shape[0]):
        s = sgn[i]; ext = np.flatnonzero(s[1:] * s[:-1] < 0) + 1       # interior extrema positions within window
        if len(ext) < 5: continue
        e = ext[-5:]
        if e[-1] < L - 4: continue                                       # fifth extremum must be within the last 3 bars
        t = i + L - 1
        key = (t - (L - 1) + e[-1])
        vals = sm[i, e]; ismax = d[i, e - 1] > 0                          # rising into the extremum -> max
        E1, E2, E3, E4, E5 = vals; m1, m2, m3, m4, m5 = ismax
        pat = None; side = 0; level = np.nan
        def close_(a, b_, tol=TOL): return abs(a - b_) <= tol * (abs(a) + abs(b_)) / 2
        if m1 and not m2 and m3 and not m4 and m5:
            if E3 > E1 and E3 > E5 and close_(E1, E5) and close_(E2, E4): pat, side, level = 'head-and-shoulders', -1, (E2 + E4) / 2
            elif E1 < E3 < E5 and E2 > E4: pat, side, level = 'broadening top', -1, min(E2, E4)
            elif E1 > E3 > E5 and E2 < E4: pat, side, level = 'triangle top', 0, (max(E1, E3, E5), min(E2, E4))
            elif close_(E1, E3, RTOL) and close_(E3, E5, RTOL) and close_(E2, E4, RTOL) and min(E1, E3, E5) > max(E2, E4): pat, side, level = 'rectangle top', 0, (max(E1, E3, E5), min(E2, E4))
        if (not m1) and m2 and (not m3) and m4 and (not m5):
            if E3 < E1 and E3 < E5 and close_(E1, E5) and close_(E2, E4): pat, side, level = 'inverse head-and-shoulders', +1, (E2 + E4) / 2
            elif E1 > E3 > E5 and E2 < E4: pat, side, level = 'broadening bottom', +1, max(E2, E4)
            elif E1 < E3 < E5 and E2 > E4: pat, side, level = 'triangle bottom', 0, (max(E2, E4), min(E1, E3, E5))
            elif close_(E1, E3, RTOL) and close_(E3, E5, RTOL) and close_(E2, E4, RTOL) and max(E1, E3, E5) < min(E2, E4): pat, side, level = 'rectangle bottom', 0, (max(E2, E4), min(E1, E3, E5))
        if pat is None:
            # double top / bottom: first extremum and the highest/lowest later same-type extremum within 1.5%, >= 22 bars apart
            if m1:
                later = [(vals[k], e[k]) for k in (2, 4) if ismax[k]]
                if later:
                    v, pos = max(later)
                    if close_(E1, v) and pos - e[0] >= 22: pat, side, level = 'double top', -1, min(vals[1:4][~ismax[1:4]]) if (~ismax[1:4]).any() else np.nan
            else:
                later = [(vals[k], e[k]) for k in (2, 4) if not ismax[k]]
                if later:
                    v, pos = min(later)
                    if close_(E1, v) and pos - e[0] >= 22: pat, side, level = 'double bottom', +1, max(vals[1:4][ismax[1:4]]) if ismax[1:4].any() else np.nan
        if pat is None or (pat, key) in seen: continue
        seen.add((pat, key))
        ev.append(dict(i=t, pattern=pat, side=side, level=level))
    E = pd.DataFrame(ev)
    if len(E) == 0: return E
    # breakout direction for triangles / rectangles: first close beyond a bound within 10 bars
    hi_, lo_ = b['high'].to_numpy(float), b['low'].to_numpy(float)
    rows = []
    for _, r in E.iterrows():
        t = int(r.i)
        if r.side == 0:
            up, dn = r.level
            brk = None
            for k in range(t + 1, min(t + 11, n)):
                if c[k] > up: brk = (k, +1, up); break
                if c[k] < dn: brk = (k, -1, dn); break
            if brk is None: continue
            k, sd, lvl = brk
            rows.append(dict(i=k, pattern=r.pattern, side=sd, level=lvl, comp=t))
        else:
            rows.append(dict(i=t, pattern=r.pattern, side=int(r.side), level=r.level, comp=t))
    E = pd.DataFrame(rows)
    if len(E) == 0: return E
    # busted: within 5 bars after the entry bar, a close back through the level against the side
    bust_i = []
    for _, r in E.iterrows():
        t = int(r.i); b_ = np.nan
        if np.isfinite(r.level):
            for k in range(t + 1, min(t + 6, n)):
                if (r.side > 0 and c[k] < r.level) or (r.side < 0 and c[k] > r.level): b_ = k; break
        bust_i.append(b_)
    E['bust_i'] = bust_i; E['tf'] = tf
    E['timestamp'] = ts[E['i'].to_numpy()]; E['close'] = c[E['i'].to_numpy()]
    return E


def flag_events(b, tf):
    c = b['close'].to_numpy(float); h = b['high'].to_numpy(float); l = b['low'].to_numpy(float); n = len(c); ts = b['ts'].to_numpy(np.int64)
    thr = 0.90 if tf == 'D' else 0.25
    ev = []; last = -999
    for t in range(45, n):
        # pole: a rise >= thr from the 40-bar low to a local high at t-k (k = consolidation length 3..15)
        for k in range(3, 16):
            top = t - k
            if top < 40: continue
            lo40 = c[top - 40:top].min(); rise = c[top] / lo40 - 1
            if rise < thr: continue
            if c[top] < c[top - 40:top + 1].max(): continue
            seg_h = h[top + 1:t + 1].max(); seg_l = l[top + 1:t + 1].min()
            if (seg_h - seg_l) > 0.25 * (c[top] - lo40): continue
            if c[t] > h[top + 1:t].max() and t - last > 15:          # breakout above the consolidation
                ev.append(dict(i=t, pattern='high-and-tight flag', side=+1, level=h[top + 1:t].max(), pole=c[top] - lo40)); last = t; break
    E = pd.DataFrame(ev)
    if len(E): E['tf'] = tf; E['timestamp'] = ts[E['i'].to_numpy()]; E['close'] = c[E['i'].to_numpy()]
    return E


def grimes_events(b, tf):
    c = b['close'].to_numpy(float); h = b['high'].to_numpy(float); l = b['low'].to_numpy(float); n = len(c); ts = b['ts'].to_numpy(np.int64)
    a = CC.atr(b); ema20 = pd.Series(c).ewm(span=20, adjust=False).mean().to_numpy()
    ev = []
    for sd in (+1, -1):
        last = -999
        for t in range(25, n - 12):
            imp = sd * (c[t] - c[t - 10]) / a[t]
            is_ext = c[t] >= c[t - 20:t + 1].max() if sd > 0 else c[t] <= c[t - 20:t + 1].min()
            if imp < 3 or not is_ext or t - last < 10: continue
            # pullback within 10 bars: touches within 1 ATR of the EMA20 against the impulse, with weaker 3-bar momentum
            for k in range(t + 2, min(t + 11, n - 1)):
                near = (l[k] <= ema20[k] + a[k]) if sd > 0 else (h[k] >= ema20[k] - a[k])
                pb_mom = abs(c[k] - c[k - 3]) / a[k]
                if near and pb_mom < imp / 3:
                    # entry: first close beyond the pullback bar's extreme within 5 bars
                    for j in range(k + 1, min(k + 6, n)):
                        if (sd > 0 and c[j] > h[k]) or (sd < 0 and c[j] < l[k]):
                            ev.append(dict(i=j, pattern='pullback template (Grimes)', side=sd, level=h[k] if sd > 0 else l[k])); last = j; break
                    break
    # the Anti: 3/10 oscillator vs its 16-bar signal
    osc = pd.Series(c).ewm(span=3, adjust=False).mean() - pd.Series(c).ewm(span=10, adjust=False).mean()
    sig = osc.rolling(16).mean(); o = osc.to_numpy(); s = sig.to_numpy()
    up = (s > np.roll(s, 1)) & (np.roll(o, 1) < np.roll(s, 1)) & (o > s)
    dn = (s < np.roll(s, 1)) & (np.roll(o, 1) > np.roll(s, 1)) & (o < s)
    up[:20] = False; dn[:20] = False
    for sd, m in ((+1, up), (-1, dn)):
        for t in np.flatnonzero(m): ev.append(dict(i=int(t), pattern='the Anti (Raschke)', side=sd, level=np.nan))
    # streaks of same-colour long bodies
    body = np.abs(c - b['open'].to_numpy(float)); avg = pd.Series(body).rolling(10).mean().shift(1).to_numpy()
    col = np.sign(c - b['open'].to_numpy(float)); strong = body >= avg
    run = np.zeros(n, int)
    for t in range(1, n):
        run[t] = run[t - 1] + 1 if (strong[t] and col[t] != 0 and col[t] == col[t - 1] and strong[t - 1]) else (1 if strong[t] and col[t] != 0 else 0)
    for k in (3, 4, 5):
        for t in np.flatnonzero(run == k): ev.append(dict(i=int(t), pattern=f'streak of {k}', side=int(col[t]), level=np.nan))
    E = pd.DataFrame(ev)
    if len(E): E['tf'] = tf; E['timestamp'] = ts[E['i'].to_numpy()]; E['close'] = c[E['i'].to_numpy()]
    return E


def main():
    POOL = pd.read_pickle('flow_data/pool_cache/ALL.pkl'); cells = CC.cell_means(POOL)
    allE, retest, busted = [], [], []
    for sym in CC.SYMS:
        p = CC.hourly(sym); b4 = CC.bars4h(p); bd = CC.daily(p)
        for tf, b in (('4H', b4), ('D', bd)):
            parts = [x for x in (lmw_events(b, tf), flag_events(b, tf), grimes_events(b, tf)) if len(x)]
            if not parts: continue
            E = pd.concat(parts, ignore_index=True); E['symbol'] = sym
            E = E[E.timestamp < CC.BOUNDARY].copy()
            allE.append(E)
            # throwback retest: limit at the level within 40h, hold 72h (LMW patterns with a level)
            R = E[E.level.notna() & E.pattern.isin(['head-and-shoulders', 'inverse head-and-shoulders', 'broadening top', 'broadening bottom', 'triangle top', 'triangle bottom', 'rectangle top', 'rectangle bottom', 'double top', 'double bottom'])]
            for sd, side in ((+1, 'LONG'), (-1, 'SHORT')):
                r = R[R.side == sd]
                if len(r) < 3: continue
                a = CC.atr(b); am = pd.Series(a / b['close'].to_numpy(), index=b['ts'].to_numpy())
                f = pd.DataFrame(dict(timestamp=r.timestamp.to_numpy(), price=r.close.to_numpy(), atrPercent=am.reindex(r.timestamp).to_numpy() * 100, limit_px=r.level.to_numpy().astype(float)))
                f = f[(sd > 0) & (f.limit_px < f.price) | (sd < 0) & (f.limit_px > f.price)].reset_index(drop=True)
                if len(f) < 3: continue
                o, _ = simulate(f, p, symbol=sym, depth_atr=0.0, side=side, anchor='bar_close', entry_mode='limit', params=CC.PRM_LIMIT)
                o['symbol'] = sym; o['tf'] = tf; o['side'] = sd
                o['pattern'] = r.drop_duplicates('timestamp').set_index('timestamp')['pattern'].reindex(o.timestamp).to_numpy()   # two patterns can complete on one bar
                retest.append(o)
            B_ = E[E.bust_i.notna()] if 'bust_i' in E else E.iloc[0:0]
            if len(B_):
                bi = B_.bust_i.to_numpy().astype(int)
                busted.append(pd.DataFrame(dict(symbol=sym, tf=tf, pattern=B_.pattern.to_numpy(), side=-B_.side.to_numpy(), timestamp=b['ts'].to_numpy()[bi])))
        print(f'  {sym} done', file=sys.stderr, flush=True)
    A = pd.concat(allE, ignore_index=True); A['trade'] = 'breakout'
    A = CC.attach_controls(A, POOL, cells)
    print(f'G4 - CHART PATTERNS AS OBJECTS. {len(A):,} events on {A.symbol.nunique()} symbols (4H {int((A.tf == "4H").sum()):,}, daily {int((A.tf == "D").sum()):,}), development < 2025-12-29')
    keys = ['tf', 'pattern', 'side']
    R, J = CC.judge_cells(A, keys)
    CC.print_cells(J.sort_values(['tf', 'pattern']), keys, 'BREAKOUT / completion trade: direction at 72h vs base; oppR vs the matched cell (2 ATR / 6 ATR / 72h)')
    small = R[~R.judged]; print('  too few to judge: ' + ', '.join(f"{t}/{p}/{s}({n})" for t, p, s, n in zip(small.tf, small.pattern, small.side, small.n)))
    V, pw = CC.wrc_cells(A, J, keys); print(f"  WRC across {len(J)} breakout cells: best excess R {V:+.4f}, p {pw:.3f}")
    # busted
    if busted:
        Bst = pd.concat(busted, ignore_index=True); Bst = CC.attach_controls(Bst, POOL, cells)
        RB, JB = CC.judge_cells(Bst, keys)
        CC.print_cells(JB.sort_values(['tf', 'pattern']), keys, 'BUSTED pattern: fade through the level within 5 bars (direction at 72h; oppR vs matched)')
        print(f"  busted cells too few: " + ', '.join(f"{t}/{p}/{s}({n})" for t, p, s, n in zip(RB[~RB.judged].tf, RB[~RB.judged].pattern, RB[~RB.judged].side, RB[~RB.judged].n)))
    # retest
    if retest:
        Rt = pd.concat(retest, ignore_index=True); Rt['week'] = Rt.timestamp // CC.WEEK
        print('\n  THROWBACK RETEST: resting limit at the pattern level, wait 40h, hold 72h, per opportunity (unfilled = 0)')
        for (tf, pat, sd), g in Rt.groupby(['tf', 'pattern', 'side']):
            if len(g) < 30: continue
            lo, hi = CC.ci(g.oppR, g.week)
            print(f"  {tf:<3}{pat:<28}{sd:>+3}  n {len(g):>5}  filled {g.filled.mean():.2f}  oppR {g.oppR.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]")
        lo, hi = CC.ci(Rt.oppR, Rt.week); print(f"  ALL retests n {len(Rt):,}  filled {Rt.filled.mean():.2f}  oppR {Rt.oppR.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]")
    print(f"\n  verdicts (breakout cells): {J.verdict.value_counts().to_dict()}; Holm min {J.holm.min():.3f}")
    print('  holdout not opened.' if 'SUPPORTED' not in J.verdict.values else '  HOLDOUT would open (see note).')
    J.to_csv('flow_data/g4_cells.csv', index=False); A.to_csv('flow_data/g4_events.csv', index=False)


if __name__ == '__main__':
    main()
