#!/usr/bin/env python3
"""
Does trading the BREAKOUT of a trendline / channel make money — and does the drawn line add
anything over (a) the pivot it passes through and (b) the momentum of the bar that broke it?

Pre-declared in docs/research/channel-breakout.md (committed BEFORE this ran). Every threshold,
arm, geometry and verdict rule below is fixed there; nothing here is tuned after a result.

Detection reuses level_validation (swings, ATR, BREAK_ATR). Payoff goes through _payoff.simulate
— the standing rule is that no private simulation loop may justify a production change.

Run:  python3 channel_breakout_test.py
"""
import bisect, glob, os, sys
import numpy as np
import pandas as pd

from _payoff import simulate, PayoffParams

LV = __import__('level_validation')

FEAT, PATH = 'csv_exports_v14', 'vision_backfill/klines_long'
BAR_S = 14400
WEEK_S = 7 * 86400
GEOMS = {'G1': (2.0, 6.0), 'G2': (1.0, 5.0), 'G3': (2.0, 3.0)}   # (stop ATR, target ATR); G1 primary
R1_EDGES = [-np.inf, 0, .5, 1, 1.5, 2, 3, np.inf]
R6_EDGES = [-np.inf, -2, 0, 2, 4, 6, np.inf]
CTRL_MIN_GAP = 4          # control bars sit >= this many 4H bars from any event on that side
CTRL_MIN_CELL = 5
BAR_LIFT = 0.02
MIN_PERIOD_N = 40
B = 2000

# POST-HOC AMENDMENTS, made AFTER the pre-declared run was read, and run only with --amended so the
# pre-declared output stays reproducible. Both are recorded in channel-breakout.md.
#   A1  drop rows whose feature price is >1% off the path's 4H close. ICPUSDT's hourly path is
#       flat-filled at 6.44 from 2022-06-10 to 2022-08-27 (338 rows); entries there are fiction.
#   A2  the pre-declared control excluded bars within 4 bars EITHER side of an event. Excluding the
#       bars BEFORE an event selects on the future: those bars' forward window contains the
#       breakout itself, so removing them biases the control DOWN (for the event's own side) and
#       flatters every event arm. Amended: exclude only [event, event+3].
AMENDED = '--amended' in sys.argv


# ─────────────────────────────────────────────────────────────────────────────
# data
# ─────────────────────────────────────────────────────────────────────────────
def to_4h(p):
    """Hourly → 4H on the 00:00 UTC grid. Only COMPLETE bars (4 hourly rows) survive, so a hole in
    the hourly series becomes a hole in the 4H series rather than a silently short bar."""
    k = p['ts'].to_numpy(np.int64) // BAR_S
    g = p.groupby(k, sort=True)
    out = pd.DataFrame({'ts': g['ts'].min(), 'open': g['open'].first(), 'high': g['high'].max(),
                        'low': g['low'].min(), 'close': g['close'].last(), 'n': g['ts'].size()})
    out = out[(out['n'] == 4) & (out['ts'] % BAR_S == 0)].reset_index(drop=True)
    return out


def runs(ts):
    """Contiguous stretches of 4H bars. Swings and lines never span a hole."""
    brk = np.where(np.diff(ts) != BAR_S)[0] + 1
    edges = np.concatenate([[0], brk, [len(ts)]])
    return [(int(a), int(b)) for a, b in zip(edges[:-1], edges[1:]) if b - a >= 200]


def half_year(ts_s):
    d = pd.to_datetime(ts_s, unit='s')
    return (d.year.astype(str) + np.where(d.month <= 6, 'H1', 'H2'))


# ─────────────────────────────────────────────────────────────────────────────
# detection — ONE function for all three line arms, so `horizontal` is literally slope=0
# ─────────────────────────────────────────────────────────────────────────────
def first_break(c, atr, p2, y2, slope, lo, hi, sgn):
    """First bar j in [lo+1, hi] whose close crosses beyond the line by BREAK_ATR in direction
    `sgn`, where bar j-1 (>= lo, the confirm bar) had NOT. Returns j or None."""
    if hi <= lo:
        return None
    j = np.arange(lo, hi + 1)
    line = y2 + slope * (j - p2)
    a = np.where(atr[j] > 0, atr[j], line * 0.003)
    beyond = sgn * (c[j] - line) > LV.BREAK_ATR * a
    cross = beyond[1:] & ~beyond[:-1]
    if not cross.any():
        return None
    return int(j[1:][cross.argmax()])


def detect(sym, b, rng, slopes_seen):
    """Events for one symbol: rows of (ts, side, arm, slope_atr, opp_slope_atr)."""
    ev = []
    ts_all = b['ts'].to_numpy(np.int64)
    for (r0, r1) in runs(ts_all):
        h = b['high'].to_numpy(float)[r0:r1]; l = b['low'].to_numpy(float)[r0:r1]
        c = b['close'].to_numpy(float)[r0:r1]; ts = ts_all[r0:r1]
        atr = LV.atr_series(h, l, c); n = len(c)
        sw = LV.swings(h, l)
        piv = {True: [(pi, ci, p) for pi, ci, p, isH in sw if isH],
               False: [(pi, ci, p) for pi, ci, p, isH in sw if not isH]}
        conf = {k: [x[1] for x in v] for k, v in piv.items()}

        def opp_slope(is_high, j):
            """Slope/ATR of the concurrent line of the OTHER kind, from pivots confirmed by bar j."""
            o = piv[not is_high]; k = bisect.bisect_right(conf[not is_high], j)
            if k < 2:
                return np.nan
            (q1, _, z1), (q2, _, z2) = o[k - 2], o[k - 1]
            if q2 <= q1:
                return np.nan
            aj = atr[j] if atr[j] > 0 else c[j] * 0.003
            return (z2 - z1) / (q2 - q1) / aj

        for is_high, side, sgn in [(True, 'LONG', +1), (False, 'SHORT', -1)]:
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
                # superseded when the NEXT pivot of this kind confirms; abandoned at MAX_LEVEL_AGE
                nxt = pts[t + 1][1] if t + 1 < len(pts) else n
                hi = min(nxt - 1, c2 + LV.MAX_LEVEL_AGE, n - 1)
                rs = float(rng.choice(slopes_seen)) * a_anchor if len(slopes_seen) > 50 else slope
                for arm, s in [('channel', slope), ('horizontal', 0.0), ('randslope', rs)]:
                    j = first_break(c, atr, p2, y2, s, c2, hi, sgn)
                    if j is not None:
                        ev.append((sym, int(ts[j]), side, arm, s / a_anchor, opp_slope(is_high, j)))
    return ev


def momentum_frame(sym, b):
    """Per 4H bar: r1 and r6 in ATR units (unsigned by side here; signed at use)."""
    out = []
    ts_all = b['ts'].to_numpy(np.int64)
    for (r0, r1_) in runs(ts_all):
        h = b['high'].to_numpy(float)[r0:r1_]; l = b['low'].to_numpy(float)[r0:r1_]
        c = b['close'].to_numpy(float)[r0:r1_]; ts = ts_all[r0:r1_]
        atr = LV.atr_series(h, l, c)
        a = np.where(atr > 0, atr, c * 0.003)
        r1 = np.full(len(c), np.nan); r6 = np.full(len(c), np.nan)
        r1[1:] = (c[1:] - c[:-1]) / a[1:]
        r6[6:] = (c[6:] - c[:-6]) / a[6:]
        out.append(pd.DataFrame({'symbol': sym, 'timestamp': ts, 'r1': r1, 'r6': r6}))
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


# ─────────────────────────────────────────────────────────────────────────────
# stats — ratio-estimator cluster bootstrap, vectorised
# ─────────────────────────────────────────────────────────────────────────────
def _cluster_sums(df, col, by, keys):
    g = df.groupby(by)[col].agg(['sum', 'size']).reindex(keys).fillna(0.0)
    return g['sum'].to_numpy(float), g['size'].to_numpy(float)


def mean_ci(df, col, by, seed=0):
    keys = np.array(sorted(df[by].unique()))
    if len(keys) < 5:
        return (np.nan, np.nan)
    s, n = _cluster_sums(df, col, by, keys)
    idx = np.random.default_rng(seed).integers(0, len(keys), size=(B, len(keys)))
    d = s[idx].sum(1) / np.maximum(n[idx].sum(1), 1)
    return (float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5)))


def diff_ci(a, b_, col, by, seed=0):
    """CI on mean(a) - mean(b), clusters resampled JOINTLY so shared weeks/symbols stay shared."""
    keys = np.array(sorted(set(a[by].unique()) | set(b_[by].unique())))
    if len(keys) < 5:
        return (np.nan, np.nan)
    sa, na = _cluster_sums(a, col, by, keys); sb, nb = _cluster_sums(b_, col, by, keys)
    idx = np.random.default_rng(seed).integers(0, len(keys), size=(B, len(keys)))
    d = sa[idx].sum(1) / np.maximum(na[idx].sum(1), 1) - sb[idx].sum(1) / np.maximum(nb[idx].sum(1), 1)
    return (float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5)))


def wider(df_a, df_b, col):
    """Headline CI = the WIDER of symbol-cluster and week-cluster. df_b None → CI on the mean."""
    cis = {}
    for by in ('symbol', 'week'):
        cis[by] = mean_ci(df_a, col, by) if df_b is None else diff_ci(df_a, df_b, col, by)
    by = max(cis, key=lambda k: (cis[k][1] - cis[k][0]) if np.isfinite(cis[k][0]) else -1)
    return cis[by], by


def verdict(point, lo, hi):
    if not np.isfinite(lo):
        return 'n/a'
    if hi < BAR_LIFT:
        return 'NOT SUPPORTED'
    if point >= BAR_LIFT and lo > 0:
        return 'magnitude PASS'
    return 'INCONCLUSIVE'


def periods_pos(a, col, b_=None):
    pos = tot = 0; detail = []
    for p in sorted(a['period'].unique()):
        x = a[a['period'] == p]
        if len(x) < MIN_PERIOD_N:
            continue
        base = 0.0
        if b_ is not None:
            y = b_[b_['period'] == p]
            if len(y) < MIN_PERIOD_N:
                continue
            base = y[col].mean()
        g = x[col].mean() - base
        tot += 1; pos += g > 0; detail.append(f"{p}:{g:+.3f}")
    return pos, tot, detail


# ─────────────────────────────────────────────────────────────────────────────
def main():
    syms = sorted({os.path.basename(x)[:-4] for x in glob.glob(f'{FEAT}/*.csv')} &
                  {os.path.basename(x)[:-4] for x in glob.glob(f'{PATH}/*.csv')})
    print(f"symbols: {len(syms)}", flush=True)

    rng = np.random.RandomState(31)
    slopes_seen, events, moms, sims, bad_rows = [], [], [], [], []
    parity = []
    for si, s in enumerate(syms):
        f = pd.read_csv(f'{FEAT}/{s}.csv', low_memory=False, usecols=['timestamp', 'price', 'atrPercent'])
        ts = f['timestamp'].to_numpy(np.int64)
        f['timestamp'] = (ts // 1000) if ts[0] > 1e12 else ts
        dup = int(f.duplicated('timestamp').sum())
        f = f.drop_duplicates('timestamp').sort_values('timestamp').reset_index(drop=True)
        p = pd.read_csv(f'{PATH}/{s}.csv').sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
        b = to_4h(p)

        # STARTUP PARITY: detection's 4H close must be the bar the simulator enters on.
        m = f.merge(b[['ts', 'close']], left_on='timestamp', right_on='ts')
        rel = (m['close'] - m['price']).abs() / m['price']
        parity.append((s, len(m), float(rel.median()), float(rel.quantile(.99)), dup))
        bad_rows += [(s, int(t)) for t in m.loc[rel > 0.01, 'timestamp']]

        events += detect(s, b, rng, slopes_seen)
        moms.append(momentum_frame(s, b))
        for side in ('LONG', 'SHORT'):
            for g, (st, tp) in GEOMS.items():
                out, _ = simulate(f, p, symbol=s, depth_atr=0.0, side=side, anchor='bar_close',
                                  entry_mode='market',
                                  params=PayoffParams(wait_h=0, hold_h=72, stop_atr=st, tp_atr=tp))
                fee_r = 0.171 / np.clip(out['atrPct'].to_numpy(float) * st, 0.05, None)
                sims.append(out.assign(side=side, geom=g, gross=out['oppR'] + fee_r)[
                    ['symbol', 'timestamp', 'side', 'geom', 'oppR', 'gross']])
        if (si + 1) % 6 == 0:
            print(f"  ..{si+1}/{len(syms)}", file=sys.stderr, flush=True)

    par = pd.DataFrame(parity, columns=['symbol', 'n', 'med', 'p99', 'dups'])
    pooled = float(np.average(par['med'], weights=par['n']))
    print(f"parity 4H-aggregated close vs feature price: pooled median rel diff {pooled:.2e}, "
          f"worst symbol median {par['med'].max():.2e}, worst p99 {par['p99'].max():.2e}, "
          f"feature duplicate timestamps dropped {int(par['dups'].sum())}")
    if pooled > 1e-3 or par['med'].max() > 2e-3:
        sys.exit("PARITY FAILED: detection bars are not the bars the simulator enters on")

    ev = pd.DataFrame(events, columns=['symbol', 'timestamp', 'side', 'arm', 'slope', 'opp_slope'])
    sim = pd.concat(sims, ignore_index=True)
    mom = pd.concat(moms, ignore_index=True)
    if AMENDED:
        badset = set(bad_rows)
        keep = np.array([(a, b_) not in badset for a, b_ in zip(sim['symbol'], sim['timestamp'])])
        print(f"AMENDED RUN: A1 dropped {int((~keep).sum()):,} simulated rows on {len(badset):,} bad-parity bars; "
              f"A2 control excludes [event, event+{CTRL_MIN_GAP - 1}] only")
        sim = sim[keep].reset_index(drop=True)
    sim['period'] = half_year(sim['timestamp'].to_numpy()); sim['week'] = sim['timestamp'] // WEEK_S

    for side, sgn in [('LONG', +1), ('SHORT', -1)]:
        e_side = ev[ev['side'] == side]
        # control pool: bars >= CTRL_MIN_GAP from ANY event of ANY arm on this side
        blocked = set()
        for sym_, t in zip(e_side['symbol'], e_side['timestamp']):
            for k in range(0 if AMENDED else -CTRL_MIN_GAP + 1, CTRL_MIN_GAP):
                blocked.add((sym_, t + k * BAR_S))
        mm = mom.copy()
        mm['b1'] = np.digitize(sgn * mm['r1'], R1_EDGES[1:-1]); mm['b6'] = np.digitize(sgn * mm['r6'], R6_EDGES[1:-1])
        mm = mm.dropna(subset=['r1', 'r6'])

        for g in GEOMS:
            S = sim[(sim['side'] == side) & (sim['geom'] == g)].merge(mm, on=['symbol', 'timestamp'], how='left')
            arms = {a: S.merge(e_side[e_side['arm'] == a][['symbol', 'timestamp', 'slope', 'opp_slope']]
                               .drop_duplicates(['symbol', 'timestamp']), on=['symbol', 'timestamp'])
                    for a in ('channel', 'horizontal', 'randslope')}
            key = list(zip(S['symbol'], S['timestamp']))
            ctrl = S[[k not in blocked for k in key]].dropna(subset=['r1', 'r6'])
            cell = ctrl.groupby(['symbol', 'period', 'b1', 'b6'])['oppR'].agg(['mean', 'size']).reset_index()
            cell = cell[cell['size'] >= CTRL_MIN_CELL].rename(columns={'mean': 'ctrl_mean'})

            tag = 'PRIMARY' if g == 'G1' else 'robustness'
            st, tp = GEOMS[g]
            print(f"\n{'='*92}\n{side}  {g} ({tag}): stop {st:g} ATR, target {tp:g} ATR ({tp/st:g}R), 72h exit, net of 0.171%\n{'='*92}")
            print(f"  {'arm':<18}{'n':>8}{'gross R':>10}{'net R':>10}   95% CI (wider)          periods>0")
            for a in ('channel', 'horizontal', 'randslope'):
                d = arms[a]
                (lo, hi), by = wider(d, None, 'oppR')
                pos, tot, _ = periods_pos(d, 'oppR')
                print(f"  {a:<18}{len(d):>8,}{d['gross'].mean():>+10.4f}{d['oppR'].mean():>+10.4f}   "
                      f"[{lo:+.4f}, {hi:+.4f}] by {by:<7} {pos}/{tot}")
            (lo, hi), by = wider(S, None, 'oppR')
            print(f"  {'take-all':<18}{len(S):>8,}{S['gross'].mean():>+10.4f}{S['oppR'].mean():>+10.4f}   "
                  f"[{lo:+.4f}, {hi:+.4f}] by {by}")

            ch, hz, rs = arms['channel'], arms['horizontal'], arms['randslope']
            if g == 'G1':
                (lo, hi), _ = wider(ch, None, 'oppR'); pos, tot, _ = periods_pos(ch, 'oppR')
                q1 = (lo > 0) and tot > 0 and pos / tot >= 0.7
                print(f"\n  Q1 (does it make money at all?): net {ch['oppR'].mean():+.4f}  CI lo {lo:+.4f}  "
                      f"periods {pos}/{tot}  ->  {'PASS' if q1 else 'FAIL'}")

            print(f"\n  Q2 contrasts (bar: >= +{BAR_LIFT:.2f}R, CI lower > 0):")
            for lab, A, Bf in [('channel - horizontal', ch, hz), ('channel - randslope', ch, rs)]:
                pt = A['oppR'].mean() - Bf['oppR'].mean()
                (lo, hi), by = wider(A, Bf, 'oppR')
                pos, tot, det = periods_pos(A, 'oppR', Bf)
                print(f"    {lab:<24}{pt:>+9.4f}  [{lo:+.4f}, {hi:+.4f}] by {by:<7} periods {pos}/{tot}  -> {verdict(pt, lo, hi)}")
                if g == 'G1' and lab.endswith('horizontal'):
                    print(f"      per period: {'  '.join(det)}")
            x = ch.merge(cell, on=['symbol', 'period', 'b1', 'b6'], how='inner')
            x = x.assign(excess=x['oppR'] - x['ctrl_mean'])
            (lo, hi), by = wider(x, None, 'excess')
            pt = x['excess'].mean()
            print(f"    {'channel - momentum-matched':<24}{pt:>+9.4f}  [{lo:+.4f}, {hi:+.4f}] by {by:<7} "
                  f"coverage {len(x)/max(len(ch),1)*100:.0f}%  -> {verdict(pt, lo, hi)}")
            xh = hz.merge(cell, on=['symbol', 'period', 'b1', 'b6'], how='inner')
            print(f"    (horizontal - momentum-matched {(xh['oppR'] - xh['ctrl_mean']).mean():+.4f}, "
                  f"matched control mean {x['ctrl_mean'].mean():+.4f})")

            if g == 'G1':
                same = len(ch.merge(hz[['symbol', 'timestamp']], on=['symbol', 'timestamp']))
                print(f"\n  secondary cuts (never decisive):")
                print(f"    overlap: {same/max(len(ch),1)*100:.0f}% of channel events are the same bar as a horizontal event")
                user = ch[sgn * ch['slope'] < 0]      # LONG: descending resistance; SHORT: ascending support
                rest = ch[sgn * ch['slope'] >= 0]
                true_ch = ch[(np.sign(ch['slope']) == np.sign(ch['opp_slope'])) & (ch['slope'] != 0)]
                for lab, d in [("user's pattern (line sloping AGAINST the break)", user),
                               ('line sloping WITH the break', rest),
                               ('true channel (both lines slope the same way)', true_ch),
                               ("user's pattern AND true channel", user[user.index.isin(true_ch.index)])]:
                    if len(d) < 50:
                        continue
                    (lo, hi), by = wider(d, None, 'oppR')
                    pos, tot, _ = periods_pos(d, 'oppR')
                    print(f"    {lab:<50} n {len(d):>6,}  net {d['oppR'].mean():+.4f}  [{lo:+.4f}, {hi:+.4f}]  periods>0 {pos}/{tot}")


if __name__ == '__main__':
    main()
