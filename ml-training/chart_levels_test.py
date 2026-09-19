#!/usr/bin/env python3
"""
Are the lines the chart actually draws — S/R clusters, VWAP, POC/VAH/VAL — real levels?

Pre-declared in docs/research/level-chart-lines.md (committed BEFORE this ran). Levels come from
the worker's PRODUCTION computeFullIndicators (scripts/dump-chart-levels.ts), so nothing is
ported; the outcome is the canonical LV.forward_outcome; the control is a distance-matched random
line with no exclusion window.

Run:  python3 chart_levels_test.py            (writes 4H inputs, runs the TS dumper, evaluates)
"""
import os, subprocess, sys
import numpy as np
import pandas as pd

import channel_breakout_test as CB

LV = CB.LV
WORK = os.environ.get('CHART_LEVELS_WORK', '/tmp/chart_levels')
K_CTRL = 3
BAND_ATR = 2.5
BAR_PP = 2.0
CLASSES = ['swing', 'sr_cluster', 'vwap', 'poc', 'vah', 'val']


def export_4h():
    """Complete 4H bars WITH volume, bad-parity bars dropped, one file per contiguous run."""
    os.makedirs(f'{WORK}/in', exist_ok=True)
    for f in os.listdir(f'{WORK}/in'):
        os.remove(f'{WORK}/in/{f}')
    syms = sorted({os.path.basename(x)[:-4] for x in os.listdir(CB.PATH) if x.endswith('.csv')} &
                  {os.path.basename(x)[:-4] for x in os.listdir(CB.FEAT) if x.endswith('.csv')})
    bars = {}
    for s in syms:
        p = pd.read_csv(f'{CB.PATH}/{s}.csv').sort_values('ts').drop_duplicates('ts')
        k = p['ts'].to_numpy(np.int64) // CB.BAR_S
        g = p.groupby(k, sort=True)
        b = pd.DataFrame({'ts': g['ts'].min(), 'open': g['open'].first(), 'high': g['high'].max(),
                          'low': g['low'].min(), 'close': g['close'].last(), 'volume': g['volume'].sum(),
                          'n': g['ts'].size()})
        b = b[(b['n'] == 4) & (b['ts'] % CB.BAR_S == 0)].drop(columns='n').reset_index(drop=True)
        f = pd.read_csv(f'{CB.FEAT}/{s}.csv', usecols=['timestamp', 'price']).drop_duplicates('timestamp')
        m = b.merge(f, left_on='ts', right_on='timestamp', how='left')
        bad = (m['price'].notna()) & ((m['close'] - m['price']).abs() / m['price'] > 0.01)
        b = b[~bad.to_numpy()].reset_index(drop=True)
        for ri, (r0, r1) in enumerate(CB.runs(b['ts'].to_numpy(np.int64))):
            if r1 - r0 < 400:
                continue
            seg = b.iloc[r0:r1].reset_index(drop=True)
            name = f'{s}__{ri}'
            seg.to_csv(f'{WORK}/in/{name}.csv', index=False)
            bars[name] = seg
    return bars


def run_dumper():
    out = f'{WORK}/levels.csv'
    subprocess.run(['npx', 'tsx', 'scripts/dump-chart-levels.ts', f'{WORK}/in', out, '300', '6'],
                   cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'marketscope-worker'),
                   check=True)
    return pd.read_csv(out)


def evaluate(bars, lv):
    rng = np.random.RandomState(11)
    rows = []
    for name, g in lv.groupby('symbol'):
        b = bars[name]
        h = b['high'].to_numpy(float); l = b['low'].to_numpy(float); c = b['close'].to_numpy(float)
        ts = b['ts'].to_numpy(np.int64)
        atr = LV.atr_series(h, l, c)
        per = CB.half_year(ts)
        n = len(c)
        by_period = {}
        for idx in range(300, n - LV.HORIZON - 2):
            by_period.setdefault(per[idx], []).append(idx)
        seen = set()
        for r in g.itertuples():
            i = int(r.i)
            if i >= n - 2 or not (r.atr > 0) or abs(r.level - r.price) > BAND_ATR * r.atr:
                continue
            a_i = atr[i] if atr[i] > 0 else c[i] * 0.003
            d = (r.level - c[i]) / a_i
            out = LV.forward_outcome(h, l, c, atr, i, float(r.level), is_resistance=(r.level > c[i]))
            if out is None:
                continue
            pool = by_period.get(per[i], [])
            if len(pool) < 20:
                continue
            ctrl = []
            for tj in rng.choice(pool, K_CTRL):
                a_j = atr[tj] if atr[tj] > 0 else c[tj] * 0.003
                L2 = c[tj] + d * a_j
                o2 = LV.forward_outcome(h, l, c, atr, int(tj), float(L2), is_resistance=(L2 > c[tj]))
                if o2 is not None:
                    ctrl.append(o2[0])
            if not ctrl:
                continue
            key = (r.cls, round(float(r.level), 8))
            first = key not in seen
            seen.add(key)
            sym = name.split('__')[0]
            rows.append((sym, int(ts[i]), per[i], r.cls, 'res' if r.level > c[i] else 'sup', abs(d),
                         float(out[0]), float(out[1]), float(np.mean(ctrl)), first))
    d = pd.DataFrame(rows, columns=['symbol', 'timestamp', 'period', 'cls', 'side', 'dist', 'held',
                                    'bounce', 'ctrl', 'first'])
    d['excess'] = d['held'] - d['ctrl']
    d['week'] = d['timestamp'] // CB.WEEK_S
    return d


def line(d, label):
    if len(d) < 50:
        return f"  {label:<34}{len(d):>8,}  (too few)"
    (lo, hi), by = CB.wider(d, None, 'excess')
    pos = tot = 0
    for p, x in d.groupby('period'):
        if len(x) >= 40:
            tot += 1; pos += x['excess'].mean() > 0
    gap = d['excess'].mean() * 100
    v = ('REAL' if gap >= BAR_PP and lo * 100 > 0 and tot and pos / tot >= 0.7
         else 'NOT A LEVEL' if hi * 100 < BAR_PP else 'INCONCLUSIVE')
    return (f"  {label:<34}{len(d):>8,}{d['held'].mean()*100:>8.2f}%{d['ctrl'].mean()*100:>8.2f}%"
            f"{gap:>+8.2f}pp  [{lo*100:+.2f}, {hi*100:+.2f}] by {by:<7}{pos:>3}/{tot:<3}"
            f"{d['dist'].median():>6.2f}  {v}")


def main():
    bars = export_4h()
    print(f"4H segments: {len(bars)}  bars: {sum(len(b) for b in bars.values()):,}", flush=True)
    lv = run_dumper()
    print(f"level rows from production computeFullIndicators: {len(lv):,}", flush=True)
    d = evaluate(bars, lv)
    hdr = f"  {'class':<34}{'events':>8}{'hold':>9}{'ctrl':>9}{'gap':>10}  95% CI (wider)          periods  |d|ATR  verdict"
    print(f"\n{'='*118}\nHOLD RATE vs DISTANCE-MATCHED RANDOM LINE (LV.forward_outcome: 0.5 ATR reject vs 0.5 ATR close-through, 48h)\n{'='*118}")
    print(hdr)
    for cls in CLASSES:
        print(line(d[d['cls'] == cls], cls))
    print(f"\n  harness check: swing gap must be > 0 -> {'OK' if d[d['cls']=='swing']['excess'].mean() > 0 else 'FAILED - do not read the rest'}")
    print(f"\n  secondary (never decisive):")
    for cls in CLASSES:
        for side in ('res', 'sup'):
            print(line(d[(d['cls'] == cls) & (d['side'] == side)], f"{cls} {side}"))
    for cls in ('swing', 'sr_cluster'):
        print(line(d[(d['cls'] == cls) & d['first']], f"{cls} first appearance only"))
    print(f"\n  mean rejection size when held (ATR): " +
          "  ".join(f"{c} {d[(d['cls']==c) & (d['held']==1)]['bounce'].mean():.2f}" for c in CLASSES))


if __name__ == '__main__':
    main()
