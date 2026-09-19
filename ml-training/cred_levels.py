#!/usr/bin/env python3
"""
CryptoCred battery 3 — level-quality claims (hold rate vs a same-distance random price) and four
timing facts. Pre-declared in docs/research/cryptocred-battery.md (committed BEFORE this ran).

Run:  python3 cred_levels.py
"""
import glob, os, sys
import numpy as np
import pandas as pd

import channel_breakout_test as CB
import level_channel_test as LCT
from flow_direction_test import holm

LV = CB.LV
FEAT, PATH = CB.FEAT, CB.PATH
WEEK = 7 * 86400
K_CTRL = 3
N_BOOT = 10000


def fo(h, l, c, atr, start, y):
    """First retest outcome of a horizontal level from `start`: (held, bounce, retest_bar) or None."""
    return LCT.forward_outcome_sloped(h, l, c, atr, start, lambda j, v=y: v)


class Ctrl:
    """Same-distance random price in the same half-year (the level-chart-lines control)."""
    def __init__(self, h, l, c, atr, per, rng):
        self.h, self.l, self.c, self.atr, self.rng = h, l, c, atr, rng
        n = len(c)
        self.pool = {}
        for i in range(20, n - LV.HORIZON - 2):
            self.pool.setdefault(per[i], []).append(i)

    def __call__(self, start, y, period):
        a0 = self.atr[start] if self.atr[start] > 0 else self.c[start] * 0.003
        d = (y - self.c[start]) / a0
        pool = self.pool.get(period, [])
        if len(pool) < 20:
            return np.nan
        out = []
        for t in self.rng.choice(pool, K_CTRL):
            a = self.atr[t] if self.atr[t] > 0 else self.c[t] * 0.003
            L2 = self.c[t] + d * a
            r = LV.forward_outcome(self.h, self.l, self.c, self.atr, int(t), float(L2), is_resistance=(L2 > self.c[t]))
            if r is not None:
                out.append(r[0])
        return float(np.mean(out)) if out else np.nan


def daily_bars(p):
    k = p['ts'].to_numpy(np.int64) // 86400
    g = p.groupby(k)
    d = pd.DataFrame({'day': g['ts'].min() // 86400, 'open': g['open'].first(), 'high': g['high'].max(),
                      'low': g['low'].min(), 'close': g['close'].last(), 'n': g['ts'].size()})
    return d[d['n'] == 24].reset_index(drop=True)


def main():
    syms = sorted({os.path.basename(x)[:-4] for x in glob.glob(f'{FEAT}/*.csv')} &
                  {os.path.basename(x)[:-4] for x in glob.glob(f'{PATH}/*.csv')})
    rng = np.random.default_rng(41)
    E, F1, F2, F3, F4 = [], [], [], [], []
    for s in syms:
        p = pd.read_csv(f'{PATH}/{s}.csv').sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
        b = CB.to_4h(p)
        hp = p.set_index('ts')
        ts_all = b['ts'].to_numpy(np.int64)
        for (r0, r1) in CB.runs(ts_all):
            o = b['open'].to_numpy(float)[r0:r1]; h = b['high'].to_numpy(float)[r0:r1]
            l = b['low'].to_numpy(float)[r0:r1]; c = b['close'].to_numpy(float)[r0:r1]; ts = ts_all[r0:r1]
            n = len(c); atr = LV.atr_series(h, l, c); per = CB.half_year(ts)
            ctrl = Ctrl(h, l, c, atr, per, rng)
            sw = LV.swings(h, l)
            highs = [(pi, ci, y) for pi, ci, y, isH in sw if isH]
            lows = [(pi, ci, y) for pi, ci, y, isH in sw if not isH]

            def add(test, grp, start, y, extra=None):
                r = fo(h, l, c, atr, start, y)
                if r is None:
                    return None
                E.append(dict(symbol=s, ts=int(ts[start]), period=per[start], test=test, grp=grp,
                              held=float(r[0]), ctrl=ctrl(start, y, per[start]), **(extra or {})))
                return r

            # ── flipped levels (L1-L4) + breakout facts (F2, F3) + MSB-origin (L5) ──
            origins = set()
            for side, pts, opp in (('up', highs, lows), ('down', lows, highs)):
                sg = 1 if side == 'up' else -1
                seq = []
                for pi, ci, y in pts:
                    end = min(n - 2, ci + LV.MAX_LEVEL_AGE)
                    tb = next((j for j in range(ci + 1, end) if sg * (c[j] - y) > 0), None)
                    if tb is None:
                        continue
                    a = atr[tb] if atr[tb] > 0 else c[tb] * 0.003
                    age = tb - pi
                    # L4 as declared: mean reaction of the PRE-BREAK touches (the pivot itself, then each
                    # later bar that re-enters the 0.25 ATR zone after leaving it), reaction = largest move
                    # away from the level within 6 bars, in ATR, never looking past the break bar.
                    reacts, inz = [], True
                    for j in range(pi, tb):
                        aj = atr[j] if atr[j] > 0 else a
                        near = (h[j] >= y - 0.25 * aj) if side == 'up' else (l[j] <= y + 0.25 * aj)
                        if near and (j == pi or not inz):
                            k = slice(j, min(tb, j + 7))
                            reacts.append(((y - l[k].min()) if side == 'up' else (h[k].max() - y)) / aj)
                        inz = near
                    viol = float(np.mean(reacts)) if reacts else np.nan
                    fut = slice(pi + 1, min(n, pi + 13))
                    depart = ((h[pi] - l[fut].min()) if side == 'up' else (h[fut].max() - l[pi])) / (atr[pi] if atr[pi] > 0 else a)
                    r1 = add('L1 flipped, 1st retest', 'first', tb, y, dict(age=age, viol=viol, depart=depart, ntouch=len(reacts)))
                    if r1 is not None:
                        gap = r1[2] - tb
                        E[-1]['gap'] = gap
                        if r1[0]:
                            add('L1b 2nd retest', 'second', min(n - 3, r1[2] + 1), y)
                    # F2 retested within 30 bars / F3 stall and failure
                    w = slice(tb + 1, min(n, tb + 31))
                    retested = bool(((l[w] <= y + 0.25 * a) if side == 'up' else (h[w] >= y - 0.25 * a)).any())
                    seq.append(retested)
                    stall = int((np.abs(c[tb + 1:min(n, tb + 7)] - y) <= 0.25 * a).sum())
                    failed = bool(((c[w] < y - 0.5 * a) if side == 'up' else (c[w] > y + 0.5 * a)).any())
                    F3.append(dict(symbol=s, stall=stall, failed=failed))
                    # L5: the swing on the other side that preceded this break = MSB origin (once per swing)
                    org = [q for q in opp if q[1] <= tb and q[0] < tb]
                    if org and org[-1][0] not in origins:
                        origins.add(org[-1][0])
                        add('L5 MSB-origin swing', 'origin', tb, org[-1][2])
                for k in range(3, len(seq)):
                    F2.append(dict(symbol=s, prev=sum(seq[k - 3:k]), retested=seq[k]))
            # L5 comparison: every swing that never originated a structure break, from its confirmation
            for pi, ci, y, isH in sw:
                if pi not in origins and ci < n - 3:
                    add('L5 MSB-origin swing', 'other', ci, y)

            # ── L7 fib extensions after a break of the correction's high (low) ──
            piv = sorted(sw, key=lambda z: z[0])
            for i in range(1, len(piv) - 1):
                (p1, c1, y1, h1), (p2, c2, y2, h2) = piv[i - 1], piv[i]
                if not (h1 and not h2) and not (not h1 and h2):
                    continue
                up = h1 and not h2                        # high then low: correction; extensions above the high
                sg = 1 if up else -1
                end = min(n - 2, c2 + LV.MAX_LEVEL_AGE)
                tb = next((j for j in range(c2 + 1, end) if sg * (c[j] - y1) > 0), None)
                if tb is None:
                    continue
                span = abs(y1 - y2)
                for rr in (1.272, 1.618):
                    add('L7 fib extension', 'fib', tb, y2 + sg * rr * span)
                for rr in rng.uniform(1.1, 2.0, 6):
                    if min(abs(rr - 1.272), abs(rr - 1.618)) > 0.03:
                        add('L7 fib extension', 'random ratio', tb, y2 + sg * rr * span)

            # ── F4 equilibrium swing: (H2 - H1) / (H1 - L1), real vs shuffled returns ──
            def ratios(hh, ll):
                ps = sorted(LV.swings(hh, ll), key=lambda z: z[0]); out = []
                for i in range(3, len(ps)):
                    (a1, _, v1, t1), (a2, _, v2, t2), (a3, _, v3, t3), (a4, _, v4, t4) = ps[i - 3:i + 1]
                    if (not t1) and t2 and (not t3) and t4 and v2 > v1 and v4 > v2:
                        out.append((v4 - v2) / (v2 - v1))
                return out
            F4 += [dict(symbol=s, kind='real', x=x) for x in ratios(h, l)]
            lr = np.diff(np.log(c)); sh = rng.permutation(lr)
            cs = c[0] * np.exp(np.r_[0, np.cumsum(sh)]); sc = cs / c                  # rescale highs/lows by the same factor
            F4 += [dict(symbol=s, kind='shuffled', x=x) for x in ratios(h * sc, l * sc)]

        # ── L6 prior-day high/low and weekly open (4H grid, from each day's first bar) ──
        dly = daily_bars(p)
        idx4 = {int(t): i for i, t in enumerate(ts_all)}
        h4, l4, c4 = (b[k].to_numpy(float) for k in ('high', 'low', 'close'))
        atr4 = LV.atr_series(h4, l4, c4); per4 = CB.half_year(ts_all); ctrl4 = Ctrl(h4, l4, c4, atr4, per4, rng)
        for d0, d1 in zip(dly.itertuples(), dly.iloc[1:].itertuples()):
            st = idx4.get(int(d1.day * 86400))
            if st is None or st < 1 or st > len(c4) - 20:
                continue
            if (np.diff(ts_all[st - 1:st + LV.MAX_LEVEL_AGE]) != 14400).any():   # never span a hole
                continue
            for y, lab in ((d0.high, 'PDH'), (d0.low, 'PDL')):
                r = fo(h4, l4, c4, atr4, st - 1, y)
                if r is not None:
                    E.append(dict(symbol=s, ts=int(ts_all[st]), period=per4[st], test='L6 PDH/PDL/weekly open', grp=lab,
                                  held=float(r[0]), ctrl=ctrl4(st - 1, y, per4[st])))
            if pd.Timestamp(d1.day * 86400, unit='s').weekday() == 0:
                r = fo(h4, l4, c4, atr4, st, float(b['open'].iloc[st]))
                if r is not None:
                    E.append(dict(symbol=s, ts=int(ts_all[st]), period=per4[st], test='L6 PDH/PDL/weekly open', grp='weekly open',
                                  held=float(r[0]), ctrl=ctrl4(st, float(b['open'].iloc[st]), per4[st])))

        # ── F1 first 1H close beyond a 4H level → does the 4H bar close beyond it? (and 1D) ──
        hc = p['close'].to_numpy(float); hts = p['ts'].to_numpy(np.int64)
        for tf, bars, secs in (('4H', b, 14400), ('1D', dly.assign(ts=dly['day'] * 86400), 86400)):
            hh, ll, cc, tt = (bars[k].to_numpy(float) for k in ('high', 'low', 'close', 'ts'))
            for pi, ci, y, isH in LV.swings(hh, ll):
                t_known = tt[ci] + secs
                i0 = np.searchsorted(hts, t_known)
                seg = slice(i0, min(len(hc), i0 + 120 * secs // 3600))
                beyond = (hc[seg] > y) if isH else (hc[seg] < y)
                if not beyond.any():
                    continue
                t_h = hts[i0 + int(beyond.argmax())]
                bi = np.searchsorted(tt, t_h - (t_h % secs))
                if bi < len(tt) and tt[bi] == t_h - (t_h % secs):
                    F1.append(dict(symbol=s, tf=tf, native=bool((cc[bi] > y) if isH else (cc[bi] < y)),
                                   last_hour=bool(t_h % secs == secs - 3600)))   # same close: true by construction
        print(f'  {s}', file=sys.stderr, flush=True)

    D = pd.DataFrame(E).dropna(subset=['ctrl'])
    D['excess'] = D['held'] - D['ctrl']; D['week'] = D['ts'] // WEEK
    print("BATTERY 3 — levels: hold rate (0.5 ATR rejection before a 0.5 ATR close-through, 48h) vs a same-distance random price")

    def gap_row(label, d):
        (lo, hi), by = CB.wider(d, None, 'excess'); pos, tot, _ = CB.periods_pos(d, 'excess')
        ps = []
        for k in ('week', 'symbol'):
            g = d.groupby(k)['excess'].agg(['sum', 'size']); sm, nn = g['sum'].to_numpy(), g['size'].to_numpy()
            ix = np.random.default_rng(7).integers(0, len(sm), size=(N_BOOT, len(sm))); m = sm[ix].sum(1) / nn[ix].sum(1)
            ps.append(float((m <= 0).mean()))
        return dict(label=label, n=len(d), held=d['held'].mean(), ctrl=d['ctrl'].mean(), gap=d['excess'].mean() * 100,
                    lo=lo * 100, hi=hi * 100, pos=pos, tot=tot, p=max(ps))

    def contrast_row(label, a, b_):
        a = a.assign(week=a['ts'] // WEEK); b_ = b_.assign(week=b_['ts'] // WEEK)
        (lo, hi), by = CB.wider(a, b_, 'excess')
        both = pd.concat([a.assign(_g=1), b_.assign(_g=0)])
        pos = tot = 0
        for pr, x in both.groupby('period'):
            xa, xb = x[x['_g'] == 1], x[x['_g'] == 0]
            if len(xa) >= 40 and len(xb) >= 40:
                tot += 1; pos += xa['excess'].mean() > xb['excess'].mean()
        diff = a['excess'].mean() - b_['excess'].mean()
        ps = []
        for k in ('week', 'symbol'):
            keys = np.array(sorted(set(a[k]) | set(b_[k])))
            ga = a.groupby(k)['excess'].agg(['sum', 'size']).reindex(keys).fillna(0); gb = b_.groupby(k)['excess'].agg(['sum', 'size']).reindex(keys).fillna(0)
            ix = np.random.default_rng(7).integers(0, len(keys), size=(N_BOOT, len(keys)))
            m = ga['sum'].to_numpy()[ix].sum(1) / np.maximum(ga['size'].to_numpy()[ix].sum(1), 1) - gb['sum'].to_numpy()[ix].sum(1) / np.maximum(gb['size'].to_numpy()[ix].sum(1), 1)
            ps.append(float((m <= 0).mean()))
        return dict(label=label, n=f"{len(a):,} vs {len(b_):,}", held=a['held'].mean(), ctrl=b_['held'].mean(),
                    gap=diff * 100, lo=lo * 100, hi=hi * 100, pos=pos, tot=tot, p=max(ps))

    L = lambda t, g=None: D[(D['test'] == t) & ((D['grp'] == g) if g else True)]
    first = L('L1 flipped, 1st retest')
    q = lambda x, col: (x[x[col] >= x[col].quantile(2 / 3)], x[x[col] <= x[col].quantile(1 / 3)])
    rows = [gap_row('L1  flipped level, 1st retest vs same-distance random', first),
            contrast_row('L2  rounded (≥6 bars) vs micro (≤3 bars) retest', first[first['gap'] >= 6], first[first['gap'] <= 3]),
            contrast_row('L3  long-standing vs young level (age terciles)', *q(first, 'age')),
            contrast_row('L4  "violent" vs mild level (departure terciles)', *q(first, 'viol')),
            contrast_row('L5  MSB-origin swing vs other swings', L('L5 MSB-origin swing', 'origin'), L('L5 MSB-origin swing', 'other')),
            gap_row('L6  prior-day H/L + weekly open vs same-distance random', L('L6 PDH/PDL/weekly open')),
            contrast_row('L7  fib 1.272/1.618 extension vs random ratio', L('L7 fib extension', 'fib'), L('L7 fib extension', 'random ratio'))]
    adj = holm([r['p'] for r in rows])
    print(f"  {'claim':<58}{'n':>18}{'hold':>8}{'vs':>8}{'gap pp':>9}   95% CI           half-yrs  holm   verdict")
    for r, a in zip(rows, adj):
        v = ('REAL' if r['gap'] >= 2 and r['lo'] > 0 and r['tot'] and r['pos'] / r['tot'] >= 0.7 and a < 0.05 else
             'NOT SUPPORTED' if r['hi'] < 2 else 'INCONCLUSIVE')
        print(f"  {r['label']:<58}{str(r['n']):>18}{r['held']*100:>7.1f}%{r['ctrl']*100:>7.1f}%{r['gap']:>+9.2f}   "
              f"[{r['lo']:+.2f}, {r['hi']:+.2f}]  {r['pos']:>3}/{r['tot']:<4}{a:>6.3f}   {v}")
    sec = L('L1b 2nd retest')
    print(f"\n  secondary: L1b 2nd retest (after a held 1st) hold {sec['held'].mean()*100:.1f}% vs 1st {first['held'].mean()*100:.1f}%; "
          f"excess 2nd {sec['excess'].mean()*100:+.2f}pp vs 1st {first['excess'].mean()*100:+.2f}pp (n {len(sec):,})")
    for g in ('PDH', 'PDL', 'weekly open'):
        x = L('L6 PDH/PDL/weekly open', g)
        print(f"  secondary: L6 {g:<12} n {len(x):>6,}  hold {x['held'].mean()*100:.1f}%  same-distance random {x['ctrl'].mean()*100:.1f}%  gap {x['excess'].mean()*100:+.2f}pp")

    lo4, hi4 = q(first.dropna(subset=['depart']), 'depart')
    x = contrast_row('', lo4, hi4)
    print(f"  secondary: L4 proxy used in the first (superseded) run — pivot departure over 12 bars, top vs bottom tercile: "
          f"{x['gap']:+.2f}pp [{x['lo']:+.2f}, {x['hi']:+.2f}]; L4 levels with ≥2 pre-break touches: {int((first['ntouch'] >= 2).sum()):,} of {len(first):,}")

    def sym_ci(df, fn, B=2000):
        """Symbol-cluster bootstrap of a statistic fn(df) — the facts' CIs."""
        g = {k: v for k, v in df.groupby('symbol')}; keys = list(g); r = np.random.default_rng(11); out = []
        for _ in range(B):
            out.append(fn(pd.concat([g[k] for k in r.choice(keys, len(keys))])))
        return np.nanpercentile(out, [2.5, 97.5]) * 100

    print("\nFACTS (95% CIs: symbol-cluster bootstrap)")
    f1 = pd.DataFrame(F1)
    for tf in ('4H', '1D'):
        for lab, x in (('all', f1[f1['tf'] == tf]), ('excl. the final hour (same close)', f1[(f1['tf'] == tf) & ~f1['last_hour']])):
            lo, hi = sym_ci(x, lambda d: d['native'].mean())
            print(f"  F1 first 1H close beyond a {tf} swing level → that {tf} bar closes beyond it too [{lab}]: "
                  f"{x['native'].mean()*100:.1f}% [{lo:.1f}, {hi:.1f}]  (n {len(x):,})")
    f2 = pd.DataFrame(F2)
    for lab, m in (('all', f2.prev >= 0), ('after 3 of 3 retested', f2.prev == 3), ('after 0 of 3 retested', f2.prev == 0)):
        x = f2[m]; lo, hi = sym_ci(x, lambda d: d['retested'].mean())
        print(f"  F2 breakout retested (within 0.25 ATR, 30 bars) {lab:<22}: {x['retested'].mean()*100:.1f}% [{lo:.1f}, {hi:.1f}]  (n {len(x):,})")
    f3 = pd.DataFrame(F3)
    f3['b'] = pd.cut(f3['stall'], [-1, 0, 2, 6], labels=['0 bars', '1-2 bars', '3-6 bars'])
    for k, x in f3.groupby('b', observed=True):
        lo, hi = sym_ci(x, lambda d: d['failed'].mean())
        print(f"  F3 break fails (close 0.5 ATR back through, 30 bars) | {k} within 0.25 ATR in the 6 bars after: "
              f"{x['failed'].mean()*100:.1f}% [{lo:.1f}, {hi:.1f}]  (n {len(x):,})")
    f4 = pd.DataFrame(F4)
    for k in ('real', 'shuffled'):
        x = f4[f4['kind'] == k]
        mode = lambda d: ((d['x'] >= 0.9) & (d['x'] <= 1.1)).mean() - (((d['x'] >= 0.7) & (d['x'] < 0.9)) | ((d['x'] > 1.1) & (d['x'] <= 1.3))).mean() / 2
        lo, hi = sym_ci(x.assign(symbol=[0] * len(x)) if 'symbol' not in x else x, mode)
        core = ((x['x'] >= 0.9) & (x['x'] <= 1.1)).mean()
        print(f"  F4 equilibrium swing ({k:<8}): n {len(x):,}  median ratio {x['x'].median():.2f}  share in [0.9,1.1] {core*100:.1f}%  "
              f"excess over the neighbouring 0.2-wide bins {mode(x)*100:+.1f}pp [{lo:+.1f}, {hi:+.1f}]")


if __name__ == '__main__':
    main()
