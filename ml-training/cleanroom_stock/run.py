import sys, pickle, numpy as np, pandas as pd, core, detect
from concurrent.futures import ProcessPoolExecutor
OUT = 'out/'
ARMS = {'A': dict(hold=20, H=20, Hs=(20,)), 'B': dict(hold=20, H=20, Hs=(5, 10, 20)), 'C': dict(hold=5, H=5, Hs=(1, 5, 10))}

def per_symbol(args):
    sym, panel, end = args
    S = core.Sym(sym, panel, end)
    evs = []
    for arm, fns in (('A', [detect.lmw_events, detect.flag_events]),
                     ('B', [detect.grimes_events, detect.anti_events, detect.streak_events]),
                     ('C', [detect.candle_events])):
        for f in fns:
            for cell, t, sd in f(S): evs.append((arm, cell, t, sd))
    ev = pd.DataFrame(evs, columns=['arm', 'cell', 't', 'side']).drop_duplicates(['arm', 'cell', 't'])
    ev = ev[S.sig_ok[ev.t.to_numpy()]] if len(ev) else ev
    pool = core.build_pool([S])
    if len(ev):
        t = ev.t.to_numpy(); sd = ev.side.to_numpy()
        ev['sym'] = sym; ev['panel'] = panel; ev['date'] = S.date[t]; ev['hy'] = S.hy[t]; ev['week'] = S.week[t]
        ev['r1b'] = np.digitize(sd*S.r1[t], core.R1_EDGES[1:-1]); ev['r6b'] = np.digitize(sd*S.r6[t], core.R6_EDGES[1:-1])
        ev['R'] = np.nan
        for arm, cfg in ARMS.items():
            m = (ev.arm == arm).to_numpy()
            if m.any(): ev.loc[m, 'R'] = core.simulate(S, t[m], sd[m], cfg['hold'])
        for H in (1, 5, 10, 20):
            f = core.fwd(S, t, H); ev[f'c{H}'] = np.where(np.isnan(f), np.nan, (np.sign(f) == sd).astype(float))
        ev['ult'] = core.ultimate(S, t, sd)
    # pattern-free breakouts (A1 control ii)
    c = S.c; br = []
    aidx = np.sort(ev.t[ev.arm == 'A'].to_numpy()) if len(ev) else np.array([], int)
    for t in np.nonzero(S.sig_ok)[0]:
        if t < 21: continue
        prev = c[t-20:t]
        for sd, ok in ((1, c[t] > prev.max()), (-1, c[t] < prev.min())):
            if not ok: continue
            k = np.searchsorted(aidx, t-10)
            if k < len(aidx) and aidx[k] <= t: continue
            br.append((t, sd))
    br = pd.DataFrame(br, columns=['t', 'side'])
    if len(br):
        br['sym'] = sym; br['hy'] = S.hy[br.t]; br['ult'] = core.ultimate(S, br.t.to_numpy(), br.side.to_numpy())
    pool['panel'] = panel
    return ev, pool, br

def main():
    L, W = core.panels()
    jobs = [(s, 'long', core.DEV_END) for s in L] + [(s, 'wide', core.DEV_END) for s in W]
    with ProcessPoolExecutor(8) as ex: res = list(ex.map(per_symbol, jobs))
    ev = pd.concat([r[0] for r in res if len(r[0])], ignore_index=True)
    pool = pd.concat([r[1] for r in res], ignore_index=True)
    br = pd.concat([r[2] for r in res if len(r[2])], ignore_index=True)
    pickle.dump((ev, pool, br), open(OUT + 'stage1.pkl', 'wb'))
    print('events', len(ev), 'pool', len(pool), 'breakouts', len(br))
    print(ev.groupby(['panel', 'arm']).size())

if __name__ == '__main__': main()
