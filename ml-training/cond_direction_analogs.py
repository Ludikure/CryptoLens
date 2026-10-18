#!/usr/bin/env python3
"""
Conditional direction search, Arm 2 - analogs. Pre-declared in docs/research/conditional-direction-search.md.

"Things repeat based on prior events", taken literally: for each daily row (the 00:00 UTC bar), the
k = 50 most similar PAST rows across all symbols on a 30-feature z-scored vector; prediction = the
share of those analogs that went UP over 24h (and 72h). Reference rows are at least 14 days older
than the query block. Controls: shuffled analog labels (chance band) and the reference base rate.

Run:  python3 cond_direction_analogs.py
"""
import os, sys
import numpy as np
import pandas as pd
from sklearn.neighbors import NearestNeighbors

from cond_direction_states import load, HOLDOUT_MONTHS, FEE, cluster_boot_means

FEATS = ['dRsi', 'hRsi', 'eRsi', 'dMacdHist', 'hMacdHist', 'dAdx', 'hAdx', 'dStochK', 'hStochK', 'dBBPercentB',
         'hBBPercentB', 'dBBBandwidth', 'atrPercentile', 'atrPercent', 'dVolumeRatio', 'hVolumeRatio',
         'fundingRateRaw', 'oiChangePct', 'takerRatioRaw', 'longPctRaw', 'basisPct', 'fearGreedIndex',
         'ethBtcRatio', 'vix', 'dRsiDelta', 'hRsiDelta', 'hMacdHistDelta', 'r1', 'r6', 'streak']
PRICE_UNITS = ['dMacdHist', 'hMacdHist', 'hMacdHistDelta']      # divided by price so symbols are comparable
K, EMBARGO, CLIP = 50, 14 * 86400, 5.0
BLOCKS = [2021, 2022, 2023, 2024, 2025]
BANDS = [(0.5, 0.6), (0.6, 0.7), (0.7, 1.01)]
TARGETS = {'24h': 'fwdReturn24H', '72h': 'fwdReturn72H'}
MIN_SYM_REF = 200


def prep(df):
    X = df[FEATS].copy()
    for c in PRICE_UNITS:
        X[c] = X[c] / df['price'] * 100.0
    X['oiChangePct'] = X['oiChangePct'].clip(-100, 1000)
    return X


def zscore(Xq, Xr):
    mu, sd = Xr.mean(), Xr.std().replace(0, 1.0)
    f = lambda X: ((X - mu) / sd).clip(-CLIP, CLIP).fillna(0.0).to_numpy(np.float32)
    return f(Xq), f(Xr)


def knn_predict(Xq, Xr, labels, rng=None):
    nn = NearestNeighbors(n_neighbors=min(K, len(Xr)), algorithm='brute', n_jobs=-1).fit(Xr)
    idx = nn.kneighbors(Xq, return_distance=False)
    out = {t: labels[t][idx].mean(1) for t in labels}
    if rng is not None:
        out_shuf = {t: labels[t][rng.permutation(len(Xr))][idx].mean(1) for t in labels}
        return out, out_shuf
    return out, None


def band_table(pred, actual, label):
    conf = np.maximum(pred, 1 - pred); side = pred >= 0.5; correct = side == actual
    cells = []
    for lo, hi in BANDS:
        m = (conf >= lo) & (conf < hi)
        cells.append((m.sum(), correct[m].mean() if m.sum() else np.nan))
    return cells, correct, conf


def main():
    print('CONDITIONAL DIRECTION SEARCH - Arm 2, analogs (k=50 nearest past rows, 30 features, all symbols)')
    extra = [c for c in FEATS if c not in ('r1', 'r6', 'streak')] + ['fwdReturn72H']
    F = load(extra=extra)
    daily = F[F['utc_hour'] == 0].reset_index(drop=True)
    boundary = F['timestamp'].max() - HOLDOUT_MONTHS * 30.44 * 86400
    daily['year'] = pd.to_datetime(daily['timestamp'], unit='s').dt.year
    X_all = prep(daily)
    rng = np.random.default_rng(7)
    rows = []
    print(f'  daily rows {len(daily):,}; holdout from {pd.to_datetime(boundary, unit="s").date()}')
    print(f"\n  {'block':<8}{'h':<5}{'n':>7}{'ref':>8}{'refbase':>8} | " + ' | '.join(f"{'[%.1f,%.1f)' % b:<11}{'n':>6}{'kNN':>7}{'shuf':>7}{'base':>7}" for b in BANDS))
    blocks = [(str(y), (daily['year'] == y) & (daily['timestamp'] < boundary), pd.Timestamp(f'{y}-01-01').timestamp()) for y in BLOCKS]
    blocks.append(('HOLDOUT', daily['timestamp'] >= boundary, boundary))
    for name, qmask, start in blocks:
        rmask = daily['timestamp'] <= start - EMBARGO
        if name == 'HOLDOUT':
            rmask &= daily['timestamp'] < boundary
        q, r = daily[qmask], daily[rmask]
        if len(q) < 100 or len(r) < 1000:
            continue
        Xq, Xr = zscore(X_all.loc[q.index], X_all.loc[r.index])
        labels = {t: (r[c] > 0).to_numpy(float) for t, c in TARGETS.items()}
        pred, pred_shuf = knn_predict(Xq, Xr, labels, rng)
        for t, c in TARGETS.items():
            actual = (q[c] > 0).to_numpy()
            ok = q[c].notna().to_numpy()
            cells, correct, conf = band_table(pred[t][ok], actual[ok], 'kNN')
            cells_s, _, _ = band_table(pred_shuf[t][ok], actual[ok], 'shuf')
            base = labels[t].mean(); base_side = base >= 0.5
            base_correct = (actual[ok] == base_side)
            cells_b = [(m, base_correct[(conf >= lo) & (conf < hi)].mean() if m else np.nan) for (m, _), (lo, hi) in zip(cells, BANDS)]
            line = f"  {name:<8}{t:<5}{ok.sum():>7,}{len(r):>8,}{base:>8.3f} | " + ' | '.join(
                f"{'':<11}{n:>6,}{a:>7.3f}{s:>7.3f}{b:>7.3f}" for (n, a), (_, s), (_, b) in zip(cells, cells_s, cells_b))
            print(line)
            qq = q[ok].assign(correct=correct, conf=conf, pred=pred[t][ok], shuf_correct=(pred_shuf[t][ok] >= 0.5) == actual[ok],
                              base_correct=base_correct, block=name, horizon=t, agree_base=((pred[t][ok] >= 0.5) == base_side))
            rows.append(qq[['symbol', 'timestamp', 'week', 'block', 'horizon', 'correct', 'conf', 'pred', 'shuf_correct', 'base_correct', 'agree_base', c]])
        print(f'    ...{name} done', file=sys.stderr, flush=True)

    D = pd.concat(rows, ignore_index=True)
    os.makedirs('flow_data', exist_ok=True)
    D.to_pickle('flow_data/cond_direction_analogs.pkl')

    print('\nPOOLED DEVELOPMENT (2021-2025), week-cluster 95% CI on accuracy; the bar is >= 0.55 in the >= 0.6 band in EVERY block')
    dev = D[D.block != 'HOLDOUT']
    for t in TARGETS:
        for lo, hi in BANDS[1:]:
            d = dev[(dev.horizon == t) & (dev.conf >= lo) & (dev.conf < hi)]
            if len(d) < 30:
                print(f'  {t} band [{lo},{hi}): n {len(d)} too few'); continue
            b = cluster_boot_means(d['correct'].to_numpy(float), d['week'].to_numpy())
            bs = cluster_boot_means(d['shuf_correct'].to_numpy(float), d['week'].to_numpy())
            ci = np.percentile(b, [2.5, 97.5]) if b is not None else (np.nan, np.nan)
            per_block = ' '.join(f"{blk}:{x['correct'].mean():.3f}" for blk, x in d.groupby('block'))
            share = len(d) / max(1, (dev.horizon == t).sum())
            fwd = TARGETS[t]
            net = np.mean(np.where(d['pred'] >= 0.5, 1, -1) * d[fwd]) - FEE
            print(f"  {t} band [{lo:.1f},{hi:.1f}): n {len(d):,} ({share:.1%} of queries)  acc {d['correct'].mean():.3f} [{ci[0]:.3f}, {ci[1]:.3f}]"
                  f"  shuffled {d['shuf_correct'].mean():.3f}  base-rate {d['base_correct'].mean():.3f}  agrees-with-base {d['agree_base'].mean():.1%}"
                  f"  net {net:+.3f}%   by block {per_block}")

    # same-symbol-only variant, development blocks, pooled (reported only)
    print('\nSAME-SYMBOL analogs (k=50 from the symbol\'s own past), development pooled:')
    rows2 = []
    for sym, g in daily[daily['timestamp'] < boundary].groupby('symbol'):
        for y in BLOCKS:
            start = pd.Timestamp(f'{y}-01-01').timestamp()
            q = g[g['year'] == y]; r = g[g['timestamp'] <= start - EMBARGO]
            if len(q) < 30 or len(r) < MIN_SYM_REF:
                continue
            Xq, Xr = zscore(X_all.loc[q.index], X_all.loc[r.index])
            labels = {t: (r[c] > 0).to_numpy(float) for t, c in TARGETS.items()}
            pred, _ = knn_predict(Xq, Xr, labels)
            for t, c in TARGETS.items():
                ok = q[c].notna().to_numpy(); actual = (q[c] > 0).to_numpy()
                conf = np.maximum(pred[t], 1 - pred[t])
                rows2.append(pd.DataFrame({'week': q['week'].to_numpy()[ok], 'horizon': t, 'conf': conf[ok],
                                           'correct': ((pred[t] >= 0.5) == actual)[ok]}))
    D2 = pd.concat(rows2, ignore_index=True)
    for t in TARGETS:
        for lo, hi in BANDS:
            d = D2[(D2.horizon == t) & (D2.conf >= lo) & (D2.conf < hi)]
            if len(d) < 30:
                continue
            b = cluster_boot_means(d['correct'].to_numpy(float), d['week'].to_numpy())
            ci = np.percentile(b, [2.5, 97.5]) if b is not None else (np.nan, np.nan)
            print(f"  {t} band [{lo:.1f},{hi:.1f}): n {len(d):,}  acc {d['correct'].mean():.3f} [{ci[0]:.3f}, {ci[1]:.3f}]")


if __name__ == '__main__':
    main()
