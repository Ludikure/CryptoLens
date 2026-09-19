#!/usr/bin/env python3
"""
Is ANY stop x target geometry profitable at 1H / 2H / 4H scale after costs?

Pre-declared in docs/research/intraday-geometry-grid.md (committed BEFORE this ran).

Run:  python3 intraday_geometry_grid.py --fetch     download 5m klines (BTC ETH SOL XRP DOGE)
      python3 intraday_geometry_grid.py             development map + selection
      python3 intraday_geometry_grid.py --holdout   adds the ONE holdout evaluation
"""
import glob, io, os, sys, zipfile, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'flow_data', 'spot_5m')
SYMS = ['BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'XRPUSDT', 'DOGEUSDT']
SCALES = [1, 2, 4]                       # hours
STOPS = [0.25, 0.5, 1.0, 2.0, 3.0]       # ATR
RRS = [1.0, 2.0, 3.0, 5.0]
RULES = ['both', 'momentum', 'fade', 'long', 'short']
ELIGIBLE = ['both', 'momentum', 'fade']
HOLD_BARS = 18
COST = 0.0018                            # round trip: 0.07% fee + 0.02% spread/slippage per side
BAR = 300_000
DEV_END = pd.Timestamp('2025-01-01', tz='UTC')
WEEK = 7 * 86400_000
N_BOOT = 5000


def fetch():
    jobs = []
    for s in SYMS:
        os.makedirs(f'{DATA}/{s}', exist_ok=True)
        for y in range(2020, 2027):
            for m in range(1, 13):
                if (y, m) < (2020, 6) or (y, m) > (2026, 8):
                    continue
                jobs.append((f'https://data.binance.vision/data/spot/monthly/klines/{s}/5m/{s}-5m-{y}-{m:02d}.zip',
                             f'{DATA}/{s}/{y}-{m:02d}.csv'))

    def one(job):
        url, fn = job
        if os.path.exists(fn):
            return
        try:
            raw = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read()
        except Exception:
            return
        z = zipfile.ZipFile(io.BytesIO(raw))
        df = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 2, 3, 4], names=['ts', 'high', 'low', 'close'])
        df = df[pd.to_numeric(df['ts'], errors='coerce').notna()]
        df['ts'] = df['ts'].astype('int64'); df['ts'] = df['ts'].where(df['ts'] <= 10**14, df['ts'] // 1000)
        df.to_csv(fn, index=False)
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(one, jobs))
    for s in SYMS:
        print(s, len(glob.glob(f'{DATA}/{s}/*.csv')), 'months')


def load(sym):
    d = pd.concat(pd.read_csv(f) for f in sorted(glob.glob(f'{DATA}/{sym}/*.csv')))
    d = d.drop_duplicates('ts').sort_values('ts')
    full = np.arange(d['ts'].iloc[0], d['ts'].iloc[-1] + BAR, BAR)
    d = d.set_index('ts').reindex(full)                      # holes stay NaN; entries near them are dropped
    return d


def atr_series(d, hours):
    k = d.index.to_numpy() // (hours * 3_600_000)
    g = d.groupby(k).agg(h=('high', 'max'), l=('low', 'min'), c=('close', 'last'), n=('close', 'count'))
    pc = g['c'].shift(1)
    tr = np.maximum(g['h'] - g['l'], np.maximum((g['h'] - pc).abs(), (g['l'] - pc).abs()))
    a = tr.rolling(14).mean()
    ret = g['c'] / pc - 1                                     # last closed scale-bar's return → momentum sign
    avail = (g.index.to_numpy() + 1) * hours * 3_600_000      # usable once that bar has closed
    return pd.DataFrame({'atr': a.to_numpy(), 'ret': ret.to_numpy()}, index=avail)


def run_symbol(sym):
    """Per (scale, stop, rr, rule): weekly sums and counts of net R, for pooling and bootstrap."""
    d = load(sym)
    ts = d.index.to_numpy(); h = d['high'].to_numpy(float); l = d['low'].to_numpy(float); c = d['close'].to_numpy(float)
    out = []
    for hours in SCALES:
        cap = HOLD_BARS * hours * 12
        A = atr_series(d, hours)
        # prediction at HH:00 = close of the bar opening at HH:55; filled at the close of the next bar
        j = np.where((ts + BAR) % 3_600_000 == 0)[0]
        j = j[(j > 14 * hours * 12 + 12) & (j + 1 + cap < len(c))]
        info = A.reindex(ts[j] + BAR, method='ffill')
        atr = info['atr'].to_numpy(); mom = np.sign(info['ret'].to_numpy())
        e = j + 1
        ok = np.isfinite(atr) & (atr > 0) & np.isfinite(c[e]) & np.isfinite(mom)
        e, atr, mom = e[ok], atr[ok], mom[ok]
        week = ts[e] // WEEK
        for c0 in range(0, len(e), 4000):
            ee, aa, mm, ww = e[c0:c0 + 4000], atr[c0:c0 + 4000], mom[c0:c0 + 4000], week[c0:c0 + 4000]
            idx = ee[:, None] + 1 + np.arange(cap)[None, :]
            H, L = h[idx], l[idx]
            good = ~(np.isnan(H).any(1) | np.isnan(L).any(1))
            ee, aa, mm, ww, H, L = ee[good], aa[good], mm[good], ww[good], H[good], L[good]
            if not len(ee):
                continue
            px = c[ee]
            up = (np.maximum.accumulate(H, axis=1) - px[:, None]) / aa[:, None]      # monotone, in ATR
            dn = (px[:, None] - np.minimum.accumulate(L, axis=1)) / aa[:, None]
            end = (c[ee + cap] - px) / aa                                           # timeout move, in ATR
            first = lambda M, lvl: (M < lvl).sum(1)                                  # first bar reaching lvl (cap = never)
            for s in STOPS:
                fee_r = COST / (s * aa / px)
                s_long, s_short = first(dn, s), first(up, s)
                for rr in RRS:
                    t_long, t_short = first(up, s * rr), first(dn, s * rr)
                    r_long = np.where(t_long < s_long, rr, np.where(s_long < cap, -1.0, np.clip(end / s, -1, rr)))
                    r_short = np.where(t_short < s_short, rr, np.where(s_short < cap, -1.0, np.clip(-end / s, -1, rr)))
                    rules = {'long': r_long, 'short': r_short, 'both': (r_long + r_short) / 2,
                             'momentum': np.where(mm >= 0, r_long, r_short), 'fade': np.where(mm >= 0, r_short, r_long)}
                    for rule, r in rules.items():
                        net = r - fee_r
                        g = pd.DataFrame({'week': ww, 'net': net, 'gross': r, 'win': (r == rr).astype(float)}).groupby('week').agg(
                            net=('net', 'sum'), gross=('gross', 'sum'), win=('win', 'sum'), n=('net', 'size'))
                        g = g.reset_index().assign(scale=hours, stop=s, rr=rr, rule=rule, fee=fee_r.mean())
                        out.append(g)
        print(f'  {sym} {hours}H done', file=sys.stderr, flush=True)
    o = pd.concat(out, ignore_index=True)
    return o.groupby(['scale', 'stop', 'rr', 'rule', 'week'], as_index=False).agg(
        net=('net', 'sum'), gross=('gross', 'sum'), win=('win', 'sum'), n=('n', 'sum'), fee=('fee', 'mean'))


def boot_p(w, n_boot=N_BOOT, seed=11):
    """One-sided p that the pooled mean net R is <= 0, resampling calendar weeks."""
    s, n = w['net'].to_numpy(), w['n'].to_numpy()
    idx = np.random.default_rng(seed).integers(0, len(s), size=(n_boot, len(s)))
    m = s[idx].sum(1) / n[idx].sum(1)
    return float((m <= 0).mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def holm(p):
    p = np.asarray(p, float); order = np.argsort(p); out = np.empty(len(p)); run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(p) - r) * p[i])); out[i] = run
    return out


def main():
    if '--fetch' in sys.argv:
        fetch(); return
    cache = os.path.join(HERE, 'flow_data', 'intraday_grid_weekly.pkl')
    if os.path.exists(cache):
        W = pd.read_pickle(cache)
    else:
        W = pd.concat([run_symbol(s).assign(symbol=s) for s in SYMS], ignore_index=True)
        W = W.groupby(['scale', 'stop', 'rr', 'rule', 'week'], as_index=False).agg(
            net=('net', 'sum'), gross=('gross', 'sum'), win=('win', 'sum'), n=('n', 'sum'), fee=('fee', 'mean'))
        W.to_pickle(cache)
    W['t'] = pd.to_datetime(W['week'] * WEEK, unit='ms', utc=True)
    dev, hold = W[W['t'] < DEV_END], W[W['t'] >= DEV_END]

    def cell(df):
        g = df.groupby(['scale', 'stop', 'rr', 'rule']).agg(net=('net', 'sum'), gross=('gross', 'sum'), win=('win', 'sum'),
                                                          n=('n', 'sum'), fee=('fee', 'mean'))
        return g.assign(net=g['net'] / g['n'], gross=g['gross'] / g['n'], win=g['win'] / g['n'])

    D = cell(dev)
    print(f"entries: development {int(D.xs(('both'), level='rule')['n'].iloc[0]):,} per cell, "
          f"holdout {int(cell(hold).xs(('both'), level='rule')['n'].iloc[0]):,}; cost {COST:.2%} round trip\n")
    print("DEVELOPMENT 2020-06 → 2024-12 — mean NET R per entry, rule = both (direction-agnostic)")
    for sc in SCALES:
        m = D.xs((sc, 'both'), level=('scale', 'rule'))
        print(f"\n  {sc}H scale      " + "".join(f"{'R:R ' + str(int(r)):>10}" for r in RRS) + f"{'fee in R':>11}{'win% @3R':>10}")
        for s in STOPS:
            row = m.xs(s, level='stop')
            print(f"  stop {s:>4} ATR " + "".join(f"{row.loc[r, 'net']:>+10.3f}" for r in RRS)
                  + f"{row['fee'].mean():>11.2f}{(D.loc[(sc, s, 3.0, 'long'), 'win'] + D.loc[(sc, s, 3.0, 'short'), 'win']) * 50:>10.1f}")
    print("\n  same map, GROSS (before costs), 1H scale: " + "  ".join(
        f"stop {s}: " + "/".join(f"{D.loc[(1, s, r, 'both'), 'gross']:+.3f}" for r in RRS) for s in STOPS))

    print("\nrule comparison on development (mean net R over all stops × R:R, per scale):")
    for sc in SCALES:
        print(f"  {sc}H  " + "  ".join(f"{ru} {D.xs((sc, ru), level=('scale', 'rule'))['net'].mean():+.3f}" for ru in RULES))

    picks = []
    print("\nSELECTION — best ELIGIBLE development cell per scale:")
    for sc in SCALES:
        m = D.xs(sc, level='scale'); m = m[m.index.get_level_values('rule').isin(ELIGIBLE)]
        (s, rr, ru) = m['net'].idxmax(); r = m.loc[(s, rr, ru)]
        picks.append((sc, s, rr, ru))
        print(f"  {sc}H: stop {s} ATR, R:R {rr:g}, rule {ru}: net {r['net']:+.4f}R  gross {r['gross']:+.4f}R  win {r['win']:.1%}  fee {r['fee']:.3f}R")
    best_any = D['net'].idxmax(); worst = D['net'].idxmin()
    print(f"  best cell of all 300 incl. long/short: {best_any} net {D.loc[best_any, 'net']:+.4f}R · worst: {worst} net {D.loc[worst, 'net']:+.3f}R")

    if '--holdout' not in sys.argv:
        print("\n(holdout NOT evaluated — run with --holdout after committing the development result)")
        return
    print(f"\n{'#'*100}\nHOLDOUT 2025-01 → 2026-08 — the three carried cells, evaluated once\n{'#'*100}")
    rows = []
    for (sc, s, rr, ru) in picks:
        w = hold[(hold['scale'] == sc) & (hold['stop'] == s) & (hold['rr'] == rr) & (hold['rule'] == ru)]
        p, lo, hi = boot_p(w)
        allw = W[(W['scale'] == sc) & (W['stop'] == s) & (W['rr'] == rr) & (W['rule'] == ru)].copy()
        allw['hy'] = allw['t'].dt.year.astype(str) + np.where(allw['t'].dt.month <= 6, 'H1', 'H2')
        hy = allw.groupby('hy').apply(lambda x: x['net'].sum() / x['n'].sum())
        rows.append(dict(cell=(sc, s, rr, ru), net=w['net'].sum() / w['n'].sum(), gross=w['gross'].sum() / w['n'].sum(),
                         p=p, lo=lo, hi=hi, hy_pos=int((hy > 0).sum()), hy_n=len(hy)))
    adj = holm([r['p'] for r in rows])
    for r, a in zip(rows, adj):
        ok = r['net'] > 0 and a < 0.05 and r['hy_pos'] / r['hy_n'] >= 0.7
        print(f"  {r['cell']}: holdout net {r['net']:+.4f}R [{r['lo']:+.4f}, {r['hi']:+.4f}]  gross {r['gross']:+.4f}R  p {r['p']:.3f} holm {a:.3f}  "
              f"half-years > 0: {r['hy_pos']}/{r['hy_n']}  -> {'PASS' if ok else 'FAIL'}")


if __name__ == '__main__':
    main()
