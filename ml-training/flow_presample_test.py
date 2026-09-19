#!/usr/bin/env python3
"""
Pre-sample test of the two flow leads (H3 post-liquidation recovery, H4 persistent selling at
|z| >= 0.5) on 2020-10-01 -> 2022-11-06, data no flow analysis has used.

Pre-declared in docs/research/flow-presample-h3-h4.md (committed before the data was downloaded).
Same construction as flow_direction_test.py — its functions are imported, not re-implemented.

Run:  python3 flow_presample_test.py            (venue-agreement check only, on SEEN data)
      python3 flow_presample_test.py --run      (adds the pre-sample test)
"""
import sys
import numpy as np
import pandas as pd
import flow_direction_test as T

PRE_T0 = pd.Timestamp('2020-06-01', tz='UTC')          # 90-day warm-up before the events
EV_LO = pd.Timestamp('2020-10-01', tz='UTC')
EV_HI = pd.Timestamp('2022-11-07', tz='UTC')           # every 72h outcome ends before 2022-11-10
SEEN_LO = pd.Timestamp('2023-02-08', tz='UTC')
SEEN_HI = T.DEV_END
SPEC = {'H3': 1.0, 'H4': 0.5}                          # flow threshold per hypothesis


def treated_flags(F, lo, hi):
    out = {}
    D = F[(F['t'] >= lo) & (F['t'] < hi)]
    for name, u in SPEC.items():
        ev, tr, cm, sign = T.hyp_sets(D, u)[name]
        out[name] = set(ev.loc[tr, 't'])
    return out


def agreement():
    """On SEEN data: do Binance-only / Binance+OKX spot flags match the three-venue flags?"""
    full = treated_flags(T.features(T.panel()), SEEN_LO, SEEN_HI)
    res = {}
    for lab, drop in (('Binance only', ('by', 'ok')), ('Binance + OKX', ('by',))):
        v = treated_flags(T.features(T.panel(drop=drop)), SEEN_LO, SEEN_HI)
        for name in SPEC:
            a, b = full[name], v[name]
            jac = len(a & b) / len(a | b) if (a | b) else float('nan')
            res[(lab, name)] = jac
            print(f"  {lab:<14} {name}: 3-venue treated {len(a):>3}, variant {len(b):>3}, shared {len(a & b):>3}"
                  f"  -> Jaccard {jac:.2f}  (share of 3-venue kept {len(a & b) / max(len(a), 1):.2f})")
    return res


def main():
    print("VENUE AGREEMENT on seen data 2023-02 -> 2025-08 (decides testability, before any result):")
    ag = agreement()
    testable = {n: all(ag[(lab, n)] >= 0.70 for lab in ('Binance only', 'Binance + OKX')) for n in SPEC}
    print("  testable on the pre-sample: " + ", ".join(f"{n} {'YES' if ok else 'NO'}" for n, ok in testable.items()))
    if '--run' not in sys.argv:
        return

    P = T.panel(t0=PRE_T0)
    F = T.features(P, start=PRE_T0)
    D = F[(F['t'] >= EV_LO) & (F['t'] < EV_HI)]
    print(f"\nPRE-SAMPLE {EV_LO.date()} -> {EV_HI.date()}: {len(D):,} hourly rows; "
          f"OKX present from {pd.to_datetime(P.index[P['buy_ok'].notna().argmax()], unit='ms').date()}")
    rows = {}
    for name, u in SPEC.items():
        if not testable[name]:
            print(f"  {name}: NOT TESTABLE (venue agreement < 0.70)"); continue
        ev, tr, cm, sign = T.hyp_sets(D, u)[name]
        print(f"  {name} (|z| >= {u}): onsets {len(ev)}, treated {int(tr.sum())}, comparison {int(cm.sum())}")
        for H in T.HOURS:
            ok = ev[f'y{H}'].notna()
            # p at its seed-MEDIAN over 20 bootstrap seeds: the first run's single-seed p (0.008)
            # sat inside its own Monte Carlo error of the Holm threshold and printed a false PASS.
            runs = []
            for seed in range(20):
                T.RNG = np.random.default_rng(1000 + seed)
                runs.append(T.contrast(ev[ok], tr[ok], cm[ok], H, sign))
            if runs[0] is None:
                rows[(name, H)] = None; continue
            r = dict(runs[0]); r['p'] = float(np.median([x['p'] for x in runs]))
            rows[(name, H)] = r
    ps = {k: v['p'] for k, v in rows.items() if v is not None}
    adj = dict(zip(ps, T.holm(list(ps.values())))) if ps else {}
    print(f"\n  {'hyp':<5}{'H':>4}{'β':>9}{'95% CI':>20}{'p':>8}{'p_holm':>8}{'n_t':>6}{'n_c':>6}")
    for k, v in rows.items():
        if v is None:
            print(f"  {k[0]:<5}{k[1]:>4}   too few events"); continue
        print(f"  {k[0]:<5}{k[1]:>4}{v['beta']:>+9.3f}  [{v['lo']:+.3f}, {v['hi']:+.3f}]{v['p']:>8.3f}{adj[k]:>8.3f}{v['n_t']:>6}{v['n_c']:>6}")
    for name in SPEC:
        r = [rows.get((name, H)) for H in T.HOURS]
        if not testable[name] or any(x is None for x in r):
            continue
        sign = +1 if name == 'H3' else -1
        right = [x['beta'] * sign > 0 for x in r]
        if any(adj[(name, H)] < 0.05 for H in T.HOURS) and all(right):
            v = 'SUPPORTED'
        elif not right[1] or sum(not x for x in right) >= 2:
            v = 'NOT SUPPORTED'
        else:
            v = 'INCONCLUSIVE'
        print(f"  VERDICT {name}: {v}  (predicted sign at 4h/24h/72h: {right})")


if __name__ == '__main__':
    main()
