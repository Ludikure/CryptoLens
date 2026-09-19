#!/usr/bin/env python3
"""
CryptoCred battery 1 — twelve entry signals vs momentum-matched (market) / depth-matched (limit)
controls. Pre-declared in docs/research/cryptocred-battery.md (committed BEFORE this ran).

Run:  python3 cred_signals.py
"""
import glob, os, sys
import numpy as np
import pandas as pd

from _payoff import simulate, PayoffParams
import channel_breakout_test as CB
import channel_fade_test as CF
from flow_direction_test import holm

LV = CB.LV
FEAT, PATH = CB.FEAT, CB.PATH
G1 = (2.0, 6.0)                                   # standard trade: 2 ATR stop, 3R, 72h
APP = {'LONG': (4.0, 6.0), 'SHORT': (2.0, 3.0)}   # secondary: the app's geometry
FEE = 0.171
WEEK = 7 * 86400
BAR_S = 14400
K_CTRL, MIN_CELL = 10, 5
N_BOOT = 10000
FAMILIES = ['S1 SFP', 'S2 CDC reclaim', 'S3 flip retest (limit)', 'S4 MSB→OTE (limit)', 'S5 TK cross',
            'S6 Kumo breakout', 'S7 RSI 30/70', 'S8 RSI 50 held', 'S9 RSI failure swing',
            'S10 RSI trendline', 'S11 candle reversal', 'S12 breakout with trend']


# ─────────────────────────────────────────────────────────────────────────────
# indicators (all on closed 4H bars of one contiguous run)
# ─────────────────────────────────────────────────────────────────────────────
def rsi(c, n=14):
    d = np.diff(c, prepend=c[0])
    up, dn = np.clip(d, 0, None), np.clip(-d, 0, None)
    au = pd.Series(up).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().to_numpy()
    ad = pd.Series(dn).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().to_numpy()
    with np.errstate(divide='ignore', invalid='ignore'):
        return 100 - 100 / (1 + au / ad)


def mid(h, l, n):
    return (pd.Series(h).rolling(n).max() + pd.Series(l).rolling(n).min()).to_numpy() / 2


def ichimoku(h, l, t=20, k=60, s=120, disp=30):
    ten, kij = mid(h, l, t), mid(h, l, k)
    a, b = (ten + kij) / 2, mid(h, l, s)
    A, B = np.full_like(a, np.nan), np.full_like(b, np.nan)
    A[disp:], B[disp:] = a[:-disp], b[:-disp]                   # the cloud AT bar t was plotted 30 bars earlier
    return ten, kij, np.fmax(A, B), np.fmin(A, B)


def pivots(x, n):
    """Confirmed pivots of a 1-D series: list of (idx, confirm_idx, value, is_high)."""
    out = []
    for i in range(n, len(x) - n):
        w = x[i - n:i + n + 1]
        if np.isnan(w).any():
            continue
        if x[i] == w.max() and (w[:n] < x[i]).all() and (w[n + 1:] < x[i]).all():
            out.append((i, i + n, x[i], True))
        if x[i] == w.min() and (w[:n] > x[i]).all() and (w[n + 1:] > x[i]).all():
            out.append((i, i + n, x[i], False))
    return sorted(out, key=lambda z: z[1])


# ─────────────────────────────────────────────────────────────────────────────
# signal detection — returns market events [(ts, family, side)] and limit orders
# ─────────────────────────────────────────────────────────────────────────────
def detect(sym, b):
    mk, lim = [], []
    ts_all = b['ts'].to_numpy(np.int64)
    lid = 0
    for (r0, r1) in CB.runs(ts_all):
        o = b['open'].to_numpy(float)[r0:r1]; h = b['high'].to_numpy(float)[r0:r1]
        l = b['low'].to_numpy(float)[r0:r1]; c = b['close'].to_numpy(float)[r0:r1]; ts = ts_all[r0:r1]
        n = len(c); atr = LV.atr_series(h, l, c)
        sw = LV.swings(h, l)
        highs = [(pi, ci, p) for pi, ci, p, isH in sw if isH]
        lows = [(pi, ci, p) for pi, ci, p, isH in sw if not isH]
        R = rsi(c)
        ema = pd.Series(c).ewm(span=1200, adjust=False, min_periods=600).mean().to_numpy()
        ten, kij, top, bot = ichimoku(h, l)
        add = lambda i, fam, side: mk.append((sym, int(ts[i]), fam, side))

        # S1 SFP — latest confirmed swing, first sweep-and-close-back only
        for side, pts in (('LONG', lows), ('SHORT', highs)):
            k = 0; cur = None; used = False
            for t in range(n):
                while k < len(pts) and pts[k][1] <= t - 1:
                    cur = pts[k][2]; used = False; k += 1
                if cur is None or used:
                    continue
                if side == 'LONG' and l[t] < cur and c[t] > cur:
                    add(t, 'S1 SFP', side); used = True
                if side == 'SHORT' and h[t] > cur and c[t] < cur:
                    add(t, 'S1 SFP', side); used = True

        # S2 CDC — close through a close-defined level, first return closes back
        for side, pts in (('LONG', lows), ('SHORT', highs)):
            for pi, ci, _ in pts:
                if ci >= n - 2:
                    continue
                win = c[max(0, pi - 3):min(n, pi + 4)]
                lvl = win.min() if side == 'LONG' else win.max()
                end = min(n, ci + LV.MAX_LEVEL_AGE)
                br = next((t for t in range(ci + 1, end) if (c[t] < lvl if side == 'LONG' else c[t] > lvl)), None)
                if br is None:
                    continue
                t2 = next((t for t in range(br + 1, end) if (h[t] >= lvl if side == 'LONG' else l[t] <= lvl)), None)
                if t2 is not None and (c[t2] > lvl if side == 'LONG' else c[t2] < lvl):
                    add(t2, 'S2 CDC reclaim', side)

        # S3 flip retest and S4 MSB→OTE — limit orders, one line each
        for side, brk_pts, org_pts in (('LONG', highs, lows), ('SHORT', lows, highs)):
            sg = 1 if side == 'LONG' else -1
            for pi, ci, y in brk_pts:
                end = min(n - 2, ci + LV.MAX_LEVEL_AGE)
                t = next((j for j in range(ci + 1, end) if sg * (c[j] - y) > 0), None)   # the structure break
                if t is None:
                    continue
                lid += 1
                for j in range(t, min(n - 2, t + 30)):                                   # S3: limit AT the broken level
                    a = atr[j] if atr[j] > 0 else c[j] * 0.003
                    if -sg * (c[j] - y) > 0.5 * a:
                        break
                    if sg * (c[j] - y) > 0:
                        lim.append((sym, int(ts[j]), 'S3 flip retest (limit)', side, f'{sym}|S3|{lid}', float(y)))
                org = [p for p in org_pts if p[1] <= t and p[0] < t]                      # S4: leg origin = last swing before the break
                if not org:
                    continue
                o_px = org[-1][2]
                ext = y
                for j in range(t, min(n - 2, t + 30)):
                    ext = max(ext, h[j]) if sg > 0 else min(ext, l[j])
                    if (l[j] <= o_px) if sg > 0 else (h[j] >= o_px):
                        break
                    lvl = ext - sg * 0.705 * abs(ext - o_px)
                    if sg * (c[j] - lvl) > 0:
                        lim.append((sym, int(ts[j]), 'S4 MSB→OTE (limit)', side, f'{sym}|S4|{lid}', float(lvl)))

        for t in range(1, n):
            # S5 TK cross, S6 Kumo breakout
            if not np.isnan(top[t]) and not np.isnan(top[t - 1]):
                if ten[t] > kij[t] and ten[t - 1] <= kij[t - 1] and c[t] > top[t]: add(t, 'S5 TK cross', 'LONG')
                if ten[t] < kij[t] and ten[t - 1] >= kij[t - 1] and c[t] < bot[t]: add(t, 'S5 TK cross', 'SHORT')
                if c[t] > top[t] and c[t - 1] <= top[t - 1]: add(t, 'S6 Kumo breakout', 'LONG')
                if c[t] < bot[t] and c[t - 1] >= bot[t - 1]: add(t, 'S6 Kumo breakout', 'SHORT')
            # S7 RSI 30/70
            if not np.isnan(R[t - 1]):
                if R[t] > 30 >= R[t - 1]: add(t, 'S7 RSI 30/70', 'LONG')
                if R[t] < 70 <= R[t - 1]: add(t, 'S7 RSI 30/70', 'SHORT')
            # S8 RSI 50 held (cross at t-2, still beyond at t-1 and t)
            if t >= 3 and not np.isnan(R[t - 3]):
                if R[t - 3] <= 50 < R[t - 2] and R[t - 1] > 50 and R[t] > 50: add(t, 'S8 RSI 50 held', 'LONG')
                if R[t - 3] >= 50 > R[t - 2] and R[t - 1] < 50 and R[t] < 50: add(t, 'S8 RSI 50 held', 'SHORT')
            # S11 candlestick reversal after a 20-bar trend of >= 3 ATR
            if t >= 21 and atr[t - 1] > 0:
                move = (c[t - 1] - c[t - 21]) / atr[t - 1]
                body, rng = abs(c[t] - o[t]), h[t] - l[t]
                if rng > 0:
                    bull_eng = c[t - 1] < o[t - 1] and c[t] > o[t] and o[t] <= c[t - 1] and c[t] >= o[t - 1]
                    bear_eng = c[t - 1] > o[t - 1] and c[t] < o[t] and o[t] >= c[t - 1] and c[t] <= o[t - 1]
                    hammer = (min(o[t], c[t]) - l[t]) >= 2 * body and c[t] >= l[t] + 2 / 3 * rng
                    star = (h[t] - max(o[t], c[t])) >= 2 * body and c[t] <= l[t] + 1 / 3 * rng
                    if move <= -3 and (bull_eng or hammer): add(t, 'S11 candle reversal', 'LONG')
                    if move >= 3 and (bear_eng or star): add(t, 'S11 candle reversal', 'SHORT')

        # S9 RSI failure swings and S10 RSI trendline breaks — from RSI pivots (N=2 / N=3)
        rp = pivots(R, 2)
        for idx in range(2, len(rp)):
            (ai, _, av, ah), (bi, _, bv, bh), (ci_, cc, cv, ch) = rp[idx - 2], rp[idx - 1], rp[idx]
            if not ah and bh and not ch and av < 30 and cv > av and bv > cv:           # bottom failure swing
                t = next((j for j in range(cc + 1, min(n, cc + 20)) if R[j] > bv), None)
                if t is not None: add(t, 'S9 RSI failure swing', 'LONG')
            if ah and not bh and ch and av > 70 and cv < av and bv < cv:               # top failure swing
                t = next((j for j in range(cc + 1, min(n, cc + 20)) if R[j] < bv), None)
                if t is not None: add(t, 'S9 RSI failure swing', 'SHORT')
        rp3 = pivots(R, 3)
        for want_high, side in ((True, 'LONG'), (False, 'SHORT')):
            pts = [p for p in rp3 if p[3] == want_high]
            for q in range(1, len(pts)):
                (q1, _, v1, _), (q2, c2, v2, _) = pts[q - 1], pts[q]
                if (want_high and v2 >= v1) or (not want_high and v2 <= v1) or q2 <= q1:
                    continue
                slope = (v2 - v1) / (q2 - q1)
                nxt = pts[q + 1][1] if q + 1 < len(pts) else n
                for j in range(c2 + 1, min(nxt, n)):
                    L0, L1 = v2 + slope * (j - 1 - q2), v2 + slope * (j - q2)
                    if want_high and R[j] > L1 and R[j - 1] <= L0: add(j, 'S10 RSI trendline', side); break
                    if not want_high and R[j] < L1 and R[j - 1] >= L0: add(j, 'S10 RSI trendline', side); break

        # S12 horizontal breakout (channel-breakout's arm), split by the 200-day EMA
        for is_high, side, sg in ((True, 'LONG', 1), (False, 'SHORT', -1)):
            pts = highs if is_high else lows
            for t_ in range(1, len(pts)):
                p2, c2, y2 = pts[t_]
                if c2 >= n - 2:
                    continue
                nxt = pts[t_ + 1][1] if t_ + 1 < len(pts) else n
                j = CB.first_break(c, atr, p2, y2, 0.0, c2, min(nxt - 1, c2 + LV.MAX_LEVEL_AGE, n - 1), sg)
                if j is None or np.isnan(ema[j]):
                    continue
                with_trend = (c[j] > ema[j]) if sg > 0 else (c[j] < ema[j])
                add(j, 'S12 breakout with trend' if with_trend else 'S12b breakout against trend', side)
    return mk, lim


# ─────────────────────────────────────────────────────────────────────────────
# statistics
# ─────────────────────────────────────────────────────────────────────────────
def p_one_sided(d, col):
    """P(mean <= 0), cluster bootstrap by week and by symbol; the LARGER (more conservative) p."""
    ps = []
    for by in ('week', 'symbol'):
        g = d.groupby(by)[col].agg(['sum', 'size'])
        s, n = g['sum'].to_numpy(), g['size'].to_numpy()
        if len(s) < 5:
            return np.nan
        idx = np.random.default_rng(17).integers(0, len(s), size=(N_BOOT, len(s)))
        ps.append(float(((s[idx].sum(1) / n[idx].sum(1)) <= 0).mean()))
    return max(ps)


def main():
    syms = sorted({os.path.basename(x)[:-4] for x in glob.glob(f'{FEAT}/*.csv')} &
                  {os.path.basename(x)[:-4] for x in glob.glob(f'{PATH}/*.csv')})
    rng = np.random.default_rng(23)
    mk_rows, lim_rows = [], []
    for s in syms:
        f = pd.read_csv(f'{FEAT}/{s}.csv', low_memory=False, usecols=['timestamp', 'price', 'atrPercent'])
        t = f['timestamp'].to_numpy(np.int64); f['timestamp'] = (t // 1000) if t[0] > 1e12 else t
        f = f.drop_duplicates('timestamp').sort_values('timestamp').reset_index(drop=True)
        p = pd.read_csv(f'{PATH}/{s}.csv').sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
        b = CB.to_4h(p)
        m = f.merge(b[['ts', 'close']], left_on='timestamp', right_on='ts')
        good = set(m.loc[(m['close'] - m['price']).abs() / m['price'] <= 0.01, 'timestamp'])
        f = f[f['timestamp'].isin(good)].reset_index(drop=True)
        mom = CB.momentum_frame(s, b).dropna(subset=['r1', 'r6'])
        fm = f.merge(mom, on='timestamp', how='left')
        fm['period'] = CB.half_year(fm['timestamp'].to_numpy())
        mk, lim = detect(s, b)
        ev = pd.DataFrame(mk, columns=['symbol', 'timestamp', 'family', 'side'])

        for side, sg in (('LONG', 1), ('SHORT', -1)):
            fm['b1'] = np.digitize(sg * fm['r1'], CB.R1_EDGES[1:-1]); fm['b6'] = np.digitize(sg * fm['r6'], CB.R6_EDGES[1:-1])
            sims = {}
            for gname, (st, tp) in (('G1', G1), ('APP', APP[side])):
                o, _ = simulate(f, p, symbol=s, depth_atr=0.0, side=side, anchor='bar_close', entry_mode='market',
                                params=PayoffParams(wait_h=0, hold_h=72, stop_atr=st, tp_atr=tp, fee_pct=FEE))
                sims[gname] = o[['timestamp', 'oppR']].rename(columns={'oppR': gname})
            S = fm.merge(sims['G1'], on='timestamp').merge(sims['APP'], on='timestamp')
            S = S.dropna(subset=['r1', 'r6'])
            cell = S.groupby(['period', 'b1', 'b6'])['G1'].agg(['mean', 'size']).reset_index()
            cell = cell[cell['size'] >= MIN_CELL].rename(columns={'mean': 'ctrl'})
            take_all = S['G1'].mean()
            e = ev[ev['side'] == side].drop_duplicates(['timestamp', 'family'])
            x = e.merge(S.assign(symbol=s), on=['symbol', 'timestamp'], how='inner')
            x = x.merge(cell[['period', 'b1', 'b6', 'ctrl']], on=['period', 'b1', 'b6'], how='left')
            x['take_all'] = take_all
            mk_rows.append(x)

            # limit families (S3, S4): first fill per line, depth-matched random-limit control
            L = pd.DataFrame([r for r in lim if r[3] == side], columns=['symbol', 'timestamp', 'family', 'side', 'line', 'limit_px'])
            if len(L):
                fr = L.merge(fm, on='timestamp')
                atr_px = fr['atrPercent'] / 100 * fr['price']
                fr['depth'] = sg * (fr['price'] - fr['limit_px']) / atr_px
                fr = fr[(fr['depth'] > 0) & (fr['depth'] <= 6)].reset_index(drop=True)
                if len(fr):
                    out = CF.run_sim(fr, p, s, side, *G1)
                    out = out.join(fr[['line', 'family', 'depth', 'period', 'b1', 'b6']], on='row')
                    first = out[out['filled'] == 1].sort_values('timestamp').groupby('line', sort=False).head(1).reset_index(drop=True)
                    first['ctrl'] = np.nan
                    pool = {k: v.index.to_numpy() for k, v in fm.dropna(subset=['r1', 'r6']).groupby(['period', 'b1', 'b6'])}
                    pick_ix, pick_tr = [], []
                    for ti, tr in enumerate(first.itertuples()):
                        ix = pool.get((tr.period, tr.b1, tr.b6))
                        if ix is None or len(ix) < MIN_CELL:
                            continue
                        pick_ix.append(rng.choice(ix, K_CTRL)); pick_tr.append(np.full(K_CTRL, ti))
                    if pick_ix:
                        pick_ix, pick_tr = np.concatenate(pick_ix), np.concatenate(pick_tr)
                        cf = fm.loc[pick_ix, ['timestamp', 'price', 'atrPercent']].reset_index(drop=True)
                        cf['limit_px'] = cf['price'] - sg * first['depth'].to_numpy()[pick_tr] * cf['atrPercent'] / 100 * cf['price']
                        co = CF.run_sim(cf, p, s, side, *G1)
                        co['tr'] = pick_tr[co['row'].to_numpy()]
                        cm = co[co['filled'] == 1].groupby('tr')['fillR'].mean()
                        first['ctrl'] = cm.reindex(first.index).to_numpy()
                    first = first.assign(symbol=s, side=side, G1=first['fillR'], APP=np.nan, take_all=take_all)
                    lim_rows.append(first[['symbol', 'timestamp', 'family', 'side', 'period', 'G1', 'APP', 'ctrl', 'take_all']])
        print(f'  {s}', file=sys.stderr, flush=True)

    D = pd.concat(mk_rows + lim_rows, ignore_index=True)
    D['week'] = D['timestamp'] // WEEK
    D['excess'] = D['G1'] - D['ctrl']
    print(f"BATTERY 1 — 12 signals, 24 symbols, standard trade 2 ATR / 3R / 72h, net of {FEE}% round trip")
    print(f"  {'family':<27}{'side':<6}{'n':>7}{'net R':>9}{'ctrl':>8}{'take-all':>9}{'excess':>9}   95% CI (wider)        half-yrs  p      holm   verdict")
    rows = []
    for fam in FAMILIES:
        for side in ('LONG', 'SHORT'):
            d = D[(D['family'] == fam) & (D['side'] == side)].dropna(subset=['excess'])
            if len(d) < 30:
                rows.append((fam, side, len(d), None)); continue
            (lo, hi), by = CB.wider(d, None, 'excess')
            pos, tot, _ = CB.periods_pos(d, 'excess')
            rows.append((fam, side, len(d), dict(net=d['G1'].mean(), ctrl=d['ctrl'].mean(), ta=d['take_all'].mean(),
                                                 ex=d['excess'].mean(), lo=lo, hi=hi, by=by, pos=pos, tot=tot,
                                                 p=p_one_sided(d, 'excess'))))
    ps = [r[3]['p'] for r in rows if r[3] is not None]
    adj = iter(holm(ps))
    for fam, side, n_, r in rows:
        if r is None:
            print(f"  {fam:<27}{side:<6}{n_:>7}   too few events"); continue
        a = next(adj)
        v = ('SUPPORTED' if r['ex'] >= 0.02 and r['lo'] > 0 and r['pos'] / r['tot'] >= 0.7 and a < 0.05 else
             'NOT SUPPORTED' if r['hi'] < 0.02 else 'INCONCLUSIVE')
        print(f"  {fam:<27}{side:<6}{n_:>7}{r['net']:>+9.4f}{r['ctrl']:>+8.4f}{r['ta']:>+9.4f}{r['ex']:>+9.4f}   "
              f"[{r['lo']:+.4f}, {r['hi']:+.4f}] {r['by']:<7}{r['pos']:>3}/{r['tot']:<4}{r['p']:>6.3f}{a:>7.3f}   {v}")
    print("\n  sanity gate — matched-control mean vs take-all (per side): " + "  ".join(
        f"{side} ctrl {D[D.side == side]['ctrl'].mean():+.4f} vs take-all {D[D.side == side]['take_all'].mean():+.4f}" for side in ('LONG', 'SHORT')))
    print("\n  secondary (reported only):")
    for fam in ('S12b breakout against trend',):
        for side in ('LONG', 'SHORT'):
            d = D[(D['family'] == fam) & (D['side'] == side)].dropna(subset=['excess'])
            if len(d) >= 30:
                (lo, hi), _ = CB.wider(d, None, 'excess')
                print(f"    {fam} {side}: n {len(d):,}  net {d['G1'].mean():+.4f}  excess {d['excess'].mean():+.4f} [{lo:+.4f}, {hi:+.4f}]"
                      f"  (as a FADE the sign flips: {-d['G1'].mean():+.4f} gross-ish)")
    app = D[D['APP'].notna()].groupby(['family', 'side'])['APP'].agg(['mean', 'size'])
    print("    app geometry (LONG 4 ATR / 1.5R, SHORT 2 ATR / 1.5R) net R per market-entry signal:")
    for (fam, side), r in app.iterrows():
        print(f"      {fam:<27}{side:<6} {r['mean']:+.4f}  (n {int(r['size']):,})")
    D.to_pickle(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flow_data', 'cred_signals.pkl'))


if __name__ == '__main__':
    main()
