#!/usr/bin/env python3
"""
Does moving the stop to break-even at +1R help or hurt?

Pre-declared in docs/research/break-even-stop.md (committed BEFORE this ran). Payoff through
_payoff.simulate (module 1.2.0: be_trigger_r / be_partial).

Run:  python3 break_even_test.py
"""
import glob, os, subprocess, sys, types
import numpy as np
import pandas as pd

import _payoff as P
from _payoff import simulate, locate, PayoffParams
import channel_breakout_test as CB          # wider() / periods_pos() / half_year()

FEAT, PATH = 'csv_exports_v14', 'vision_backfill/klines_long'
HOLD = 72
GEOMS = {'app': {'LONG': (4.0, 6.0), 'SHORT': (2.0, 3.0)},        # PRIMARY: the shipped shape, 1.5R
         '3R':  {'LONG': (2.0, 6.0), 'SHORT': (2.0, 6.0)}}
POLICIES = {'A hold': dict(), 'B be@1R': dict(be_trigger_r=1.0), 'C live (half off + be)': dict(be_trigger_r=1.0, be_partial=0.5),
            'B be@0.5R': dict(be_trigger_r=0.5), 'B be@0.75R': dict(be_trigger_r=0.75), 'B be@1.25R': dict(be_trigger_r=1.25)}
BAR = 0.02
WEEK = 7 * 86400


def params(st, tp, **kw):
    return PayoffParams(wait_h=0, hold_h=HOLD, stop_atr=st, tp_atr=tp, **kw)


# ─────────────────────────────────────────────────────────────────────────────
# startup assertions
# ─────────────────────────────────────────────────────────────────────────────
def assert_unchanged_default(f, p):
    """be_trigger_r=None must reproduce module 1.1.0 (commit 540ea37) exactly."""
    src = subprocess.check_output(['git', 'show', '540ea37:ml-training/_payoff.py'], text=True)
    old = types.ModuleType('_payoff_v110'); old.__dict__['__name__'] = '_payoff_v110'
    sys.modules['_payoff_v110'] = old                      # dataclasses resolve their module by name
    exec(compile(src, '_payoff_v110', 'exec'), old.__dict__)
    for side in ('LONG', 'SHORT'):
        a, _ = old.simulate(f, p, symbol='BTCUSDT', depth_atr=0.0, side=side, anchor='bar_close', entry_mode='market',
                            params=old.PayoffParams(wait_h=0, hold_h=HOLD, stop_atr=2.0, tp_atr=3.0))
        b, _ = simulate(f, p, symbol='BTCUSDT', depth_atr=0.0, side=side, anchor='bar_close', entry_mode='market',
                        params=params(2.0, 3.0))
        if not (len(a) == len(b) and np.array_equal(a['oppR'].to_numpy(), b['oppR'].to_numpy())):
            sys.exit(f'PARITY FAILED: default path differs from module 1.1.0 ({side})')


def reference_loop(f, p, side, st, tp, be_r, part, sample):
    """Bar-by-bar reference for the break-even logic. Returns gross R for the sampled located rows."""
    loc = locate(f, p, symbol='x', anchor='bar_close', span_h=HOLD, bar_hours=4)
    hi, lo, cl = (p[c].to_numpy(float) for c in ('high', 'low', 'close'))
    sg = 1.0 if side == 'LONG' else -1.0
    R = tp / st
    out = {}
    for i in sample:
        b, e, a = loc.base[i], loc.entry_px[i], loc.atr[i]
        risk = st * a; stop = e - sg * risk; tgt = e + sg * tp * a; trig = e + sg * be_r * risk
        armed, arm_bar, res = False, -1, None
        for k in range(HOLD):
            h_, l_ = hi[b + k], lo[b + k]
            fav = h_ if sg > 0 else l_; adv = l_ if sg > 0 else h_
            hit = lambda px, lvl, up: (px >= lvl) if up else (px <= lvl)
            if armed and k > arm_bar:
                if hit(adv, e, sg < 0):   res = part * be_r; break                # break-even first on a tie
                if hit(fav, tgt, sg > 0): res = part * be_r + (1 - part) * R; break
            else:
                if hit(adv, stop, sg < 0): res = -1.0; break                     # a tie with the trigger goes to the stop
                if hit(fav, tgt, sg > 0): res = part * be_r + (1 - part) * R; break
                if not armed and hit(fav, trig, sg > 0): armed, arm_bar = True, k
        if res is None:
            to_r = sg * (cl[b + HOLD - 1] - e) / risk
            res = (part * be_r + (1 - part) * np.clip(to_r, 0.0, R)) if armed else float(np.clip(to_r, -1.0, R))
        out[i] = res
    return out


def assert_reference(f, p):
    rng = np.random.default_rng(5)
    for side in ('LONG', 'SHORT'):
        for (st, tp, be_r, part) in ((2.0, 3.0, 1.0, 0.0), (2.0, 6.0, 1.0, 0.5), (4.0, 6.0, 0.5, 0.0)):
            o, _ = simulate(f, p, symbol='x', depth_atr=0.0, side=side, anchor='bar_close', entry_mode='market',
                            params=params(st, tp, be_trigger_r=be_r, be_partial=part))
            fee_r = 0.171 / np.clip(o['atrPct'].to_numpy(float) * st, 0.05, None)
            gross = o['oppR'].to_numpy() + fee_r
            sample = rng.choice(len(o), 1500, replace=False)
            ref = reference_loop(f, p, side, st, tp, be_r, part, sample)
            bad = [i for i in sample if abs(ref[i] - gross[i]) > 1e-9]
            if bad:
                i = bad[0]
                sys.exit(f'REFERENCE MISMATCH {side} st={st} tp={tp} be={be_r} part={part}: {len(bad)}/1500, e.g. row {i}: loop {ref[i]:+.4f} vs vectorised {gross[i]:+.4f}')
    print('  break-even logic: vectorised == bar-by-bar reference on 9,000 sampled rows (6 configurations)', flush=True)


# ─────────────────────────────────────────────────────────────────────────────
def main():
    syms = sorted({os.path.basename(x)[:-4] for x in glob.glob(f'{FEAT}/*.csv')} &
                  {os.path.basename(x)[:-4] for x in glob.glob(f'{PATH}/*.csv')})
    env = pd.concat([pd.read_csv(f, usecols=['symbol', 'timestamp', 'maxAllowed', 'alignedDirection'])
                     for f in glob.glob('envelope_exports_ml/*.csv')], ignore_index=True)
    env = env[(env['maxAllowed'] != 'FLAT') & env['alignedDirection'].isin(['LONG', 'SHORT'])]
    tradable = {(s, d): set(g['timestamp']) for (s, d), g in env.groupby(['symbol', 'alignedDirection'])}

    print('startup checks:')
    f0 = pd.read_csv(f'{FEAT}/BTCUSDT.csv', low_memory=False, usecols=['timestamp', 'price', 'atrPercent']).drop_duplicates('timestamp')
    p0 = pd.read_csv(f'{PATH}/BTCUSDT.csv').sort_values('ts').reset_index(drop=True)
    assert_unchanged_default(f0, p0)
    print('  be_trigger_r=None reproduces module 1.1.0 exactly', flush=True)
    assert_reference(f0, p0)

    rows = []
    for s in syms:
        f = pd.read_csv(f'{FEAT}/{s}.csv', low_memory=False, usecols=['timestamp', 'price', 'atrPercent']).drop_duplicates('timestamp')
        p = pd.read_csv(f'{PATH}/{s}.csv').sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
        for g, shape in GEOMS.items():
            for side in ('LONG', 'SHORT'):
                st, tp = shape[side]
                base = None
                for pol, kw in POLICIES.items():
                    if kw.get('be_trigger_r', 0) >= tp / st:
                        continue
                    o, _ = simulate(f, p, symbol=s, depth_atr=0.0, side=side, anchor='bar_close', entry_mode='market',
                                    params=params(st, tp, **kw))
                    if base is None:
                        base = o[['symbol', 'timestamp']].copy()
                        base['fee'] = 0.171 / np.clip(o['atrPct'].to_numpy(float) * st, 0.05, None)
                        base['geom'], base['side'] = g, side
                        base['tradable'] = base['timestamp'].isin(tradable.get((s, side), set()))
                    base[pol] = o['oppR'].to_numpy()
                    if pol == 'B be@1R':
                        base['armed'] = o['armed'].to_numpy(); base['be_exit'] = o['be_exit'].to_numpy()
                rows.append(base)
        print(f'  {s}', file=sys.stderr, flush=True)
    D = pd.concat(rows, ignore_index=True)
    D['week'] = D['timestamp'] // WEEK
    D['period'] = CB.half_year(D['timestamp'].to_numpy())

    for pop, mask in (('TRADABLE (envelope allows a trade in this direction) — PRIMARY population', D['tradable']),
                      ('ALL BARS — secondary population', np.ones(len(D), bool))):
        for g in GEOMS:
            for side in ('LONG', 'SHORT'):
                d = D[mask & (D['geom'] == g) & (D['side'] == side)]
                st, tp = GEOMS[g][side]
                tag = 'PRIMARY' if (g == 'app' and pop.startswith('TRAD')) else 'secondary'
                print(f"\n{'='*104}\n{pop}\n{side}  stop {st:g} ATR / target {tp:g} ATR ({tp/st:g}R), 72h, net of 0.171%   [{tag}]   n {len(d):,}\n{'='*104}")
                print(f"  {'policy':<26}{'net R':>9}{'sd':>7}{'win %':>8}{'Δ vs hold':>11}   95% CI (wider)         half-yrs Δ>0   verdict")
                a = d['A hold']
                for pol in POLICIES:
                    if pol not in d or d[pol].isna().all():
                        continue
                    x = d[pol]; gross = x + d['fee']
                    line = f"  {pol:<26}{x.mean():>+9.4f}{x.std():>7.2f}{(gross > 0).mean()*100:>8.1f}"
                    if pol != 'A hold':
                        dd = d.assign(delta=x - a)
                        (lo, hi), by = CB.wider(dd, None, 'delta')
                        pos, tot, _ = CB.periods_pos(dd, 'delta')
                        m = dd['delta'].mean()
                        v = ('HURTS' if m <= -BAR and hi < 0 and (tot - pos) / tot >= 0.7 else
                             'HELPS' if m >= BAR and lo > 0 and pos / tot >= 0.7 else 'no material difference')
                        line += f"{m:>+11.4f}   [{lo:+.4f}, {hi:+.4f}] by {by:<7}{pos:>4}/{tot:<8} {v}"
                    print(line)
                be = d[d['be_exit'] == 1]
                a_gross = (be['A hold'] + be['fee']).round(6)
                R = tp / st
                print(f"  reached +1R before the stop: {d['armed'].mean()*100:.1f}% of trades; of those, came back to entry before the target: "
                      f"{len(be)/max(d['armed'].sum(),1)*100:.1f}%")
                print(f"  of those break-even exits, HOLD went on to: TARGET {np.isclose(a_gross, R).mean()*100:.1f}% (the 'graveyard') · "
                      f"FULL STOP {np.isclose(a_gross, -1).mean()*100:.1f}% (the save) · timed out {(~np.isclose(a_gross, R) & ~np.isclose(a_gross, -1)).mean()*100:.1f}% "
                      f"(mean {a_gross[~np.isclose(a_gross, R) & ~np.isclose(a_gross, -1)].mean():+.2f}R) → HOLD's mean on these trades {a_gross.mean():+.3f}R vs 0")


if __name__ == '__main__':
    main()
