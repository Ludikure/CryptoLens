#!/usr/bin/env python3
"""
Does FADING the channel rails make money — long the bottom rail, short the top — and is the
rail's price special, or does any resting limit that far from price do the same?

Pre-declared in docs/research/channel-rail-fade.md (committed BEFORE this ran). Companion to
channel_breakout_test.py, whose data/stat helpers it reuses. Payoff goes through
_payoff.simulate (entry_mode='limit', module 1.1.0); no private simulation loop.

Run:  python3 channel_fade_test.py            full test
      python3 channel_fade_test.py --counts   detection only, NO payoff (the pre-run power check)
"""
import bisect, glob, os, sys
import numpy as np
import pandas as pd

from _payoff import simulate, locate, PayoffParams
import channel_breakout_test as CB

LV = CB.LV
FEAT, PATH, BAR_S, WEEK_S = CB.FEAT, CB.PATH, CB.BAR_S, CB.WEEK_S
GEOMS = CB.GEOMS                      # G1 (2,6) primary · G2 (1,5) · G3 (2,3)
SCALES = (10, 3)                      # pivot N; 10 is the headline
MAX_DEPTH = 6.0
WAIT_H, HOLD_H = 4, 72
K_CTRL, CTRL_MIN_CELL = 10, 5
PEN = 0.1


def swings_n(h, l, N):
    """LV.swings with the pivot half-width as a parameter. Asserted identical at N=3."""
    out = []
    n = len(h)
    for i in range(N, n - N):
        hi = h[i]; lo = l[i]
        if (h[i - N:i] < hi).all() and (h[i + 1:i + N + 1] < hi).all():
            out.append((i, i + N, hi, True))
        if (l[i - N:i] > lo).all() and (l[i + 1:i + N + 1] > lo).all():
            out.append((i, i + N, lo, False))
    out.sort(key=lambda s: s[1])
    return out


def assert_parity():
    p = pd.read_csv(f'{PATH}/BTCUSDT.csv').sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
    b = CB.to_4h(p).iloc[:6000]
    h = b['high'].to_numpy(float); l = b['low'].to_numpy(float)
    if swings_n(h, l, 3) != LV.swings(h, l):
        sys.exit("PARITY FAILED: swings_n(N=3) != LV.swings")
    f = pd.read_csv(f'{FEAT}/BTCUSDT.csv', usecols=['timestamp', 'price', 'atrPercent']).drop_duplicates('timestamp')
    for side, sg in (('LONG', 1), ('SHORT', -1)):
        prm = PayoffParams(wait_h=WAIT_H, hold_h=HOLD_H, stop_atr=2, tp_atr=6)
        a, _ = simulate(f, p, symbol='BTCUSDT', depth_atr=0.7, side=side, anchor='bar_close',
                        entry_mode='pullback', params=prm)
        g = f.assign(limit_px=f['price'] - sg * 0.7 * f['atrPercent'] / 100 * f['price'])
        c, _ = simulate(g, p, symbol='BTCUSDT', depth_atr=0.0, side=side, anchor='bar_close',
                        entry_mode='limit', params=prm)
        if not (len(a) == len(c) and np.array_equal(a['filled'].values, c['filled'].values)
                and np.allclose(a['oppR'].values, c['oppR'].values, atol=1e-12)):
            sys.exit(f"PARITY FAILED: limit mode does not reproduce pullback mode ({side})")
    print("  parity: swings_n(3) == LV.swings; entry_mode='limit' == 'pullback' at matched depth", flush=True)


def gen_orders(sym, b, N, rng, slopes_seen):
    """Resting-order rows: one per (live line, 4H bar). Line ids are unique per symbol×N×side×arm."""
    rows = []
    ts_all = b['ts'].to_numpy(np.int64)
    lid = 0
    for (r0, r1) in CB.runs(ts_all):
        h = b['high'].to_numpy(float)[r0:r1]; l = b['low'].to_numpy(float)[r0:r1]
        c = b['close'].to_numpy(float)[r0:r1]; ts = ts_all[r0:r1]
        atr = LV.atr_series(h, l, c); n = len(c)
        sw = swings_n(h, l, N)
        piv = {True: [(pi, ci, p) for pi, ci, p, isH in sw if isH],
               False: [(pi, ci, p) for pi, ci, p, isH in sw if not isH]}
        conf = {k: [x[1] for x in v] for k, v in piv.items()}

        def opp_slope(is_high, j):
            o = piv[not is_high]; k = bisect.bisect_right(conf[not is_high], j)
            if k < 2:
                return np.nan
            (q1, _, z1), (q2, _, z2) = o[k - 2], o[k - 1]
            aj = atr[j] if atr[j] > 0 else c[j] * 0.003
            return (z2 - z1) / (q2 - q1) / aj if q2 > q1 else np.nan

        # support (swing lows) → BUY the rail; resistance (swing highs) → SELL it
        for is_high, side, sg in [(False, 'LONG', +1), (True, 'SHORT', -1)]:
            pts = piv[is_high]
            for t in range(1, len(pts)):
                (p1, _, y1), (p2, c2, y2) = pts[t - 1], pts[t]
                if p2 <= p1 or c2 >= n - 2:
                    continue
                slope = (y2 - y1) / (p2 - p1)
                a_anchor = atr[c2] if atr[c2] > 0 else y2 * 0.003
                if abs(slope) > 0.5 * a_anchor:
                    continue
                slopes_seen.append(slope / a_anchor)
                nxt = pts[t + 1][1] if t + 1 < len(pts) else n
                hi = min(nxt - 1, c2 + LV.MAX_LEVEL_AGE, n - 2)
                if hi < c2:
                    continue
                rs = float(rng.choice(slopes_seen)) * a_anchor if len(slopes_seen) > 50 else slope
                osl = opp_slope(is_high, c2)
                lid += 1
                for arm, s in [('channel', slope), ('horizontal', 0.0), ('randslope', rs)]:
                    j = np.arange(c2, hi + 1)
                    line = y2 + s * (j - p2)
                    a = np.where(atr[j] > 0, atr[j], line * 0.003)
                    dead = -sg * (c[j] - line) > LV.BREAK_ATR * a      # a close THROUGH the rail
                    if dead.any():
                        j = j[:dead.argmax()]
                    if not len(j):
                        continue
                    limit = y2 + s * (j + 1 - p2)
                    ok = (sg * (c[j] - limit) > 0) & (limit > 0)
                    for jj, lp in zip(j[ok], limit[ok]):
                        rows.append((sym, int(ts[jj]), side, arm, f"{sym}|{N}|{lid}", float(lp),
                                     s / a_anchor, osl))
    return rows


def run_sim(feat_rows, p, sym, side, st, tp, pen=0.0):
    """simulate() in limit mode, with the positional row index re-attached (output order ==
    locate().rows order, asserted) so duplicate timestamps cannot mis-join."""
    prm = PayoffParams(wait_h=WAIT_H, hold_h=HOLD_H, stop_atr=st, tp_atr=tp, trigger_penetration_atr=pen)
    out, _ = simulate(feat_rows, p, symbol=sym, depth_atr=0.0, side=side, anchor='bar_close',
                      entry_mode='limit', params=prm)
    loc = locate(feat_rows, p, symbol=sym, anchor='bar_close', span_h=WAIT_H + HOLD_H, bar_hours=4)
    assert len(out) == len(loc.rows) and np.array_equal(out['timestamp'].to_numpy(), loc.fts)
    fee_r = 0.171 / np.clip(out['atrPct'].to_numpy(float) * st, 0.05, None)
    return out.assign(row=loc.rows, gross=out['fillR'] + fee_r)


def tbl(d, col='fillR'):
    if len(d) < 30:
        return f"{len(d):>7,}  (too few)"
    (lo, hi), by = CB.wider(d, None, col)
    pos, tot, _ = CB.periods_pos(d, col)
    return (f"{len(d):>7,}{d['gross'].mean():>+10.4f}{d[col].mean():>+10.4f}   "
            f"[{lo:+.4f}, {hi:+.4f}] by {by:<7}{pos:>3}/{tot}")


def main():
    counts_only = '--counts' in sys.argv
    print("startup checks:")
    assert_parity()
    syms = sorted({os.path.basename(x)[:-4] for x in glob.glob(f'{FEAT}/*.csv')} &
                  {os.path.basename(x)[:-4] for x in glob.glob(f'{PATH}/*.csv')})

    data = {}
    for s in syms:
        f = pd.read_csv(f'{FEAT}/{s}.csv', low_memory=False, usecols=['timestamp', 'price', 'atrPercent'])
        t = f['timestamp'].to_numpy(np.int64)
        f['timestamp'] = (t // 1000) if t[0] > 1e12 else t
        f = f.drop_duplicates('timestamp').sort_values('timestamp').reset_index(drop=True)
        p = pd.read_csv(f'{PATH}/{s}.csv').sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
        b = CB.to_4h(p)
        m = f.merge(b[['ts', 'close']], left_on='timestamp', right_on='ts')
        good = m.loc[(m['close'] - m['price']).abs() / m['price'] <= 0.01, 'timestamp']
        f = f[f['timestamp'].isin(good)].reset_index(drop=True)          # bad-parity bars dropped up front
        mom = CB.momentum_frame(s, b).dropna(subset=['r1', 'r6'])
        data[s] = (f, p, b, mom)

    for N in SCALES:
        rng = np.random.RandomState(31)
        slopes_seen = []
        orders = []
        for s in syms:
            orders += gen_orders(s, data[s][2], N, rng, slopes_seen)
        od = pd.DataFrame(orders, columns=['symbol', 'timestamp', 'side', 'arm', 'line', 'limit_px', 'slope', 'opp_slope'])
        print(f"\n{'#'*96}\nPIVOT SCALE N={N} {'(PRIMARY)' if N == SCALES[0] else '(secondary)'}\n{'#'*96}")
        c = od.groupby(['side', 'arm']).agg(lines=('line', 'nunique'), orders=('line', 'size'))
        print(c.to_string())
        if counts_only:
            continue

        crng = np.random.RandomState(77)
        for g, (st, tp), pen in [('G1', GEOMS['G1'], 0.0), ('G2', GEOMS['G2'], 0.0),
                                 ('G3', GEOMS['G3'], 0.0), ('G1+0.1ATR penetration', GEOMS['G1'], PEN)]:
            trades = {a: [] for a in ('channel', 'horizontal', 'randslope')}
            ctrl_m, ctrl_u, nlines = [], [], {}
            for s in syms:
                f, p, b, mom = data[s]
                fm = f.merge(mom, on='timestamp', how='left')
                fm['period'] = CB.half_year(fm['timestamp'].to_numpy())
                for side, sg in (('LONG', 1), ('SHORT', -1)):
                    fm['b1'] = np.digitize(sg * fm['r1'], CB.R1_EDGES[1:-1])
                    fm['b6'] = np.digitize(sg * fm['r6'], CB.R6_EDGES[1:-1])
                    for arm in trades:
                        o = od[(od['symbol'] == s) & (od['side'] == side) & (od['arm'] == arm)]
                        fr = o.merge(fm, on='timestamp')
                        atr_px = fr['atrPercent'] / 100 * fr['price']
                        fr['depth'] = sg * (fr['price'] - fr['limit_px']) / atr_px
                        fr = fr[(fr['depth'] > 0) & (fr['depth'] <= MAX_DEPTH) & (atr_px > 0)].reset_index(drop=True)
                        if not len(fr):
                            continue
                        nlines[(side, arm)] = nlines.get((side, arm), 0) + fr['line'].nunique()
                        out = run_sim(fr, p, s, side, st, tp, pen)
                        out = out.join(fr[['line', 'slope', 'opp_slope', 'depth', 'period', 'b1', 'b6']], on='row')
                        first = out[out['filled'] == 1].sort_values('timestamp').groupby('line', sort=False).head(1)
                        trades[arm].append(first.assign(side=side))

                        if arm == 'randslope' or not len(first):
                            continue
                        # depth-matched controls (momentum-matched, and unconditional for the sanity gate)
                        for store, keys in ((ctrl_m, ['period', 'b1', 'b6']), (ctrl_u, ['period'])):
                            pool = {k: v.index.to_numpy() for k, v in fm.dropna(subset=['r1', 'r6']).groupby(keys)}
                            pick_tr, pick_ix = [], []
                            for ti, tr in enumerate(first.itertuples()):
                                k = tuple(getattr(tr, x) for x in keys)     # pandas keys a list-groupby by TUPLE, even of one
                                ix = pool.get(k)
                                if ix is None or len(ix) < CTRL_MIN_CELL:
                                    continue
                                pick_ix.append(crng.choice(ix, K_CTRL)); pick_tr.append(np.full(K_CTRL, ti))
                            if not pick_ix:
                                continue
                            pick_ix = np.concatenate(pick_ix); pick_tr = np.concatenate(pick_tr)
                            cf = fm.loc[pick_ix, ['timestamp', 'price', 'atrPercent']].reset_index(drop=True)
                            d = first['depth'].to_numpy()[pick_tr]
                            cf['limit_px'] = cf['price'] - sg * d * cf['atrPercent'] / 100 * cf['price']
                            co = run_sim(cf, p, s, side, st, tp, pen)
                            co['tr'] = pick_tr[co['row'].to_numpy()]
                            cm = co[co['filled'] == 1].groupby('tr')['fillR'].mean()
                            x = first.reset_index(drop=True).join(cm.rename('ctrl'), how='inner')
                            store.append(x.assign(side=side, arm=arm, excess=x['fillR'] - x['ctrl']))

            T = {}
            for a, parts in trades.items():
                d = pd.concat(parts, ignore_index=True)
                d['week'] = d['timestamp'] // WEEK_S
                T[a] = d
            st_, tp_ = st, tp
            print(f"\n{'='*96}\nN={N}  {g}: stop {st_:g} ATR, target {tp_:g} ATR, 72h, net of 0.171% — net R per FILLED trade\n{'='*96}")
            print(f"  {'book':<8}{'arm':<12}{'fill/line':>10}{'trades':>8}{'gross R':>10}{'net R':>10}   95% CI (wider)            periods>0")
            for book in ('LONG', 'SHORT', 'POOLED'):
                for a in ('channel', 'horizontal', 'randslope'):
                    d = T[a] if book == 'POOLED' else T[a][T[a]['side'] == book]
                    nl = sum(v for (sd, ar), v in nlines.items() if ar == a and (book == 'POOLED' or sd == book))
                    print(f"  {book:<8}{a:<12}{len(d)/max(nl,1)*100:>9.0f}%{tbl(d)}")

            ch, hz, rs = T['channel'], T['horizontal'], T['randslope']
            if g == 'G1':
                (lo, hi), _ = CB.wider(ch, None, 'fillR'); pos, tot, _ = CB.periods_pos(ch, 'fillR')
                q1 = lo > 0 and tot > 0 and pos / tot >= 0.7
                print(f"\n  Q1 (pooled channel book): net {ch['fillR'].mean():+.4f}  CI lo {lo:+.4f}  periods {pos}/{tot}  -> {'PASS' if q1 else 'FAIL'}")
            print(f"\n  Q2 contrasts on the POOLED book (bar >= +{CB.BAR_LIFT:.2f}R, CI lower > 0):")
            for lab, A, Bf in (('channel - horizontal', ch, hz), ('channel - randslope', ch, rs)):
                pt = A['fillR'].mean() - Bf['fillR'].mean()
                (lo, hi), by = CB.wider(A, Bf, 'fillR'); pos, tot, _ = CB.periods_pos(A, 'fillR', Bf)
                print(f"    {lab:<28}{pt:>+9.4f}  [{lo:+.4f}, {hi:+.4f}] by {by:<7} periods {pos}/{tot}  -> {CB.verdict(pt, lo, hi)}")
            cm = pd.concat(ctrl_m, ignore_index=True); cu = pd.concat(ctrl_u, ignore_index=True)
            for d in (cm, cu):
                d['week'] = d['timestamp'] // WEEK_S
            for a in ('channel', 'horizontal'):
                x = cm[cm['arm'] == a]; u = cu[cu['arm'] == a]
                (lo, hi), by = CB.wider(x, None, 'excess')
                cov = len(x) / max(len(T[a]), 1) * 100
                print(f"    {a + ' - depth-matched':<28}{x['excess'].mean():>+9.4f}  [{lo:+.4f}, {hi:+.4f}] by {by:<7} "
                      f"coverage {cov:.0f}%  -> {CB.verdict(x['excess'].mean(), lo, hi)}")
                print(f"      sanity gate: matched-control mean {x['ctrl'].mean():+.4f} · unconditional same-depth "
                      f"limit {u['ctrl'].mean():+.4f} · {a} trades {x['fillR'].mean():+.4f}")

            if g == 'G1':
                print("\n  secondary cuts, pooled channel book (never decisive):")
                sgn = np.where(ch['side'] == 'LONG', 1, -1)
                cuts = [('fade WITH the line\'s slope', ch[sgn * ch['slope'] > 0]),
                        ('fade AGAINST the line\'s slope', ch[sgn * ch['slope'] < 0]),
                        ('true channel (both lines slope the same way)',
                         ch[(np.sign(ch['slope']) == np.sign(ch['opp_slope'])) & (ch['slope'] != 0)]),
                        ('falling channel: LONG the bottom rail',
                         ch[(ch['side'] == 'LONG') & (ch['slope'] < 0) & (ch['opp_slope'] < 0)]),
                        ('falling channel: SHORT the top rail',
                         ch[(ch['side'] == 'SHORT') & (ch['slope'] < 0) & (ch['opp_slope'] < 0)])]
                for lab, d in cuts:
                    print(f"    {lab:<48}{tbl(d)}")
                print(f"    median fill depth at order time: channel {ch['depth'].median():.2f} ATR · horizontal {hz['depth'].median():.2f} ATR")


if __name__ == '__main__':
    main()
