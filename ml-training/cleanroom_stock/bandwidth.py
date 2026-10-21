import numpy as np, core
from numpy.lib.stride_tricks import sliding_window_view as swv
L, _ = core.panels(); rng = np.random.default_rng(3)
grid = np.arange(1.0, 10.01, 0.5); P = np.arange(38)
Ks = []
for h in grid:
    K = np.exp(-(P[:, None]-P[None, :])**2/(2*h*h)); np.fill_diagonal(K, 0); Ks.append(K/K.sum(1, keepdims=True))
best = []
for s in rng.choice(L, 30, replace=False):
    S = core.Sym(s, 'long'); W = swv(S.c, 38)
    for i in rng.integers(0, len(W), 100):
        x = W[i]; cv = [np.mean((x - K @ x)**2) for K in Ks]; best.append(grid[int(np.argmin(cv))])
best = np.array(best); med = np.median(best)
print('n windows', len(best), 'median CV h*', med, 'mean', best.mean(), 'quartiles', np.percentile(best, [25, 75]))
print('chosen h = max(1.0, round(0.3*h*,1)) =', max(1.0, round(0.3*med, 1)))
