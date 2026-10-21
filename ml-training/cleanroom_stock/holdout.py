"""Opened only for SUPPORTED-and-replicated cells: IHS_L, TTOP_L (TBOT_L failed the wide-panel sign check)."""
import numpy as np, pandas as pd, core, detect
CELLS = ['IHS_L', 'TTOP_L']
L, _ = core.panels(); evs = []; pools = []
for s in L:
    S = core.Sym(s, 'long', core.HOLD_END)
    hold = np.asarray(pd.DatetimeIndex(S.date) >= core.HOLD_START)
    ev = [e for e in detect.lmw_events(S) if e[0] in CELLS and hold[e[1]] and S.sig_ok[e[1]]]
    t = np.nonzero(S.sig_ok & hold)[0]
    for sd in (1,):
        f = core.fwd(S, t, 20)
        pools.append(pd.DataFrame(dict(sym=s, hy=S.hy[t], side=sd, r1b=np.digitize(sd*S.r1[t], core.R1_EDGES[1:-1]),
            r6b=np.digitize(sd*S.r6[t], core.R6_EDGES[1:-1]), R20=core.simulate(S, t, sd, 20),
            c20=np.where(np.isnan(f), np.nan, (np.sign(f) == sd).astype(float)))))
    for cell, ti, sd in ev:
        f = core.fwd(S, [ti], 20)[0]
        evs.append(dict(cell=cell, sym=s, t=ti, date=S.date[ti], side=sd, hy=S.hy[ti], week=S.week[ti],
            r1b=int(np.digitize(sd*S.r1[ti], core.R1_EDGES[1:-1])), r6b=int(np.digitize(sd*S.r6[ti], core.R6_EDGES[1:-1])),
            R=core.simulate(S, [ti], sd, 20)[0], c20=np.nan if np.isnan(f) else float(np.sign(f) == sd)))
E = pd.DataFrame(evs); P = pd.concat(pools)
print('holdout events detected', E.groupby('cell').size().to_dict(), 'with complete 20-session trade', E.R.notna().groupby(E.cell).sum().to_dict())
g = P.groupby(['sym', 'hy', 'r1b', 'r6b', 'side']).R20.agg(cm='mean', cn='count').reset_index()
b = P.groupby(['sym', 'hy', 'side']).c20.mean().rename('base').reset_index()
E = E.merge(g, on=['sym', 'hy', 'r1b', 'r6b', 'side'], how='left').merge(b, on=['sym', 'hy', 'side'], how='left')
E['exR'] = E.R - E.cm
for cell, x in E.groupby('cell'):
    y = x[(x.cn >= 5) & x.R.notna() & x.c20.notna()]
    out = dict(cell=cell, n_detected=len(x), n_judgeable=len(y), weeks=y.week.nunique())
    if len(y) >= 2:
        out.update(P=y.c20.mean(), base=y.base.mean(), exR=y.exR.mean(), rawR=y.R.mean())
        if y.week.nunique() > 1:
            out['P_ci'] = core.ci(y.week.to_numpy(), y.c20.to_numpy()); out['exR_ci'] = core.ci(y.week.to_numpy(), y.exR.to_numpy())
    z = x[x.R.notna()]
    out['all_complete_rawR'] = z.R.mean() if len(z) else np.nan; out['all_complete_P'] = z.c20.mean() if len(z) else np.nan
    print(out)
E.to_csv('out/holdout_events.csv', index=False)
