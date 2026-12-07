#!/usr/bin/env python3
"""Large point-in-time BTC inflows into offshore exchanges -> BTC over the next 4h / 24h / 72h.
Pre-declared in docs/research/whale-inflow-test.md. Modes:

  events   build the per-event table (point-in-time labels, hop flag, sender cluster) and count units.
           Reads no prices.
  power    placebo CI width: the real event hours shifted by whole years (one offset for all), so the
           weekly clustering is kept and the outcomes say nothing about inflows.
  dev      development 2020-01-01 -> 2025-12-28, the verdict.
  holdout  2025-12-29 -> 2026-12-05, opened once and only if development is SUPPORTED.
"""
import collections, csv, glob, gzip, io, json, os, sys, zipfile
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, 'flow_data', 'ext', 'whale'); C = os.path.join(W, 'cache')
EVENTS = os.path.join(W, 'inflow_events_pit.csv.gz')
VC = os.path.join(HERE, 'vision_cache')
MAJOR9 = {'Binance', 'Deribit', 'Crypto.com', 'Gemini', 'OKX', 'Bitfinex', 'HTX', 'Bybit', 'Bitstamp'}
H = 3600; WEEK = 7 * 86400
t = lambda s: int(pd.Timestamp(s, tz='UTC').timestamp())
DEV = (t('2020-01-01'), t('2025-12-29')); HOLD = (t('2025-12-29'), t('2026-12-05'))
SPLIT = t('2023-01-01')
RECOG_MAX = 24 * H            # a deposit recognised more than 24h after its block is not an event
HORIZONS = (4, 24, 72)
FEE = 0.171                   # % round trip (the user's measured Coinbase futures cost)
BAR = 0.20                    # % excess 24h return the claimed direction must reach
DRAWS = 5000


# ---------------------------------------------------------------- events (no prices)
def build_events():
    g = lambda n: np.load(os.path.join(C, n + '.npy'))
    txid = g('tx_txid'); in_tx, in_addr, in_v = g('in_tx'), g('in_addr'), g('in_v')
    out_tx, out_addr = g('out_tx'), g('out_addr'); root = g('cioh_root'); tx_t = g('tx_t')
    N = len(txid); ist = np.searchsorted(in_tx, np.arange(N + 1))
    rows = [r for r in csv.DictReader(gzip.open(os.path.join(W, 'events_pit.csv.gz'), 'rt')) if r['direction'] == 'in']
    need = {r['txid'].encode() for r in rows}
    pos = {x: i for i, x in enumerate(txid.tolist()) if x in need}
    # senders paid by any labelled exchange in the 7 days before (labels as known at the paying tx)
    L1, tau1 = g('lab_pit'), g('tau_pit')
    ents = list(csv.DictReader(open(os.path.join(W, 'entities.csv'))))
    is_ex = np.array([e['category'] == 'exchange' for e in ents])
    il = L1[in_addr].astype(np.int64)
    m = (il >= 0) & is_ex[np.where(il >= 0, il, 0)] & (tau1[in_addr] <= tx_t[in_tx])
    exin = np.zeros(N, bool); exin[in_tx[m]] = True
    paid = collections.defaultdict(list)
    mm = exin[out_tx]
    for a, tt in zip(out_addr[mm].tolist(), tx_t[out_tx[mm]].tolist()):
        paid[a].append(tt)
    out = []
    for r in rows:
        T = pos[r['txid'].encode()]
        j = ist[T] + int(np.argmax(in_v[ist[T]:ist[T + 1]]))
        tt = int(tx_t[T])
        hop = any(tt - 7 * 86400 <= tf <= tt for a in in_addr[ist[T]:ist[T + 1]].tolist() for tf in paid.get(a, ()))
        out.append((r['txid'], int(r['block_time']), int(r['known_time']), r['exchange'], float(r['btc']), int(hop), int(root[in_addr[j]])))
    df = pd.DataFrame(out, columns=['txid', 'block_time', 'known_time', 'exchange', 'btc', 'hop', 'sender'])
    df.to_csv(EVENTS, index=False, compression='gzip')
    print(f'wrote {EVENTS}: {len(df)} point-in-time inflows >= 100 BTC')
    return df


def episodes(ev, thr, unit='exchange', scope=MAJOR9):
    """Event hours: point-in-time inflows recognised within 24h, senders not recently paid by an
    exchange, into `scope`, summed per (exchange, hour of recognition) [or per (sender, exchange, hour)],
    kept where the sum >= thr, then merged across exchanges into one row per hour."""
    e = ev[(ev.hop == 0) & ((ev.known_time - ev.block_time) <= RECOG_MAX) & ev.exchange.isin(scope)].copy()
    e['hour'] = e.known_time // H
    keys = ['exchange', 'hour'] if unit == 'exchange' else ['sender', 'exchange', 'hour']
    a = e.groupby(keys, as_index=False).btc.sum()
    a = a[a.btc >= thr]
    hrs = a.groupby('hour', as_index=False).agg(btc=('btc', 'sum'), n_ex=('exchange', 'nunique'))
    hrs['entry'] = (hrs.hour + 2) * H          # close of the hour AFTER the recognition hour
    return hrs.sort_values('entry').reset_index(drop=True)


def count_units(ev):
    for unit in ('exchange', 'sender'):
        for thr in (1000, 5000):
            for nm, scope in (('major9', MAJOR9), ('Kraken', {'Kraken'})):
                hrs = episodes(ev, thr, unit, scope)
                for lab, (a, b) in (('dev', DEV), ('dev 2020-22', (DEV[0], SPLIT)), ('dev 2023-25', (SPLIT, DEV[1])), ('holdout', HOLD)):
                    x = hrs[(hrs.entry >= a) & (hrs.entry < b)]
                    print(f'  unit={unit:8s} >= {thr:5d} {nm:7s} {lab:12s} hours {len(x):5d}  weeks {x.entry.floordiv(WEEK).nunique():4d}')


# ---------------------------------------------------------------- prices
def btc_hourly():
    p = pd.read_csv(os.path.join(HERE, 'vision_backfill', 'klines_long', 'BTCUSDT.csv'))
    p = p.rename(columns={p.columns[0]: 'ts'})[['ts', 'open', 'high', 'low', 'close']]
    extra = []
    for f in sorted(glob.glob(os.path.join(VC, 'spot__*__klines__BTCUSDT__1h__*.zip'))):
        with zipfile.ZipFile(f) as z:
            txt = z.read(z.namelist()[0]).decode()
        for c in csv.reader(io.StringIO(txt)):
            if not c or not c[0].isdigit():
                continue
            ot = int(c[0]); ts = ot // 1_000_000 if ot > 1e15 else ot // 1000   # Vision switched ms -> µs in 2025
            extra.append((ts, float(c[1]), float(c[2]), float(c[3]), float(c[4])))
    p = pd.concat([p, pd.DataFrame(extra, columns=['ts', 'open', 'high', 'low', 'close'])])
    p = p.drop_duplicates('ts', keep='first').sort_values('ts').reset_index(drop=True)
    p['ts'] = p.ts.astype(np.int64)
    p = p[(p.ts >= DEV[0] - 30 * 86400) & (p.ts < HOLD[1] + 4 * 86400)].reset_index(drop=True)
    gaps = np.flatnonzero(np.diff(p.ts.to_numpy()) != H)
    grid = np.arange(p.ts.iloc[0], p.ts.iloc[-1] + H, H)
    p = p.set_index('ts').reindex(grid).rename_axis('ts').reset_index()     # a missing hour stays NaN
    print(f'BTC hourly {pd.to_datetime(p.ts.iloc[0], unit="s")} -> {pd.to_datetime(p.ts.iloc[-1], unit="s")}, '
          f'{len(p)} bars, {len(gaps)} gaps')
    return p


def frame(p):
    """One row per hourly CLOSE time c (= bar ts + 1h): prior momentum and forward returns from c."""
    close = p.close.to_numpy(); c = p.ts.to_numpy() + H
    f = pd.DataFrame({'entry': c})
    lc = np.log(close)
    for h in HORIZONS:
        fw = np.full(len(lc), np.nan); fw[:-h] = (lc[h:] - lc[:-h]) * 100; f[f'fwd{h}'] = fw
    for h in (4, 24):
        bk = np.full(len(lc), np.nan); bk[h:] = (lc[h:] - lc[:-h]) * 100; f[f'past{h}'] = bk
    f['half'] = pd.to_datetime(f.entry, unit='s').dt.year * 2 + (pd.to_datetime(f.entry, unit='s').dt.month > 6)
    # momentum cells within each half-year: past-24h quintile x past-4h tercile
    f['q24'] = f.groupby('half').past24.transform(lambda s: pd.qcut(s, 5, labels=False, duplicates='drop'))
    f['q4'] = f.groupby('half').past4.transform(lambda s: pd.qcut(s, 3, labels=False, duplicates='drop'))
    f['cell'] = f.half.astype(str) + '_' + f.q24.astype(str) + '_' + f.q4.astype(str)
    return f.dropna(subset=['past24', 'past4']).reset_index(drop=True)


def attach(f, entries, window):
    """Event rows with their momentum-matched control mean. Control pool: every hour in the window
    except the 72h AFTER each event (never before it)."""
    a, b = window
    E = f[f.entry.isin(set(entries))].copy()
    E = E[(E.entry >= a) & (E.entry < b)]
    excl = np.zeros(len(f), bool)
    ent = np.sort(np.asarray(list(entries)))
    i = np.searchsorted(ent, f.entry.to_numpy(), side='right') - 1
    ok = i >= 0
    excl[ok] = (f.entry.to_numpy()[ok] - ent[i[ok]]) < 72 * H
    pool = f[(~excl) & (f.entry >= a) & (f.entry < b)]
    pool.attrs['all24'] = f[(f.entry >= a) & (f.entry < b)].fwd24.mean()
    for h in HORIZONS:
        cm = pool.groupby('cell')[f'fwd{h}'].mean()
        cd = pool.groupby('cell')[f'fwd{h}'].apply(lambda s: (s < 0).mean())
        E[f'ctl{h}'] = E.cell.map(cm); E[f'ctldown{h}'] = E.cell.map(cd)
        E[f'ex{h}'] = E[f'fwd{h}'] - E[f'ctl{h}']
    E['week'] = E.entry // WEEK
    return E.dropna(subset=[f'ex{h}' for h in HORIZONS]), pool


def wboot(E, col, seed=0, draws=DRAWS):
    wk = E.week.to_numpy(); uw = np.unique(wk); by = [np.flatnonzero(wk == w) for w in uw]
    x = E[col].to_numpy(); rng = np.random.default_rng(seed)
    m = np.empty(draws)
    for k in range(draws):
        idx = np.concatenate([by[j] for j in rng.integers(0, len(uw), len(uw))]); m[k] = x[idx].mean()
    return np.percentile(m, [2.5, 97.5])


def report(E, pool, title):
    print(f'\n== {title}: {len(E)} event hours, {E.week.nunique()} weeks ==')
    print(f'  control sanity: pool mean fwd24 {pool.fwd24.mean():+.3f}% vs all-hours {pool.attrs["all24"]:+.3f}% '
          f'(event-matched control mean {E.ctl24.mean():+.3f}%)')
    res = {}
    for h in HORIZONS:
        lo, hi = wboot(E, f'ex{h}')
        short_net = -E[f'fwd{h}'] - FEE
        res[h] = dict(ex=E[f'ex{h}'].mean(), lo=lo, hi=hi, med_ex=E[f'ex{h}'].median(),
                      down=(E[f'fwd{h}'] < 0).mean(), ctl_down=E[f'ctldown{h}'].mean(),
                      net=short_net.mean(), net_med=short_net.median())
        r = res[h]
        print(f'  {h:2d}h  excess {r["ex"]:+.3f}% [{lo:+.3f}, {hi:+.3f}]  median excess {r["med_ex"]:+.3f}%  '
              f'P(down) {r["down"]:.3f} vs control {r["ctl_down"]:.3f}  SHORT net mean {r["net"]:+.3f}% median {r["net_med"]:+.3f}%')
    return res


def build_all(thr=1000, unit='exchange', scope=MAJOR9):
    ev = pd.read_csv(EVENTS)
    hrs = episodes(ev, thr, unit, scope)
    f = frame(btc_hourly())
    return hrs, f


def power():
    hrs, f = build_all()
    real = hrs.entry.to_numpy()
    widths = []
    for k in (-3, -2, -1, 1, 2, 3):
        sh = real + k * 52 * WEEK
        sh = sh[(sh >= DEV[0]) & (sh < DEV[1])]
        E, _ = attach(f, sh, DEV)
        lo, hi = wboot(E, 'ex24', draws=2000)
        widths.append((hi - lo) / 2)
        print(f'  placebo shift {k:+d}y: {len(E)} hours, {E.week.nunique()} weeks, 24h excess CI half-width {(hi - lo) / 2:.3f}%')
    print(f'median CI half-width {np.median(widths):.3f}% (range {min(widths):.3f}-{max(widths):.3f}); '
          f'MDE80 ≈ {2.8 * np.median(widths) / 1.96:.3f}%')


def verdict(res, halves):
    r = res[24]
    sup = (r['hi'] < 0 and r['ex'] <= -BAR and r['med_ex'] < 0 and r['net'] > 0 and r['net_med'] > 0
           and all(h[24]['ex'] < 0 for h in halves) and res[4]['ex'] < 0 and res[72]['ex'] < 0)
    if sup:
        return 'SUPPORTED'
    if r['lo'] > -BAR:
        return 'NOT SUPPORTED'
    return 'INCONCLUSIVE'


def dev():
    hrs, f = build_all()
    E, pool = attach(f, hrs.entry.to_numpy(), DEV)
    res = report(E, pool, 'PRIMARY: major-9 exchange-hours >= 1,000 BTC, development 2020-01 -> 2025-12')
    halves = []
    for lab, w in (('2020-22', (DEV[0], SPLIT)), ('2023-25', (SPLIT, DEV[1]))):
        Eh, ph = attach(f, hrs.entry.to_numpy(), w)
        halves.append(report(Eh, ph, f'half {lab}'))
    v = verdict(res, halves)
    print(f'\nDEVELOPMENT VERDICT (primary): {v}')
    yrs = pd.to_datetime(E.entry, unit='s').dt.year
    print('  24h excess by year:', {int(y): round(E.ex24[yrs == y].mean(), 3) for y in sorted(yrs.unique())})
    ev = pd.read_csv(EVENTS)
    for lab, thr, unit, scope in (('>= 5,000 BTC (second arm)', 5000, 'exchange', MAJOR9),
                                  ('sender-cluster unit >= 1,000 (aggregation look-ahead)', 1000, 'sender', MAJOR9),
                                  ('Kraken only >= 1,000 (descriptive)', 1000, 'exchange', {'Kraken'})):
        h2 = episodes(ev, thr, unit, scope)
        E2, p2 = attach(f, h2.entry.to_numpy(), DEV)
        if len(E2):
            report(E2, p2, f'secondary: {lab}')
    return v


def holdout():
    hrs, f = build_all()
    E, pool = attach(f, hrs.entry.to_numpy(), HOLD)
    res = report(E, pool, 'HOLDOUT 2025-12-29 -> 2026-12-05 (one look)')
    ok = res[24]['ex'] < 0 and res[24]['net'] > 0
    print(f'\nHOLDOUT: {"CONFIRMS" if ok else "DOES NOT CONFIRM"} (needs 24h excess < 0 and SHORT net mean > 0)')


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'events'
    if mode == 'events':
        count_units(build_events())
    elif mode == 'power':
        power()
    elif mode == 'dev':
        dev()
    elif mode == 'holdout':
        holdout()
