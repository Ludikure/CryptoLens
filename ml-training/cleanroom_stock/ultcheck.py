import numpy as np, core
S = core.Sym('AAPL', 'long'); rng = np.random.default_rng(1)
def ref(t, sd):
    c0 = S.c[t]; M = c0
    for j in range(t+1, min(t+251, S.n)):
        x = S.c[j]
        if sd > 0:
            if x <= 0.8*M: break
            M = max(M, x)
        else:
            if x >= 1.2*M: break
            M = min(M, x)
    return M/c0 - 1 if sd > 0 else 1 - M/c0
ts = rng.integers(30, S.n-1, 3000); sds = rng.choice([1, -1], 3000)
v = core.ultimate(S, ts, sds); r = np.array([ref(t, s) for t, s in zip(ts, sds)])
print('ultimate max diff', np.abs(v-r).max())
