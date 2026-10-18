#!/usr/bin/env python3
"""
Rally precursors, Arms A and B. Pre-declared in docs/research/rally-precursors.md (committed BEFORE this ran).

  Rally-72 = fwdReturn72H >= +15%, Crash-72 = <= -15%  (primary);  Rally-7d >= +30%, Crash-7d <= -30% (secondary).
  Arm A  profile: standardised mean of 35 features over pre-rally ONSET bars, pre-crash onset bars, all bars.
  Arm B  converse: per feature decile, directional lift = [P(rally|cell) - P(crash|cell)] - [P(rally) - P(crash)];
         Holm across all cells; top-5 survivors confirmed once on the frozen holdout, with the net bar on BOTH.

Run:  python3 rally_precursors.py
"""
import os, sys
import numpy as np
import pandas as pd

from cond_direction_states import load, HOLDOUT_MONTHS, FEE, BAR_S, WEEK
from flow_direction_test import holm

RALLY, CRASH = 15.0, -15.0
RALLY7, CRASH7 = 30.0, -30.0
N_BOOT = 5000
MIN_CELL = 2000
LIFT_BAR = 0.02
TOP_K = 5
BASE_FEATS = ['dRsi', 'hRsi', 'dMacdHist', 'hMacdHist', 'dAdx', 'hAdx', 'dStochK', 'hStochK', 'dBBPercentB', 'hBBPercentB',
              'dBBBandwidth', 'dBBSqueeze', 'atrPercentile', 'atrPercent', 'dVolumeRatio', 'hVolumeRatio', 'fundingRateRaw',
              'fundingSlope', 'oiChangePct', 'takerRatioRaw', 'longPctRaw', 'basisPct', 'fearGreedIndex', 'ethBtcRatio', 'vix',
              'dRsiDelta', 'hRsiDelta', 'distToFiftyTwoHigh']
DERIVED = ['r1', 'r6', 'r7d_trail', 'r30d_trail', 'streak', 'btc_trail', 'barsSinceRally']
FEATS = BASE_FEATS + DERIVED


def build_frame(extra=()):
    """The shared frame for Arms A-C: production rows + forward 7d, trailing 7d/30d, bars since the symbol's last rally."""
    F = load(extra=list(dict.fromkeys([c for c in BASE_FEATS if c not in ('r1', 'r6')] + ['fwdReturn72H'] + list(extra))))
    F = F.sort_values(['symbol', 'timestamp']).reset_index(drop=True)
    px = F['price'].to_numpy(float); ts = F['timestamp'].to_numpy(np.int64); sym = F['symbol'].to_numpy()
    n = len(F)
    def shifted_return(k, forward):
        out = np.full(n, np.nan)
        if forward:
            ok = np.zeros(n, bool); ok[:-k] = (ts[k:] - ts[:-k] == k * BAR_S) & (sym[k:] == sym[:-k])
            i = np.flatnonzero(ok); out[i] = (px[i + k] / px[i] - 1.0) * 100.0
        else:
            ok = np.zeros(n, bool); ok[k:] = (ts[k:] - ts[:-k] == k * BAR_S) & (sym[k:] == sym[:-k])
            i = np.flatnonzero(ok); out[i] = (px[i] / px[i - k] - 1.0) * 100.0
        return out
    F['fwd7d'] = shifted_return(42, True)
    F['r7d_trail'] = shifted_return(42, False)
    F['r30d_trail'] = shifted_return(180, False)
    past72 = shifted_return(18, False)                       # the symbol's own REALISED 72h return, known at the row
    bsr = np.full(n, np.nan); last = -1; prev_sym = None
    for i in range(n):
        if sym[i] != prev_sym:
            last = -1; prev_sym = sym[i]
        if last >= 0:
            bsr[i] = i - last
        if past72[i] >= RALLY:
            last = i
    F['barsSinceRally'] = np.minimum(bsr, 2000)
    for c in ('dMacdHist', 'hMacdHist'):
        F[c] = F[c] / F['price'] * 100.0
    F['oiChangePct'] = F['oiChangePct'].clip(-100, 1000)
    F['rally'] = (F['fwdReturn72H'] >= RALLY).astype(int); F['crash'] = (F['fwdReturn72H'] <= CRASH).astype(int)
    F['rally7'] = (F['fwd7d'] >= RALLY7).astype(float); F['crash7'] = (F['fwd7d'] <= CRASH7).astype(float)
    F.loc[F['fwd7d'].isna(), ['rally7', 'crash7']] = np.nan
    q = F['rally'].to_numpy(bool); F['rally_onset'] = q & ~np.r_[False, q[:-1] & (sym[1:] == sym[:-1])]
    q = F['crash'].to_numpy(bool); F['crash_onset'] = q & ~np.r_[False, q[:-1] & (sym[1:] == sym[:-1])]
    return F


def wk_boot_mean(x, weeks, seed=0, n_boot=N_BOOT):
    g = pd.DataFrame({'x': x, 'w': weeks}).groupby('w')['x'].agg(['sum', 'size'])
    s, c = g['sum'].to_numpy(float), g['size'].to_numpy(float)
    if len(s) < 5:
        return None
    idx = np.random.default_rng(seed).integers(0, len(s), size=(n_boot, len(s)))
    return s[idx].sum(1) / np.maximum(c[idx].sum(1), 1)


def wk_boot_diff(xa, wa, xb, wb, seed=0, n_boot=N_BOOT):
    """Bootstrap of mean(a) - mean(b) with weeks resampled JOINTLY."""
    keys = np.array(sorted(set(wa) | set(wb)))
    if len(keys) < 5:
        return None
    def sums(x, w):
        g = pd.DataFrame({'x': x, 'w': w}).groupby('w')['x'].agg(['sum', 'size']).reindex(keys).fillna(0.0)
        return g['sum'].to_numpy(float), g['size'].to_numpy(float)
    sa, ca = sums(xa, wa); sb, cb = sums(xb, wb)
    idx = np.random.default_rng(seed).integers(0, len(keys), size=(n_boot, len(keys)))
    return sa[idx].sum(1) / np.maximum(ca[idx].sum(1), 1) - sb[idx].sum(1) / np.maximum(cb[idx].sum(1), 1)


def main():
    print('RALLY PRECURSORS - Arms A and B')
    F = build_frame()
    boundary = F['timestamp'].max() - HOLDOUT_MONTHS * 30.44 * 86400
    dev, hold = F[F['timestamp'] < boundary].copy(), F[F['timestamp'] >= boundary].copy()
    feats = [c for c in FEATS if c in dev.columns and dev[c].notna().mean() > 0.5]
    dropped = [c for c in FEATS if c not in feats]
    print(f'  dev {len(dev):,} rows ({dev.week.nunique()} weeks)  holdout {len(hold):,} ({hold.week.nunique()} weeks)  features used {len(feats)}'
          + (f'  dropped (mostly empty for crypto): {dropped}' if dropped else ''))
    for name, D in (('dev', dev), ('holdout', hold)):
        print(f"  {name}: P(rally-72) {D.rally.mean():.4f}  P(crash-72) {D.crash.mean():.4f}  onsets {int(D.rally_onset.sum()):,} / {int(D.crash_onset.sum()):,}"
              f"  P(rally-7d) {D.rally7.mean():.4f}  P(crash-7d) {D.crash7.mean():.4f}")

    # ── Arm A ────────────────────────────────────────────────────────────────────────────────────
    print('\nARM A - PROFILE (development). d = (mean_group - mean_all) / sd_all over ONSET bars; sorted by |d_rally|')
    print(f"  {'feature':<18}{'mean_all':>10}{'pre-rally':>11}{'pre-crash':>11}{'d_rally':>9}{'d_crash':>9}{'d_r-c':>8}   95% CI (r-c)        tag")
    R, C = dev[dev.rally_onset], dev[dev.crash_onset]
    prof = []
    for c in feats:
        x = dev[c]; mu, sd = x.mean(), x.std()
        if not sd > 0:
            continue
        mr, mc = R[c].mean(), C[c].mean()
        d_r, d_c, d_rc = (mr - mu) / sd, (mc - mu) / sd, (mr - mc) / sd
        b = wk_boot_diff(R[c].fillna(mu).to_numpy(), R['week'].to_numpy(), C[c].fillna(mu).to_numpy(), C['week'].to_numpy())
        lo, hi = (np.percentile(b, [2.5, 97.5]) / sd) if b is not None else (np.nan, np.nan)
        tag = ('DIRECTION-carrying' if (lo > 0 or hi < 0) and abs(d_rc) >= 0.10 else
               'volatility-carrying' if abs(d_r) >= 0.10 and np.sign(d_c) == np.sign(d_r) else '')
        prof.append((c, mu, mr, mc, d_r, d_c, d_rc, lo, hi, tag))
    prof.sort(key=lambda r: -abs(r[4]))
    for c, mu, mr, mc, d_r, d_c, d_rc, lo, hi, tag in prof:
        print(f"  {c:<18}{mu:>10.3f}{mr:>11.3f}{mc:>11.3f}{d_r:>+9.3f}{d_c:>+9.3f}{d_rc:>+8.3f}   [{lo:+.3f}, {hi:+.3f}]   {tag}")
    top10 = prof[:10]
    same = sum(1 for r in top10 if np.sign(r[5]) == np.sign(r[4]))
    print(f"  top-10 by |d_rally|: {same}/10 have d_crash with the SAME sign; {sum(1 for r in prof if abs(r[6]) < 0.10)}/{len(prof)} features have |d_r-c| < 0.10 sd")

    # ── Arm B ────────────────────────────────────────────────────────────────────────────────────
    print('\nARM B - CONVERSE (development). Per feature decile: directional lift = [P(rally|cell) - P(crash|cell)] - [P(rally) - P(crash)]')
    z_dev = (dev['rally'] - dev['crash']).to_numpy(float); base_gap = z_dev.mean()
    base_r, base_c = dev.rally.mean(), dev.crash.mean()
    cells = []
    for c in feats:
        x = dev[c].to_numpy(float); ok = ~np.isnan(x)
        edges = np.unique(np.quantile(x[ok], np.linspace(0, 1, 11)))
        if len(edges) < 3:
            continue
        dec = np.full(len(x), -1); dec[ok] = np.clip(np.searchsorted(edges, x[ok], side='right') - 1, 0, len(edges) - 2)
        for d in range(len(edges) - 1):
            m = dec == d
            if m.sum() < MIN_CELL:
                continue
            b = wk_boot_mean(z_dev[m], dev['week'].to_numpy()[m])
            if b is None:
                continue
            lift = z_dev[m].mean() - base_gap
            lo, hi = np.percentile(b, [2.5, 97.5]) - base_gap
            p = float((b <= base_gap).mean())
            cells.append(dict(feature=c, decile=d, lo_edge=edges[d], hi_edge=edges[d + 1], n=int(m.sum()),
                              p_rally=dev.rally.to_numpy()[m].mean(), p_crash=dev.crash.to_numpy()[m].mean(),
                              lift=lift, lo=lo, hi=hi, p=p, net=dev['fwdReturn72H'].to_numpy()[m].mean() - FEE,
                              lift7=np.nanmean((dev['rally7'] - dev['crash7']).to_numpy()[m]) - np.nanmean((dev['rally7'] - dev['crash7']).to_numpy()),
                              edges=edges))
    T = pd.DataFrame(cells); T['holm'] = holm(T['p'].to_numpy())
    T['plain_lift'] = T['p_rally'] / base_r; T['crash_lift'] = T['p_crash'] / base_c
    print(f"  {len(T)} cells across {T.feature.nunique()} features; base P(rally) {base_r:.4f}, P(crash) {base_c:.4f}, gap {base_gap:+.4f}")
    print("\n  top 15 by DIRECTIONAL lift:")
    print(f"  {'feature':<18}{'dec':>4}{'range':>22}{'n':>8}{'P(rally)':>9}{'P(crash)':>9}{'lift':>8}   95% CI            {'holm':>6}{'net72%':>8}{'lift7d':>8}")
    for r in T.sort_values('lift', ascending=False).head(15).itertuples():
        print(f"  {r.feature:<18}{r.decile:>4}{f'[{r.lo_edge:.3g}, {r.hi_edge:.3g})':>22}{r.n:>8,}{r.p_rally:>9.4f}{r.p_crash:>9.4f}{r.lift:>+8.4f}   [{r.lo:+.4f}, {r.hi:+.4f}] {r.holm:>6.3f}{r.net:>+8.3f}{r.lift7:>+8.4f}")
    print("\n  top 10 by PLAIN rally lift (the volatility picture), with the crash twin:")
    for r in T.sort_values('plain_lift', ascending=False).head(10).itertuples():
        print(f"  {r.feature:<18}{r.decile:>4}  P(rally) {r.p_rally:.4f} = {r.plain_lift:.2f}x base   P(crash) {r.p_crash:.4f} = {r.crash_lift:.2f}x base   directional lift {r.lift:+.4f}")
    sel = T[(T['holm'] < 0.05) & (T['lift'] >= LIFT_BAR)].sort_values('lift', ascending=False).head(TOP_K)
    print(f"\n  SELECTED (Holm < 0.05, lift >= +{LIFT_BAR:.0%}, top {TOP_K}): {len(sel)}")

    # ── holdout, once ───────────────────────────────────────────────────────────────────────────
    print('\nHOLDOUT (opened once for the selected cells; same decile edges)')
    z_h = (hold['rally'] - hold['crash']).to_numpy(float); gap_h = z_h.mean()
    print(f"  holdout P(rally) {hold.rally.mean():.4f}  P(crash) {hold.crash.mean():.4f}  gap {gap_h:+.4f}")
    for r in sel.itertuples():
        x = hold[r.feature].to_numpy(float); ok = ~np.isnan(x)
        dec = np.full(len(x), -1); dec[ok] = np.clip(np.searchsorted(r.edges, x[ok], side='right') - 1, 0, len(r.edges) - 2)
        m = dec == r.decile
        if m.sum() < 100:
            print(f"  {r.feature} dec {r.decile}: {m.sum()} holdout rows, too few -> SELECTED-UNCONFIRMED"); continue
        b = wk_boot_mean(z_h[m], hold['week'].to_numpy()[m])
        lift_h = z_h[m].mean() - gap_h; lo, hi = np.percentile(b, [2.5, 97.5]) - gap_h
        net_h = hold['fwdReturn72H'].to_numpy()[m].mean() - FEE
        v = ('DIRECTIONAL-PRECURSOR' if lo > 0 and r.net > 0 and net_h > 0 else
             'SELECTED-UNCONFIRMED' if lo <= 0 <= hi else 'REJECTED')
        print(f"  {r.feature:<18} dec {r.decile}  n {m.sum():>6,}  P(rally) {hold.rally.to_numpy()[m].mean():.4f}  P(crash) {hold.crash.to_numpy()[m].mean():.4f}"
              f"  lift {lift_h:+.4f} [{lo:+.4f}, {hi:+.4f}]  net72 dev {r.net:+.3f}% / hold {net_h:+.3f}%  -> {v}")
    os.makedirs('flow_data', exist_ok=True)
    T.drop(columns=['edges']).to_csv('flow_data/rally_precursors_cells.csv', index=False)
    pd.DataFrame(prof, columns=['feature', 'mean_all', 'pre_rally', 'pre_crash', 'd_rally', 'd_crash', 'd_rc', 'lo', 'hi', 'tag']).to_csv('flow_data/rally_precursors_profile.csv', index=False)


if __name__ == '__main__':
    main()
