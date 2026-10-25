#!/usr/bin/env python3
"""
Download long-history daily prices for the out-of-domain weekly trend test (docs/research/weekly-trend-out-of-domain.md).
Yahoo via yfinance (indices: price; stocks and funds: dividend/split-adjusted OHLC; futures: front-month, unadjusted)
and FRED (FX, close only, no key). Writes flow_data/ext/longhist/<group>__<symbol>.csv with day,open,high,low,close.

Run:  python3 longhist_download.py
"""
import io, os, time, urllib.request
import pandas as pd
import yfinance as yf

OUT = 'flow_data/ext/longhist'
GROUPS = {
    'index': ['^GSPC', '^DJI', '^IXIC', '^NYA', '^RUT', '^N225', '^FTSE', '^GDAXI', '^FCHI', '^HSI', '^GSPTSE', '^AXJO', '^BVSP',
              '^KS11', '^TWII', '^BSESN', '^MXX', '^SSMI', '^AEX', '^IBEX', '^STI', '^JKSE', '^SPGSCI'],
    'stock': ['IBM', 'KO', 'GE', 'XOM', 'PG', 'JNJ', 'MMM', 'CAT', 'DIS', 'MCD', 'MO', 'BA', 'HPQ', 'CVX', 'MRK', 'PFE', 'WMT', 'F',
              'GD', 'HON', 'ED', 'KR', 'CL', 'GIS', 'K', 'HSY', 'MSFT', 'AAPL', 'INTC', 'ORCL', 'AMGN', 'ADM', 'AEP', 'BAX', 'CSX',
              'DE', 'EMR', 'ETN', 'FDX', 'HAL', 'IP', 'LLY', 'LMT', 'NOC', 'PEP', 'SLB', 'T', 'TXN', 'UNP', 'WFC'],
    'fund': ['VFINX', 'VUSTX', 'VBMFX', 'VWEHX', 'VGPMX', 'VWINX', 'VGENX', 'VWELX', 'FMAGX', 'FCNTX', 'VFIIX', 'VWESX', 'PRGFX',
             'FRESX', 'VGSIX', 'FSPHX', 'FSELX', 'FSRBX'],
    'future': ['GC=F', 'SI=F', 'CL=F', 'NG=F', 'HG=F', 'ZC=F', 'ZW=F', 'ZS=F', 'ZB=F', 'ZN=F', 'KC=F', 'SB=F', 'CT=F', 'CC=F',
               'LE=F', 'HE=F', 'PL=F', 'PA=F', 'HO=F', 'ES=F', 'NQ=F', 'YM=F'],
}
FRED_FX = ['DEXJPUS', 'DEXUSUK', 'DEXSZUS', 'DEXCAUS', 'DEXUSAL', 'DEXUSEU', 'DEXMXUS', 'DEXKOUS', 'DEXSDUS', 'DEXNOUS',
           'DEXDNUS', 'DEXSIUS', 'DEXUSNZ', 'DEXSFUS', 'DEXINUS', 'DEXTHUS', 'DEXHKUS', 'DEXCHUS', 'DEXBZUS', 'DEXMAUS']


def yahoo(sym, group):
    d = yf.download(sym, period='max', interval='1d', auto_adjust=False, progress=False)
    if d is None or d.empty: return None
    d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
    d = d.dropna(subset=['Close'])
    k = (d['Adj Close'] / d['Close']) if group in ('stock', 'fund') else 1.0      # total return for stocks and funds
    out = pd.DataFrame({'day': d.index.tz_localize(None).normalize(), 'open': d.Open * k, 'high': d.High * k, 'low': d.Low * k, 'close': d.Close * k})
    # rows with a flat or missing range (old index history is close-only) keep the close in every column
    bad = out[['open', 'high', 'low']].isna().any(axis=1) | (out.high <= 0) | (out.low <= 0)
    for c in ('open', 'high', 'low'): out.loc[bad, c] = out.loc[bad, 'close']
    return out[out.close > 0]


def fred(sid):
    txt = urllib.request.urlopen(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}', timeout=60).read().decode()
    d = pd.read_csv(io.StringIO(txt)); d.columns = ['day', 'close']
    d['close'] = pd.to_numeric(d.close, errors='coerce'); d = d.dropna(); d['day'] = pd.to_datetime(d.day)
    for c in ('open', 'high', 'low'): d[c] = d.close
    return d[['day', 'open', 'high', 'low', 'close']]


def main():
    os.makedirs(OUT, exist_ok=True); rows = []
    for g, syms in GROUPS.items():
        for s in syms:
            try: d = yahoo(s, g)
            except Exception as e: print(f'{g} {s}: FAIL {e}'); d = None
            if d is not None and len(d):
                d.to_csv(f'{OUT}/{g}__{s.replace("^", "").replace("=", "_")}.csv', index=False)
                rows.append((g, s, d.day.min().date(), d.day.max().date(), len(d)))
            time.sleep(0.5)
    for s in FRED_FX:
        try:
            d = fred(s); d.to_csv(f'{OUT}/fx__{s}.csv', index=False); rows.append(('fx', s, d.day.min().date(), d.day.max().date(), len(d)))
        except Exception as e: print(f'fx {s}: FAIL {e}')
        time.sleep(0.5)
    M = pd.DataFrame(rows, columns=['group', 'symbol', 'first', 'last', 'rows'])
    M.to_csv(f'{OUT}/_manifest.csv', index=False); print(M.to_string())


if __name__ == '__main__':
    main()
