#!/usr/bin/env python3
"""
Backfill for docs/research/flow-positioning-direction.md — 5-minute BTC spot/perp flow + positioning.

Sources (all public, no keys):
  binance_spot   data.binance.vision spot 5m klines        (taker-buy base volume = aggressive buys)
  binance_perp   data.binance.vision USD-M 5m klines         (same, perpetual)
  binance_fund   data.binance.vision USD-M fundingRate       (settled rate + interval hours)
  binance_metr   data.binance.vision USD-M daily metrics     (5m OI in BTC; extends vision_backfill/metrics)
  bybit_spot     public.bybit.com spot trades (side = taker) -> 5m buy/sell BTC volume
  okx_spot       static.okx.com spot trades (side = taker)   -> 5m buy/sell BTC volume

Raw tick files are aggregated per day and discarded. Resumable: a day/month already written is skipped.

Run:  python3 flow_backfill.py [source ...]      (default: all)
"""
import csv, gzip, io, os, sys, time, zipfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, timedelta

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flow_data')
START = date(2022, 11, 10)          # Bybit spot's first file: the start of the three-exchange sample
END = date(2026, 9, 18)
# Pre-sample extension (docs/research/flow-presample-h3-h4.md): FLOW_START / FLOW_END override the
# window. Files are keyed by month/day, so both runs write into the same directories.
if os.environ.get('FLOW_START'):
    START = date.fromisoformat(os.environ['FLOW_START'])
if os.environ.get('FLOW_END'):
    END = date.fromisoformat(os.environ['FLOW_END'])
BAR = 300_000                        # 5 minutes, ms
UA = {'User-Agent': 'Mozilla/5.0'}


def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (k + 1))
        except Exception:
            time.sleep(2 * (k + 1))
    raise RuntimeError(f'failed: {url}')


def months(a, b):
    y, m = a.year, a.month
    while (y, m) <= (b.year, b.month):
        yield y, m
        m += 1
        if m == 13:
            y, m = y + 1, 1


def days(a, b):
    d = a
    while d <= b:
        yield d
        d += timedelta(days=1)


def to_ms(t):
    t = int(float(t))
    return t // 1000 if t > 10**14 else t          # 2025+ spot files are microseconds


# ── Binance klines (spot / perp): keep open time, OHLC, volume, taker-buy volume, trades ──────────
def binance_klines(kind):
    base = {'spot': 'https://data.binance.vision/data/spot', 'perp': 'https://data.binance.vision/data/futures/um'}[kind]
    d = os.path.join(OUT, f'binance_{kind}'); os.makedirs(d, exist_ok=True)
    jobs = [(f'{y}-{m:02d}', f'{base}/monthly/klines/BTCUSDT/5m/BTCUSDT-5m-{y}-{m:02d}.zip')
            for y, m in months(START.replace(day=1), date(END.year, END.month - 1, 1))]
    jobs += [(x.isoformat(), f'{base}/daily/klines/BTCUSDT/5m/BTCUSDT-5m-{x.isoformat()}.zip')
             for x in days(END.replace(day=1), END)]

    def one(tag, url):
        fn = os.path.join(d, f'{tag}.csv')
        if os.path.exists(fn):
            return tag, 'held'
        raw = get(url)
        if raw is None:
            return tag, 'missing'
        with zipfile.ZipFile(io.BytesIO(raw)) as z, open(fn + '.tmp', 'w', newline='') as f:
            w = csv.writer(f); w.writerow(['ts', 'open', 'high', 'low', 'close', 'volume', 'taker_buy', 'trades'])
            for line in io.TextIOWrapper(z.open(z.namelist()[0])):
                p = line.strip().split(',')
                if not p[0].isdigit():
                    continue
                w.writerow([to_ms(p[0]), p[1], p[2], p[3], p[4], p[5], p[9], p[8]])
        os.replace(fn + '.tmp', fn)
        return tag, 'ok'
    return jobs, one


def binance_funding():
    d = os.path.join(OUT, 'binance_fund'); os.makedirs(d, exist_ok=True)
    jobs = [(f'{y}-{m:02d}', f'https://data.binance.vision/data/futures/um/monthly/fundingRate/BTCUSDT/BTCUSDT-fundingRate-{y}-{m:02d}.zip')
            for y, m in months(date(START.year - (START.month <= 3), (START.month - 4) % 12 + 1, 1),
                               date(END.year, END.month - 1, 1))]   # 3 months early: funding z warm-up

    def one(tag, url):
        fn = os.path.join(d, f'{tag}.csv')
        if os.path.exists(fn):
            return tag, 'held'
        raw = get(url)
        if raw is None:
            return tag, 'missing'
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            open(fn, 'wb').write(z.read(z.namelist()[0]))
        return tag, 'ok'
    return jobs, one


def binance_metrics():
    d = os.path.join(OUT, 'binance_metr'); os.makedirs(d, exist_ok=True)
    jobs = [(x.isoformat(), f'https://data.binance.vision/data/futures/um/daily/metrics/BTCUSDT/BTCUSDT-metrics-{x.isoformat()}.zip')
            for x in days(date(2026, 8, 15), END)]

    def one(tag, url):
        fn = os.path.join(d, f'{tag}.csv')
        if os.path.exists(fn):
            return tag, 'held'
        raw = get(url)
        if raw is None:
            return tag, 'missing'
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            open(fn, 'wb').write(z.read(z.namelist()[0]))
        return tag, 'ok'
    return jobs, one


# ── tick trades → 5m aggressive buy / sell volume (BTC) ───────────────────────────────────────────
# Module-level so a ProcessPool can pickle it: parsing millions of trades a day is CPU-bound, and the
# first version (csv.DictReader in threads) was GIL-bound at ~2 files/s.
def trade_url(exchange, x):
    if exchange == 'bybit':
        return f'https://public.bybit.com/spot/BTCUSDT/BTCUSDT_{x.isoformat()}.csv.gz'
    return (f'https://static.okx.com/cdn/okex/traderecords/trades/daily/{x.strftime("%Y%m%d")}/'
            f'BTC-USDT-trades-{x.isoformat()}.zip')


def trade_day(exchange, tag, u):
    import pandas as pd
    d = os.path.join(OUT, f'{exchange}_spot')
    fn = os.path.join(d, f'{tag}.csv')
    if os.path.exists(fn):
        return tag, 'held'
    raw = get(u)
    if raw is None:
        return tag, 'missing'
    if exchange == 'bybit':
        df = pd.read_csv(io.BytesIO(raw), compression='gzip', usecols=['timestamp', 'volume', 'side'])
        ts, qty, side = df['timestamp'], df['volume'], df['side']
    else:
        z = zipfile.ZipFile(io.BytesIO(raw))
        df = pd.read_csv(z.open(z.namelist()[0]), usecols=['created_time', 'size', 'side'])
        ts, qty, side = df['created_time'], df['size'], df['side']
    ts = ts.astype('int64')
    ts = ts.where(ts <= 10**14, ts // 1000)
    buy = side.str.lower().eq('buy')
    g = pd.DataFrame({'ts': ts - ts % BAR, 'buy': qty.where(buy, 0.0), 'sell': qty.where(~buy, 0.0), 'trades': 1})
    g = g.groupby('ts').sum().reset_index()
    g.to_csv(fn + '.tmp', index=False, float_format='%.8f')
    os.replace(fn + '.tmp', fn)
    return tag, 'ok'


def run_trades(exchange):
    from concurrent.futures import ProcessPoolExecutor
    os.makedirs(os.path.join(OUT, f'{exchange}_spot'), exist_ok=True)
    jobs = [(x.isoformat(), trade_url(exchange, x)) for x in days(START, END)]
    t0 = time.time(); stats = {}
    with ProcessPoolExecutor(8) as ex:
        futs = [ex.submit(trade_day, exchange, tag, u) for tag, u in jobs]
        for i, f in enumerate(as_completed(futs), 1):
            tag, st = f.result()
            stats[st] = stats.get(st, 0) + 1
            if st == 'missing':
                print(f'  {exchange} missing {tag}', flush=True)
            if i % 100 == 0:
                print(f'  {exchange}_spot {i}/{len(jobs)} {stats} [{time.time()-t0:.0f}s]', flush=True)
    print(f'{exchange}_spot: {stats}  [{time.time()-t0:.0f}s]', flush=True)


SOURCES = {
    'binance_spot': lambda: binance_klines('spot'),
    'binance_perp': lambda: binance_klines('perp'),
    'binance_fund': binance_funding,
    'binance_metr': binance_metrics,
}


def main():
    wanted = sys.argv[1:] or list(SOURCES) + ['bybit_spot', 'okx_spot']
    for name in wanted:
        if name in ('bybit_spot', 'okx_spot'):
            run_trades(name.split('_')[0]); continue
        jobs, one = SOURCES[name]()
        t0 = time.time(); stats = {}
        workers = 6 if name.endswith('_spot') and not name.startswith('binance') else 4
        with ThreadPoolExecutor(workers) as ex:
            futs = [ex.submit(one, tag, u) for tag, u in jobs]
            for i, f in enumerate(as_completed(futs), 1):
                tag, st = f.result()
                stats[st] = stats.get(st, 0) + 1
                if st == 'missing':
                    print(f'  {name} missing {tag}', flush=True)
                if i % 100 == 0:
                    print(f'  {name} {i}/{len(jobs)} {stats} [{time.time()-t0:.0f}s]', flush=True)
        print(f'{name}: {stats}  [{time.time()-t0:.0f}s]', flush=True)


if __name__ == '__main__':
    main()
