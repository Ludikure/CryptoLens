#!/usr/bin/env python3
"""
Golden / death cross (daily SMA50 vs SMA200) -> direction at 4h / 24h / 72h / 7d / 30d.
Pre-declared in docs/research/ma-cross-direction.md (committed at 53eb627 BEFORE this ran).

Daily close = the 20:00 UTC 4H row's close (the bar that closes at midnight; timestamps are bar opens).
Each symbol's daily series is placed on a full calendar so MA windows are calendar-aware.
Controls: the symbol x half-year base rate of the claimed direction; the same regime > 30 days after
the latest cross. Week-cluster bootstrap CIs, p at the seed-median over 20 seeds, Holm across 10 cells.
Holdout (last 6 months) opened once, only for SUPPORTED cells.

Run:  python3 ma_cross_direction.py
"""
import glob, os, sys
import numpy as np
import pandas as pd

from rally_precursors import wk_boot_mean, wk_boot_diff

FEAT = 'csv_exports_v14'
FEE = 0.171
WEEK = 7 * 86400
HOLDOUT_MONTHS = 6
SETTLED_DAYS = 30
HORIZONS = {'4h': 'fwdReturn4H', '24h': 'fwdReturn24H', '72h': 'fwdReturn72H', '7d': 'fwd7d', '30d': 'fwd30d'}
SIDES = {'golden': +1, 'death': -1}
SYMS4 = ['BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'XRPUSDT']
N_SEEDS = 20


def load():
    parts, tmax = [], 0
    for fp in sorted(glob.glob(f'{FEAT}/*.csv')):
        f = pd.read_csv(fp, usecols=['timestamp', 'price', 'fwdReturn4H', 'fwdReturn24H', 'fwdReturn72H'])
        t = f['timestamp'].to_numpy(np.int64); f['timestamp'] = (t // 1000) if t[0] > 1e12 else t
        f = f.drop_duplicates('timestamp').sort_values('timestamp')
        tmax = max(tmax, int(f['timestamp'].max()))
        d = f[(f['timestamp'] // 3600) % 24 == 20].copy()          # closes at midnight UTC
        d['day'] = d['timestamp'] // 86400
        d = d.set_index('day')
        d = d.reindex(np.arange(d.index.min(), d.index.max() + 1))   # full calendar
        px = d['price']
        d['sma50'] = px.rolling(50, min_periods=48).mean()
        d['sma200'] = px.rolling(200, min_periods=190).mean()
        d['ema50'] = px.ewm(span=50, adjust=False, min_periods=48).mean()
        d['ema200'] = px.ewm(span=200, adjust=False, min_periods=190).mean()
        d['fwd7d'] = (px.shift(-7) / px - 1) * 100
        d['fwd30d'] = (px.shift(-30) / px - 1) * 100
        d['symbol'] = os.path.basename(fp)[:-4]
        for tag, a, b in (('sma', 'sma50', 'sma200'), ('ema', 'ema50', 'ema200')):
            valid = d[a].notna() & d[b].notna()
            up = np.where(valid, (d[a] > d[b]).astype(float), np.nan)
            prev = np.r_[np.nan, up[:-1]]
            d[f'{tag}_regime'] = up
            d[f'{tag}_golden'] = (up == 1) & (prev == 0)
            d[f'{tag}_death'] = (up == 0) & (prev == 1)
            cross = d[f'{tag}_golden'] | d[f'{tag}_death']
            # days since the latest cross (either kind); NaN before the first
            idx = np.arange(len(d)); last = pd.Series(np.where(cross, idx, np.nan)).ffill().to_numpy()
            d[f'{tag}_since'] = idx - last
        d = d[d['price'].notna()].reset_index()
        parts.append(d)
    D = pd.concat(parts, ignore_index=True)
    D['timestamp'] = D['timestamp'].astype(np.int64)
    dt = pd.to_datetime(D['timestamp'], unit='s')
    D['year'] = dt.dt.year; D['half'] = dt.dt.year * 2 + (dt.dt.month >= 7).astype(int)
    D['week'] = D['timestamp'] // WEEK
    return D, tmax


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
    ps = np.asarray(ps, float); m = len(ps); order = np.argsort(ps); out = np.full(m, np.nan)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, ps[i] * (m - rank))); out[i] = run
    return out


def cells_for(D, tag, dev_mask, label):
    """One row per side x horizon with the pre-declared statistics, on the rows selected by dev_mask."""
    rows = []
    base = D[dev_mask]
    for side, sign in SIDES.items():
        ev = base[base[f'{tag}_{side}']]
        reg = base[(base[f'{tag}_regime'] == (1 if sign > 0 else 0)) & (base[f'{tag}_since'] > SETTLED_DAYS)]
        for h, col in HORIZONS.items():
            e = ev.dropna(subset=[col]); r = reg.dropna(subset=[col]); b = base.dropna(subset=[col])
            if len(e) < 5:
                continue
            correct = (np.sign(e[col].to_numpy()) == sign).astype(float)
            # base rate of the claimed direction per symbol x half-year
            bc = (np.sign(b[col]) == sign).groupby([b['symbol'], b['half']]).mean().rename('base')
            rc = (np.sign(r[col]) == sign).groupby([r['symbol'], r['half']]).mean().rename('reg')
            e2 = e[['symbol', 'half', 'week']].join(bc, on=['symbol', 'half']).join(rc, on=['symbol', 'half'])
            ex_base = correct - e2['base'].to_numpy()
            ex_reg = correct - e2['reg'].to_numpy()
            ok_b = ~np.isnan(ex_base); ok_r = ~np.isnan(ex_reg)
            w = e['week'].to_numpy()
            signed = e[col].to_numpy() * sign; net = signed - FEE
            lo_p, hi_p = ci(correct, w)
            lo_b, hi_b = ci(ex_base[ok_b], w[ok_b]); lo_r, hi_r = ci(ex_reg[ok_r], w[ok_r])
            lo_n, hi_n = ci(net, w)
            rows.append(dict(set=label, mode=tag, side=side, horizon=h, n=len(e), weeks=len(set(w)),
                             p_correct=correct.mean(), p_lo=lo_p, p_hi=hi_p,
                             base=np.nanmean(e2['base']), ex_base=np.nanmean(ex_base), ex_base_lo=lo_b, ex_base_hi=hi_b,
                             p=p_two_sided(ex_base[ok_b], w[ok_b]),
                             ex_reg=np.nanmean(ex_reg), ex_reg_lo=lo_r, ex_reg_hi=hi_r, n_reg=len(r),
                             net_mean=net.mean(), net_lo=lo_n, net_hi=hi_n, net_median=float(np.median(net))))
    C = pd.DataFrame(rows)
    return C


def verdict(r):
    if r['holm'] < 0.05 and r['p_lo'] > 0.5 and r['ex_reg_lo'] > 0 and r['net_mean'] > 0 and r['net_median'] > 0:
        return 'SUPPORTED'
    if r['p_hi'] < 0.55:
        return 'NOT SUPPORTED'
    return 'INCONCLUSIVE'


def show(C, title):
    print(f'\n  {title}')
    print(f"  {'side':<7}{'h':<5}{'n':>5}{'wks':>5}  {'P(correct)':>10} {'CI':<16} {'base':>6} {'excess':>7} {'CI':<16} {'p':>6} {'Holm':>6}  {'vs regime':>9} {'CI':<16} {'net mean':>8} {'CI':<16} {'median':>7}  verdict")
    for _, r in C.iterrows():
        print(f"  {r.side:<7}{r.horizon:<5}{r.n:>5}{r.weeks:>5}  {r.p_correct:>10.3f} [{r.p_lo:.3f}, {r.p_hi:.3f}] {r.base:>6.3f} {r.ex_base:>+7.3f} [{r.ex_base_lo:+.3f}, {r.ex_base_hi:+.3f}] {r.p:>6.3f} {r.get('holm', np.nan):>6.3f}  {r.ex_reg:>+9.3f} [{r.ex_reg_lo:+.3f}, {r.ex_reg_hi:+.3f}] {r.net_mean:>+8.2f} [{r.net_lo:+.2f}, {r.net_hi:+.2f}] {r.net_median:>+7.2f}  {r.get('verdict', '')}")


def main():
    D, tmax = load()
    boundary = tmax - HOLDOUT_MONTHS * 30.44 * 86400
    dev = D['timestamp'] < boundary; hold = ~dev
    n_g, n_d = int(D.loc[dev, 'sma_golden'].sum()), int(D.loc[dev, 'sma_death'].sum())
    wk_g = D.loc[dev & D['sma_golden'], 'week'].nunique(); wk_d = D.loc[dev & D['sma_death'], 'week'].nunique()
    print(f'MA CROSS -> DIRECTION. {D.symbol.nunique()} symbols, {len(D):,} daily closes; development < {pd.to_datetime(boundary, unit="s").date()}: '
          f'golden {n_g} events in {wk_g} weeks, death {n_d} in {wk_d}; holdout golden {int(D.loc[hold, "sma_golden"].sum())}, death {int(D.loc[hold, "sma_death"].sum())}')
    print(f'  unconditional P(up) at the daily close, development: ' + '  '.join(f"{h} {(D.loc[dev, c] > 0).mean():.3f}" for h, c in HORIZONS.items()))

    C = cells_for(D, 'sma', dev, 'dev')
    C['holm'] = holm(C['p'].to_numpy()); C['verdict'] = C.apply(verdict, axis=1)
    show(C, 'PRIMARY - SMA50/200, development, Holm across 10 cells')
    desc = C.apply(lambda r: 'at chance' if abs(r.ex_base) <= 0.03 and r.ex_base_lo <= 0 <= r.ex_base_hi else '', axis=1)
    print('  at-chance cells (descriptive): ' + ', '.join(f'{r.side} {r.horizon}' for (_, r), d in zip(C.iterrows(), desc) if d) )
    print(f"  verdicts: {C.verdict.value_counts().to_dict()}")

    sup = C[C.verdict == 'SUPPORTED']
    if len(sup):
        print('\n  HOLDOUT (opened once, SUPPORTED cells only)')
        H = cells_for(D, 'sma', hold, 'holdout')
        for _, r in sup.iterrows():
            h = H[(H.side == r.side) & (H.horizon == r.horizon)]
            if len(h) == 0:
                print(f'    {r.side} {r.horizon}: too few holdout events'); continue
            h = h.iloc[0]; ok = h.p_correct > 0.5 and h.net_mean > 0
            print(f"    {r.side} {r.horizon}: n {h.n} P(correct) {h.p_correct:.3f} [{h.p_lo:.3f}, {h.p_hi:.3f}] net mean {h.net_mean:+.2f}% -> {'CONFIRMED' if ok else 'FAILED ON HOLDOUT'}")
    else:
        print('\n  holdout not opened (no SUPPORTED cell).')

    E = cells_for(D, 'ema', dev, 'dev')
    show(E, 'SECONDARY - EMA50/200 (reported, not in the verdict)')

    # by year, 72h and 30d
    print('\n  BY YEAR (SMA, development): P(correct) and n')
    yrs = sorted(D.loc[dev, 'year'].unique())
    for side, sign in SIDES.items():
        for h in ('72h', '30d'):
            col = HORIZONS[h]; out = []
            for y in yrs:
                e = D[dev & D[f'sma_{side}'] & (D.year == y)].dropna(subset=[col])
                out.append(f"{y}: {((np.sign(e[col]) == sign).mean() if len(e) else np.nan):.2f} ({len(e)})")
            print(f'    {side:<7}{h:<4} ' + '  '.join(out))

    # mean cumulative path, days 1..30
    print('\n  MEAN PATH after the cross vs the settled regime (SMA, development, % from the cross close)')
    for side, sign in SIDES.items():
        ev = D[dev & D[f'sma_{side}']]; reg = D[dev & (D['sma_regime'] == (1 if sign > 0 else 0)) & (D['sma_since'] > SETTLED_DAYS)]
        line = []
        for k in (1, 3, 7, 14, 30):
            colk = {1: None, 3: 'fwdReturn72H', 7: 'fwd7d', 30: 'fwd30d'}.get(k)
            if k == 1: colk = 'fwdReturn24H'
            if colk is None:
                continue
            line.append(f"d{k}: cross {ev[colk].mean():+.2f} / regime {reg[colk].mean():+.2f}")
        print(f'    {side:<7}' + '   '.join(line))

    # the user's four coins: every cross
    print('\n  BTC / ETH / SOL / XRP - every SMA50/200 cross (whole sample), returns in % after the cross close')
    for s in SYMS4:
        e = D[(D.symbol == s) & (D.sma_golden | D.sma_death)]
        print(f'    {s}: {len(e)} crosses')
        for _, r in e.iterrows():
            kind = 'golden' if r.sma_golden else 'death '
            f = lambda v: 'n/a' if pd.isna(v) else f'{v:+.1f}'
            print(f"      {pd.to_datetime(r.timestamp, unit='s').date()} {kind} @ {r.price:>10.4g}   72h {f(r.fwdReturn72H):>6}  7d {f(r.fwd7d):>6}  30d {f(r.fwd30d):>6}{'   (holdout)' if r.timestamp >= boundary else ''}")

    os.makedirs('flow_data', exist_ok=True)
    pd.concat([C, E]).to_csv('flow_data/ma_cross_cells.csv', index=False)
    D[D.sma_golden | D.sma_death | D.ema_golden | D.ema_death].to_csv('flow_data/ma_cross_events.csv', index=False)


if __name__ == '__main__':
    main()
