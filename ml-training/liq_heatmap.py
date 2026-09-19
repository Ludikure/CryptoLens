#!/usr/bin/env python3
"""
Forward liquidation heatmap (OI-derived estimate) graded against the observed map.
Pre-declared in docs/research/liquidation-heatmap-forward.md (committed BEFORE this ran).

Data (exported from the box): oi.csv (ts seconds), liq.csv (ts ms), k1h.csv (ts ms).
Run:  python3 liq_heatmap.py [data_dir]
"""
import sys
import numpy as np
import pandas as pd

DIR = sys.argv[1] if len(sys.argv) > 1 else '/private/tmp/claude-501/-Volumes-External-CryptoLens/7f388274-5c30-4497-8aec-1dbdce36cf85/scratchpad/liq'
BUCKET = 0.0025                                   # 0.25% of price
SPAN, KEEP = 0.10, 0.20                           # map ±10% around price; prune clusters beyond ±20%
TIERS = [(10, .40), (25, .30), (50, .20), (100, .10)]
STEP_H, WINDOW_H = 4, 24
N_BOOT = 3000


def bidx(px, ref):
    return np.round(np.log(np.asarray(px, float) / ref) / BUCKET).astype(int)


def cluster_states(o, stamps, tiers=TIERS, split_by_long_pct=True):
    """Walk the OI snapshots ONCE; yield the live cluster state at each requested timestamp.

    A cluster is (liq_price, notional, is_long). New OI creates them at the two marks' midpoint,
    spread over the declared leverage mix; falling OI scales every survivor pro-rata; price trading
    through a level removes it (that is what a liquidation IS)."""
    t = o['timestamp'].to_numpy(); mark = o['mark_price'].to_numpy()
    oiv = o['open_interest'].to_numpy(); lp = o['long_percent'].to_numpy() / 100.0
    lev = np.array([l for l, _ in tiers], float); wt = np.array([w for _, w in tiers], float)
    P = np.empty(0); N = np.empty(0); Lg = np.empty(0, bool)
    si, out = 0, {}
    for i in range(1, len(t)):
        d = oiv[i] - oiv[i-1]
        entry = 0.5 * (mark[i] + mark[i-1])
        if d > 0:
            frac = lp[i] if (split_by_long_pct and np.isfinite(lp[i]) and 0 < lp[i] < 1) else 0.5
            notional = d * entry
            P = np.r_[P, entry * (1 - 1/lev), entry * (1 + 1/lev)]
            N = np.r_[N, notional * frac * wt, notional * (1 - frac) * wt]
            Lg = np.r_[Lg, np.ones(len(lev), bool), np.zeros(len(lev), bool)]
        elif d < 0 and len(P) and oiv[i-1] > 0:
            N = N * max(0.0, oiv[i] / oiv[i-1])
        if len(P):
            hi, lo = max(mark[i], mark[i-1]), min(mark[i], mark[i-1])
            alive = ~((Lg & (P >= lo)) | (~Lg & (P <= hi)))            # traded through ⇒ gone
            alive &= np.abs(np.log(P / mark[i])) <= KEEP               # prune the far tail
            P, N, Lg = P[alive], N[alive], Lg[alive]
        while si < len(stamps) and stamps[si] <= t[i]:
            out[stamps[si]] = (P.copy(), N.copy(), float(mark[i]))
            si += 1
        if si >= len(stamps):
            break
    return out


def event_frame(P, N, ref, path, liqs):
    """One (symbol, T) event → per-bucket estimate / hours spent / observed liquidation notional."""
    if not len(P) or path.empty:
        return None
    lo, hi = ref * (1 - SPAN), ref * (1 + SPAN)
    m = (P >= lo) & (P <= hi)
    if not m.any():
        return None
    est = pd.Series(N[m]).groupby(bidx(P[m], ref)).sum()
    occ = {}
    for h, l in zip(path['high'].to_numpy(), path['low'].to_numpy()):
        b0, b1 = int(bidx(max(l, lo), ref)), int(bidx(min(h, hi), ref))
        if b1 < b0:
            continue
        share = 1.0 / (b1 - b0 + 1)
        for b in range(b0, b1 + 1):
            occ[b] = occ.get(b, 0.0) + share
    if len(occ) < 6:
        return None
    obs = pd.Series(liqs['notional'].to_numpy()).groupby(bidx(liqs['price'].to_numpy(), ref)).sum() if len(liqs) else pd.Series(dtype=float)
    keys = sorted(occ)
    return pd.DataFrame({'bucket': keys, 'est': [float(est.get(b, 0.0)) for b in keys],
                         'hours': [occ[b] for b in keys], 'obs': [float(obs.get(b, 0.0)) for b in keys],
                         'dist': [abs(b) for b in keys], 'price': [ref * np.exp(b * BUCKET) for b in keys]})


def ratio(F, col='hot'):
    h, c = F[F[col] == 1], F[F[col] == 0]
    if h['hours'].sum() <= 0 or c['hours'].sum() <= 0 or c['obs'].sum() <= 0:
        return np.nan
    return (h['obs'].sum() / h['hours'].sum()) / (c['obs'].sum() / c['hours'].sum())


def boot_ci(F, stat, seeds=('symbol', 'day')):
    los, his = [], []
    for key in seeds:
        g = {k: v for k, v in F.groupby(key)}; ks = list(g); r = np.random.default_rng(7)
        vals = [stat(pd.concat([g[k] for k in r.choice(ks, len(ks))])) for _ in range(N_BOOT)]
        vals = [v for v in vals if np.isfinite(v)]
        if vals:
            los.append(np.percentile(vals, 2.5)); his.append(np.percentile(vals, 97.5))
    return (min(los) if los else np.nan), (max(his) if his else np.nan)


def report(lab, F, col='hot'):
    r = ratio(F, col); lo, hi = boot_ci(F, lambda d: ratio(d, col))
    pos = tot = 0
    for _, g in F.groupby(['symbol', 'week']):
        v = ratio(g, col)
        if np.isfinite(v):
            tot += 1; pos += v > 1
    v = ('REAL' if (r >= 1.5 and lo > 1.2 and tot and pos / tot >= 0.7)
         else 'NOT SUPPORTED' if hi < 1.2 else 'INCONCLUSIVE')
    print(f"  {lab:<50} ratio {r:>5.2f}x  [{lo:5.2f}, {hi:5.2f}]  symbol-weeks {pos:>2}/{tot:<3} {v}")
    return r


def build(oi, lq, k, tiers=TIERS, split=True):
    t0, t1 = lq['t'].min(), lq['t'].max()
    rows = []
    for sym in sorted(oi.symbol.unique()):
        o = oi[oi.symbol == sym].reset_index(drop=True); L = lq[lq.symbol == sym]; K = k[k.symbol == sym]
        stamps = list(range(int(t0) + WINDOW_H * 3600, int(t1) - WINDOW_H * 3600, STEP_H * 3600))
        states = cluster_states(o, stamps, tiers, split)
        for T in stamps:
            if T not in states:
                continue
            P, N, ref = states[T]
            F = event_frame(P, N, ref, K[(K.t >= T) & (K.t < T + WINDOW_H * 3600)],
                            L[(L.t >= T) & (L.t < T + WINDOW_H * 3600)])
            if F is None:
                continue
            hist = K[(K.t < T) & (K.t >= T - 7 * 86400)]
            hi7, lo7 = (hist['high'].max(), hist['low'].min()) if len(hist) else (np.inf, -np.inf)
            F['beyond7d'] = ((F['price'] > hi7) | (F['price'] < lo7)).astype(int)
            F['symbol'], F['T'] = sym, T
            F['day'] = pd.to_datetime(T, unit='s').date()
            F['week'] = pd.to_datetime(T, unit='s').strftime('%G-W%V')
            rows.append(F)
    A = pd.concat(rows, ignore_index=True)
    A['rank'] = A.groupby(['symbol', 'T'])['est'].rank(pct=True, method='average')
    A['hot'] = np.where(A['rank'] >= 0.9, 1, np.where(A['rank'] <= 0.5, 0, -1))
    return A


def main():
    oi = pd.read_csv(f'{DIR}/oi.csv').sort_values(['symbol', 'timestamp'])
    lq = pd.read_csv(f'{DIR}/liq.csv').sort_values(['symbol', 'ts'])
    k = pd.read_csv(f'{DIR}/k1h.csv').sort_values(['symbol', 'timestamp'])
    lq['t'] = lq['ts'] // 1000; k['t'] = k['timestamp'] // 1000
    print(f"window {pd.to_datetime(lq.t.min(), unit='s'):%Y-%m-%d} → {pd.to_datetime(lq.t.max(), unit='s'):%Y-%m-%d}  "
          f"{lq.symbol.nunique()} symbols  {len(lq):,} liquidations  ${lq.notional.sum()/1e6:,.0f}M observed")

    A = build(oi, lq, k)
    V = A[(A['hot'] >= 0) & (A['hours'] > 0)].copy()
    print(f"events {A.groupby(['symbol','T']).ngroups:,}  buckets {len(A):,}  scored {len(V):,}  "
          f"liq in-window ${A['obs'].sum()/1e6:,.0f}M\n")

    print("PRIMARY — observed liquidation $ per hour spent: forward-map HOT (top decile) vs COLD (bottom half)")
    report('forward map (OI deltas + assumed leverage mix)', V)

    print("\nCONTROL 1 — within distance-from-price bands (hot buckets sit nearer price)")
    V['dband'] = pd.qcut(V['dist'], 5, labels=False, duplicates='drop')
    for b, g in V.groupby('dband'):
        print(f"    band {int(b)+1}/5 ({g['dist'].min()*BUCKET*100:.2f}-{g['dist'].max()*BUCKET*100:.2f}% away): "
              f"ratio {ratio(g):>5.2f}x   hot/cold buckets {int((g.hot==1).sum()):,}/{int((g.hot==0).sum()):,}")

    print("\nCONTROL 3 — the one-line prior-7d-extreme rule, then the map inside that range only")
    report('beyond prior-7d extreme vs inside it', V.assign(hot=V['beyond7d']))
    report('forward map, inside the 7d range only', V[V['beyond7d'] == 0])

    print("\nCONTROL 4 — the same map applied to a DIFFERENT symbol at the same timestamp")
    syms = sorted(V.symbol.unique()); nxt = dict(zip(syms, syms[1:] + syms[:1]))
    sh = V[['symbol', 'T', 'bucket', 'est']].rename(columns={'est': 'est_s'}).copy()
    sh['symbol'] = sh['symbol'].map(nxt)
    S = V.merge(sh, on=['symbol', 'T', 'bucket'], how='inner')
    S['hot_s'] = np.where(S.groupby(['symbol', 'T'])['est_s'].rank(pct=True) >= 0.9, 1,
                          np.where(S.groupby(['symbol', 'T'])['est_s'].rank(pct=True) <= 0.5, 0, -1))
    report('shuffled map (other symbol, same time)', S[S['hot_s'] >= 0], 'hot_s')
    # The decisive contrast: where the two maps DISAGREE, does this symbol's own map win? If the
    # real map carries symbol-specific information the buckets only IT calls hot must out-intensify
    # the buckets only the other symbol's map calls hot. Same events, same distance profile.
    S['dis'] = np.where((S['hot'] == 1) & (S['hot_s'] == 0), 1, np.where((S['hot_s'] == 1) & (S['hot'] == 0), 0, -1))
    report('own map hot / other map cold  vs  the reverse', S[S['dis'] >= 0], 'dis')

    print("\nSECONDARY (no verdict bar)")
    V['dec'] = (V.groupby(['symbol', 'T'])['est'].rank(pct=True, method='average') * 10).clip(upper=9.99).astype(int)
    base = V['obs'].sum() / V['hours'].sum()
    print("  calibration — observed liq $/hour by decile of the estimate (1.00x = average bucket):")
    for dec, g in V.groupby('dec'):
        print(f"    decile {dec+1:>2}: {len(g):>6,} buckets  ${g['obs'].sum()/max(g['hours'].sum(),1e-9):>9,.0f}/h  "
              f"{g['obs'].sum()/max(g['hours'].sum(),1e-9)/base:>5.2f}x")
    for lev in (10, 25, 50, 100):
        Ai = build(oi, lq, k, tiers=[(lev, 1.0)])
        Vi = Ai[(Ai['hot'] >= 0) & (Ai['hours'] > 0)]
        print(f"  single tier {lev:>3}x only: ratio {ratio(Vi):>5.2f}x")
    A5 = build(oi, lq, k, split=False)
    V5 = A5[(A5['hot'] >= 0) & (A5['hours'] > 0)]
    print(f"  50/50 long-short split:   ratio {ratio(V5):>5.2f}x")
    pass



if __name__ == '__main__':
    main()
