#!/usr/bin/env python3
"""
POST-HOC DIAGNOSTIC for docs/research/level-chart-lines.md, whose pre-declared harness check
failed: the `swing` arm measured −0.80pp against a distance-matched control, where
strategy-levels.md's Finding 2 reported +4.3pp against random 0.5-3.0 ATR lines.

Two explanations, and this separates them without re-implementing anything:
  (a) the new harness is broken        → the ORIGINAL method, run unchanged on the same bars,
                                          would still show ~+4pp against its own control
  (b) the original gap was DISTANCE    → the original events, re-scored against a control
                                          matched on each event's own distance, lose the gap

The original code is called as-is (`LV.evaluate_symbol`, `LV.sample_control`); the only addition
is a recorder around `LV.forward_outcome` that captures (start, level) for each original event so
it can be distance-matched.

Run:  python3 level_control_diagnostic.py
"""
import os, sys
import numpy as np
import pandas as pd

import channel_breakout_test as CB
import chart_levels_test as CL

LV = CB.LV
WORK = os.environ.get('CHART_LEVELS_WORK', '/tmp/chart_levels')


def load(market):
    """--original: the exact 4H archives strategy-levels.md ran on. Default: the chart-lines bars."""
    if market is None:
        return {f[:-4]: pd.read_csv(f'{WORK}/in/{f}') for f in sorted(os.listdir(f'{WORK}/in'))}
    df = pd.read_csv(LV.CANDLES[market])
    out = {}
    for sym, g in df.groupby('symbol'):
        g = g.sort_values('timestamp').reset_index(drop=True)
        if len(g) < 60:
            continue
        t = g['timestamp'].to_numpy(np.int64)
        g['ts'] = (t // 1000) if t[0] > 1e12 else t
        out[f'{sym}__0'] = g.drop(columns=['timestamp'])
    return out


def main():
    markets = ['crypto', 'stock'] if '--original' in sys.argv else [None]
    for mk in markets:
        print(f"\n######## {'ORIGINAL ' + mk.upper() + ' ARCHIVE (' + LV.CANDLES[mk] + ')' if mk else 'CHART-LINES BARS'} ########")
        run(load(mk))


def run(bars):
    orig = LV.forward_outcome
    rng = np.random.RandomState(42)
    rng2 = np.random.RandomState(5)
    ev_rows, ctrl_rows = [], []
    for name, g in bars.items():
        g = g.rename(columns={'ts': 'timestamp'})
        h = g['high'].to_numpy(float); l = g['low'].to_numpy(float); c = g['close'].to_numpy(float)
        atr = LV.atr_series(h, l, c); n = len(c)
        per = CB.half_year(g['timestamp'].to_numpy(np.int64))
        rec = []

        def recorder(h_, l_, c_, atr_, start, level, is_resistance):
            out = orig(h_, l_, c_, atr_, start, level, is_resistance)
            rec.append((start, level, out))
            return out

        LV.forward_outcome = recorder
        try:
            LV.evaluate_symbol(g, [])
        finally:
            LV.forward_outcome = orig
        sw = LV.swings(h, l)
        LV.sample_control(g, sw, ctrl_rows, rng)

        pool_by = {}
        for i in range(LV.N_PIVOT + 5, n - LV.HORIZON - 2):
            pool_by.setdefault(per[i], []).append(i)
        for start, level, out in rec:
            if out is None:
                continue
            a = atr[start] if atr[start] > 0 else level * 0.003
            d = (level - c[start]) / a
            pool = pool_by.get(per[start], [])
            if len(pool) < 20:
                continue
            m = []
            for tj in rng2.choice(pool, CL.K_CTRL):
                aj = atr[tj] if atr[tj] > 0 else c[tj] * 0.003
                L2 = c[tj] + d * aj
                o2 = orig(h, l, c, atr, int(tj), float(L2), L2 > c[tj])
                if o2 is not None:
                    m.append(o2[0])
            if m:
                ev_rows.append((name.split('__')[0], int(g['timestamp'][start]), per[start], abs(d),
                                float(out[0]), float(np.mean(m))))

    ev = pd.DataFrame(ev_rows, columns=['symbol', 'timestamp', 'period', 'dist', 'held', 'ctrl'])
    ev['excess'] = ev['held'] - ev['ctrl']; ev['week'] = ev['timestamp'] // CB.WEEK_S
    ctrl = pd.DataFrame(ctrl_rows, columns=['held', 'bounce', 'dist'])

    print(f"(a) ORIGINAL method, unchanged, on these bars:")
    print(f"    swing-level retests  HOLD {ev['held'].mean()*100:.2f}%  n {len(ev):,}  median |d| {ev['dist'].median():.2f} ATR")
    print(f"    original control      HOLD {ctrl['held'].mean()*100:.2f}%  n {len(ctrl):,}  median |d| {ctrl['dist'].median():.2f} ATR")
    print(f"    -> gap {(ev['held'].mean()-ctrl['held'].mean())*100:+.2f}pp   (strategy-levels.md Finding 2: +4.3pp)")
    (lo, hi), by = CB.wider(ev, None, 'excess')
    print(f"\n(b) the SAME events vs a control matched on each event's own distance:")
    print(f"    matched control       HOLD {ev['ctrl'].mean()*100:.2f}%")
    print(f"    -> gap {ev['excess'].mean()*100:+.2f}pp  [{lo*100:+.2f}, {hi*100:+.2f}] by {by}")
    print(f"\n    hold rate by distance from price at the event bar (ATR):")
    print(f"    {'|d|':>10}{'events':>9}{'event hold':>12}{'matched':>10}{'orig ctrl':>11}{'ctrl n':>8}")
    for a, b in [(0, .5), (.5, 1), (1, 1.5), (1.5, 2.5), (2.5, 3.5)]:
        e = ev[(ev['dist'] >= a) & (ev['dist'] < b)]; k = ctrl[(ctrl['dist'] >= a) & (ctrl['dist'] < b)]
        eh = f"{e['held'].mean()*100:.2f}%" if len(e) else '-'
        em = f"{e['ctrl'].mean()*100:.2f}%" if len(e) else '-'
        kh = f"{k['held'].mean()*100:.2f}%" if len(k) else '-'
        print(f"    {a:>4.1f}-{b:<4.1f}{len(e):>9,}{eh:>12}{em:>10}{kh:>11}{len(k):>8,}")


if __name__ == '__main__':
    main()
