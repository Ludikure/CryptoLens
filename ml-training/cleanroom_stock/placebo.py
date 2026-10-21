"""Diagnostic: is arm A's positive exR on BOTH sides an artifact? (a) shift every A event +40 sessions;
(b) direction-of-R decomposition: exit types for events vs their pool cells."""
import pickle, numpy as np, pandas as pd, core
E, T, wr = pickle.load(open('out/stage2.pkl', 'rb'))
_, pool, _ = pickle.load(open('out/stage1.pkl', 'rb'))
A = E[(E.arm == 'A') & (E.panel == 'long')]
g = pool.groupby(['sym', 'hy', 'r1b', 'r6b', 'side'])['R20'].agg(cm='mean', cn='count').reset_index()
res = []
for sym, x in A.groupby('sym'):
    S = core.Sym(sym, 'long')
    for k in (40, -40):
        t = x.t.to_numpy() + k; ok = (t >= 30) & (t < S.n); t = t[ok]; sd = x.side.to_numpy()[ok]
        R = core.simulate(S, t, sd, 20)
        d = pd.DataFrame(dict(sym=sym, hy=S.hy[t], side=sd, k=k, cell=x.cell.to_numpy()[ok], week=S.week[t], R=R,
             r1b=np.digitize(sd*S.r1[t], core.R1_EDGES[1:-1]), r6b=np.digitize(sd*S.r6[t], core.R6_EDGES[1:-1])))
        res.append(d)
P = pd.concat(res).merge(g, on=['sym', 'hy', 'r1b', 'r6b', 'side'])
P = P[(P.cn >= 5) & P.R.notna()]; P['exR'] = P.R - P.cm
print('placebo (event dates shifted +/-40 sessions), mean exR by side:')
print(P.groupby(['k', 'side']).exR.agg(['mean', 'count']).round(3))
print('real A events, mean exR by side:'); print(A.groupby('side').exR.agg(['mean', 'count']).round(3))
for sd in (1, -1):
    a = A[A.side == sd]; lo, hi = core.ci(a.week.to_numpy(), a.exR.to_numpy()); print('side', sd, 'pooled exR CI', round(lo, 3), round(hi, 3))
# is it the r1/r6 bins? exR for events vs matched by ALSO atr% tercile
