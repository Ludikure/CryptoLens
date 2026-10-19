#!/usr/bin/env python3
"""
G2 - do alts follow BTC with a lag? Hourly cross-correlation (lags 0-24h), the catch-up trade after a BTC 2-sigma
hour, and the reverse (alt index -> BTC). Pre-declared in docs/research/btc-alt-lead-lag.md (5e40c4f).

Run:  python3 btc_alt_lead_lag.py
"""
import os
import numpy as np
import pandas as pd

from rally_precursors import wk_boot_mean

PATH = 'vision_backfill/klines_long'
FEE = 0.171
WEEK = 7 * 86400
BOUNDARY = int(pd.Timestamp('2025-12-29', tz='UTC').timestamp())
LAGS = [0, 1, 2, 3, 6, 12, 24]
HORIZ = {'1h': 1, '4h': 4, '24h': 24}
SIG_WIN = 720
SHOCK = 2.0
N_SEEDS = 20
OWN_EDGES = [-np.inf, -2, -1, -0.5, 0, 0.5, 1, 2, np.inf]


def load_all():
    frames = {}
    for f in sorted(os.listdir(PATH)):
        if not f.endswith('.csv'):
            continue
        s = f[:-4]
        p = pd.read_csv(f'{PATH}/{f}').sort_values('ts').drop_duplicates('ts').set_index('ts')
        frames[s] = p
    ts = frames['BTCUSDT'].index.to_numpy(np.int64)
    grid = np.arange(ts.min(), ts.max() + 1, 3600)
    C = pd.DataFrame({s: p['close'].reindex(grid) for s, p in frames.items()}, index=grid)
    V = pd.DataFrame({s: (p['close'] * p['volume']).reindex(grid) for s, p in frames.items()}, index=grid)
    return C, V


def zscore_monthly(R):
    m = pd.to_datetime(R.index, unit='s').to_period('M')
    g = R.groupby(m)
    return (R - g.transform('mean')) / g.transform('std')


def p_two_sided(x, w):
    ps = []
    for s in range(N_SEEDS):
        b = wk_boot_mean(x, w, seed=s)
        if b is None:
            return np.nan
        ps.append(2 * min((b <= 0).mean(), (b >= 0).mean()))
    return float(np.median(ps))


def ci(x, w, seed=0):
    b = wk_boot_mean(x, w, seed=seed)
    return (np.nan, np.nan) if b is None else tuple(np.percentile(b, [2.5, 97.5]))


def holm(ps):
    ps = np.asarray(ps, float); m = len(ps); order = np.argsort(ps); out = np.full(m, np.nan); run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, ps[i] * (m - rank))); out[i] = run
    return out


def main():
    C, V = load_all()
    R = np.log(C).diff()
    dev = C.index.to_numpy() < BOUNDARY
    week = C.index.to_numpy() // WEEK
    alts = [s for s in C.columns if s != 'BTCUSDT']
    liq = V.loc[dev, alts].median().sort_values(ascending=False)
    top, bot = list(liq.index[:12]), list(liq.index[12:])
    print(f'G2 - BTC -> ALT LEAD-LAG. {len(alts)} alts, hourly, development < 2025-12-29: {int(dev.sum()):,} hours, {len(set(week[dev])):,} weeks')
    print(f"  liquid half: {', '.join(s[:-4] for s in top)}\n  illiquid half: {', '.join(s[:-4] for s in bot)}")

    # ── Arm A: cross-correlation of monthly z-scored returns ──
    Z = zscore_monthly(R)
    zb = Z['BTCUSDT']
    rng = np.random.default_rng(0)
    zb_sh = zb.copy()
    for wk_, idx in pd.Series(np.arange(len(zb)), index=zb.index).groupby(week):
        vals = zb.to_numpy()[idx.to_numpy()]
        zb_sh.iloc[idx.to_numpy()] = rng.permutation(vals)
    print('\n  Arm A: pooled corr(alt[t+k], BTC[t]) = mean of z-products, week-cluster CI; reverse = corr(BTC[t+k], alt[t]); shuffled = BTC permuted within week')
    print(f"  {'lag':>4}  {'forward':>8} {'CI':<18} {'liquid':>8} {'illiquid':>9} {'reverse':>8} {'shuffled':>9}")
    A = {}
    for k in LAGS:
        prods, wks, prods_rev, prods_sh, prods_top, prods_bot = [], [], [], [], [], []
        for s in alts:
            za = Z[s]
            f = (za.shift(-k) * zb)[dev]; rv = (zb.shift(-k) * za)[dev]; sh = (za.shift(-k) * zb_sh)[dev]
            ok = f.notna()
            prods.append(f[ok].to_numpy()); wks.append(week[dev][ok.to_numpy()])
            prods_rev.append(rv[ok].to_numpy()); prods_sh.append(sh[ok].to_numpy())
            (prods_top if s in top else prods_bot).append(f[ok].to_numpy())
        x = np.concatenate(prods); w = np.concatenate(wks)
        lo, hi = ci(x, w)
        A[k] = dict(fwd=x.mean(), lo=lo, hi=hi, rev=np.nanmean(np.concatenate(prods_rev)), sh=np.nanmean(np.concatenate(prods_sh)),
                    top=np.concatenate(prods_top).mean(), bot=np.concatenate(prods_bot).mean())   # FIX (display only): nanmean - the shifted series carry NaN at the tail
        print(f"  {k:>4}  {A[k]['fwd']:>+8.4f} [{lo:+.4f}, {hi:+.4f}] {A[k]['top']:>+8.4f} {A[k]['bot']:>+9.4f} {A[k]['rev']:>+8.4f} {A[k]['sh']:>+9.4f}")
    per_sym = {s: float(((Z[s].shift(-1) * zb)[dev]).mean()) for s in alts}
    worst = sorted(per_sym.items(), key=lambda kv: -kv[1])[:5]
    print('  largest lag-1 per symbol: ' + ', '.join(f"{s[:-4]} {v:+.3f}" for s, v in worst))

    # ── Arm B: the catch-up trade ──
    rb = R['BTCUSDT']
    sig_b = rb.rolling(SIG_WIN, min_periods=SIG_WIN // 2).std().shift(1)
    zshock = rb / sig_b
    shock = zshock.abs() >= SHOCK
    small = (zshock.abs() >= 0.25) & (zshock.abs() < 1.0)
    sgn = np.sign(rb)
    print(f"\n  Arm B: BTC hourly |r| >= {SHOCK} sigma -> alt forward return in BTC's direction. Base = P(claimed dir) in alt's symbol x half-year;"
          f" matched = same alt own-return bin on hours with a SMALL BTC move (0.25-1 sigma). n shock hours (dev) {int((shock & dev).sum()):,}")
    rows = []
    half = pd.to_datetime(C.index, unit='s').year * 2 + (pd.to_datetime(C.index, unit='s').month >= 7)
    for defn in ('all', 'laggard'):
        for h, H in HORIZ.items():
            cor, ex_b, ex_m, net, wk_ = [], [], [], [], []
            for s in alts:
                ra = R[s]; sig_a = ra.rolling(SIG_WIN, min_periods=SIG_WIN // 2).std().shift(1)
                own = (sgn * ra) / sig_a                                       # own move in BTC's direction, in own sigmas
                fwd = np.log(C[s].shift(-H) / C[s])
                signed = sgn * fwd
                df = pd.DataFrame(dict(signed=signed, own=own, half=half, week=week, dev=dev, shock=shock, small=small, fwd=fwd))
                df['ownbin'] = pd.cut(df['own'], OWN_EDGES, labels=False)
                d = df[df.dev & df.signed.notna()]
                base_up = d.groupby('half')['fwd'].apply(lambda x: (x > 0).mean()); base_dn = d.groupby('half')['fwd'].apply(lambda x: (x < 0).mean())
                ev = d[d.shock & ((d.own < 0.5) if defn == 'laggard' else True)]
                ctl = d[d.small]
                mrate = ctl.assign(c=(ctl.signed > 0).astype(float)).groupby(['half', 'ownbin'])['c'].agg(['mean', 'size'])
                mrate = mrate[mrate['size'] >= 20]['mean']
                c = (ev.signed > 0).astype(float)
                bu = ev['half'].map(base_up); bd = ev['half'].map(base_dn)
                base = np.where(sgn.reindex(ev.index) > 0, bu, bd)
                m = pd.MultiIndex.from_frame(ev[['half', 'ownbin']]); matched = mrate.reindex(m).to_numpy()
                cor.append(c.to_numpy()); ex_b.append(c.to_numpy() - base); ex_m.append(c.to_numpy() - matched)
                net.append(ev.signed.to_numpy() * 100 - FEE); wk_.append(ev.week.to_numpy())
            cor = np.concatenate(cor); eb = np.concatenate(ex_b); em = np.concatenate(ex_m); nt = np.concatenate(net); w = np.concatenate(wk_)
            okb, okm = ~np.isnan(eb), ~np.isnan(em)
            plo, phi = ci(cor, w); blo, bhi = ci(eb[okb], w[okb]); mlo, mhi = ci(em[okm], w[okm]); nlo, nhi = ci(nt, w)
            rows.append(dict(defn=defn, h=h, n=len(cor), weeks=len(set(w)), p=cor.mean(), plo=plo, phi=phi, ex_base=eb[okb].mean(), blo=blo, bhi=bhi,
                             pval=p_two_sided(eb[okb], w[okb]), ex_match=em[okm].mean(), mlo=mlo, mhi=mhi, net=nt.mean(), nlo=nlo, nhi=nhi, med=float(np.median(nt))))
    B_ = pd.DataFrame(rows); B_['holm'] = holm(B_['pval'])
    print(f"  {'def':<8}{'h':<4}{'n':>7}{'wks':>5}  {'P(correct)':>10} {'CI':<16} {'vs base':>8} {'CI':<16} {'Holm':>6}  {'vs matched':>10} {'CI':<16} {'net %':>7} {'CI':<16} {'median':>7}")
    for _, r in B_.iterrows():
        print(f"  {r.defn:<8}{r.h:<4}{r.n:>7}{r.weeks:>5}  {r.p:>10.3f} [{r.plo:.3f}, {r.phi:.3f}] {r.ex_base:>+8.3f} [{r.blo:+.3f}, {r.bhi:+.3f}] {r.holm:>6.3f}  {r.ex_match:>+10.3f} [{r.mlo:+.3f}, {r.mhi:+.3f}] {r.net:>+7.3f} [{r.nlo:+.3f}, {r.nhi:+.3f}] {r.med:>+7.3f}")

    # ── Arm C: the reverse ──
    idx_r = R[alts].mean(axis=1)
    sig_i = idx_r.rolling(SIG_WIN, min_periods=SIG_WIN // 2).std().shift(1)
    ishock = (idx_r / sig_i).abs() >= SHOCK; isg = np.sign(idx_r)
    print(f"\n  Arm C: equal-weight alt index |r| >= {SHOCK} sigma -> BTC forward return in the index's direction")
    for h, H in HORIZ.items():
        fwd = np.log(C['BTCUSDT'].shift(-H) / C['BTCUSDT']); signed = (isg * fwd)
        ok = dev & ishock.to_numpy() & signed.notna().to_numpy()
        c = (signed[ok] > 0).astype(float).to_numpy(); w = week[ok]; nt = signed[ok].to_numpy() * 100 - FEE
        plo, phi = ci(c, w); nlo, nhi = ci(nt, w)
        print(f"  {h:<4} n {ok.sum():>6}  P(correct) {c.mean():.3f} [{plo:.3f}, {phi:.3f}]  net % {nt.mean():+.3f} [{nlo:+.3f}, {nhi:+.3f}]  median {np.median(nt):+.3f}")

    # ── verdict ──
    lag1 = A[1]
    sup_cells = B_[(B_.plo > 0.55) & (B_.net > 0) & (B_.med > 0)]
    if lag1['lo'] > 0.02 and len(sup_cells):
        v = 'SUPPORTED'
    elif lag1['hi'] < 0.02 and (B_.phi < 0.55).all():
        v = 'NOT SUPPORTED'
    else:
        v = 'INCONCLUSIVE'
    print(f"\n  VERDICT: lag-1 pooled {lag1['fwd']:+.4f} [{lag1['lo']:+.4f}, {lag1['hi']:+.4f}]; catch-up P(correct) upper bounds {B_.phi.round(3).tolist()} -> {v}")
    print('  holdout not opened.' if v != 'SUPPORTED' else '  HOLDOUT would open (see note).')
    os.makedirs('flow_data', exist_ok=True)
    pd.DataFrame(A).T.to_csv('flow_data/g2_xcorr.csv'); B_.to_csv('flow_data/g2_catchup.csv', index=False)


if __name__ == '__main__':
    main()
