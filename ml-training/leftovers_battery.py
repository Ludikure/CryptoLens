#!/usr/bin/env python3
"""G8 - the indicator and level leftovers: DI cross, Parabolic SAR, SuperTrend, Donchian, CCI, Williams %R, MFI, OBV cross,
VSA effort-without-result, inside-bar break, swing-high breakout split by volume; floor pivots / CPR as levels; variance
ratios, Hurst, SADF (descriptive). 4H, 24 symbols. Pre-declared in docs/research/canon-remainder.md (ba10911)."""
import sys
import numpy as np
import pandas as pd
import _canon_common as CC
import channel_breakout_test as CB

D_GRID = np.array([0.0025, 0.005, 0.0075, 0.01, 0.015, 0.02, 0.03, 0.04, 0.06])


def ind_events(b, sym):
    o, h, l, c, v = (b[k].to_numpy(float) for k in ('open', 'high', 'low', 'close', 'volume')); n = len(c); ts = b['ts'].to_numpy(np.int64)
    a = CC.atr(b); S = pd.Series
    ev = []
    def add(mask, name, side):
        for t in np.flatnonzero(mask): ev.append(dict(i=int(t), pattern=name, side=side))
    # DMI / ADX (Wilder 14)
    up_m = np.r_[0, np.diff(h)]; dn_m = np.r_[0, -np.diff(l)]
    pdm = np.where((up_m > dn_m) & (up_m > 0), up_m, 0.0); ndm = np.where((dn_m > up_m) & (dn_m > 0), dn_m, 0.0)
    tr = np.maximum(h - l, np.maximum(np.abs(h - np.roll(c, 1)), np.abs(l - np.roll(c, 1)))); tr[0] = h[0] - l[0]
    def wilder(x, p=14): return S(x).ewm(alpha=1 / p, adjust=False).mean().to_numpy()
    atr14 = wilder(tr); pdi = 100 * wilder(pdm) / atr14; ndi = 100 * wilder(ndm) / atr14
    dx = 100 * np.abs(pdi - ndi) / np.maximum(pdi + ndi, 1e-9); adx = wilder(dx)
    add((pdi > ndi) & (np.roll(pdi, 1) <= np.roll(ndi, 1)) & (adx > 20), '+DI/-DI cross, ADX>20', +1)
    add((pdi < ndi) & (np.roll(pdi, 1) >= np.roll(ndi, 1)) & (adx > 20), '-DI/+DI cross, ADX>20', -1)
    # Parabolic SAR
    sar = np.zeros(n); trend = 1; af = 0.02; ep = h[0]; sar[0] = l[0]
    flips_up = np.zeros(n, bool); flips_dn = np.zeros(n, bool)
    for t in range(1, n):
        sar[t] = sar[t - 1] + af * (ep - sar[t - 1])
        if trend == 1:
            sar[t] = min(sar[t], l[t - 1], l[t - 2] if t > 1 else l[t - 1])
            if h[t] > ep: ep = h[t]; af = min(af + 0.02, 0.2)
            if l[t] < sar[t]: trend = -1; sar[t] = ep; ep = l[t]; af = 0.02; flips_dn[t] = True
        else:
            sar[t] = max(sar[t], h[t - 1], h[t - 2] if t > 1 else h[t - 1])
            if l[t] < ep: ep = l[t]; af = min(af + 0.02, 0.2)
            if h[t] > sar[t]: trend = 1; sar[t] = ep; ep = h[t]; af = 0.02; flips_up[t] = True
    add(flips_up, 'Parabolic SAR flip up', +1); add(flips_dn, 'Parabolic SAR flip down', -1)
    # SuperTrend (10, 3)
    atr10 = wilder(tr, 10); hl2 = (h + l) / 2; ub = hl2 + 3 * atr10; lb = hl2 - 3 * atr10
    fu = ub.copy(); fl = lb.copy(); st_dir = np.ones(n, int)
    for t in range(1, n):
        fu[t] = ub[t] if (ub[t] < fu[t - 1] or c[t - 1] > fu[t - 1]) else fu[t - 1]
        fl[t] = lb[t] if (lb[t] > fl[t - 1] or c[t - 1] < fl[t - 1]) else fl[t - 1]
        st_dir[t] = 1 if c[t] > fu[t - 1] else (-1 if c[t] < fl[t - 1] else st_dir[t - 1])
    add((st_dir == 1) & (np.roll(st_dir, 1) == -1), 'SuperTrend flip up', +1); add((st_dir == -1) & (np.roll(st_dir, 1) == 1), 'SuperTrend flip down', -1)
    # Donchian 20 / 55
    for nn in (20, 55):
        hh = S(h).rolling(nn).max().shift(1).to_numpy(); ll = S(l).rolling(nn).min().shift(1).to_numpy()
        add(c > hh, f'Donchian {nn} break up', +1); add(c < ll, f'Donchian {nn} break down', -1)
    # CCI(20)
    tp = (h + l + c) / 3; ma = S(tp).rolling(20).mean(); md = S(tp).rolling(20).apply(lambda x: np.abs(x - x.mean()).mean(), raw=True)
    cci = ((tp - ma) / (0.015 * md)).to_numpy()
    add((cci > 100) & (np.roll(cci, 1) <= 100), 'CCI crosses +100 (momentum)', +1); add((cci < -100) & (np.roll(cci, 1) >= -100), 'CCI crosses -100 (momentum)', -1)
    add((cci < 100) & (np.roll(cci, 1) >= 100), 'CCI back under +100 (fade)', -1); add((cci > -100) & (np.roll(cci, 1) <= -100), 'CCI back over -100 (fade)', +1)
    # Williams %R(14)
    hh14 = S(h).rolling(14).max().to_numpy(); ll14 = S(l).rolling(14).min().to_numpy(); wr = -100 * (hh14 - c) / np.maximum(hh14 - ll14, 1e-9)
    add((wr > -80) & (np.roll(wr, 1) <= -80), 'Williams %R up through -80', +1); add((wr < -20) & (np.roll(wr, 1) >= -20), 'Williams %R down through -20', -1)
    # MFI(14)
    mf = tp * v; pos = np.where(tp > np.roll(tp, 1), mf, 0.0); neg = np.where(tp < np.roll(tp, 1), mf, 0.0)
    mfi = 100 - 100 / (1 + S(pos).rolling(14).sum() / np.maximum(S(neg).rolling(14).sum(), 1e-9)); mfi = mfi.to_numpy()
    add((mfi > 20) & (np.roll(mfi, 1) <= 20), 'MFI up through 20', +1); add((mfi < 80) & (np.roll(mfi, 1) >= 80), 'MFI down through 80', -1)
    # OBV vs its 20-bar average
    obv = np.cumsum(np.sign(c - np.roll(c, 1)) * v); obv_ma = S(obv).rolling(20).mean().to_numpy()
    add((obv > obv_ma) & (np.roll(obv, 1) <= np.roll(obv_ma, 1)), 'OBV crosses above its 20-MA', +1); add((obv < obv_ma) & (np.roll(obv, 1) >= np.roll(obv_ma, 1)), 'OBV crosses below its 20-MA', -1)
    # VSA effort without result: volume >= 2x avg, range <= 0.5x avg -> fade the bar
    v20 = S(v).rolling(20).mean().shift(1).to_numpy(); r20 = S(h - l).rolling(20).mean().shift(1).to_numpy()
    vsa = (v >= 2 * v20) & ((h - l) <= 0.5 * r20)
    add(vsa & (c > o), 'VSA effort/no result on an up bar (fade)', -1); add(vsa & (c < o), 'VSA effort/no result on a down bar (fade)', +1)
    # inside-bar breakout
    inside = (h < np.roll(h, 1)) & (l > np.roll(l, 1))
    ib = np.roll(inside, 1); add(ib & (c > np.roll(h, 1)), 'inside-bar break up', +1); add(ib & (c < np.roll(l, 1)), 'inside-bar break down', -1)
    # swing-high / swing-low breakout (close >= 0.5 ATR beyond the last 20-bar swing), split by volume
    sh = S(h).rolling(20).max().shift(1).to_numpy(); sl = S(l).rolling(20).min().shift(1).to_numpy()
    bu = c >= sh + 0.5 * a; bd = c <= sl - 0.5 * a; hv = v >= 1.5 * v20
    add(bu & hv, 'swing break up, volume >= 1.5x', +1); add(bu & ~hv, 'swing break up, volume < 1.5x', +1)
    add(bd & hv, 'swing break down, volume >= 1.5x', -1); add(bd & ~hv, 'swing break down, volume < 1.5x', -1)
    E = pd.DataFrame(ev); E = E[E.i >= 60]
    E['timestamp'] = ts[E['i'].to_numpy()]; E['symbol'] = sym; E['tf'] = '4H'
    return E


def pivot_touch(b4, bd, sym):
    """Floor pivots and CPR from the prior day; touch within 6 / 18 bars vs a level at the same distance on all bars."""
    c = b4['close'].to_numpy(float); h = b4['high'].to_numpy(float); l = b4['low'].to_numpy(float); ts = b4['ts'].to_numpy(np.int64)
    day = ts // 86400
    D = bd.assign(day=(bd["ts"] + CB.BAR_S) // 86400 - 1)      # bd.ts is the 20:00 bar whose close is the day's close -> day index of that day
    piv = pd.DataFrame({'day': D.day + 1, 'PP': (D.high + D.low + D.close) / 3}); piv['R1'] = 2 * piv.PP - D.low.to_numpy(); piv['S1'] = 2 * piv.PP - D.high.to_numpy()
    piv['BC'] = (D.high.to_numpy() + D.low.to_numpy()) / 2; piv['TC'] = 2 * piv.PP - piv.BC
    P = piv.set_index('day').reindex(day)
    fl = {H: CC.pd.Series(l[::-1]).rolling(H, min_periods=H).min().to_numpy()[::-1] for H in (6, 18)}
    fh = {H: CC.pd.Series(h[::-1]).rolling(H, min_periods=H).max().to_numpy()[::-1] for H in (6, 18)}
    for H in (6, 18):
        fl[H] = np.r_[fl[H][1:], np.nan]; fh[H] = np.r_[fh[H][1:], np.nan]
    half = CB.half_year(ts); week = ts // CC.WEEK
    rows = []
    for H in (6, 18):
        # control grid: touch of a level d below / above the close, all bars
        Tdn = (fl[H][:, None] <= c[:, None] * (1 - D_GRID[None, :])).astype(float); Tup = (fh[H][:, None] >= c[:, None] * (1 + D_GRID[None, :])).astype(float)
        Tdn[np.isnan(fl[H])] = np.nan; Tup[np.isnan(fh[H])] = np.nan
        gdn = pd.DataFrame(Tdn).groupby(half).mean(); gup = pd.DataFrame(Tup).groupby(half).mean()
        for lvl in ('PP', 'R1', 'S1', 'TC', 'BC'):
            L_ = P[lvl].to_numpy(); d = (L_ - c) / c; below = d < 0; ok = np.isfinite(d) & (np.abs(d) >= 0.002) & (np.abs(d) <= 0.06)
            touch = np.where(below, fl[H] <= L_, fh[H] >= L_).astype(float); touch[np.isnan(fl[H])] = np.nan
            exp = np.full(len(c), np.nan)
            for i in np.flatnonzero(ok):
                row = (gdn if below[i] else gup).loc[half[i]].to_numpy() if half[i] in gdn.index else None
                if row is not None: exp[i] = np.interp(abs(d[i]), D_GRID, row)
            m = ok & np.isfinite(touch) & np.isfinite(exp) & (ts < CC.BOUNDARY)
            rows.append(pd.DataFrame(dict(symbol=sym, level=lvl, H=H, touch=touch[m], exp=exp[m], week=week[m], dist=np.abs(d[m]))))
    return pd.concat(rows, ignore_index=True)


def descriptive(b4, bd, sym):
    r = np.diff(np.log(b4['close'].to_numpy(float))); r = r[np.isfinite(r)]
    def vr(q):
        rq = pd.Series(np.log(b4['close'].to_numpy(float))).diff(q).dropna().to_numpy(); return rq.var() / (q * r.var())
    # Hurst by R/S over 256-bar chunks
    def hurst(x):
        ns = [16, 32, 64, 128, 256]; rs = []
        for nn in ns:
            k = len(x) // nn; chunks = x[:k * nn].reshape(k, nn); z = np.cumsum(chunks - chunks.mean(1, keepdims=True), 1)
            R = z.max(1) - z.min(1); S_ = chunks.std(1); ok = S_ > 0; rs.append(np.mean(R[ok] / S_[ok]))
        return np.polyfit(np.log(ns), np.log(rs), 1)[0]
    # SADF (daily, min window 90, start step 5, ADF with one lag) - BTC/ETH/SOL/XRP only
    sadf = None
    if sym in ('BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'XRPUSDT'):
        y = np.log(bd['close'].to_numpy(float)); n = len(y); out = np.full(n, np.nan)
        for t in range(90, n):
            best = -np.inf
            for s in range(0, t - 90 + 1, 5):
                yy = y[s:t + 1]; dy = np.diff(yy); X = np.column_stack([np.ones(len(dy) - 1), yy[1:-1], dy[:-1]]); Y = dy[1:]
                beta, res, rk, _ = np.linalg.lstsq(X, Y, rcond=None)
                e = Y - X @ beta; s2 = (e @ e) / max(len(Y) - 3, 1); cov = s2 * np.linalg.pinv(X.T @ X); tstat = beta[1] / np.sqrt(max(cov[1, 1], 1e-18))
                best = max(best, tstat)
            out[t] = best
        flag = out > 1.49; fwd30 = np.r_[y[30:] - y[:-30], np.full(30, np.nan)]
        dev = bd['ts'].to_numpy() < CC.BOUNDARY
        sadf = dict(frac=np.nanmean(flag[dev]), fwd_flag=np.nanmean(fwd30[flag & dev]) * 100, fwd_no=np.nanmean(fwd30[~flag & dev & np.isfinite(out)]) * 100, n_flag=int(np.nansum(flag & dev)))
    return dict(symbol=sym, vr6=vr(6), vr18=vr(18), vr42=vr(42), hurst=hurst(r), sadf=sadf)


def main():
    POOL = pd.read_pickle('flow_data/pool_cache/ALL.pkl'); cells = CC.cell_means(POOL)
    allE, piv, desc = [], [], []
    for sym in CC.SYMS:
        p = CC.hourly(sym); b4 = CC.bars4h(p); bd = CC.daily(p)
        E = ind_events(b4, sym); E = E[E.timestamp < CC.BOUNDARY]; allE.append(E)
        piv.append(pivot_touch(b4, bd, sym)); desc.append(descriptive(b4, bd, sym))
        print(f'  {sym} done', file=sys.stderr, flush=True)
    A = CC.attach_controls(pd.concat(allE, ignore_index=True), POOL, cells)
    print(f'G8 - LEFTOVERS BATTERY. {len(A):,} indicator events on {A.symbol.nunique()} symbols, 4H, development < 2025-12-29')
    keys = ['pattern', 'side']; R, J = CC.judge_cells(A, keys)
    CC.print_cells(J.sort_values('pattern'), keys, 'entries: direction at 72h vs base; oppR vs the matched cell (2 ATR / 6 ATR / 72h)')
    V, pw = CC.wrc_cells(A, J, keys); print(f"  WRC across {len(J)} cells: best excess R {V:+.4f}, p {pw:.3f};  verdicts {J.verdict.value_counts().to_dict()}; Holm min {J.holm.min():.3f}")
    # volume-confirmation split, paired
    for d_, (hv, lv) in (('up', ('swing break up, volume >= 1.5x', 'swing break up, volume < 1.5x')), ('down', ('swing break down, volume >= 1.5x', 'swing break down, volume < 1.5x'))):
        a_ = A[A.pattern == hv].dropna(subset=['oppR']); b_ = A[A.pattern == lv].dropna(subset=['oppR'])
        from rally_precursors import wk_boot_diff
        bb = wk_boot_diff(a_.oppR.to_numpy(), a_.week.to_numpy(), b_.oppR.to_numpy(), b_.week.to_numpy()); lo, hi = np.percentile(bb, [2.5, 97.5])
        print(f"  Dow's confirmation, break {d_}: high-volume oppR {a_.oppR.mean():+.4f} (n {len(a_)}) vs low-volume {b_.oppR.mean():+.4f} (n {len(b_)})  diff {a_.oppR.mean() - b_.oppR.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]")
    Pv = pd.concat(piv, ignore_index=True)
    print('\n  LEVELS: floor pivots and the CPR from the prior day - touch rate vs a level at the same distance (all bars), week-cluster CI')
    for (lvl, H), g in Pv.groupby(['level', 'H']):
        ex = g.touch - g.exp; lo, hi = CC.ci(ex, g.week)
        print(f"  {lvl:<3} within {H:>2} bars  n {len(g):>7}  touch {g.touch.mean():.3f}  same-distance {g.exp.mean():.3f}  excess {ex.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]  median dist {g.dist.median() * 100:.2f}%")
    Dsc = pd.DataFrame(desc)
    print('\n  DESCRIPTIVE: variance ratios (q-bar var / q x 1-bar var) and Hurst (R/S), 4H log returns')
    print(f"  pooled medians: VR(6) {Dsc.vr6.median():.3f}  VR(18) {Dsc.vr18.median():.3f}  VR(42) {Dsc.vr42.median():.3f}  Hurst {Dsc.hurst.median():.3f}   ranges: VR6 {Dsc.vr6.min():.2f}-{Dsc.vr6.max():.2f}, H {Dsc.hurst.min():.2f}-{Dsc.hurst.max():.2f}")
    for _, r in Dsc[Dsc.symbol.isin(['BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'XRPUSDT'])].iterrows():
        s = r.sadf; print(f"  {r.symbol}: VR6 {r.vr6:.3f} VR18 {r.vr18:.3f} VR42 {r.vr42:.3f} Hurst {r.hurst:.3f}   SADF flagged {s['frac']:.1%} of days (n {s['n_flag']}), 30d fwd after a flag {s['fwd_flag']:+.1f}% vs {s['fwd_no']:+.1f}% unflagged")
    print('  holdout not opened.' if 'SUPPORTED' not in J.verdict.values else '  HOLDOUT would open (see note).')
    J.to_csv('flow_data/g8_cells.csv', index=False); Pv.to_csv('flow_data/g8_pivots.csv', index=False); Dsc.drop(columns=['sadf']).to_csv('flow_data/g8_desc.csv', index=False)


if __name__ == '__main__':
    main()
