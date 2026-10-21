#!/usr/bin/env python3
"""Planted-signal test of the stock-replication method. Pre-declared in docs/research/planted-signal-test.md.

Does the method in stock_replication.py (imported, unchanged) say SUPPORTED to a real edge, and how often to nothing?
  1. placebo: random pool bars as events, n / weeks typical of real cells; single cells and 88-cell families (Holm, WRC)
  2. planted: the real price path after random signal bars bent by a drift of d ATR by the exit close, then the whole
     pipeline (ATR, simulator, pool, control cells, bootstrap, verdict) run on the bent series

Run:  python3 planted_signal_test.py [calib|placebo|family|planted|all] [--reps N]
"""
import sys, os, time
import numpy as np
import pandas as pd

import stock_replication as SR

OUT = 'flow_data/planted_signal'
NW = {100: 80, 300: 200, 800: 400}
SIZES = [0.0, 0.05, 0.10, 0.20, 0.30, 0.50, 0.75]
HS = (SR.H_CDL, SR.H_PAT)

# ── data, built once in the parent and inherited by forked workers ─────────────────────────────────────────────
D, LONG, _W = SR.load()
SYMS = LONG
FWD_H = (1, 5, 10, 20)


def pool_for(sym, b, start_ts=0):
    """Copy of the pool block of SR.per_symbol (minus the A1-only columns). Asserted equal to it below."""
    a = SR.wilder_atr(b); c = b['close'].to_numpy(float); ts = b['ts'].to_numpy(np.int64); n = len(c)
    r1 = np.full(n, np.nan); r6 = np.full(n, np.nan); r1[1:] = (c[1:] - c[:-1]) / a[1:]; r6[6:] = (c[6:] - c[:-6]) / a[6:]
    fwd = {H: np.r_[c[H:] / c[:-H] - 1, np.full(H, np.nan)] for H in FWD_H}
    valid = np.flatnonzero((ts >= start_ts) & (ts < SR.DEV_END) & (np.arange(n) >= 40))
    pool = pd.DataFrame(dict(symbol=sym, i=valid, ts=ts[valid], r1=r1[valid], r6=r6[valid]))
    for H in HS:
        for sd, nm in ((1, 'L'), (-1, 'S')): pool[f'{nm}{H}'] = SR.sim(b, a, valid, sd, H)
    for H in FWD_H: pool[f'f{H}'] = fwd[H][valid]
    return pool, a


ORIG = {s: pool_for(s, D[s]) for s in SYMS}
P0 = pd.concat([ORIG[s][0] for s in SYMS], ignore_index=True)
P0['week'] = P0.ts // SR.WEEK
WEEKS = np.array(sorted(P0.week.unique()))
ROW = {s: {int(i): k for k, i in enumerate(ORIG[s][0].i.to_numpy())} for s in SYMS}


def parity():
    """My pool == SR.per_symbol's pool; event oppR == pool column; a d=0 bend is the identity."""
    cols = ['i', 'ts', 'r1', 'r6', 'L5', 'S5', 'L20', 'S20', 'f5', 'f20']
    for s in SYMS:
        p, e, _ = SR.per_symbol(s, D[s], 0)
        q = ORIG[s][0]
        for c in cols:
            assert np.allclose(p[c].to_numpy(float), q[c].to_numpy(float), equal_nan=True, atol=0, rtol=0), (s, c)
    b, a = D[SYMS[0]], ORIG[SYMS[0]][1]
    ii = ORIG[SYMS[0]][0].i.to_numpy()[::7]
    assert np.allclose(SR.sim(b, a, ii, 1, 20), ORIG[SYMS[0]][0].L20.to_numpy()[::7], equal_nan=True, atol=0)
    bb = bend(SYMS[0], [(int(ii[3]), 1, 20, 0.0)])
    assert all(np.array_equal(bb[k].to_numpy(), D[SYMS[0]][k].to_numpy()) for k in ('open', 'high', 'low', 'close'))
    print(f'  parity: pool copy == SR.per_symbol on {len(SYMS)} symbols x {len(cols)} columns; event oppR == pool; d=0 bend is identity', flush=True)


# ── event drawing ─────────────────────────────────────────────────────────────────────────────────────────────
ELIG = {}
for H in HS:
    for sd, nm in ((1, 'L'), (-1, 'S')):
        ok = P0[f'{nm}{H}'].notna() & P0[f'f{H}'].notna()
        ELIG[(H, sd)] = P0[ok]
BYWEEK = {k: {w: g.index.to_numpy() for w, g in v.groupby('week')} for k, v in ELIG.items()}


def draw(rng, n, w, H, side, spacing=True):
    """n events in w distinct random weeks (each >= 1); random pool bar per event; optional same-symbol spacing H + 5."""
    bw = BYWEEK[(H, side)]; wk = np.array(sorted(bw))
    weeks = rng.choice(wk, w, replace=False); cnt = 1 + rng.multinomial(n - w, np.full(w, 1 / w))
    taken = {}; rows = []; gap = H + 5
    for wv, k in zip(weeks, cnt):
        cand = rng.permutation(bw[wv]); got = 0
        for r in cand:
            if got == k: break
            if spacing:
                s = P0.at[r, 'symbol']; i = P0.at[r, 'i']; lst = taken.setdefault(s, [])
                if any(abs(i - j) < gap for j in lst): continue
                lst.append(i)
            rows.append(r); got += 1
    return P0.loc[rows, ['symbol', 'i']].reset_index(drop=True)


def events_from(pools, ev, side, H):
    """Event rows exactly as SR.per_symbol builds them (oppR = sim at the bar = the pool column)."""
    nm = 'L' if side > 0 else 'S'; out = []
    for s, g in ev.groupby('symbol'):
        p = pools[s]; k = [ROW[s][int(i)] for i in g.i]
        q = p.iloc[k]
        out.append(pd.DataFrame(dict(symbol=s, i=q.i.to_numpy(), ts=q.ts.to_numpy(), r1=q.r1.to_numpy(), r6=q.r6.to_numpy(),
                                     side=side, H=H, oppR=q[f'{nm}{H}'].to_numpy(), f1=q.f1.to_numpy(), f5=q.f5.to_numpy(),
                                     f10=q.f10.to_numpy(), f20=q.f20.to_numpy())))
    E = pd.concat(out, ignore_index=True); E['cell'] = 'x'
    return E


# ── planting ──────────────────────────────────────────────────────────────────────────────────────────────────
def bend(sym, evs):
    """evs: list of (i, side, H, d). Bar i+k scaled by f_k: 1 at k=1, exp(s g (k-1)) to k=H, held after. g from ORIGINAL bars."""
    b = D[sym]; a = ORIG[sym][1]; c = b['close'].to_numpy(float); n = len(c); lf = np.zeros(n)
    for i, s, H, d in evs:
        if d == 0: continue
        g = d * a[i] / (c[i] * (H - 1))
        k = np.arange(2, H + 1); lf[i + k] += s * g * (k - 1); lf[i + H + 1:] += s * g * (H - 1)
    if not lf.any(): return b
    bb = b.copy(); f = np.exp(lf)
    for col in ('open', 'high', 'low', 'close'): bb[col] = b[col].to_numpy(float) * f
    return bb


def planted_rep(ev, side, H, d):
    """Bend every affected symbol, rebuild its pool, return (E_bent, P_bent, true paired delta per event)."""
    pools = {s: ORIG[s][0] for s in SYMS}; delta = []
    for s, g in ev.groupby('symbol'):
        bb = bend(s, [(int(i), side, H, d) for i in g.i])
        if bb is D[s]: delta.append(np.zeros(len(g))); continue
        p, a = pool_for(s, bb); pools[s] = p
        delta.append(SR.sim(bb, a, g.i.to_numpy(), side, H) - SR.sim(D[s], ORIG[s][1], g.i.to_numpy(), side, H))
    E = events_from(pools, ev, side, H)
    P = pd.concat([pools[s] for s in SYMS], ignore_index=True) if d != 0 else P0
    return E, P, np.concatenate(delta)


def verdict_row(E, P, Pclean=None):
    A = SR.attach(E, P); _, J = SR.judge(A, ['cell']); r = J.iloc[0].to_dict() if len(J) else dict(verdict='UNJUDGED')
    out = dict(verdict=r.get('verdict'), n=r.get('n'), weeks=r.get('weeks'), P=r.get('p'), lo=r.get('lo'), hi=r.get('hi'),
               ex_base=r.get('ex_base'), pval=r.get('pval'), exR=r.get('exR'), rlo=r.get('rlo'), rhi=r.get('rhi'),
               base=A.base.mean())
    if Pclean is not None:
        Ac = SR.attach(E, Pclean); out['exR_clean'] = (Ac.oppR - Ac.exp).mean()
    return out


# ── tasks ─────────────────────────────────────────────────────────────────────────────────────────────────────
def t_calib(args):
    H, side, ds, seed = args
    rng = np.random.default_rng(seed); ev = draw(rng, 4000, 600, H, side)
    res = []
    for d in ds:
        dl = []
        for s, g in ev.groupby('symbol'):
            bb = bend(s, [(int(i), side, H, d) for i in g.i]); a = SR.wilder_atr(bb)
            dl.append(SR.sim(bb, a, g.i.to_numpy(), side, H) - SR.sim(D[s], ORIG[s][1], g.i.to_numpy(), side, H))
        res.append((H, side, d, float(np.nanmean(np.concatenate(dl)))))
    return res


def t_placebo(args):
    H, side, n, rep = args
    rng = np.random.default_rng([1, H, side + 1, n, rep])
    ev = draw(rng, n, NW[n], H, side); E = events_from({s: ORIG[s][0] for s in SYMS}, ev, side, H)
    r = verdict_row(E, P0); r.update(H=H, side=side, n_target=n, rep=rep); return r


def t_planted(args):
    H, side, n, size, d, rep = args
    rng = np.random.default_rng([2, H, side + 1, n, rep])   # same events across sizes: paired detection curve
    ev = draw(rng, n, NW[n], H, side); E, P, dl = planted_rep(ev, side, H, d)
    r = verdict_row(E, P, Pclean=P0); r.update(H=H, side=side, n_target=n, size=size, d=d, rep=rep, true_delta=float(np.nanmean(dl)))
    return r


CELLS = pd.read_csv('flow_data/stock_replication_cells.csv')
KEYS = ['arm', 'pattern', 'side', 'context']


def t_family(rep):
    rng = np.random.default_rng([3, rep]); parts = []
    for _, c in CELLS.iterrows():
        H = SR.H_CDL if c.arm == 'C' else SR.H_PAT
        ev = draw(rng, int(c.n), int(c.weeks), H, int(c.side), spacing=False)
        E = events_from({s: ORIG[s][0] for s in SYMS}, ev, int(c.side), H)
        E['arm'] = c.arm; E['pattern'] = c.pattern; E['context'] = c.context; parts.append(E)
    E = SR.attach(pd.concat(parts, ignore_index=True).drop(columns='cell'), P0)
    out = {'rep': rep}; cells = []
    _, Jall = SR.judge(E, KEYS); out['n88_supported'] = int((Jall.verdict == 'SUPPORTED').sum())
    out['n88_notsup'] = int((Jall.verdict == 'NOT SUPPORTED').sum()); out['holm88_min'] = float(Jall.holm.min())
    V, pw = SR.wrc(E, Jall, KEYS); out.update(wrc88_best=V, wrc88_p=pw)
    for arm in ('A', 'B', 'C'):
        _, J = SR.judge(E[E.arm == arm], KEYS); V, pw = SR.wrc(E[E.arm == arm], J, KEYS)
        out[f'wrc{arm}_p'] = pw; out[f'wrc{arm}_best'] = V
        J = J.rename(columns={'holm': 'holm_arm'}).merge(Jall[KEYS + ['holm']].rename(columns={'holm': 'holm88'}), on=KEYS)
        J['rep'] = rep; cells.append(J)
    C = pd.concat(cells, ignore_index=True)
    sup = C.verdict == 'SUPPORTED'
    defs = {'a': sup & (C.exR >= 0.142) & (C.p >= 0.609), 'b': sup & (C.exR >= 0.142) & (C.ex_base >= 0.084), 'c': C.holm_arm <= 0.0056}
    for k, m in defs.items():
        out[f'any88_{k}'] = bool(m.any()); out[f'anyA_{k}'] = bool((m & (C.arm == 'A')).any())
    out['anyA_supported'] = bool((sup & (C.arm == 'A')).any()); out['nA_supported'] = int((sup & (C.arm == 'A')).sum())
    out['holmA_min'] = float(C[C.arm == 'A'].holm_arm.min())
    return out, C


def run(fn, tasks, procs=10):
    import multiprocessing as mp
    with mp.get_context("fork").Pool(procs) as pool:
        return pool.map(fn, tasks, chunksize=1)


def calibrate():
    ds = [0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0]
    tasks = [(H, sd, ds, 100 + k) for k, (H, sd) in enumerate([(h, s) for h in HS for s in (1, -1)])]
    res = [r for rr in run(t_calib, tasks, 4) for r in rr]
    C = pd.DataFrame(res, columns=['H', 'side', 'd', 'delta']); C.to_csv(f'{OUT}_calib.csv', index=False)
    print('  CALIBRATION (paired delta in R, 4,000 random spaced events, no control, no verdict)')
    print(C.pivot_table(index='d', columns=['H', 'side'], values='delta').round(4).to_string())
    return C


def d_for(C, H, side, size):
    if size == 0: return 0.0
    g = C[(C.H == H) & (C.side == side)].sort_values('d')
    x = np.r_[0.0, g.d.to_numpy()]; y = np.r_[0.0, g.delta.to_numpy()]
    assert np.all(np.diff(y) > 0), 'delta not monotone in d'
    assert size <= y[-1], f'size {size} beyond calibrated range {y[-1]:.3f}'
    return float(np.interp(size, y, x))


def t_diag(args):
    """POST-HOC DIAGNOSTIC (labelled, changes no verdict): where does the dilution come from? Same draw as t_planted."""
    H, side, n, size, d, rep = args
    rng = np.random.default_rng([2, H, side + 1, n, rep])
    ev = draw(rng, n, NW[n], H, side); E, P, dl = planted_rep(ev, side, H, d)
    out = dict(H=H, side=side, n_target=n, size=size, rep=rep, true_delta=float(np.nanmean(dl)))
    near_b = np.zeros(len(P), bool); near_a = np.zeros(len(P), bool); self_ = np.zeros(len(P), bool)
    Pi = P.i.to_numpy(); Ps = P.symbol.to_numpy()
    for s, g in ev.groupby('symbol'):
        m = Ps == s
        for i in g.i:
            near_b |= m & (Pi >= i - H) & (Pi < i); near_a |= m & (Pi > i) & (Pi <= i + H); self_ |= m & (Pi == i)
    for lab, keep in (('all', None), ('drop_self', ~self_), ('drop_before', ~near_b), ('drop_after', ~near_a), ('drop_all', ~(near_b | near_a | self_))):
        Q = P if keep is None else P[keep]
        A = SR.attach(E, Q); out[f'exR_{lab}'] = (A.oppR - A.exp).mean()
    A = SR.attach(E, P0); out['exR_clean'] = (A.oppR - A.exp).mean()
    return out


def report():
    L = []; pr = lambda *a: L.append(' '.join(str(x) for x in a))
    R = pd.read_csv(f'{OUT}_placebo.csv'); g = R.groupby(['H', 'side', 'n_target'])
    T = pd.DataFrame(dict(reps=g.size(), SUPPORTED=g.apply(lambda x: (x.verdict == 'SUPPORTED').mean()),
                          NOT_SUP=g.apply(lambda x: (x.verdict == 'NOT SUPPORTED').mean()), dir_leg=g.apply(lambda x: (x.lo > 0.55).mean()),
                          exR_lo_gt0=g.apply(lambda x: (x.rlo > 0).mean()), exR_hi_lt0=g.apply(lambda x: (x.rhi < 0).mean()),
                          dir_p_lt05=g.apply(lambda x: (x.pval < 0.05).mean()), mean_exR=g.exR.mean(), sd_exR=g.exR.std(),
                          ci_half_over_1p96=g.apply(lambda x: ((x.rhi - x.rlo) / 2 / 1.96).mean()), base=g.base.mean(), P=g.P.mean()))
    pr('1. PLACEBO single cells (random spaced pool bars; n events in w weeks: 100/80, 300/200, 800/400)'); pr(T.round(4).to_string())
    P = pd.read_csv(f'{OUT}_planted.csv'); g = P.groupby(['H', 'side', 'n_target', 'size'])
    T = pd.DataFrame(dict(reps=g.size(), d_atr=g.d.mean(), true=g.true_delta.mean(), SUPPORTED=g.apply(lambda x: (x.verdict == 'SUPPORTED').mean()),
                          dir_leg=g.apply(lambda x: (x.lo > 0.55).mean()), exR_leg=g.apply(lambda x: (x.rlo > 0).mean()),
                          NOT_SUP=g.apply(lambda x: (x.verdict == 'NOT SUPPORTED').mean()), meas_exR=g.exR.mean(), clean_exR=g.exR_clean.mean(),
                          ratio=g.apply(lambda x: x.exR.mean() / x.true_delta.mean() if x.true_delta.mean() > 0 else np.nan),
                          dir_lift=g.ex_base.mean(), P=g.P.mean()))
    pr('\n2. PLANTED edge (true = paired sim(bent) - sim(original); meas = pipeline excess R, pool rebuilt on bent series; clean = vs original cells)')
    pr(T.round(4).to_string())
    pr('\n   smallest planted edge (R) with SUPPORTED >= 80% (linear interpolation on the size grid; ">" = not reached by +0.75R)')
    for (H, sd, n), x in T.reset_index().groupby(['H', 'side', 'n_target']):
        x = x.sort_values('size'); y = x.SUPPORTED.to_numpy(); s_ = x['true'].to_numpy()
        k = np.flatnonzero(y >= 0.8)
        if not len(k): pr(f'   H={H} side={sd:+d} n={n}: > {s_[-1]:.2f}R (max rate {y.max():.2f})'); continue
        k = k[0]; v = s_[k] if k == 0 else s_[k - 1] + (0.8 - y[k - 1]) * (s_[k] - s_[k - 1]) / (y[k] - y[k - 1])
        pr(f'   H={H} side={sd:+d} n={n}: {v:.2f}R  (exR leg alone reaches 80% at ' + (lambda kk: f"{(s_[kk[0]-1] + (0.8 - x.exR_leg.to_numpy()[kk[0]-1]) * (s_[kk[0]] - s_[kk[0]-1]) / (x.exR_leg.to_numpy()[kk[0]] - x.exR_leg.to_numpy()[kk[0]-1])) if kk[0] > 0 else s_[kk[0]]:.2f}R" if len(kk) else '>0.75R')(np.flatnonzero(x.exR_leg.to_numpy() >= 0.8)) + ')')
    F = pd.read_csv(f'{OUT}_family.csv'); C = pd.read_csv(f'{OUT}_family_cells.csv.gz')
    pr(f'\n3. PLACEBO FAMILIES ({len(F)} x 88 cells matched to the real cells\' side / H / n / weeks; no spacing)')
    pr(f'   SUPPORTED cells per family: mean {F.n88_supported.mean():.2f}; P(>=1) {(F.n88_supported >= 1).mean():.3f}; P(>=2) {(F.n88_supported >= 2).mean():.3f}')
    pr(f'   NOT SUPPORTED cells per family: mean {F.n88_notsup.mean():.2f} (real run: 2)')
    pr(f'   arm-A family (14 cells): P(>=1 SUPPORTED) {F.anyA_supported.mean():.3f}; min Holm(A) <= 0.0056: {(F.holmA_min <= 0.0056).mean():.3f}')
    for k, lab in (('a', 'SUPPORTED, exR>=+0.142, P>=0.609'), ('b', 'SUPPORTED, exR>=+0.142, vs base>=+8.4pp'), ('c', 'Holm(arm) p<=0.0056')):
        pr(f'   as strong as broadening bottom [{lab}]: 88-cell {F[f"any88_{k}"].mean():.3f}   14-cell arm A {F[f"anyA_{k}"].mean():.3f}')
    for a_ in ('88', 'A', 'B', 'C'):
        pr(f'   WRC {a_}: P(p<=0.05) {(F[f"wrc{a_}_p"] <= 0.05).mean():.3f}; median p {F[f"wrc{a_}_p"].median():.2f}; best exR median {F[f"wrc{a_}_best"].median():+.3f}')
    pr(f'   real WRC p: A 0.408 -> placebo P(p<=0.408) {(F.wrcA_p <= 0.408).mean():.3f};  C 0.040 -> placebo P(p<=0.040) {(F.wrcC_p <= 0.040).mean():.3f};  B 0.18 -> {(F.wrcB_p <= 0.18).mean():.3f}')
    C['Hh'] = np.where(C.arm == 'C', 5, 20)
    g = C.groupby(['Hh', 'side']); pr('   per-cell rates in families (overlapping events allowed):')
    pr(pd.DataFrame(dict(cells=g.size(), SUPPORTED=g.apply(lambda x: (x.verdict == 'SUPPORTED').mean()), NOT_SUP=g.apply(lambda x: (x.verdict == 'NOT SUPPORTED').mean()),
                         exR_lo_gt0=g.apply(lambda x: (x.rlo > 0).mean()), exR_hi_lt0=g.apply(lambda x: (x.rhi < 0).mean()), dir_p_lt05=g.apply(lambda x: (x.pval < 0.05).mean()))).round(4).to_string())
    txt = '\n'.join(L); print(txt); open(f'{OUT}_report.txt', 'w').write(txt + '\n')


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    reps = int(sys.argv[sys.argv.index('--reps') + 1]) if '--reps' in sys.argv else 200
    print(f'PLANTED-SIGNAL TEST of stock_replication.py — long panel {len(SYMS)} stocks, {len(P0):,} pool bars, {len(WEEKS)} weeks', flush=True)
    if mode == 'report': report(); return
    parity()
    if mode in ('calib', 'all', 'planted'):
        C = calibrate() if mode != 'planted' or not os.path.exists(f'{OUT}_calib.csv') else pd.read_csv(f'{OUT}_calib.csv')
    if mode in ('placebo', 'all'):
        t = time.time(); tasks = [(H, sd, n, r) for H in HS for sd in (1, -1) for n in NW for r in range(reps)]
        R = pd.DataFrame(run(t_placebo, tasks)); R.to_csv(f'{OUT}_placebo.csv', index=False); print(f'  placebo {len(R)} cells, {time.time() - t:.0f}s', flush=True)
    if mode in ('planted', 'all'):
        t = time.time(); tasks = []
        for H in HS:
            rr = reps if H == SR.H_PAT else max(reps // 2, 1)
            for sd in (1, -1):
                for n in NW:
                    for sz in SIZES:
                        d = d_for(C, H, sd, sz)
                        tasks += [(H, sd, n, sz, d, r) for r in range(rr)]
        R = pd.DataFrame(run(t_planted, tasks)); R.to_csv(f'{OUT}_planted.csv', index=False); print(f'  planted {len(R)} cells, {time.time() - t:.0f}s', flush=True)
    if mode == 'diag':
        C = pd.read_csv(f'{OUT}_calib.csv'); tasks = [(20, 1, n, 0.30, d_for(C, 20, 1, 0.30), r) for n in (300, 800) for r in range(100)]
        R = pd.DataFrame(run(t_diag, tasks)); R.to_csv(f'{OUT}_diag.csv', index=False)
        print(R.groupby('n_target')[[c for c in R.columns if c.startswith('exR') or c == 'true_delta']].mean().round(4).to_string())
    if mode in ('family', 'all'):
        t = time.time(); res = run(t_family, list(range(reps)))
        F = pd.DataFrame([r[0] for r in res]); F.to_csv(f'{OUT}_family.csv', index=False)
        pd.concat([r[1] for r in res], ignore_index=True).to_csv(f'{OUT}_family_cells.csv.gz', index=False)
        print(f'  family {len(F)} families, {time.time() - t:.0f}s', flush=True)


if __name__ == '__main__':
    main()
