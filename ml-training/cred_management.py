#!/usr/bin/env python3
"""
CryptoCred battery 2 — six trade-management rules vs HOLD, paired on the envelope's tradable entries.
Pre-declared in docs/research/cryptocred-battery.md (committed BEFORE this ran).

Run:  python3 cred_management.py
"""
import glob, os, sys
import numpy as np
import pandas as pd

from _payoff import simulate, locate, PayoffParams
import channel_breakout_test as CB
from flow_direction_test import holm

LV = CB.LV
FEAT, PATH = CB.FEAT, CB.PATH
HOLD_H, FEE = 72, 0.171
GEOMS = {'app': {'LONG': (4.0, 6.0), 'SHORT': (2.0, 3.0)}, '3R': {'LONG': (2.0, 6.0), 'SHORT': (2.0, 6.0)}}
PRIMARY = ['M1 time stop 12h', 'M2 TP at 90%', 'M3 interim level → BE', 'M4 trail swings, no target',
           'M5 stop on 4H close', 'M6 tracker 6h tighten']
SECONDARY = ['M1b time stop 4h', 'M1c time stop 24h', 'M2b TP at 80%', 'LIVE full (half-off+BE+tighten)']
WEEK, BAR = 7 * 86400, 0.02
N_BOOT = 10000


def swings_timed(p):
    """4H swings (LV.swings) with the epoch-second time each becomes known (close of the confirm bar)."""
    b = CB.to_4h(p)
    out = {True: [], False: []}
    ts = b['ts'].to_numpy(np.int64)
    for (r0, r1) in CB.runs(ts):
        h = b['high'].to_numpy(float)[r0:r1]; l = b['low'].to_numpy(float)[r0:r1]
        for pi, ci, px, isH in LV.swings(h, l):
            out[isH].append((ts[r0 + pi], ts[r0 + ci] + 14400, px))
    return {k: np.array(v, float).reshape(-1, 3) for k, v in out.items()}


def windows(f, p, side, st, tp):
    loc = locate(f, p, symbol='x', anchor='bar_close', span_h=HOLD_H, bar_hours=4)
    hi, lo, cl = (p[c].to_numpy(float) for c in ('high', 'low', 'close'))
    pts = p['ts'].to_numpy(np.int64)
    gi = loc.base[:, None] + np.arange(HOLD_H)[None, :]
    e, a = loc.entry_px, loc.atr
    sg = 1.0 if side == 'LONG' else -1.0
    risk = st * a
    W = dict(e=e, risk=risk, sg=sg, R=tp / st, t0=pts[loc.base], fts=loc.fts,
             H=hi[gi], L=lo[gi], C=cl[gi], fee=FEE / np.clip(loc.atr_pct * st, 0.05, None))
    W['fav'] = (W['H'] - e[:, None]) if sg > 0 else (e[:, None] - W['L'])          # price distance in favour
    W['adv'] = (e[:, None] - W['L']) if sg > 0 else (W['H'] - e[:, None])          # price distance against
    W['clr'] = sg * (W['C'] - e[:, None]) / risk[:, None]                          # close, in R
    return W


def first(mask, never=HOLD_H + 10):
    return np.where(mask.any(1), mask.argmax(1), never)


def hold(W):
    """Must equal _payoff.simulate (market, bar_close) exactly — asserted per symbol."""
    stop_px = W['e'] - W['sg'] * W['risk']; tgt_px = W['e'] + W['sg'] * W['R'] * W['risk']
    if W['sg'] > 0:
        si, qi = first(W['L'] <= stop_px[:, None]), first(W['H'] >= tgt_px[:, None])
    else:
        si, qi = first(W['H'] >= stop_px[:, None]), first(W['L'] <= tgt_px[:, None])
    never = HOLD_H + 10
    won = qi < si; lost = (si < never) & ~won
    r = np.where(won, W['R'], np.where(lost, -1.0, np.clip(W['clr'][:, -1], -1.0, W['R'])))
    return r, si, qi


def time_stop(W, r0, si, qi, T):
    mfe = W['fav'][:, :T].max(1) / W['risk']
    cut = (si >= T) & (qi >= T) & (mfe < 0.5)
    return np.where(cut, W['clr'][:, T - 1], r0)


def interim(W, r0, si, qi, sw_opp):
    """Stop to entry once an hourly close clears the nearest opposing swing between entry and target."""
    r = r0.copy(); never = HOLD_H + 10
    tgt = W['e'] + W['sg'] * W['R'] * W['risk']
    for i in range(len(r)):
        te = W['t0'][i]
        s = sw_opp[(sw_opp[:, 1] <= te) & (sw_opp[:, 0] >= te - 120 * 14400)]
        lvl = s[:, 2][(W['sg'] * (s[:, 2] - W['e'][i]) > 0) & (W['sg'] * (tgt[i] - s[:, 2]) > 0)]
        if not len(lvl):
            continue
        lv = lvl.min() if W['sg'] > 0 else lvl.max()
        crossed = W['sg'] * (W['C'][i] - lv) > 0
        kc = int(crossed.argmax()) if crossed.any() else never
        if kc >= min(si[i], qi[i]):
            continue
        back = (W['L'][i] <= W['e'][i]) if W['sg'] > 0 else (W['H'][i] >= W['e'][i])
        back[:kc + 1] = False
        bei = int(back.argmax()) if back.any() else never
        r[i] = W['R'] if qi[i] < bei else (0.0 if bei < never else float(np.clip(W['clr'][i, -1], 0.0, W['R'])))
    return r


def trail(W, sw_same):
    """No target; the stop ratchets to each new swing (low for LONG) confirmed after entry; 72h cap."""
    out = np.empty(len(W['e']))
    for i in range(len(out)):
        te = W['t0'][i]
        init = W['e'][i] - W['sg'] * W['risk'][i]
        stop = np.full(HOLD_H, init)
        s = sw_same[(sw_same[:, 1] > te) & (sw_same[:, 1] <= te + HOLD_H * 3600)]
        for conf, px in zip(s[:, 1], s[:, 2]):
            k0 = int((conf - te) // 3600)                       # live from the hour starting at the confirmation
            if k0 < HOLD_H:
                stop[k0:] = np.maximum(stop[k0:], px) if W['sg'] > 0 else np.minimum(stop[k0:], px)
        hit = (W['L'][i] <= stop) if W['sg'] > 0 else (W['H'][i] >= stop)
        if hit.any():
            k = int(hit.argmax()); out[i] = W['sg'] * (stop[k] - W['e'][i]) / W['risk'][i]
        else:
            out[i] = W['clr'][i, -1]
    return out


def close_stop(W, qi):
    k4 = np.zeros(HOLD_H, bool); k4[3::4] = True                  # hours that end a 4H bar
    sc = first((W['clr'] <= -1.0) & k4[None, :])
    never = HOLD_H + 10
    return np.where(qi < sc, W['R'], np.where(sc < never, W['clr'][np.arange(len(sc)), np.minimum(sc, HOLD_H - 1)],
                                              np.minimum(W['clr'][:, -1], W['R'])))


def tighten(W, qi, partial=None):
    """Tracker: from hour 6, while the best excursion so far is < 0.5R, the stop sits at 0.7R.
    partial=None → tighten only; partial=True → the full live rule (half off + BE at 1R, and tighten)."""
    k = np.arange(HOLD_H)[None, :]
    mfe = np.maximum.accumulate(W['fav'], axis=1) / W['risk'][:, None]
    lvl = np.where((k >= 6) & (mfe < 0.5), 0.7, 1.0)
    adv = W['adv'] / W['risk'][:, None]
    never = HOLD_H + 10
    si = first(adv >= lvl)
    r_stop = -lvl[np.arange(len(si)), np.minimum(si, HOLD_H - 1)]
    if partial is None:
        return np.where(qi < si, W['R'], np.where(si < never, r_stop, np.clip(W['clr'][:, -1], -1.0, W['R'])))
    bi = first(mfe >= 1.0)
    armed = (bi < si) & (bi < never)
    back = (adv >= 0) & (k > bi[:, None])
    bei = first(back)
    rest = np.where(qi < bei, W['R'], np.where(bei < never, 0.0, np.clip(W['clr'][:, -1], 0.0, W['R'])))
    rest = np.where(qi <= bi, W['R'], rest)
    managed = 0.5 * 1.0 + 0.5 * rest
    base = np.where(qi < si, W['R'], np.where(si < never, r_stop, np.clip(W['clr'][:, -1], -1.0, W['R'])))
    return np.where(armed, managed, base)


# ── bar-by-bar references for the new exits (asserted on a sample before anything is read) ──
def ref_trade(H, L, C, e, risk, sg, R, policy, extra=None):
    stop = e - sg * risk; tgt = e + sg * R * risk
    mfe = 0.0
    for k in range(HOLD_H):
        fav = (H[k] - e) if sg > 0 else (e - L[k]); adv_px = L[k] if sg > 0 else H[k]
        mfe = max(mfe, fav / risk)
        if policy == 'tighten':
            s_lvl = 0.7 if (k >= 6 and mfe < 0.5) else 1.0
            s_px = e - sg * s_lvl * risk
            if (adv_px <= s_px) if sg > 0 else (adv_px >= s_px): return -s_lvl
            if (H[k] >= tgt) if sg > 0 else (L[k] <= tgt): return R
            continue
        if policy == 'close_stop':
            if (H[k] >= tgt) if sg > 0 else (L[k] <= tgt): return R
            if k % 4 == 3 and sg * (C[k] - e) / risk <= -1.0: return sg * (C[k] - e) / risk
            continue
        if (adv_px <= stop) if sg > 0 else (adv_px >= stop): return -1.0
        if (H[k] >= tgt) if sg > 0 else (L[k] <= tgt): return R
        if policy == 'time' and k == extra - 1 and max(((H[:k + 1] - e) if sg > 0 else (e - L[:k + 1])).max(), 0) / risk < 0.5:
            return sg * (C[k] - e) / risk
    end = sg * (C[-1] - e) / risk
    return min(end, R) if policy == 'close_stop' else float(np.clip(end, -1.0, R))


def assert_refs(W):
    rng = np.random.default_rng(3)
    r0, si, qi = hold(W)
    got = {'time': time_stop(W, r0, si, qi, 12), 'tighten': tighten(W, qi), 'close_stop': close_stop(W, qi)}
    for i in rng.choice(len(r0), 800, replace=False):
        args = (W['H'][i], W['L'][i], W['C'][i], W['e'][i], W['risk'][i], W['sg'], W['R'])
        for pol, val in got.items():
            ref = ref_trade(*args, pol, 12)
            if abs(ref - val[i]) > 1e-9:
                sys.exit(f'REFERENCE MISMATCH {pol}: row {i} loop {ref:+.5f} vs vectorised {val[i]:+.5f}')


def p_two_sided(d, col):
    ps = []
    for by in ('week', 'symbol'):
        g = d.groupby(by)[col].agg(['sum', 'size'])
        s, n = g['sum'].to_numpy(), g['size'].to_numpy()
        idx = np.random.default_rng(29).integers(0, len(s), size=(N_BOOT, len(s)))
        m = s[idx].sum(1) / n[idx].sum(1)
        ps.append(min(1.0, 2 * min((m <= 0).mean(), (m >= 0).mean())))
    return max(ps)


def main():
    syms = sorted({os.path.basename(x)[:-4] for x in glob.glob(f'{FEAT}/*.csv')} &
                  {os.path.basename(x)[:-4] for x in glob.glob(f'{PATH}/*.csv')})
    env = pd.concat([pd.read_csv(f, usecols=['symbol', 'timestamp', 'maxAllowed', 'alignedDirection'])
                     for f in glob.glob('envelope_exports_ml/*.csv')], ignore_index=True)
    env = env[(env['maxAllowed'] != 'FLAT') & env['alignedDirection'].isin(['LONG', 'SHORT'])]
    tradable = {(s, d): set(g['timestamp']) for (s, d), g in env.groupby(['symbol', 'alignedDirection'])}
    rows, checked = [], False
    for s in syms:
        f = pd.read_csv(f'{FEAT}/{s}.csv', low_memory=False, usecols=['timestamp', 'price', 'atrPercent']).drop_duplicates('timestamp')
        p = pd.read_csv(f'{PATH}/{s}.csv').sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
        sw = swings_timed(p)
        for g, shape in GEOMS.items():
            for side in ('LONG', 'SHORT'):
                st, tp = shape[side]
                W = windows(f, p, side, st, tp)
                r0, si, qi = hold(W)
                ref, _ = simulate(f, p, symbol=s, depth_atr=0.0, side=side, anchor='bar_close', entry_mode='market',
                                  params=PayoffParams(wait_h=0, hold_h=HOLD_H, stop_atr=st, tp_atr=tp, fee_pct=FEE))
                if not np.allclose(r0 - W['fee'], ref['oppR'].to_numpy(), atol=1e-12, rtol=0):
                    sys.exit(f'PARITY FAILED: custom HOLD != _payoff ({s} {g} {side})')
                if not checked:
                    assert_refs(W); checked = True
                    print('startup checks: custom HOLD == _payoff exactly; time-stop / tighten / close-stop == bar-by-bar reference', flush=True)
                sg_ = W['sg']
                pol = {'HOLD': r0,
                       'M1 time stop 12h': time_stop(W, r0, si, qi, 12), 'M1b time stop 4h': time_stop(W, r0, si, qi, 4),
                       'M1c time stop 24h': time_stop(W, r0, si, qi, 24),
                       'M3 interim level → BE': interim(W, r0, si, qi, sw[sg_ > 0]),
                       'M4 trail swings, no target': trail(W, sw[sg_ < 0]),
                       'M5 stop on 4H close': close_stop(W, qi), 'M6 tracker 6h tighten': tighten(W, qi),
                       'LIVE full (half-off+BE+tighten)': tighten(W, qi, partial=True)}
                for tag, frac in (('M2 TP at 90%', 0.9), ('M2b TP at 80%', 0.8)):
                    o, _ = simulate(f, p, symbol=s, depth_atr=0.0, side=side, anchor='bar_close', entry_mode='market',
                                    params=PayoffParams(wait_h=0, hold_h=HOLD_H, stop_atr=st, tp_atr=tp * frac, fee_pct=FEE))
                    pol[tag] = o['oppR'].to_numpy() + W['fee']
                df = pd.DataFrame({k: v - W['fee'] for k, v in pol.items()})
                df['symbol'], df['timestamp'], df['geom'], df['side'] = s, W['fts'], g, side
                df['tradable'] = df['timestamp'].isin(tradable.get((s, side), set()))
                rows.append(df)
        print(f'  {s}', file=sys.stderr, flush=True)
    D = pd.concat(rows, ignore_index=True)
    D['week'] = D['timestamp'] // WEEK
    D['period'] = CB.half_year(D['timestamp'].to_numpy())

    res = []
    for g in GEOMS:
        for side in ('LONG', 'SHORT'):
            d = D[D['tradable'] & (D['geom'] == g) & (D['side'] == side)]
            for pol in PRIMARY + SECONDARY:
                dd = d.assign(delta=d[pol] - d['HOLD'])
                (lo, hi), by = CB.wider(dd, None, 'delta')
                pos, tot, _ = CB.periods_pos(dd, 'delta')
                res.append(dict(geom=g, side=side, pol=pol, n=len(d), hold=d['HOLD'].mean(), val=d[pol].mean(),
                                sd=d[pol].std(), sd0=d['HOLD'].std(), delta=dd['delta'].mean(), lo=lo, hi=hi, pos=pos, tot=tot,
                                p=p_two_sided(dd, 'delta') if (g == 'app' and pol in PRIMARY) else np.nan))
    R_ = pd.DataFrame(res)
    prim = R_[(R_['geom'] == 'app') & R_['pol'].isin(PRIMARY)]
    R_.loc[prim.index, 'holm'] = holm(prim['p'].to_numpy())
    print("\nBATTERY 2 — management vs HOLD, paired on the envelope's tradable entries, net R per trade")
    for g in GEOMS:
        for side in ('LONG', 'SHORT'):
            x = R_[(R_['geom'] == g) & (R_['side'] == side)]
            st, tp = GEOMS[g][side]
            print(f"\n  {side}  {g} geometry ({st:g} ATR stop, {tp/st:g}R)  n {int(x['n'].iloc[0]):,}  HOLD {x['hold'].iloc[0]:+.4f}  sd {x['sd0'].iloc[0]:.2f}"
                  f"   {'[PRIMARY]' if g == 'app' else '[secondary]'}")
            print(f"    {'policy':<34}{'net R':>9}{'sd':>6}{'Δ vs HOLD':>11}   95% CI (wider)        half-yrs Δ>0   holm   verdict")
            for r in x.itertuples():
                v = ('HURTS' if r.delta <= -BAR and r.hi < 0 and (r.tot - r.pos) / r.tot >= 0.7 else
                     'HELPS' if r.delta >= BAR and r.lo > 0 and r.pos / r.tot >= 0.7 else 'no material difference')
                if g == 'app' and r.pol in PRIMARY and not np.isnan(r.holm) and r.holm >= 0.05 and v != 'no material difference':
                    v += ' (fails Holm)'
                h = f"{r.holm:.3f}" if g == 'app' and r.pol in PRIMARY else '  -  '
                print(f"    {r.pol:<34}{r.val:>+9.4f}{r.sd:>6.2f}{r.delta:>+11.4f}   [{r.lo:+.4f}, {r.hi:+.4f}]   {r.pos:>3}/{r.tot:<9}{h:>6}   {v}")


if __name__ == '__main__':
    main()
