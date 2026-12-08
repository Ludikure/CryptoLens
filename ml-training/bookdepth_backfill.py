"""Binance Vision USDT-M futures order-book depth → one row per symbol per UTC day.

Source: data.binance.vision/data/futures/um/daily/bookDepth/<SYM>/<SYM>-bookDepth-<day>.zip
(2023-01-01 onward). Each file holds a snapshot roughly every 30 s of the CUMULATIVE depth within
±1, 2, 3, 4, 5 % of price: columns timestamp, percentage (−5..−1 bids, 1..5 asks), depth (base),
notional (USD).

Why daily and why from Vision: the box's live order book (fapi/v1/depth, 500 levels) reaches only
±0.14% on BTC and ±0.37% on ETH, so it cannot measure these bands live. The plan is a slow
liquidity feature LAGGED two days, which serving can build from the same Vision files: identical
in training and serving by construction. See docs/research/ml-v16-depth-taker.md.

Output: flow_data/ext/bookdepth/<SYM>.csv with, per UTC day:
  n            snapshots in the file
  b1..b5       median over the day's snapshots of bid notional within 1..5 %
  a1..a5       same, asks
  imb1, imb5   median of (bid − ask) / (bid + ask) at 1 % and 5 %
Each zip is parsed in memory and never written to disk (≈ 45 GB in total if kept).
Resumable: a (symbol, month) whose days are all present in the output is skipped.

    python3 bookdepth_backfill.py [--symbols BTCUSDT,ETHUSDT] [--workers 16]
"""
import argparse, io, os, sys, time, zipfile, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, timedelta

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'flow_data', 'ext', 'bookdepth')
BASE = 'https://data.binance.vision/data/futures/um/daily/bookDepth'
START = date(2023, 1, 1)
FUT_NAME = {'PEPEUSDT': '1000PEPEUSDT'}   # futures symbol differs from spot
COLS = ['n'] + [f'b{i}' for i in range(1, 6)] + [f'a{i}' for i in range(1, 6)] + ['imb1', 'imb5']


def fetch(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 ** k)
        except Exception:
            time.sleep(2 ** k)
    raise RuntimeError(f'failed after {tries} tries: {url}')


def aggregate(raw: bytes):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        df = pd.read_csv(z.open(z.namelist()[0]))
    w = df.pivot_table(index='timestamp', columns='percentage', values='notional', aggfunc='last')
    need = [-1, -2, -3, -4, -5, 1, 2, 3, 4, 5]
    if any(p not in w.columns for p in need):
        return None
    w = w[need].dropna()
    if not len(w):
        return None
    b = w[[-1, -2, -3, -4, -5]].to_numpy(); a = w[[1, 2, 3, 4, 5]].to_numpy()
    with np.errstate(invalid='ignore', divide='ignore'):
        imb1 = (b[:, 0] - a[:, 0]) / (b[:, 0] + a[:, 0])
        imb5 = (b[:, 4] - a[:, 4]) / (b[:, 4] + a[:, 4])
    return [len(w), *np.median(b, axis=0), *np.median(a, axis=0), np.nanmedian(imb1), np.nanmedian(imb5)]


def job(sym, d):
    fs = FUT_NAME.get(sym, sym)
    raw = fetch(f'{BASE}/{fs}/{fs}-bookDepth-{d.isoformat()}.zip')
    if raw is None:
        return sym, d, None
    return sym, d, aggregate(raw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--symbols', default=None)
    ap.add_argument('--workers', type=int, default=16)
    ap.add_argument('--end', default=None, help='last day (default: two days ago, UTC)')
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    syms = a.symbols.split(',') if a.symbols else sorted(
        f[:-4] for f in os.listdir(os.path.join(HERE, 'csv_exports_v14')) if f.endswith('.csv'))
    end = date.fromisoformat(a.end) if a.end else (pd.Timestamp.utcnow().date() - timedelta(days=2))
    all_days = [START + timedelta(days=i) for i in range((end - START).days + 1)]

    for sym in syms:
        path = os.path.join(OUT, f'{sym}.csv')
        have = pd.read_csv(path, parse_dates=['date']) if os.path.exists(path) else pd.DataFrame(columns=['date', 'missing'] + COLS)
        done = set(pd.to_datetime(have['date']).dt.date) if len(have) else set()
        todo = [d for d in all_days if d not in done]
        if not todo:
            print(f'{sym}: complete ({len(done)} days)', flush=True); continue
        t0 = time.time(); rows = []
        with ThreadPoolExecutor(a.workers) as ex:
            for fut in as_completed([ex.submit(job, sym, d) for d in todo]):
                s, d, agg = fut.result()
                rows.append({'date': pd.Timestamp(d), 'missing': int(agg is None),
                             **({c: v for c, v in zip(COLS, agg)} if agg else {})})
        new = pd.DataFrame(rows)
        out = pd.concat([have, new]).sort_values('date') if len(have) else new.sort_values('date')
        out.to_csv(path, index=False, float_format='%.6g', date_format='%Y-%m-%d')
        got = int((new['missing'] == 0).sum())
        print(f'{sym}: +{len(new)} days ({got} with data, {len(new) - got} missing) in {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    sys.exit(main())
