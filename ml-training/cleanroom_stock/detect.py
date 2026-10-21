import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as swv

WL, H, LAG, BO = 38, 1.0, 3, 20
_P = np.arange(WL); _K = np.exp(-(_P[:, None]-_P[None, :])**2/(2*H*H)); _K /= _K.sum(1, keepdims=True)

def _within(a, b, tol):
    m = (a+b)/2; return abs(a-m) <= tol*m and abs(b-m) <= tol*m

def _line(ta, pa, tb, pb, x):
    return pa + (pb-pa)*(x-ta)/(tb-ta)

def lmw_events(S):
    c = S.c; n = S.n
    if n < WL + 5: return []
    Wn = swv(c, WL); m = Wn @ _K.T; d = np.diff(m, axis=1)
    ismax = np.zeros_like(m, bool); ismin = np.zeros_like(m, bool)
    ismax[:, 1:-1] = (d[:, :-1] > 0) & (d[:, 1:] < 0); ismin[:, 1:-1] = (d[:, :-1] < 0) & (d[:, 1:] > 0)
    seen = {}
    for w in range(len(Wn)):
        t = w + WL - 1  # detection day (window end)
        pos = np.nonzero(ismax[w] | ismin[w])[0]
        if len(pos) < 2: continue
        ext = []  # (global idx, price, type +1 max / -1 min)
        for p in pos:
            lo, hi = max(0, p-1), min(WL-1, p+1)
            seg = Wn[w, lo:hi+1]
            if ismax[w, p]: k = lo + int(np.argmax(seg)); ty = 1
            else: k = lo + int(np.argmin(seg)); ty = -1
            g = w + k; pr = c[g]
            if ext and ext[-1][2] == ty:
                if (ty == 1 and pr > ext[-1][1]) or (ty == -1 and pr < ext[-1][1]): ext[-1] = (g, pr, ty)
                continue
            if ext and ext[-1][0] == g: continue
            ext.append((g, pr, ty))
        ext = [e for e in ext if e[0] <= t - LAG]
        if len(ext) >= 5:
            E = ext[-5:]; (g1, p1, y1), (g2, p2, _), (g3, p3, _), (g4, p4, _), (g5, p5, _) = E
            key = tuple(e[0] for e in E); typs = []
            if y1 == 1:
                if p3 > p1 and p3 > p5 and _within(p1, p5, .015) and _within(p2, p4, .015): typs.append('HS')
                if p1 < p3 < p5 and p2 > p4: typs.append('BTOP')
                if p1 > p3 > p5 and p2 < p4: typs.append('TTOP')
                tops, bots = [p1, p3, p5], [p2, p4]
                if max(tops)-min(tops) <= 0 or True:
                    mt, mb = np.mean(tops), np.mean(bots)
                    if all(abs(x-mt) <= .0075*mt for x in tops) and all(abs(x-mb) <= .0075*mb for x in bots) and min(tops) > max(bots): typs.append('RTOP')
            else:
                if p3 < p1 and p3 < p5 and _within(p1, p5, .015) and _within(p2, p4, .015): typs.append('IHS')
                if p1 > p3 > p5 and p2 < p4: typs.append('BBOT')
                if p1 < p3 < p5 and p2 > p4: typs.append('TBOT')
                bots, tops = [p1, p3, p5], [p2, p4]
                mt, mb = np.mean(tops), np.mean(bots)
                if all(abs(x-mt) <= .0075*mt for x in tops) and all(abs(x-mb) <= .0075*mb for x in bots) and min(tops) > max(bots): typs.append('RBOT')
            for ty in typs:
                k2 = (ty,) + key
                if k2 not in seen: seen[k2] = (t, E)
        # doubles: E1 = first extremum of window
        if len(ext) >= 3:
            g1, p1, y1 = ext[0]
            later = [e for e in ext[1:] if e[2] == y1]
            if later:
                ga, pa, _ = (max if y1 == 1 else min)(later, key=lambda e: e[1])
                if _within(p1, pa, .015) and ga - g1 > 22:
                    ty = 'DTOP' if y1 == 1 else 'DBOT'
                    k2 = (ty, g1, ga)
                    if k2 not in seen: seen[k2] = (t, [ext[0], (ga, pa, y1)])
    out = []
    for k2, (t, E) in seen.items():
        ty = k2[0]; last = E[-1][0]
        specs = []  # (cell, side, level function)
        if ty in ('HS', 'IHS'):
            (a, pa, _), (b, pb, _) = E[1], E[3]
            f = lambda x, a=a, pa=pa, b=b, pb=pb: _line(a, pa, b, pb, x)
            specs.append(('HS_S', -1, f) if ty == 'HS' else ('IHS_L', 1, f))
        elif ty == 'BTOP': specs.append(('BTOP_S', -1, lambda x, v=E[3][1]: v))
        elif ty == 'BBOT': specs.append(('BBOT_L', 1, lambda x, v=E[3][1]: v))
        elif ty in ('TTOP', 'TBOT'):
            pk = [e for e in E if e[2] == 1][-2:]; tr = [e for e in E if e[2] == -1][-2:]
            up = lambda x, A=pk: _line(A[0][0], A[0][1], A[1][0], A[1][1], x)
            dn = lambda x, A=tr: _line(A[0][0], A[0][1], A[1][0], A[1][1], x)
            specs += [(ty+'_L', 1, up), (ty+'_S', -1, dn)]
        elif ty in ('RTOP', 'RBOT'):
            u = max(e[1] for e in E if e[2] == 1); lw = min(e[1] for e in E if e[2] == -1)
            specs += [(ty+'_L', 1, lambda x, v=u: v), (ty+'_S', -1, lambda x, v=lw: v)]
        elif ty == 'DTOP':
            g1, ga = E[0][0], E[1][0]; v = c[g1:ga+1].min(); specs.append(('DTOP_S', -1, lambda x, v=v: v))
        elif ty == 'DBOT':
            g1, ga = E[0][0], E[1][0]; v = c[g1:ga+1].max(); specs.append(('DBOT_L', 1, lambda x, v=v: v))
        for cell, sd, f in specs:
            for x in range(last+1, min(last+BO, n-1)+1):
                if sd*(c[x] - f(x)) > 0:
                    if x >= t: out.append((cell, x, sd))
                    break
    return out

def flag_events(S):
    c, h, l = S.c, S.h, S.l; n = S.n; out = []
    for b in range(42, n-4):
        if c[b] / c[b-42:b+1].min() < 1.90: continue
        for t in range(b+1, min(b+21, n-1)+1):
            lvl = h[b:t].max()
            if c[b:t].max() > c[b]: break
            if t > b+1 and l[b+1:t].min() < 0.8*c[b]: break
            if c[t] > lvl:
                if t >= b+4: out.append(('FLAG_L', t, 1))
                break
    return out

def grimes_events(S):
    c, h, l, a, e = S.c, S.h, S.l, S.atr, S.ema20; n = S.n; out = []
    for sd in (1, -1):
        cs = sd*c; hs = h if sd > 0 else l; ls = l if sd > 0 else h  # "extreme side" and "pullback side"
        for i in range(30, n-3):
            if not (a[i] > 0): continue
            if cs[i] < cs[i-19:i+1].max() or (cs[i] - cs[i-10]) < 3*a[i]: continue
            imp = (cs[i] - cs[i-10]) / 10
            for k in range(i+3, min(i+16, n-1)+1):
                seg = slice(i+1, k)
                if (sd*(hs[seg] - hs[i])).max() > 0: break
                j = i+1 + (int(np.argmin(ls[seg])) if sd > 0 else int(np.argmax(ls[seg])))
                if j - i > 10: break
                if j - i < 2 or k - j > 5: continue
                okpb = abs(ls[j] - e[j]) <= a[j] and (cs[i] - cs[j])/(j - i) < imp/3
                trig = sd*(c[k] - (h[j] if sd > 0 else l[j])) > 0
                if trig:
                    if okpb: out.append(('GRIMES_' + ('L' if sd > 0 else 'S'), k, sd))
                    break
    return out

def anti_events(S):
    c, h, l = S.c, S.h, S.l; n = S.n
    K = np.full(n, np.nan)
    for t in range(6, n):
        hh, ll = h[t-6:t+1].max(), l[t-6:t+1].min()
        K[t] = 100*(c[t]-ll)/(hh-ll) if hh > ll else 50
    D = np.full(n, np.nan); cs = np.nancumsum(np.nan_to_num(K))
    for t in range(15, n): D[t] = K[t-9:t+1].mean()
    out = []
    for t in range(20, n):
        if D[t] > D[t-3] and K[t-1] < K[t-2] < K[t-3] and K[t-1] < D[t-1] and K[t] > K[t-1]: out.append(('ANTI_L', t, 1))
        if D[t] < D[t-3] and K[t-1] > K[t-2] > K[t-3] and K[t-1] > D[t-1] and K[t] < K[t-1]: out.append(('ANTI_S', t, -1))
    return out

def streak_events(S):
    body = S.c - S.o; rng_ = S.h - S.l
    strong = (np.abs(body) >= 0.6*rng_) & (np.abs(body) >= 0.5*np.nan_to_num(S.atr)) & (rng_ > 0)
    col = np.sign(body) * strong
    out = []; run = 0; prev = 0
    for t in range(S.n):
        if col[t] != 0 and col[t] == prev: run += 1
        elif col[t] != 0: run = 1
        else: run = 0
        prev = col[t]
        if run in (3, 4, 5) and t >= 30:
            sd = int(col[t]); out.append((f'STREAK{run}_' + ('L' if sd > 0 else 'S'), t, sd))
    return out

# ---------------- candlesticks ----------------
CONT = {'MARUBOZU_W', 'MARUBOZU_B', 'RISING3', 'FALLING3', 'RISING_WINDOW', 'FALLING_WINDOW', 'UPTASUKI', 'DOWNTASUKI'}
SIDE = {'HAMMER': 1, 'HANGMAN': -1, 'INVHAMMER': 1, 'SHOOTSTAR': -1, 'ENGULF_BULL': 1, 'ENGULF_BEAR': -1,
        'HARAMI_BULL': 1, 'HARAMI_BEAR': -1, 'PIERCING': 1, 'DARKCLOUD': -1, 'MORNSTAR': 1, 'EVESTAR': -1,
        '3SOLDIERS': 1, '3CROWS': -1, 'DRAGONFLY': 1, 'GRAVESTONE': -1, 'MARUBOZU_W': 1, 'MARUBOZU_B': -1,
        'TWEEZER_BOT': 1, 'TWEEZER_TOP': -1, 'RISING3': 1, 'FALLING3': -1,
        'MORNSTAR_GAP': 1, 'EVESTAR_GAP': -1, 'ABANDBABY_BULL': 1, 'ABANDBABY_BEAR': -1,
        'RISING_WINDOW': 1, 'FALLING_WINDOW': -1, 'UPTASUKI': 1, 'DOWNTASUKI': -1}
NBARS = {'HAMMER': 1, 'HANGMAN': 1, 'INVHAMMER': 1, 'SHOOTSTAR': 1, 'DRAGONFLY': 1, 'GRAVESTONE': 1, 'MARUBOZU_W': 1, 'MARUBOZU_B': 1,
         'ENGULF_BULL': 2, 'ENGULF_BEAR': 2, 'HARAMI_BULL': 2, 'HARAMI_BEAR': 2, 'PIERCING': 2, 'DARKCLOUD': 2,
         'TWEEZER_BOT': 2, 'TWEEZER_TOP': 2, 'RISING_WINDOW': 2, 'FALLING_WINDOW': 2,
         'MORNSTAR': 3, 'EVESTAR': 3, '3SOLDIERS': 3, '3CROWS': 3, 'MORNSTAR_GAP': 3, 'EVESTAR_GAP': 3,
         'ABANDBABY_BULL': 3, 'ABANDBABY_BEAR': 3, 'UPTASUKI': 3, 'DOWNTASUKI': 3, 'RISING3': 5, 'FALLING3': 5}

def candle_events(S):
    o, h, l, c = S.o, S.h, S.l, S.c; n = S.n
    body = np.abs(c-o); rg = h-l; us = h-np.maximum(o, c); ls = np.minimum(o, c)-l
    white = c > o; black = c < o
    def roll_prev(x, k=10):  # mean of x over the 10 bars before index i
        cs = np.concatenate([[0], np.cumsum(x)]); out = np.full(n, np.nan)
        out[k:] = (cs[k:n] - cs[0:n-k]) / k; return out  # out[i] = mean x[i-10..i-1]
    aB, aR = roll_prev(body), roll_prev(rg)
    def sh(x, k):  # x shifted so that sh(x,k)[t] = x[t-k]
        y = np.full(n, np.nan) if x.dtype != bool else np.zeros(n, bool)
        y[k:] = x[:n-k]; return y
    # references taken relative to the pattern's FIRST bar: ref(k)[t] = avg over 10 bars before bar t-k
    res = {}
    def longb(k): return sh(body, k) > sh(aB, k)
    def shortb(k): return sh(body, k) < sh(aB, k)
    def doji(k): return sh(body, k) <= 0.1*sh(aR, k)
    def vshort(x, k, f): return sh(x, k) < 0.1*sh(aR, f)
    O = lambda k: sh(o, k); Hh = lambda k: sh(h, k); Ll = lambda k: sh(l, k); C = lambda k: sh(c, k)
    W = lambda k: sh(white, k); Bk = lambda k: sh(black, k); BD = lambda k: sh(body, k)
    hm = shortb(0) & (ls >= 2*body) & vshort(us, 0, 0) & (body > 0)
    res['HAMMER'] = hm; res['HANGMAN'] = hm
    ih = shortb(0) & (us >= 2*body) & vshort(ls, 0, 0) & (body > 0)
    res['INVHAMMER'] = ih; res['SHOOTSTAR'] = ih
    res['ENGULF_BULL'] = Bk(1) & W(0) & (o <= C(1)) & (c >= O(1)) & (body > BD(1))
    res['ENGULF_BEAR'] = W(1) & Bk(0) & (o >= C(1)) & (c <= O(1)) & (body > BD(1))
    res['HARAMI_BULL'] = Bk(1) & longb(1) & W(0) & shortb(0) & (np.maximum(o, c) < O(1)) & (np.minimum(o, c) > C(1))
    res['HARAMI_BEAR'] = W(1) & longb(1) & Bk(0) & shortb(0) & (np.maximum(o, c) < C(1)) & (np.minimum(o, c) > O(1))
    mid1 = (O(1)+C(1))/2
    res['PIERCING'] = Bk(1) & longb(1) & W(0) & (body > sh(aB, 1)) & (o < Ll(1)) & (c > mid1) & (c < O(1))
    res['DARKCLOUD'] = W(1) & longb(1) & Bk(0) & (body > sh(aB, 1)) & (o > Hh(1)) & (c < mid1) & (c > O(1))
    mid2 = (O(2)+C(2))/2
    ms = Bk(2) & longb(2) & (BD(1) < sh(aB, 2)) & W(0) & (c > mid2)
    es = W(2) & longb(2) & (BD(1) < sh(aB, 2)) & Bk(0) & (c < mid2)
    res['MORNSTAR'] = ms; res['EVESTAR'] = es
    res['MORNSTAR_GAP'] = ms & (np.maximum(O(1), C(1)) < np.minimum(O(2), C(2)))
    res['EVESTAR_GAP'] = es & (np.minimum(O(1), C(1)) > np.maximum(O(2), C(2)))
    a2 = sh(aB, 2); r2 = sh(aR, 2)
    def lb(k): return BD(k) > a2
    res['3SOLDIERS'] = W(2) & W(1) & W(0) & lb(2) & lb(1) & lb(0) & (C(1) > C(2)) & (c > C(1)) & \
        (O(1) > O(2)) & (O(1) < C(2)) & (o > O(1)) & (o < C(1)) & (sh(us, 2) < .1*r2) & (sh(us, 1) < .1*r2) & (us < .1*r2)
    res['3CROWS'] = Bk(2) & Bk(1) & Bk(0) & lb(2) & lb(1) & lb(0) & (C(1) < C(2)) & (c < C(1)) & \
        (O(1) < O(2)) & (O(1) > C(2)) & (o < O(1)) & (o > C(1)) & (sh(ls, 2) < .1*r2) & (sh(ls, 1) < .1*r2) & (ls < .1*r2)
    dj = doji(0) & (rg > 0)
    res['DRAGONFLY'] = dj & vshort(us, 0, 0) & (ls >= 0.6*rg)
    res['GRAVESTONE'] = dj & vshort(ls, 0, 0) & (us >= 0.6*rg)
    res['MARUBOZU_W'] = W(0) & longb(0) & vshort(us, 0, 0) & vshort(ls, 0, 0)
    res['MARUBOZU_B'] = Bk(0) & longb(0) & vshort(us, 0, 0) & vshort(ls, 0, 0)
    r1 = sh(aR, 1)
    res['TWEEZER_BOT'] = Bk(1) & W(0) & (np.abs(l - Ll(1)) <= 0.05*r1)
    res['TWEEZER_TOP'] = W(1) & Bk(0) & (np.abs(h - Hh(1)) <= 0.05*r1)
    a4 = sh(aB, 4)
    inside = np.ones(n, bool); small = np.ones(n, bool)
    for k in (1, 2, 3):
        inside &= (Hh(k) <= Hh(4)) & (Ll(k) >= Ll(4)); small &= BD(k) < a4
    res['RISING3'] = W(4) & (BD(4) > a4) & inside & small & W(0) & (body > a4) & (c > C(4))
    res['FALLING3'] = Bk(4) & (BD(4) > a4) & inside & small & Bk(0) & (body > a4) & (c < C(4))
    res['ABANDBABY_BULL'] = Bk(2) & longb(2) & (BD(1) <= .1*r2) & (Hh(1) < Ll(2)) & W(0) & (l > Hh(1)) & (c > C(2) + 0.3*BD(2))
    res['ABANDBABY_BEAR'] = W(2) & longb(2) & (BD(1) <= .1*r2) & (Ll(1) > Hh(2)) & Bk(0) & (h < Ll(1)) & (c < C(2) - 0.3*BD(2))
    res['RISING_WINDOW'] = l > Hh(1)
    res['FALLING_WINDOW'] = h < Ll(1)
    res['UPTASUKI'] = W(2) & W(1) & (Ll(1) > Hh(2)) & Bk(0) & (o < C(1)) & (o > O(1)) & (c > Hh(2)) & (c < O(1))
    res['DOWNTASUKI'] = Bk(2) & Bk(1) & (Hh(1) < Ll(2)) & W(0) & (o > C(1)) & (o < O(1)) & (c < Ll(2)) & (c > O(1))
    out = []
    a = S.atr
    for name, m in res.items():
        m = np.asarray(m, bool).copy(); m[:30] = False
        nb = NBARS[name]; sd = SIDE[name]
        for t in np.nonzero(m)[0]:
            f = t - nb + 1
            if f - 11 < 0 or not (a[f-1] > 0): continue
            leg = (c[f-1] - c[f-11]) / a[f-1]
            ctx = (sd*leg >= 2) if name in CONT else (sd*leg <= -2)
            out.append((name + '|raw', int(t), sd))
            if ctx: out.append((name + '|ctx', int(t), sd))
    return out
