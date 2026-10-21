import pickle, numpy as np, pandas as pd, core
from run import ARMS
OUT = 'out/'
ev, pool, br = pickle.load(open(OUT + 'stage1.pkl', 'rb'))
K = ['sym', 'hy', 'r1b', 'r6b', 'side']

def attach(ev, pool):
    parts = []
    for arm, cfg in ARMS.items():
        e = ev[ev.arm == arm].copy(); N = cfg['hold']
        g = pool.groupby(K)[f'R{N}'].agg(cm='mean', cn='count').reset_index()
        e = e.merge(g, on=K, how='left')
        for H in cfg['Hs']:
            b = pool.groupby(['sym', 'hy', 'side'])[f'c{H}'].mean().rename(f'b{H}').reset_index()
            e = e.merge(b, on=['sym', 'hy', 'side'], how='left')
        e['exR'] = e.R - e.cm
        e = e[(e.cn >= 5) & e.R.notna() & e[f'c{cfg["H"]}'].notna()]
        parts.append(e)
    return pd.concat(parts, ignore_index=True)

E = attach(ev, pool)
E['date'] = pd.to_datetime(E.date)

def stats(x, H, p=False):
    d = dict(n=len(x), weeks=x.week.nunique())
    if len(x) < 2 or d['weeks'] < 2:
        return d
    d['P'] = x[f'c{H}'].mean(); d['P_lo'], d['P_hi'] = core.ci(x.week.to_numpy(), x[f'c{H}'].to_numpy())
    d['base'] = x[f'b{H}'].mean()
    d['exR'] = x.exR.mean(); d['exR_lo'], d['exR_hi'] = core.ci(x.week.to_numpy(), x.exR.to_numpy())
    d['rawR'] = x.R.mean()
    if p: d['p'] = core.pval(x.week.to_numpy(), x.exR.to_numpy())
    return d

def verdict(d):
    if d['n'] < 50 or d['weeks'] < 30: return 'n/j'
    if d['P_lo'] > .55 and d['exR_lo'] > 0: return 'SUPPORTED'
    if d['P_hi'] < .55 and d['exR_hi'] < .02: return 'NOT SUPPORTED'
    return 'INCONCLUSIVE'

rows = []
for arm, cfg in ARMS.items():
    H = cfg['H']; ea = E[E.arm == arm]
    for cell in sorted(ea.cell.unique()):
        x = ea[ea.cell == cell]; lp = x[x.panel == 'long']; wp = x[x.panel == 'wide']
        d = dict(arm=arm, cell=cell, **stats(lp, H, p=True))
        d['verdict'] = verdict(d) if 'P' in d else 'n/j'
        for nm, sub in (('p1', lp[lp.date <= '2019-12-31']), ('p2', lp[lp.date >= '2020-01-01'])):
            s = stats(sub, H)
            for k in ('n', 'P', 'exR', 'exR_lo', 'exR_hi'): d[f'{nm}_{k}'] = s.get(k, np.nan)
        s = stats(wp, H)
        for k in ('n', 'weeks', 'P', 'base', 'exR', 'exR_lo', 'exR_hi'): d[f'w_{k}'] = s.get(k, np.nan)
        for h2 in cfg['Hs']:
            if h2 != H and len(lp): d[f'P{h2}'] = lp[f'c{h2}'].mean(); d[f'base{h2}'] = lp[f'b{h2}'].mean()
        rows.append(d)
T = pd.DataFrame(rows)
T['holm'] = np.nan; T['wrc_p'] = np.nan
wr = {}
for arm in ARMS:
    m = (T.arm == arm) & (T.verdict != 'n/j')
    T.loc[m, 'holm'] = core.holm(T.loc[m, 'p'].to_numpy())
    cells = T.loc[m, 'cell'].tolist()
    el = E[(E.arm == arm) & (E.panel == 'long')]
    wr[arm] = core.wrc(el, cells) if cells else (np.nan, np.nan)
    T.loc[T.arm == arm, 'wrc_p'] = wr[arm][0]
T.to_csv(OUT + 'cells.csv', index=False)
pickle.dump((E, T, wr), open(OUT + 'stage2.pkl', 'wb'))
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 200)
cols = ['arm', 'cell', 'n', 'weeks', 'P', 'P_lo', 'P_hi', 'base', 'exR', 'exR_lo', 'exR_hi', 'p', 'holm', 'verdict', 'w_n', 'w_exR']
print(T[cols].round(3).to_string())
print(T.groupby(['arm', 'verdict']).size())
print('WRC', wr)
