import pickle, numpy as np, pandas as pd
ev, pool, br = pickle.load(open('out/stage1.pkl', 'rb'))
K = ['sym', 'hy', 'r1b', 'r6b', 'side']
A = ev[(ev.arm == 'A') & (ev.panel == 'long') & ev.ult.notna()].copy()
pool = pool[pool.panel == 'long'].copy(); pool['fail'] = (pool.ult < .05).astype(float)
gi = pool[pool.ult.notna()].groupby(K).agg(ci=('ult', 'mean'), cfi=('fail', 'mean'), cn=('ult', 'size')).reset_index()
gi = gi[gi.cn >= 5]
br = br[br.sym.isin(A.sym.unique()) & br.ult.notna()].copy(); br['fail'] = (br.ult < .05).astype(float)
gb = br.groupby(['sym', 'hy', 'side']).agg(cb=('ult', 'mean'), cfb=('fail', 'mean'), bn=('ult', 'size')).reset_index()
gb = gb[gb.bn >= 3]
A['fail'] = (A.ult < .05).astype(float)
A = A.merge(gi, on=K, how='left').merge(gb, on=['sym', 'hy', 'side'], how='left')
rows = []
for cell, x in A.groupby('cell'):
    xi = x[x.ci.notna()]; xb = x[x.cb.notna()]
    rows.append(dict(cell=cell, n=len(x), mean_move=x.ult.mean(), median_move=x.ult.median(), fail=x.fail.mean(),
        ratio_vs_momday=xi.ult.mean()/xi.ci.mean(), fail_ratio_vs_momday=xi.fail.mean()/xi.cfi.mean(), n_i=len(xi),
        ratio_vs_breakout=xb.ult.mean()/xb.cb.mean(), fail_ratio_vs_breakout=xb.fail.mean()/xb.cfb.mean(), n_b=len(xb),
        ctrl_mom_move=xi.ci.mean(), ctrl_brk_move=xb.cb.mean()))
R = pd.DataFrame(rows); R.to_csv('out/a1.csv', index=False)
pd.set_option('display.width', 250); print(R.round(3).to_string())
