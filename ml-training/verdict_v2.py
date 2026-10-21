#!/usr/bin/env python3
"""Verdict rule v2 — pre-declared in docs/research/verdict-rule-v2.md (3e10369), amendments A1-A10 there.

  SUPPORTED     : delta CI lo > +0.05 AND exR CI lo > 0 AND Holm-adjusted one-sided p(mean exR <= 0) < 0.05
  NOT SUPPORTED : delta CI hi < +0.05 AND exR CI hi < +0.02R
  delta = P(correct) - base per event; exR against a take-all control FORWARD-purged of every bar of the same symbol in
  [i_e, i_e + H] for every event of the cell (never before an event). Non-supported cells report MDE80 = 2.80 se / ratio.

Imports stock_replication.py, planted_signal_test.py and cleanroom_stock/ unchanged; writes only flow_data/verdict_v2_* and
flow_data/cleanroom_v2_*.

Run:  python3 verdict_v2.py calibrate      (placebo, planted, 400 families under v2; pass check)
      python3 verdict_v2.py apply          (only if calibration passed: original + clean-room detectors, v1 vs v2)
"""
import sys, os, json, time, pickle
import numpy as np
import pandas as pd
import multiprocessing as mp
import stock_replication as SR
import planted_signal_test as PST
from rally_precursors import wk_boot_mean
import _canon_common as CC

CB = SR.CB
OUT = 'flow_data/'
DBAR = 0.05
HS = (SR.H_CDL, SR.H_PAT)
SYMC = {s: k for k, s in enumerate(sorted(PST.D))}


# ── control tables, original pipeline ─────────────────────────────────────────────────────────────────────────
def half_code(ts):
    d = pd.to_datetime(np.asarray(ts, np.int64), unit='s')
    return (d.year.to_numpy() * 2 + (d.month.to_numpy() > 6)).astype(np.int64) - 4000


def bkey(sym, half, r1, r6, sd):
    b1 = pd.cut(sd * np.asarray(r1, float), CB.R1_EDGES, labels=False); b6 = pd.cut(sd * np.asarray(r6, float), CB.R6_EDGES, labels=False)
    b1 = np.asarray(b1, float); b6 = np.asarray(b6, float); ok = np.isfinite(b1) & np.isfinite(b6)
    k = ((sym * 128 + half) * 8 + np.nan_to_num(b1).astype(np.int64)) * 8 + np.nan_to_num(b6).astype(np.int64)
    return np.where(ok, k, -1)


class OrigTables:
    """Group sums of the take-all pool by symbol x half-year x r1 x r6 (SR.attach's cell), with subtraction for a purge."""
    def __init__(self, P):
        self.P = P; self.sym = P.symbol.map(SYMC).to_numpy(np.int64); self.half = half_code(P.ts)
        self.id = self.sym * 10 ** 6 + P.i.to_numpy(np.int64); self._t = {}; self._b = {}

    def tab(self, sd, H):
        if (sd, H) not in self._t:
            k = bkey(self.sym, self.half, self.P.r1, self.P.r6, sd); R = self.P[f"{'L' if sd > 0 else 'S'}{H}"].to_numpy(float)
            v = k >= 0; uk, inv = np.unique(k[v], return_inverse=True); pos = np.full(len(k), -1); pos[v] = inv
            fin = np.isfinite(R)
            size = np.bincount(pos[v], minlength=len(uk)).astype(float)
            cnt = np.bincount(pos[v & fin], minlength=len(uk)).astype(float); sm = np.bincount(pos[v & fin], weights=R[v & fin], minlength=len(uk))
            self._t[(sd, H)] = (uk, pos, R, size, cnt, sm)
        return self._t[(sd, H)]

    def exp(self, E, sd, H, purge_ids=None):
        uk, pos, R, size, cnt, sm = self.tab(sd, H)
        ek = bkey(E.symbol.map(SYMC).to_numpy(np.int64), half_code(E.ts), E.r1, E.r6, sd)
        j = np.searchsorted(uk, ek); j = np.minimum(j, len(uk) - 1); hit = (ek >= 0) & (uk[j] == ek)
        if purge_ids is not None and len(purge_ids):
            m = np.isin(self.id, purge_ids) & (pos >= 0); size = size.copy(); cnt = cnt.copy(); sm = sm.copy()
            np.subtract.at(size, pos[m], 1.0); f = m & np.isfinite(R)
            np.subtract.at(cnt, pos[f], 1.0); np.subtract.at(sm, pos[f], R[f])
        with np.errstate(invalid='ignore', divide='ignore'):
            mean = np.where((size >= 5) & (cnt > 0), sm / cnt, np.nan)
        return np.where(hit, mean[j], np.nan)

    def base(self, E, sd, H):
        if (sd, H) not in self._b:
            f = self.P[f'f{H}'].to_numpy(float); ok = np.where(np.isfinite(f), (sd * f > 0).astype(float), np.nan)
            k = self.sym * 128 + self.half; g = pd.Series(ok).groupby(k).mean(); self._b[(sd, H)] = g
        g = self._b[(sd, H)]
        return g.reindex(E.symbol.map(SYMC).to_numpy(np.int64) * 128 + half_code(E.ts)).to_numpy()


def purge_ids(E, H):
    """Forward window [i_e, i_e + H] of every event, same symbol. Never before an event."""
    s = E.symbol.map(SYMC).to_numpy(np.int64) * 10 ** 6 + E.i.to_numpy(np.int64)
    return np.unique((s[:, None] + np.arange(H + 1)[None, :]).ravel())


def attach_orig(E, T, cellcols):
    """E: SR-style events (symbol, i, ts, r1, r6, side, H, oppR, f5, f20 + cellcols). Adds v1 exp/exR, v2 exp2/exR2, base."""
    E = E.copy(); E['week'] = E.ts // SR.WEEK
    E['exp'] = np.nan; E['exp2'] = np.nan; E['base'] = np.nan
    for (sd, H), g in E.groupby(['side', 'H']):
        sd, H = int(sd), int(H)
        E.loc[g.index, 'exp'] = T.exp(g, sd, H); E.loc[g.index, 'base'] = T.base(g, sd, H)
        for _, c in g.groupby(cellcols, dropna=False):
            E.loc[c.index, 'exp2'] = T.exp(c, sd, H, purge_ids(c, H))
    E['exR'] = E.oppR - E.exp; E['exR2'] = E.oppR - E.exp2
    E['fH'] = np.where(E.H == SR.H_CDL, E.f5, E.f20); E['correct'] = (np.sign(E.fH) == E.side).astype(float).where(E.fH.notna())
    return E


# ── v2 judge (generic over the bootstrap) ─────────────────────────────────────────────────────────────────────
def boot_orig(x, w, seed):
    b = wk_boot_mean(np.asarray(x, float), np.asarray(w), seed=seed); return b


ORIG_BOOT = dict(fn=boot_orig, B=5000, ci_seed=0, p_seeds=range(20))


def judge_v2(E, keys, boot=ORIG_BOOT, exr='exR2', ratio=None, hold_of=None, with_v1=False):
    rows = []; fn, B = boot['fn'], boot['B']
    for k, g in E.groupby(keys):
        k = k if isinstance(k, tuple) else (k,)
        g = g.dropna(subset=['correct', 'base']); gg = g.dropna(subset=[exr])
        r = dict(zip(keys, k)); r.update(n=len(g), weeks=int(g.week.nunique())); r['judged'] = r['n'] >= 50 and r['weeks'] >= 30
        if r['judged'] and gg.week.nunique() >= 5:
            d = (g.correct - g.base).to_numpy(); bd = fn(d, g.week.to_numpy(), boot['ci_seed'])
            be = fn(gg[exr].to_numpy(), gg.week.to_numpy(), boot['ci_seed'])
            ps = [max(float((fn(gg[exr].to_numpy(), gg.week.to_numpy(), s) <= 0).mean()), 1.0 / B) for s in boot['p_seeds']]
            r.update(P=g.correct.mean(), base=g.base.mean(), delta=d.mean(), dlo=np.percentile(bd, 2.5), dhi=np.percentile(bd, 97.5),
                     exR=gg[exr].mean(), rlo=np.percentile(be, 2.5), rhi=np.percentile(be, 97.5), se=float(be.std(ddof=1)),
                     p=float(np.median(ps)), n_exR=len(gg))
            if with_v1:
                bp = fn(g.correct.to_numpy(), g.week.to_numpy(), boot['ci_seed']); g1 = g.dropna(subset=['exR'])
                b1 = fn(g1.exR.to_numpy(), g1.week.to_numpy(), boot['ci_seed'])
                r.update(Plo=np.percentile(bp, 2.5), Phi=np.percentile(bp, 97.5), exR_v1=g1.exR.mean(), rlo_v1=np.percentile(b1, 2.5), rhi_v1=np.percentile(b1, 97.5))
        else:
            r['judged'] = False
        rows.append(r)
    R = pd.DataFrame(rows); J = R[R.judged].copy()
    if len(J):
        J['holm'] = CC.holm(J.p.to_numpy())
        sup = (J.dlo > DBAR) & (J.rlo > 0) & (J.holm < 0.05); ns = (J.dhi < DBAR) & (J.rhi < 0.02)
        J['verdict'] = np.where(sup, 'SUPPORTED', np.where(ns, 'NOT SUPPORTED', 'INCONCLUSIVE'))
        if with_v1:
            J['verdict_v1'] = np.where((J.Plo > 0.55) & (J.rlo_v1 > 0), 'SUPPORTED', np.where((J.Phi < 0.55) & (J.rhi_v1 < 0.02), 'NOT SUPPORTED', 'INCONCLUSIVE'))
        if ratio is not None:
            h = J.apply(hold_of, axis=1) if hold_of else pd.Series(SR.H_PAT, index=J.index)
            J['MDE80'] = np.where(J.verdict != 'SUPPORTED', 2.80 * J.se / h.map(ratio).to_numpy(), np.nan)
    return R, J


# ── calibration (original machinery, planted-signal-test draws) ────────────────────────────────────────────────
T0 = OrigTables(PST.P0)
ORIGP = {s: PST.ORIG[s][0] for s in PST.SYMS}


def one_cell(E, T):
    A = attach_orig(E, T, ['cell']); _, J = judge_v2(A, ['cell'])
    r = J.iloc[0].to_dict() if len(J) else dict(verdict='UNJUDGED')
    keep = ('verdict', 'n', 'weeks', 'P', 'base', 'delta', 'dlo', 'dhi', 'exR', 'rlo', 'rhi', 'se', 'p', 'holm')
    out = {k: r.get(k) for k in keep}; out['exR_v1'] = (A.oppR - A.exp).mean(); return out


def t_placebo(a):
    H, sd, n, rep = a; rng = np.random.default_rng([1, H, sd + 1, n, rep])
    ev = PST.draw(rng, n, PST.NW[n], H, sd); E = PST.events_from(ORIGP, ev, sd, H)
    r = one_cell(E, T0); r.update(H=H, side=sd, n_target=n, rep=rep); return r


def t_planted(a):
    H, sd, n, size, d, rep = a; rng = np.random.default_rng([2, H, sd + 1, n, rep])
    ev = PST.draw(rng, n, PST.NW[n], H, sd); E, P, dl = PST.planted_rep(ev, sd, H, d)
    T = T0 if d == 0 else OrigTables(P)
    r = one_cell(E, T); r.update(H=H, side=sd, n_target=n, size=size, d=d, rep=rep, true_delta=float(np.nanmean(dl))); return r


KEYS = ['arm', 'pattern', 'side', 'context']


def t_family(rep):
    rng = np.random.default_rng([3, rep]); parts = []
    for _, c in PST.CELLS.iterrows():
        H = SR.H_CDL if c.arm == 'C' else SR.H_PAT
        ev = PST.draw(rng, int(c.n), int(c.weeks), H, int(c.side), spacing=False)
        E = PST.events_from(ORIGP, ev, int(c.side), H); E['arm'] = c.arm; E['pattern'] = c.pattern; E['context'] = c.context
        parts.append(E.drop(columns='cell'))
    E = attach_orig(pd.concat(parts, ignore_index=True), T0, KEYS)
    out = dict(rep=rep); cells = []
    for arm in ('A', 'B', 'C'):
        _, J = judge_v2(E[E.arm == arm], KEYS); J['rep'] = rep; cells.append(J)
        Ew = E[E.arm == arm].copy(); Ew['exR'] = Ew['exR2']
        out[f'wrc{arm}_p'] = SR.wrc(Ew, J, KEYS)[1]
        out[f'sup{arm}'] = int((J.verdict == 'SUPPORTED').sum()); out[f'ns{arm}'] = int((J.verdict == 'NOT SUPPORTED').sum())
    C = pd.concat(cells, ignore_index=True); Ew = E.copy(); Ew['exR'] = Ew['exR2']
    out['wrc88_p'] = SR.wrc(Ew, C, KEYS)[1]; out['sup88'] = int((C.verdict == 'SUPPORTED').sum())
    return out, C


def run(fn, tasks, procs=10):
    with mp.get_context('fork').Pool(procs) as pool:
        return pool.map(fn, tasks, chunksize=1)


def interp80(s, y):
    k = np.flatnonzero(y >= 0.8)
    if not len(k): return np.nan
    k = k[0]; return s[k] if k == 0 else s[k - 1] + (0.8 - y[k - 1]) * (s[k] - s[k - 1]) / (y[k] - y[k - 1])


def calibrate(reps=200, fam=400):
    L = []; pr = lambda *a: (print(*a, flush=True), L.append(' '.join(str(x) for x in a)))
    pr('VERDICT RULE v2 — CALIBRATION (original pipeline, long panel, planted-signal-test draws)')
    t = time.time(); tasks = [(H, sd, n, r) for H in HS for sd in (1, -1) for n in PST.NW for r in range(reps)]
    Pl = pd.DataFrame(run(t_placebo, tasks)); Pl.to_csv(OUT + 'verdict_v2_placebo.csv', index=False); pr(f'  placebo {len(Pl)} cells {time.time() - t:.0f}s')
    C = pd.read_csv(OUT + 'planted_signal_calib.csv'); t = time.time(); tasks = []
    for H in HS:
        rr = reps if H == SR.H_PAT else max(reps // 2, 1)
        for sd in (1, -1):
            for n in PST.NW:
                for sz in PST.SIZES: tasks += [(H, sd, n, sz, PST.d_for(C, H, sd, sz), r) for r in range(rr)]
    Pt = pd.DataFrame(run(t_planted, tasks)); Pt.to_csv(OUT + 'verdict_v2_planted.csv', index=False); pr(f'  planted {len(Pt)} cells {time.time() - t:.0f}s')
    t = time.time(); res = run(t_family, list(range(fam)))
    F = pd.DataFrame([r[0] for r in res]); F.to_csv(OUT + 'verdict_v2_family.csv', index=False)
    pd.concat([r[1] for r in res], ignore_index=True).to_csv(OUT + 'verdict_v2_family_cells.csv.gz', index=False); pr(f'  families {len(F)} {time.time() - t:.0f}s')
    summarize(pr)
    open(OUT + 'verdict_v2_calibration.txt', 'w').write('\n'.join(L) + '\n')


def summarize(pr):
    Pl = pd.read_csv(OUT + 'verdict_v2_placebo.csv'); Pt = pd.read_csv(OUT + 'verdict_v2_planted.csv'); F = pd.read_csv(OUT + 'verdict_v2_family.csv')
    g = Pl.groupby(['H', 'side', 'n_target'])
    T = pd.DataFrame(dict(reps=g.size(), SUPPORTED=g.apply(lambda x: (x.verdict == 'SUPPORTED').mean()), NOT_SUP=g.apply(lambda x: (x.verdict == 'NOT SUPPORTED').mean()),
                          delta_leg=g.apply(lambda x: (x.dlo > DBAR).mean()), exR_lo_gt0=g.apply(lambda x: (x.rlo > 0).mean()), holm_lt05=g.apply(lambda x: (x.holm < 0.05).mean()),
                          mean_exR2=g.exR.mean(), mean_exR_v1=g.exR_v1.mean()))
    pr('\n1. PLACEBO single cells under v2'); pr(T.round(4).to_string())
    g = Pt.groupby(['H', 'side', 'n_target', 'size'])
    U = pd.DataFrame(dict(reps=g.size(), true=g.true_delta.mean(), SUPPORTED=g.apply(lambda x: (x.verdict == 'SUPPORTED').mean()),
                          delta_leg=g.apply(lambda x: (x.dlo > DBAR).mean()), exR_leg=g.apply(lambda x: ((x.rlo > 0) & (x.holm < 0.05)).mean()),
                          NOT_SUP=g.apply(lambda x: (x.verdict == 'NOT SUPPORTED').mean()), meas_v2=g.exR.mean(), meas_v1=g.exR_v1.mean()))
    U['ratio_v2'] = U.meas_v2 / U['true']; U['ratio_v1'] = U.meas_v1 / U['true']
    pr('\n2. PLANTED under v2'); pr(U.round(4).to_string())
    big = Pt[Pt['size'] >= 0.20]; rat = {}
    pr('\n   bias ratio (sum measured / sum true, planted sizes >= +0.20R)')
    for (H, sd), x in big.groupby(['H', 'side']):
        r2 = x.exR.sum() / x.true_delta.sum(); r1 = x.exR_v1.sum() / x.true_delta.sum(); rat.setdefault(int(H), []).append(r2)
        pr(f'   H={H} side={sd:+d}: v2 {r2:.3f}   v1 {r1:.3f}')
    ratio = {H: float(min(v)) for H, v in rat.items()}; pr(f'   MDE80 divisor (A3, lower of the two sides): {ratio}')
    json.dump(ratio, open(OUT + 'verdict_v2_ratio.json', 'w'))
    pr('\n   80% detection (smallest true edge with SUPPORTED >= 80%), n = 100 / 300 / 800')
    for (H, sd), x in U.reset_index().groupby(['H', 'side']):
        v = [interp80(y.sort_values('size')['true'].to_numpy(), y.sort_values('size').SUPPORTED.to_numpy()) for _, y in x.groupby('n_target')]
        pr(f'   H={H} side={sd:+d}: ' + ' / '.join('>0.75R' if not np.isfinite(a) else f'{a:.2f}R' for a in v))
    pr(f'\n3. FAMILIES ({len(F)} x 88)')
    for k in ('88', 'A', 'B', 'C'): pr(f'   WRC {k}: P(p <= 0.05) = {(F[f"wrc{k}_p"] <= 0.05).mean():.4f}')
    pr(f'   SUPPORTED per family: mean {F.sup88.mean():.3f}, P(>=1) {(F.sup88 >= 1).mean():.3f}; arm A P(>=1) {(F.supA >= 1).mean():.3f}')
    pr(f'   NOT SUPPORTED per family: A {F.nsA.mean():.2f}, B {F.nsB.mean():.2f}, C {F.nsC.mean():.2f}')
    mx = T.SUPPORTED.max(); wr = {k: (F[f'wrc{k}_p'] <= 0.05).mean() for k in ('88', 'A', 'B', 'C')}
    ok = (mx <= 0.05) and all(0.025 <= v <= 0.075 for v in wr.values())
    pr(f'\n   PASS CRITERIA: max placebo SUPPORTED {mx:.3f} (<= 0.05); WRC sizes {wr} (each in 0.025-0.075)  ->  {"PASS" if ok else "FAIL"}')
    json.dump(dict(passed=bool(ok), max_placebo=float(mx), wrc={k: float(v) for k, v in wr.items()}), open(OUT + 'verdict_v2_pass.json', 'w'))
    return ok


# ── application ───────────────────────────────────────────────────────────────────────────────────────────────
def apply_original(ratio, pr):
    D, LONG, WIDE = SR.load(); res = {}
    for panel, syms, start in (('long', LONG, 0), ('wide', WIDE, SR.WIDE_START)):
        P, EV = [], []
        for s in syms:
            p, e, _ = SR.per_symbol(s, D[s], start); P.append(p); EV.append(e)
        P = pd.concat(P, ignore_index=True); E = pd.concat(EV, ignore_index=True)
        A1 = SR.attach(E, P); T = OrigTables(P); A2 = attach_orig(E, T, KEYS)
        assert np.allclose(A1.exp.to_numpy(float), A2.exp.to_numpy(float), equal_nan=True, rtol=0, atol=1e-12), 'v1 control parity'
        assert np.allclose(A1.base.to_numpy(float), A2.base.to_numpy(float), equal_nan=True, rtol=0, atol=1e-12), 'v1 base parity'
        res[panel] = (P, A1, A2); pr(f'  original {panel}: {len(E):,} events; v1 control and base reproduced exactly by the v2 tables')
    hold = lambda r: SR.H_CDL if r['arm'] == 'C' else SR.H_PAT
    out = []
    for arm in ('A', 'B', 'C'):
        _, J1 = SR.judge(res['long'][1][res['long'][1].arm == arm], KEYS)
        _, J1w = SR.judge(res['wide'][1][res['wide'][1].arm == arm], KEYS)
        J1 = J1.merge(J1w[KEYS + ['exR']].rename(columns={'exR': 'exR_wide_v1'}), on=KEYS, how='left')
        J1.loc[(J1.verdict == 'SUPPORTED') & ~(np.sign(J1.exR_wide_v1) == np.sign(J1.exR)), 'verdict'] = 'SUPPORTED-unreplicated'
        _, J2 = judge_v2(res['long'][2][res['long'][2].arm == arm], KEYS, ratio=ratio, hold_of=hold)
        _, J2w = judge_v2(res['wide'][2][res['wide'][2].arm == arm], KEYS)
        J2 = J2.merge(J2w[KEYS + ['exR', 'n']].rename(columns={'exR': 'exR_wide_v2', 'n': 'n_wide'}), on=KEYS, how='left')
        J = J2.merge(J1[KEYS + ['verdict', 'exR', 'p', 'holm', 'rlo', 'rhi', 'lo', 'hi']].rename(columns={'verdict': 'verdict_v1', 'exR': 'exR_v1', 'p': 'P_v1', 'holm': 'holm_v1_dir',
                     'rlo': 'rlo_v1', 'rhi': 'rhi_v1', 'lo': 'Plo_v1', 'hi': 'Phi_v1'}), on=KEYS, how='outer')
        Ew = res['long'][2][res['long'][2].arm == arm].copy(); Ew['exR'] = Ew['exR2']
        J['wrc_v2_p'] = SR.wrc(Ew, J2, KEYS)[1]; J['wrc_v1_p'] = SR.wrc(res['long'][1][res['long'][1].arm == arm], J1, KEYS)[1]
        out.append(J)
    J = pd.concat(out, ignore_index=True)
    J['repl_v2'] = np.where(J.verdict == 'SUPPORTED', np.where(np.sign(J.exR_wide_v2) == np.sign(J.exR), 'replicated', 'unreplicated'), '')
    J.to_csv(OUT + 'verdict_v2_original_cells.csv', index=False)
    E2 = res['long'][2]; c = E2[(E2.arm == 'C') & (E2.context == 'raw')].dropna(subset=['exR2'])
    be = boot_orig(c.exR2.to_numpy(), c.week.to_numpy(), 0)
    pooled = dict(n=len(c), weeks=int(c.week.nunique()), exR=c.exR2.mean(), exR_v1=c.dropna(subset=['exR']).exR.mean(), lo=np.percentile(be, 2.5), hi=np.percentile(be, 97.5),
                  se=float(be.std(ddof=1)), MDE80=2.80 * float(be.std(ddof=1)) / ratio[SR.H_CDL])
    return J, pooled


CR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cleanroom_stock')


def _cr_job(args):
    sys.path.insert(0, CR); import run as CRrun
    return CRrun.per_symbol(args)


def apply_cleanroom(ratio, pr):
    sys.path.insert(0, CR); import core, run as CRrun
    cache = OUT + 'cleanroom_v2_stage1.pkl'
    if os.path.exists(cache): ev, pool = pickle.load(open(cache, 'rb'))
    else:
        L, W = core.panels(); jobs = [(s, 'long', core.DEV_END) for s in L] + [(s, 'wide', core.DEV_END) for s in W]
        with mp.get_context('fork').Pool(8) as p: res = p.map(_cr_job, jobs, chunksize=1)
        ev = pd.concat([r[0] for r in res if len(r[0])], ignore_index=True); pool = pd.concat([r[1] for r in res], ignore_index=True)
        pickle.dump((ev, pool), open(cache, 'wb'))
    pr(f'  clean room: {len(ev):,} events, {len(pool):,} pool rows (both sides), panels {ev.panel.value_counts().to_dict()}')
    sc = {s: k for k, s in enumerate(sorted(pool.sym.unique()))}
    K = ['sym', 'hy', 'r1b', 'r6b', 'side']
    pool = pool.copy(); pool['pid'] = pool.sym.map(sc).to_numpy(np.int64) * 10 ** 6 + pool.t.to_numpy(np.int64)
    parts = []
    for arm, cfg in CRrun.ARMS.items():
        N, H = cfg['hold'], cfg['H']; e = ev[ev.arm == arm].copy()
        g = pool.groupby(K)[f'R{N}'].agg(cm='mean', cn='count', cs='sum').reset_index()
        e = e.merge(g, on=K, how='left')
        b = pool.groupby(['sym', 'hy', 'side'])[f'c{H}'].mean().rename('base').reset_index(); e = e.merge(b, on=['sym', 'hy', 'side'], how='left')
        e['exR'] = e.R - e.cm; e = e[(e.cn >= 5) & e.R.notna() & e[f'c{H}'].notna()].copy()       # v1 event set (analyze.attach)
        e['correct'] = e[f'c{H}']; e['H'] = H; e['exR2'] = np.nan
        for cell, c in e.groupby('cell'):
            ids = np.unique((c.sym.map(sc).to_numpy(np.int64) * 10 ** 6 + c.t.to_numpy(np.int64))[:, None] + np.arange(N + 1)[None, :])
            pp = pool[pool.pid.isin(ids) & (pool.side == int(c.side.iloc[0]))]
            sub = pp.groupby(K)[f'R{N}'].agg(pn='count', ps='sum').reset_index()
            cc = c[K].merge(sub, on=K, how='left').fillna({'pn': 0, 'ps': 0.0})
            n2 = c.cn.to_numpy() - cc.pn.to_numpy(); s2 = c.cs.to_numpy() - cc.ps.to_numpy()
            with np.errstate(invalid='ignore', divide='ignore'):
                e.loc[c.index, 'exR2'] = np.where(n2 >= 5, c.R.to_numpy() - s2 / n2, np.nan)
        parts.append(e)
    E = pd.concat(parts, ignore_index=True)
    boot = dict(fn=lambda x, w, s: core.boot_means(np.asarray(w), np.asarray(x, float), 2000, s), B=2000, ci_seed=1, p_seeds=range(100, 120))
    boot_p = dict(fn=lambda x, w, s: core.boot_means(np.asarray(w), np.asarray(x, float), 1000, s), B=1000, ci_seed=1, p_seeds=range(100, 120))
    hold = lambda r: SR.H_CDL if r['arm'] == 'C' else SR.H_PAT
    out = []
    for arm in CRrun.ARMS:
        x = E[(E.arm == arm) & (E.panel == 'long')]; xw = E[(E.arm == arm) & (E.panel == 'wide')]
        _, J = judge_cr(x, boot, boot_p, ratio, hold); _, Jw = judge_cr(xw, boot, boot_p, None, None)
        J = J.merge(Jw[['arm', 'cell', 'exR', 'exR_v1', 'n']].rename(columns={'exR': 'exR_wide_v2', 'exR_v1': 'exR_wide_v1', 'n': 'n_wide'}), on=['arm', 'cell'], how='left')
        xe = x.copy(); xe['exR'] = xe['exR2']; J['wrc_v2_p'] = core.wrc(xe.dropna(subset=['exR']), J.cell.tolist())[0] if len(J) else np.nan
        J['wrc_v1_p'] = core.wrc(x, J.cell.tolist())[0] if len(J) else np.nan
        out.append(J)
    J = pd.concat(out, ignore_index=True)
    J['repl_v2'] = np.where(J.verdict == 'SUPPORTED', np.where(np.sign(J.exR_wide_v2) == np.sign(J.exR), 'replicated', 'unreplicated'), '')
    J['repl_v1'] = np.where(J.verdict_v1 == 'SUPPORTED', np.where(np.sign(J.exR_wide_v1) == np.sign(J.exR_v1), 'replicated', 'unreplicated'), '')
    J.to_csv(OUT + 'cleanroom_v2_cells.csv', index=False)
    c = E[(E.arm == 'C') & (E.panel == 'long') & E.cell.str.endswith('|raw')].dropna(subset=['exR2'])
    be = core.boot_means(c.week.to_numpy(), c.exR2.to_numpy(), 2000, 1)
    pooled = dict(n=len(c), weeks=int(c.week.nunique()), exR=c.exR2.mean(), exR_v1=c.exR.mean(), lo=np.percentile(be, 2.5), hi=np.percentile(be, 97.5),
                  se=float(be.std(ddof=1)), MDE80=2.80 * float(be.std(ddof=1)) / ratio[SR.H_CDL])
    return J, pooled


def judge_cr(x, boot, boot_p, ratio, hold):
    """v1 exactly as cleanroom analyze.py (P CI, exR CI with core.ci B=2000 seed 1, p = core.pval), v2 from the same draws."""
    if not len(x): return pd.DataFrame(), pd.DataFrame(columns=['arm', 'cell', 'exR', 'exR_v1', 'n', 'verdict', 'verdict_v1'])
    y = x.copy()
    _, J = judge_v2(y, ['arm', 'cell'], boot=dict(boot, p_seeds=[]), ratio=None, with_v1=True)   # CIs (p replaced below)
    if not len(J): return _, J
    fnp = boot_p['fn']; pv2 = []; pv1 = []
    for _, r in J.iterrows():
        g = y[(y.cell == r.cell)]; g2 = g.dropna(subset=['exR2'])
        pv2.append(float(np.median([max(float((fnp(g2.exR2.to_numpy(), g2.week.to_numpy(), s) <= 0).mean()), 1 / boot_p['B']) for s in boot_p['p_seeds']])))
    J['p'] = pv2; J['holm'] = CC.holm(J.p.to_numpy())
    sup = (J.dlo > DBAR) & (J.rlo > 0) & (J.holm < 0.05); ns = (J.dhi < DBAR) & (J.rhi < 0.02)
    J['verdict'] = np.where(sup, 'SUPPORTED', np.where(ns, 'NOT SUPPORTED', 'INCONCLUSIVE'))
    if ratio is not None:
        h = J.apply(hold, axis=1); J['MDE80'] = np.where(J.verdict != 'SUPPORTED', 2.80 * J.se / h.map(ratio).to_numpy(), np.nan)
    return _, J


def apply():
    pas = json.load(open(OUT + 'verdict_v2_pass.json'))
    assert pas['passed'], 'calibration did not pass: v2 must not be applied'
    ratio = {int(k): v for k, v in json.load(open(OUT + 'verdict_v2_ratio.json')).items()}
    L = []; pr = lambda *a: (print(*a, flush=True), L.append(' '.join(str(x) for x in a)))
    pr(f'VERDICT RULE v2 — APPLICATION (development only). MDE80 divisor {ratio}')
    Jo, po = apply_original(ratio, pr); Jc, pc = apply_cleanroom(ratio, pr)
    for nm, J, pool_ in (('ORIGINAL (stock_replication.py detectors)', Jo, po), ('CLEAN ROOM (cleanroom_stock detectors)', Jc, pc)):
        pr(f'\n== {nm}'); pr('   verdict counts by arm, v1 -> v2:')
        for arm, g in J.groupby('arm'):
            pr(f'   {arm}: v1 {g.verdict_v1.value_counts().to_dict()}   v2 {g.verdict.value_counts().to_dict()}   WRC p v1 {g.wrc_v1_p.iloc[0]:.3f} v2 {g.wrc_v2_p.iloc[0]:.3f}')
        keys = [k for k in ('arm', 'pattern', 'side', 'context', 'cell') if k in J.columns]
        cols = keys + ['n', 'weeks', 'P', 'base', 'delta', 'dlo', 'dhi', 'exR_v1', 'exR', 'rlo', 'rhi', 'p', 'holm', 'MDE80', 'verdict_v1', 'verdict', 'repl_v2']
        sel = J[J.verdict.isin(['SUPPORTED', 'NOT SUPPORTED']) | J.verdict_v1.isin(['SUPPORTED', 'NOT SUPPORTED', 'SUPPORTED-unreplicated'])]
        pr('   every SUPPORTED / NOT SUPPORTED cell (either rule):'); pr(sel[[c for c in cols if c in sel.columns]].round(3).to_string(index=False))
        jj = J.dropna(subset=['exR', 'exR_v1'])
        rr = (jj.exR / jj.exR_v1)[jj.exR_v1.abs() > 0.02]
        pr(f'   purge effect on exR: median v2/v1 {rr.median():.3f} (cells with |v1| > 0.02R, {len(rr)}); sign changes {int((np.sign(jj.exR) != np.sign(jj.exR_v1)).sum())} of {len(jj)}'
           f' (of which |v1| > 0.02R: {int(((np.sign(jj.exR) != np.sign(jj.exR_v1)) & (jj.exR_v1.abs() > 0.02)).sum())})')
        pr(f'   candlesticks pooled (raw cells): n {pool_["n"]}, exR v1 {pool_["exR_v1"]:+.4f} v2 {pool_["exR"]:+.4f} [{pool_["lo"]:+.4f}, {pool_["hi"]:+.4f}], MDE80 {pool_["MDE80"]:.3f}R')
    open(OUT + 'verdict_v2_apply.txt', 'w').write('\n'.join(L) + '\n')
    json.dump(dict(original=po, cleanroom=pc), open(OUT + 'verdict_v2_pooled.json', 'w'), default=float)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'calibrate': calibrate()
    elif mode == 'summary':
        L = []; summarize(lambda *a: print(*a))
    elif mode == 'apply': apply()
    else: print(__doc__)
