import numpy as np, core
L, W = core.panels()
rng = np.random.default_rng(0)
syms = [core.Sym(s, 'long') for s in rng.choice(L, 15, replace=False)] + [core.Sym(s, 'wide') for s in rng.choice(W, 5, replace=False)]
tot = 0; mx = 0
for N in (5, 20):
    for k in range(6000):
        S = syms[rng.integers(len(syms))]; ok = np.nonzero(S.sig_ok)[0]; t = int(rng.choice(ok)); sd = int(rng.choice([1, -1]))
        v = core.simulate(S, [t], sd, N)[0]; r = core.simulate_ref(S, t, sd, N)
        if np.isnan(v) and np.isnan(r): continue
        d = abs(v - r); mx = max(mx, d); tot += 1
        assert d < 1e-9, (S.sym, t, sd, N, v, r)
print('simulator agrees on', tot, 'rows, max |diff|', mx)
