#!/usr/bin/env python3
"""
Are liquidation clusters magnets? P(price reaches a cluster) vs a matched visited price.
Pre-declared in docs/research/liquidation-magnet.md (committed BEFORE this ran).

Data (exported from the box): oi.csv (unused here), liq.csv (ts ms), k1h.csv (ts ms).
Run:  python3 liq_magnet_test.py [data_dir]
"""
import sys
import numpy as np
import pandas as pd

DIR = sys.argv[1] if len(sys.argv) > 1 else '/private/tmp/claude-501/-Volumes-External-CryptoLens/7f388274-5c30-4497-8aec-1dbdce36cf85/scratchpad/liq'
CACHE = '/private/tmp/claude-501/-Volumes-External-CryptoLens/7f388274-5c30-4497-8aec-1dbdce36cf85/scratchpad/magnet_cands.csv'
BUCKET = 0.0025                 # 0.25% buckets, as the chart draws
NEAR, FAR = 0.005, 0.10         # candidates 0.5%..10% from price
LOOKBACK_H, STEP_H = 168, 4     # 7-day trailing map, 4h evaluation grid
WINDOWS = (24, 72)              # reach horizons (24h primary)
N_BOOT = 1200          # CIs are ±0.3pp stable at this count; the bootstrap dominates runtime


def bidx(px, ref):
    return np.floor(np.log(np.asarray(px, float) / ref) / BUCKET).astype(int)


def touched(hi, lo, b, ref):
    """Did the path enter bucket b (price range [lo_b, hi_b]) at any point?"""
    lo_b, hi_b = ref * np.exp(b * BUCKET), ref * np.exp((b + 1) * BUCKET)
    return bool(((hi >= lo_b) & (lo <= hi_b)).any())


def main():
    import os
    if os.path.exists(CACHE):                      # reporting-only re-run (the build is deterministic)
        D = pd.read_csv(CACHE)
        print(f'candidate frame loaded from cache: {len(D):,} rows')
        return report_all(D)
    lq = pd.read_csv(f'{DIR}/liq.csv'); k = pd.read_csv(f'{DIR}/k1h.csv')
    lq['t'] = lq['ts'] // 1000; k['t'] = k['timestamp'] // 1000
    lq = lq.sort_values(['symbol', 't']); k = k.sort_values(['symbol', 't'])
    t0, t1 = int(lq['t'].min()), int(lq['t'].max())
    print(f"window {pd.to_datetime(t0, unit='s'):%Y-%m-%d} → {pd.to_datetime(t1, unit='s'):%Y-%m-%d}  "
          f"{lq.symbol.nunique()} symbols  {len(lq):,} liquidations")

    rows = []
    for sym in sorted(lq.symbol.unique()):
        L = lq[lq.symbol == sym]; K = k[k.symbol == sym]
        lt, lp, ln, lsd = (L[c].to_numpy() for c in ('t', 'price', 'notional', 'side'))
        kt = K['t'].to_numpy(); kh = K['high'].to_numpy(float); kl = K['low'].to_numpy(float); kc = K['close'].to_numpy(float)
        for T in range(t0 + LOOKBACK_H * 3600, t1 - max(WINDOWS) * 3600, STEP_H * 3600):
            i = int(np.searchsorted(kt, T)) - 1
            if i < 2 or kt[i] < T - 2 * 3600:
                continue
            ref = float(kc[i])
            # trailing 7d: occupancy per bucket + liquidation notional per bucket (past only)
            m = (kt >= T - LOOKBACK_H * 3600) & (kt < T)
            if m.sum() < 100:
                continue
            occ = {}
            for h_, l_ in zip(kh[m], kl[m]):
                b0, b1 = int(bidx(l_, ref)), int(bidx(h_, ref))
                if b1 < b0:
                    continue
                share = 1.0 / (b1 - b0 + 1)
                for b in range(b0, b1 + 1):
                    occ[b] = occ.get(b, 0.0) + share
            lm = (lt >= T - LOOKBACK_H * 3600) & (lt < T)
            usd, side = {}, {}
            for b, v, sd in zip(bidx(lp[lm], ref), ln[lm], lsd[lm]):
                usd[int(b)] = usd.get(int(b), 0.0) + v
                side[int(b)] = side.get(int(b), 0.0) + (v if sd == 'long' else 0.0)
            lo_b, hi_b = int(np.ceil(np.log(1 + NEAR) / BUCKET)), int(np.floor(np.log(1 + FAR) / BUCKET))
            cands = [b for b in occ if lo_b <= abs(b) <= hi_b]
            if len(cands) < 12:
                continue
            u = np.array([usd.get(b, 0.0) for b in cands])
            r = pd.Series(u).rank(pct=True, method='average').to_numpy()
            hot = np.where(r >= 0.9, 1, np.where(r <= 0.5, 0, -1))
            fut = {w: (kt >= T) & (kt < T + w * 3600) for w in WINDOWS}
            for b, uu, hh in zip(cands, u, hot):
                if hh < 0:
                    continue
                rec = dict(symbol=sym, T=T, bucket=b, dist=abs(b) * BUCKET, above=int(b > 0),
                           hot=int(hh), usd=uu, hours=occ[b],
                           long_share=(side.get(b, 0.0) / uu) if uu > 0 else np.nan,
                           day=pd.to_datetime(T, unit='s').date(),
                           week=pd.to_datetime(T, unit='s').strftime('%G-W%V'))
                for w in WINDOWS:
                    f = fut[w]
                    rec[f'reach{w}'] = int(touched(kh[f], kl[f], b, ref)) if f.any() else np.nan
                rows.append(rec)
        print(f'  {sym}', file=sys.stderr, flush=True)

    D = pd.DataFrame(rows).dropna(subset=[f'reach{w}' for w in WINDOWS])
    D.to_csv(CACHE, index=False)
    return report_all(D)


def report_all(D):
    D['dband'] = D.groupby('T')['dist'].rank(pct=True).mul(10).clip(upper=9.99).astype(int)
    D['oband'] = D.groupby('T')['hours'].rank(pct=True).mul(10).clip(upper=9.99).astype(int)
    D['dband3'] = (D['dband'] // 4).clip(upper=2)      # coarse strata for per-week consistency
    D['oband3'] = (D['oband'] // 4).clip(upper=2)
    print(f"events {D.groupby(['symbol','T']).ngroups:,}  candidate buckets {len(D):,}  "
          f"HOT {int((D.hot==1).sum()):,} / COLD {int((D.hot==0).sum()):,}\n")

    def matched_gap(d, col='reach24', hotcol='hot'):
        """Σ over (distance × occupancy) strata of the HOT−COLD difference, weighted by stratum size."""
        num = den = 0.0
        for _, g in d.groupby(['dband', 'oband']):
            h, c = g[g[hotcol] == 1], g[g[hotcol] == 0]
            if len(h) >= 20 and len(c) >= 20:
                w = len(h) + len(c)
                num += w * (h[col].mean() - c[col].mean()); den += w
        return num / den if den else np.nan

    def coarse_gap(d, col='reach24', hotcol='hot'):
        """matched_gap on 3x3 strata with a 5-per-arm minimum — the fine 10x10 grid is empty inside
        a single symbol-week, which left the consistency criterion unevaluated on the first run."""
        num = den = 0.0
        for _, g in d.groupby(['dband3', 'oband3']):
            h, c = g[g[hotcol] == 1], g[g[hotcol] == 0]
            if len(h) >= 5 and len(c) >= 5:
                w = len(h) + len(c)
                num += w * (h[col].mean() - c[col].mean()); den += w
        return num / den if den else np.nan

    def raw_gap(d, col='reach24', hotcol='hot'):
        h, c = d[d[hotcol] == 1], d[d[hotcol] == 0]
        return h[col].mean() - c[col].mean() if len(h) and len(c) else np.nan

    def boot(d, stat, keys=('symbol', 'day')):
        los, his = [], []
        for key in keys:
            g = {kk: v for kk, v in d.groupby(key)}; ks = list(g); rng = np.random.default_rng(7)
            vals = [stat(pd.concat([g[kk] for kk in rng.choice(ks, len(ks))])) for _ in range(N_BOOT)]
            vals = [v for v in vals if np.isfinite(v)]
            if vals:
                los.append(np.percentile(vals, 2.5)); his.append(np.percentile(vals, 97.5))
        return (min(los) if los else np.nan), (max(his) if his else np.nan)

    def report(lab, d, stat, col='reach24', hotcol='hot'):
        g = stat(d, col, hotcol); lo, hi = boot(d, lambda x: stat(x, col, hotcol))
        pos = tot = 0
        for _, x in d.groupby(['symbol', 'week']):
            v = coarse_gap(x, col, hotcol) if stat is matched_gap else stat(x, col, hotcol)
            if np.isfinite(v):
                tot += 1; pos += v > 0
        v = ('REAL' if (g >= 0.03 and lo > 0.01 and tot and pos / tot >= 0.7)
             else 'NOT SUPPORTED' if hi < 0.01 else 'INCONCLUSIVE')
        print(f"  {lab:<52}{g*100:>+7.2f}pp  [{lo*100:+6.2f}, {hi*100:+6.2f}]  symbol-weeks {pos:>2}/{tot:<3} {v}")
        return g

    print("PRIMARY — P(price reaches the bucket within 24h): cluster HOT minus matched COLD")
    report('matched (distance x occupancy strata)', D, matched_gap)
    report('unmatched, for comparison (control 1)', D, raw_gap)
    print(f"  base rates: HOT reached {D[D.hot==1]['reach24'].mean()*100:.1f}%  "
          f"COLD reached {D[D.hot==0]['reach24'].mean()*100:.1f}%  "
          f"(HOT median distance {D[D.hot==1]['dist'].median()*100:.2f}% vs COLD {D[D.hot==0]['dist'].median()*100:.2f}%, "
          f"HOT median trailing hours {D[D.hot==1]['hours'].median():.1f} vs COLD {D[D.hot==0]['hours'].median():.1f})")

    print("\nCONTROL 2 — another symbol's HOT/COLD labels, same timestamp and bucket")
    syms = sorted(D.symbol.unique()); nxt = dict(zip(syms, syms[1:] + syms[:1]))
    sh = D[['symbol', 'T', 'bucket', 'hot']].rename(columns={'hot': 'hot_s'}).copy()
    sh['symbol'] = sh['symbol'].map(nxt)
    S = D.merge(sh, on=['symbol', 'T', 'bucket'], how='inner')
    report('shuffled labels, matched', S, matched_gap, 'reach24', 'hot_s')

    print("\nCONTROL 3 — by cluster side")
    for lab, d in (('long-liquidation clusters (below price)', D[D.above == 0]),
                   ('short-liquidation clusters (above price)', D[D.above == 1])):
        report(lab, d, matched_gap)

    print("\nCONTROL 4 — with the near floor raised from 0.5% to 1.5%")
    report('matched, |distance| >= 1.5%', D[D.dist >= 0.015], matched_gap)

    print("\nSECONDARY (no bar)")
    report('72h window, matched', D, matched_gap, 'reach72')
    for w in WINDOWS:
        h = D[(D.hot == 1) & (D[f'reach{w}'] == 1)]; c = D[(D.hot == 0) & (D[f'reach{w}'] == 1)]
        print(f"  reached within {w}h: HOT {len(h):,} of {int((D.hot==1).sum()):,} "
              f"({D[D.hot==1][f'reach{w}'].mean()*100:.1f}%)   COLD {len(c):,} of {int((D.hot==0).sum()):,} "
              f"({D[D.hot==0][f'reach{w}'].mean()*100:.1f}%)")


if __name__ == '__main__':
    main()
