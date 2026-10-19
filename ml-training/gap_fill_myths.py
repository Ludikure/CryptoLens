#!/usr/bin/env python3
"""
G1 - "gaps get filled": the CME weekend gap (BTC primary, ETH replication) and the fair-value gap (24 symbols, 4H).
Pre-declared in docs/research/gap-fill-myths.md (committed 5e40c4f BEFORE this ran).

Both are "price returns to a level" claims, judged against what price does at a level of the same size /
distance that nobody is watching: weekday pseudo-gaps of the same 49h span (CME), and a level at the same
relative distance on momentum-matched bars without an FVG (FVG). Week-cluster bootstrap CIs.

Run:  python3 gap_fill_myths.py
"""
import os, sys
import numpy as np
import pandas as pd
from zoneinfo import ZoneInfo

import channel_breakout_test as CB
import level_validation as LV
from rally_precursors import wk_boot_mean, wk_boot_diff
from _payoff import simulate, PayoffParams

PATH = 'vision_backfill/klines_long'
FEE = 0.171
WEEK = 7 * 86400
BOUNDARY = int(pd.Timestamp('2025-12-29', tz='UTC').timestamp())
CT = ZoneInfo('America/Chicago')
HORIZ_H = {'24h': 24, '72h': 72, '7d': 168, '30d': 720}
HORIZ_B = {'24h': 6, '72h': 18, '7d': 42, '30d': 180}
GAP_EDGES = [0, 1, 2, 4, np.inf]
D_GRID = np.array([0.0025, 0.005, 0.0075, 0.01, 0.015, 0.02, 0.03, 0.04, 0.06, 0.09])
MIN_FVG_ATR = 0.1
SEED = 0


def load(sym):
    p = pd.read_csv(f'{PATH}/{sym}.csv').sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
    p['ts'] = p['ts'].astype(np.int64)
    return p


# ───────────────────────────── G1a: CME weekend gap ─────────────────────────────
def fill_after(j, level, up, lo, hi, H):
    """First hour offset (1-based) at which price trades back to `level` after row j; NaN if not within H."""
    seg_lo = lo[j + 1: j + 1 + H]; seg_hi = hi[j + 1: j + 1 + H]
    if len(seg_lo) < H:
        return np.nan
    hit = np.flatnonzero(seg_lo <= level) if up else np.flatnonzero(seg_hi >= level)
    return float(hit[0] + 1) if len(hit) else np.inf


def fade_trade(j, p_open, p_close, lo, hi, cl, hold=72):
    """Fade the gap at the reopen close: target = the fill, stop = 1x|gap| beyond, 72h mark-out. R net of fee."""
    gap = p_open - p_close
    if gap == 0:
        return np.nan
    short = gap > 0
    risk = abs(gap)
    stop = p_open + risk if short else p_open - risk
    for k in range(j + 1, min(j + 1 + hold, len(lo))):
        if short:
            if hi[k] >= stop: r = -1.0; break
            if lo[k] <= p_close: r = +1.0; break
        else:
            if lo[k] <= stop: r = -1.0; break
            if hi[k] >= p_close: r = +1.0; break
    else:
        k = min(j + hold, len(cl) - 1)
        r = (p_open - cl[k]) / risk if short else (cl[k] - p_open) / risk
    return r - FEE / 100 * p_open / risk


def cme_events(p, start_wd, start_h, end_wd, end_h, span_h):
    """Spans from a bar ending (start_wd, start_h) CT to the bar ending span_h later; returns per-span rows."""
    ts = p['ts'].to_numpy(np.int64)
    t_end = pd.to_datetime(ts + 3600, unit='s', utc=True).tz_convert(CT)
    wd, hr = t_end.weekday.to_numpy(), t_end.hour.to_numpy()
    idx = {t: i for i, t in enumerate(ts)}
    lo, hi, cl = (p[c].to_numpy(float) for c in ('low', 'high', 'close'))
    rows = []
    for i in np.flatnonzero((wd == start_wd) & (hr == start_h)):
        j = idx.get(ts[i] + span_h * 3600)
        if j is None or wd[j] != end_wd or hr[j] != end_h:
            continue
        p_close, p_open = cl[i], cl[j]
        gap = p_open / p_close - 1
        up = gap > 0
        row = dict(ts=int(ts[j]), week=int(ts[j] // WEEK), gap_pct=gap * 100, abs_gap=abs(gap) * 100,
                   fadeR=fade_trade(j, p_open, p_close, lo, hi, cl))
        # AMENDMENT 2026-10-18 (labelled, added after the pre-declared run was read; descriptive, no verdict depends on it):
        # plain mark-out TOWARD the fill with no stop, in percent of price, at 24h / 72h / 7d after the reopen.
        for h, H in (('24h', 24), ('72h', 72), ('7d', 168)):
            k = j + H
            row[f'mo_{h}'] = (-np.sign(gap) * (cl[k] / p_open - 1) * 100) if k < len(cl) else np.nan
        for h, H in HORIZ_H.items():
            f = fill_after(j, p_close, up, lo, hi, H)
            row[f'fill_{h}'] = (f < np.inf) if np.isfinite(f) or f == np.inf else np.nan
            if h == '7d':
                row['ttf_7d'] = f if np.isfinite(f) else np.nan
        rows.append(row)
    return pd.DataFrame(rows)


def run_cme(sym):
    p = load(sym)
    wk = cme_events(p, 4, 16, 6, 17, 49)                       # Fri 16:00 CT -> Sun 17:00 CT
    wk['arm'] = 'weekend'
    ctl = pd.concat([cme_events(p, d, 16, d + 2, 17, 49) for d in (0, 1, 2)], ignore_index=True)   # Mon/Tue/Wed -> +49h
    ctl['arm'] = 'weekday'
    E = pd.concat([wk, ctl], ignore_index=True)
    E['bin'] = pd.cut(E['abs_gap'], GAP_EDGES, right=False, labels=False)
    E['symbol'] = sym
    return E


def cme_report(E, label, min_gap=0.0):
    e = E[(E['abs_gap'] >= min_gap)]
    w, c = e[e.arm == 'weekend'], e[e.arm == 'weekday']
    print(f"\n  {label}: |gap| >= {min_gap}%  weekend n {len(w)} ({w.week.nunique()} wks)  weekday control n {len(c)}  "
          f"median |gap| weekend {w.abs_gap.median():.2f}% / weekday {c.abs_gap.median():.2f}%")
    print(f"  {'horizon':<8}{'weekend fill':>13}{'control fill':>14}{'excess (size-matched)':>24} {'CI':<18}")
    out = {}
    for h in HORIZ_H:
        col = f'fill_{h}'
        ww = w.dropna(subset=[col]); cc = c.dropna(subset=[col])
        ctl_rate = cc.groupby('bin')[col].mean()
        exp = ww['bin'].map(ctl_rate)
        ok = exp.notna()
        ex = (ww[col].astype(float) - exp)[ok]
        b = wk_boot_mean(ex.to_numpy(), ww.loc[ok, 'week'].to_numpy())
        lo, hi = (np.percentile(b, [2.5, 97.5]) if b is not None else (np.nan, np.nan))
        print(f"  {h:<8}{ww[col].mean():>13.3f}{cc[col].mean():>14.3f}{ex.mean():>+24.3f} [{lo:+.3f}, {hi:+.3f}]")
        out[h] = dict(fill=ww[col].mean(), ctl=cc[col].mean(), ex=ex.mean(), lo=lo, hi=hi, n=len(ww))
    ttf = w['ttf_7d'].dropna()
    print(f"  median time-to-fill (filled within 7d): weekend {ttf.median():.0f}h / weekday {c['ttf_7d'].dropna().median():.0f}h")
    for arm, d in (('weekend', w), ('weekday', c)):
        fr = d.dropna(subset=['fadeR'])
        b = wk_boot_mean(fr['fadeR'].to_numpy(), fr['week'].to_numpy())
        lo, hi = (np.percentile(b, [2.5, 97.5]) if b is not None else (np.nan, np.nan))
        print(f"  fade trade {arm:<8} n {len(fr):>4}  net R mean {fr.fadeR.mean():+.3f} [{lo:+.3f}, {hi:+.3f}]  median {fr.fadeR.median():+.3f}  win {(fr.fadeR > 0).mean():.3f}")
    print("  fill within 7d by |gap| bin (weekend / weekday): " + "  ".join(
        f"{['<1%','1-2%','2-4%','>4%'][int(bn)]}: {w[w.bin == bn]['fill_7d'].mean():.2f}/{c[c.bin == bn]['fill_7d'].mean():.2f} (n {int((w.bin == bn).sum())})"
        for bn in sorted(w.bin.dropna().unique())))
    out['fade'] = dict(mean=w.fadeR.mean(), median=w.fadeR.median())
    # AMENDMENT 2026-10-18 (descriptive): mark-out toward the fill, no stop, weekend vs weekday, % of price
    for h in ('24h', '72h', '7d'):
        ww = w.dropna(subset=[f'mo_{h}']); cc = c.dropna(subset=[f'mo_{h}'])
        b = wk_boot_diff(ww[f'mo_{h}'].to_numpy(), ww['week'].to_numpy(), cc[f'mo_{h}'].to_numpy(), cc['week'].to_numpy())
        lo, hi = (np.percentile(b, [2.5, 97.5]) if b is not None else (np.nan, np.nan))
        print(f"  mark-out toward fill {h:<4} weekend {ww[f'mo_{h}'].mean():+.3f}% (median {ww[f'mo_{h}'].median():+.3f})  weekday {cc[f'mo_{h}'].mean():+.3f}%  diff {ww[f'mo_{h}'].mean() - cc[f'mo_{h}'].mean():+.3f} [{lo:+.3f}, {hi:+.3f}]")
    return out


def cme_verdict(o):
    r = o['7d']; f = o['fade']
    if r['ex'] >= 0.10 and r['lo'] > 0 and f['mean'] > 0 and f['median'] > 0:
        return 'SUPPORTED'
    if r['hi'] < 0.05:
        return 'NOT SUPPORTED'
    return 'INCONCLUSIVE'


# ───────────────────────────── G1b: fair-value gap ─────────────────────────────
def fut_extreme(x, H, kind):
    """min (kind='low') / max (kind='high') over the NEXT H bars (excluding the bar itself); NaN when short."""
    s = pd.Series(x[::-1])
    r = (s.rolling(H, min_periods=H).min() if kind == 'low' else s.rolling(H, min_periods=H).max()).to_numpy()[::-1]
    out = np.full(len(x), np.nan); out[:-1] = r[1:]
    return out


def fvg_frame(sym):
    p = load(sym)
    b = CB.to_4h(p)
    ts = b['ts'].to_numpy(np.int64)
    hi, lo, cl, op = (b[c].to_numpy(float) for c in ('high', 'low', 'close', 'open'))
    atr = LV.atr_series(hi, lo, cl)
    atr = np.where(atr > 0, atr, cl * 0.003)
    mf = CB.momentum_frame(sym, b).set_index('timestamp')
    r1 = mf['r1'].reindex(ts).to_numpy(); r6 = mf['r6'].reindex(ts).to_numpy()
    contig = np.r_[False, np.diff(ts) == CB.BAR_S]                       # bar i-1 is the previous bar
    contig2 = np.r_[False, False, (ts[2:] - ts[:-2]) == 2 * CB.BAR_S]    # bars i-2, i-1, i contiguous
    n = len(ts)
    # FVG formed at bar f (= i+1): bullish if low[f] > high[f-2] by >= MIN_FVG_ATR * atr[f-1]
    bull = np.zeros(n, bool); bear = np.zeros(n, bool); ce = np.full(n, np.nan); far = np.full(n, np.nan)
    f = np.arange(2, n)
    g_up = lo[f] - hi[f - 2]; g_dn = lo[f - 2] - hi[f]
    bu = contig2[f] & (g_up >= MIN_FVG_ATR * atr[f - 1]); be = contig2[f] & (g_dn >= MIN_FVG_ATR * atr[f - 1])
    bull[f[bu]] = True; bear[f[be]] = True
    ce[f[bu]] = (hi[f - 2][bu] + lo[f][bu]) / 2; far[f[bu]] = hi[f - 2][bu]
    ce[f[be]] = (lo[f - 2][be] + hi[f][be]) / 2; far[f[be]] = lo[f - 2][be]
    F = pd.DataFrame(dict(symbol=sym, timestamp=ts, close=cl, atr=atr, atrPercent=atr / cl * 100, r1=r1, r6=r6,
                          bull=bull, bear=bear, ce=ce, far=far))
    F['week'] = ts // WEEK; F['half'] = CB.half_year(ts)
    F['d'] = np.where(bull, (cl - ce) / cl, np.where(bear, (ce - cl) / cl, np.nan))
    F['d_far'] = np.where(bull, (cl - far) / cl, np.where(bear, (far - cl) / cl, np.nan))
    for h, H in HORIZ_B.items():
        fl, fh = fut_extreme(lo, H, 'low'), fut_extreme(hi, H, 'high')
        F[f'fl_{h}'] = fl; F[f'fh_{h}'] = fh
        # event touches
        F[f'touch_{h}'] = np.where(bull, fl <= ce, np.where(bear, fh >= ce, np.nan))
        F[f'full_{h}'] = np.where(bull, fl <= far, np.where(bear, fh >= far, np.nan))
    return F, p


def matched_touch(F, side):
    """For each event of `side`, the matched cell's touch probability at the event's own distance, per horizon.
    Cell = symbol x half x r1 bin x r6 bin (signed in the event's direction); control = cell bars with no FVG."""
    sg = 1 if side == 'bull' else -1
    F = F.copy()
    F['b1'] = pd.cut(sg * F['r1'], CB.R1_EDGES, labels=False); F['b6'] = pd.cut(sg * F['r6'], CB.R6_EDGES, labels=False)
    ev = F[F[side]].copy()
    ctl = F[~F['bull'] & ~F['bear']].copy()
    out = {}
    for h in HORIZ_B:
        col = 'fl_' + h if side == 'bull' else 'fh_' + h
        # touch at each grid distance for every control bar
        ext = ctl[col].to_numpy(); c0 = ctl['close'].to_numpy()
        T = (ext[:, None] <= c0[:, None] * (1 - D_GRID[None, :])) if side == 'bull' else (ext[:, None] >= c0[:, None] * (1 + D_GRID[None, :]))
        T = np.where(np.isnan(ext)[:, None], np.nan, T.astype(float))
        tdf = pd.DataFrame(T, columns=[f'g{i}' for i in range(len(D_GRID))])
        tdf[['symbol', 'half', 'b1', 'b6']] = ctl[['symbol', 'half', 'b1', 'b6']].to_numpy()
        cell = tdf.groupby(['symbol', 'half', 'b1', 'b6']).agg(['mean', 'count'])
        means = cell.xs('mean', axis=1, level=1); counts = cell.xs('count', axis=1, level=1)['g0']
        key = pd.MultiIndex.from_frame(ev[['symbol', 'half', 'b1', 'b6']])
        M = means.reindex(key).to_numpy(); C = counts.reindex(key).to_numpy()
        d = ev['d'].to_numpy()
        exp = np.array([np.interp(di, D_GRID, row) if np.all(np.isfinite(row)) else np.nan for di, row in zip(d, M)])
        exp[~(C >= 5)] = np.nan
        out[h] = exp
    return ev, out


def fvg_trade(F, p, sym, side, rng):
    """ICT entry: resting limit at the CE, _payoff limit mode; control = same-depth limit on one matched bar per event."""
    sg = 1 if side == 'bull' else -1
    F = F.copy()
    F['b1'] = pd.cut(sg * F['r1'], CB.R1_EDGES, labels=False); F['b6'] = pd.cut(sg * F['r6'], CB.R6_EDGES, labels=False)
    ev = F[F[side]].copy()
    ctl = F[~F['bull'] & ~F['bear'] & F['b1'].notna() & F['b6'].notna()]
    if len(ev) < 5:
        return None, None
    # one control bar per event from its cell (sampled; same relative depth)
    groups = {k: g.index.to_numpy() for k, g in ctl.groupby(['symbol', 'half', 'b1', 'b6'])}
    pick = []
    for _, r in ev.iterrows():
        g = groups.get((r['symbol'], r['half'], r['b1'], r['b6']))
        pick.append(rng.choice(g) if g is not None and len(g) >= 5 else -1)
    pick = np.array(pick); okc = pick >= 0
    cev = F.loc[pick[okc]].copy(); cev['d'] = ev['d'].to_numpy()[okc]
    prm = PayoffParams(wait_h=72, hold_h=72, stop_atr=2.0, tp_atr=6.0, fee_pct=FEE)
    pside = 'LONG' if side == 'bull' else 'SHORT'
    def run(df):
        f = pd.DataFrame(dict(timestamp=df['timestamp'].to_numpy(), price=df['close'].to_numpy(), atrPercent=df['atrPercent'].to_numpy(),
                              limit_px=(df['close'] * (1 - sg * df['d'])).to_numpy())).reset_index(drop=True)
        o, _ = simulate(f, p, symbol=sym, depth_atr=0.0, side=pside, anchor='bar_close', entry_mode='limit', params=prm)
        o['week'] = o['timestamp'] // WEEK; o['symbol'] = sym; o['period'] = CB.half_year(o['timestamp'].to_numpy())
        return o
    return run(ev), run(cev)


def fvg_report(ALL, label):
    print(f"\n  {label}")
    print(f"  {'side':<5}{'h':<5}{'n':>6}{'wks':>5}  {'CE touch':>9}{'full':>7}{'matched':>9}{'excess':>8} {'CI':<18}")
    res = {}
    for side in ('bull', 'bear'):
        for h in HORIZ_B:
            e = ALL[(ALL.side == side)].dropna(subset=[f'touch_{h}', f'exp_{h}'])
            if len(e) < 5:
                continue
            ex = e[f'touch_{h}'].astype(float) - e[f'exp_{h}']
            b = wk_boot_mean(ex.to_numpy(), e['week'].to_numpy())
            lo, hi = (np.percentile(b, [2.5, 97.5]) if b is not None else (np.nan, np.nan))
            print(f"  {side:<5}{h:<5}{len(e):>6}{e.week.nunique():>5}  {e[f'touch_{h}'].mean():>9.3f}{e[f'full_{h}'].mean():>7.3f}{e[f'exp_{h}'].mean():>9.3f}{ex.mean():>+8.3f} [{lo:+.3f}, {hi:+.3f}]")
            res[(side, h)] = dict(ex=ex.mean(), lo=lo, hi=hi)
    return res


def main():
    cme_only = '--cme-only' in sys.argv
    print('G1 - GAPS GET FILLED?  development < 2025-12-29; holdout opened only on a SUPPORTED cell')
    # ── G1a ──
    cme_all = {}
    for sym in ('BTCUSDT', 'ETHUSDT'):
        E = run_cme(sym); cme_all[sym] = E
        dev = E[E.ts < BOUNDARY]
        print(f"\n== G1a CME weekend gap, {sym} (spot proxy), development")
        o_all = cme_report(dev, f'{sym} all gaps', 0.0)
        o_big = cme_report(dev, f'{sym} material gaps', 0.5)
        v = cme_verdict(o_big)
        print(f"  VERDICT ({sym}, |gap| >= 0.5%, 7d, size-matched excess {o_big['7d']['ex']:+.3f} [{o_big['7d']['lo']:+.3f}, {o_big['7d']['hi']:+.3f}], fade mean {o_big['fade']['mean']:+.3f} / median {o_big['fade']['median']:+.3f}): {v}")
        yr = dev[dev.arm == 'weekend'].assign(year=pd.to_datetime(dev[dev.arm == 'weekend'].ts, unit='s').dt.year).groupby('year')['fill_7d'].agg(['mean', 'size'])
        print('  weekend 7d fill by year: ' + '  '.join(f"{y}: {r['mean']:.2f} ({int(r['size'])})" for y, r in yr.iterrows()))
        if v == 'SUPPORTED':
            hold = E[E.ts >= BOUNDARY]
            print('  HOLDOUT (opened once):'); cme_report(hold, f'{sym} holdout', 0.5)
    if cme_only:
        return
    # ── G1b ──
    print('\n== G1b fair-value gap, 24 symbols, 4H (CE touch vs a same-distance level on matched bars; limit trade at the CE)')
    syms = sorted(os.path.basename(x)[:-4] for x in os.listdir(PATH) if x.endswith('.csv'))
    rows, trades, ctrades = [], [], []
    rng = np.random.default_rng(SEED)
    for sym in syms:
        F, p = fvg_frame(sym)
        Fd = F[F.timestamp < BOUNDARY]
        for side in ('bull', 'bear'):
            ev, exp = matched_touch(Fd, side)
            ev = ev.assign(side=side, **{f'exp_{h}': exp[h] for h in HORIZ_B})
            rows.append(ev)
            t, c = fvg_trade(Fd, p, sym, side, rng)
            if t is not None:
                t['side'] = side; c['side'] = side; trades.append(t); ctrades.append(c)
        print(f'  {sym}: bull {int(Fd.bull.sum())} bear {int(Fd.bear.sum())}', file=sys.stderr, flush=True)
    ALL = pd.concat(rows, ignore_index=True)
    print(f"  events: {len(ALL):,} FVGs (bull {int((ALL.side == 'bull').sum()):,}, bear {int((ALL.side == 'bear').sum()):,}) on {ALL.symbol.nunique()} symbols, {ALL.week.nunique()} weeks; "
          f"median CE distance {ALL.d.median() * 100:.2f}% of price, median gap {((ALL.d - ALL.d_far).abs().median() * 200):.2f}%")
    res = fvg_report(ALL, 'CE touch rate vs matched same-distance level, development')
    T = pd.concat(trades, ignore_index=True); Cc = pd.concat(ctrades, ignore_index=True)
    print(f"\n  limit at the CE (wait 72h, hold 72h, 2 ATR stop, 6 ATR target), per opportunity, net of {FEE}%")
    tr = {}
    for side in ('bull', 'bear', 'both'):
        e = T if side == 'both' else T[T.side == side]; c = Cc if side == 'both' else Cc[Cc.side == side]
        (lo, hi), by = CB.wider(e, None, 'oppR'); (dlo, dhi), dby = CB.wider(e, c, 'oppR')
        pos, tot, _ = CB.periods_pos(e, 'oppR')
        print(f"  {side:<5} n {len(e):>6}  filled {e.filled.mean():.3f}  oppR {e.oppR.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] ({by})  half-yrs+ {pos}/{tot}"
              f"   control oppR {c.oppR.mean():+.4f}  FVG - control {e.oppR.mean() - c.oppR.mean():+.4f} [{dlo:+.4f}, {dhi:+.4f}] ({dby})")
        tr[side] = dict(mean=e.oppR.mean(), lo=lo, dlo=dlo, dmean=e.oppR.mean() - c.oppR.mean())
    verdicts = {}
    for side in ('bull', 'bear'):
        r = res.get((side, '72h')); t = tr[side]
        if r is None:
            continue
        if r['ex'] >= 0.05 and r['lo'] > 0 and t['mean'] > 0 and t['dlo'] > 0:
            verdicts[side] = 'SUPPORTED'
        elif r['hi'] < 0.02:
            verdicts[side] = 'NOT SUPPORTED'
        else:
            verdicts[side] = 'INCONCLUSIVE'
    print(f"\n  VERDICTS (FVG, 72h CE-touch excess + CE limit trade): {verdicts}")
    if 'SUPPORTED' in verdicts.values():
        print('  HOLDOUT would open here (SUPPORTED cell present) - see note.')
    else:
        print('  holdout not opened.')
    os.makedirs('flow_data', exist_ok=True)
    pd.concat(cme_all.values()).to_csv('flow_data/g1_cme_gaps.csv', index=False)
    ALL.drop(columns=[c for c in ALL.columns if c.startswith(('fl_', 'fh_'))]).to_csv('flow_data/g1_fvg_events.csv', index=False)
    T.to_pickle('flow_data/g1_fvg_trades.pkl'); Cc.to_pickle('flow_data/g1_fvg_control_trades.pkl')


if __name__ == '__main__':
    main()
