#!/usr/bin/env python3
"""The ONE expensive pass: every Bitcoin transaction since 2020-01-01 that moves >= 99 BTC in total.

Writes the SQL to flow_data/ext/whale/sql/ and runs it through whale_bq.py (dry run + budget + ledger).

  python3 whale_extract.py sql   [first_month] [last_month]   # write SQL only
  python3 whale_extract.py dry   [first_month] [last_month]
  python3 whale_extract.py run   <first_month> <last_month> <dest_table> <label>

Why "total output >= 99 BTC": it catches every transaction with a single output >= 100 BTC AND every
transaction that SPENDS >= 100 BTC (a sweep of a large deposit, a consolidation), because outputs =
inputs - fee. The filter reads only outputs.value, which the SELECT reads anyway, so it is free.

Compact row: inputs are aggregated by address (address, sats, n_inputs) and ALL kept, because the
sender side decides the classification (an exchange consolidating many small deposits into its
cold wallet must not look like a whale inflow). Outputs >= 0.1 BTC are kept with their position;
smaller outputs are collapsed into a count and a sum (they never decide a >= 100 BTC event).
Columns NOT read, to save bytes: ARRAY_LENGTH(inputs) (it reads EVERY input sub-field, scripts
included: 8.6 GB for one month against 0.3 GB for input_count/output_count), block_number, is_coinbase (coinbase = no inputs), input/output
index, script fields, type.
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SQL_DIR = os.path.join(HERE, "flow_data", "ext", "whale", "sql")

TEMPLATE = """
SELECT
  t.hash AS txid,
  t.block_timestamp AS ts,
  t.input_count AS n_in,
  t.output_count AS n_out,
  (SELECT CAST(IFNULL(SUM(i.value), 0) AS INT64) FROM UNNEST(t.inputs) i) AS in_v,
  (SELECT CAST(SUM(o.value) AS INT64) FROM UNNEST(t.outputs) o) AS out_v,
  ARRAY(SELECT AS STRUCT ARRAY_TO_STRING(i.addresses, ',') AS a,
                         CAST(SUM(i.value) AS INT64) AS v, COUNT(*) AS n
        FROM UNNEST(t.inputs) i GROUP BY a ORDER BY v DESC) AS ins,
  ARRAY(SELECT AS STRUCT ARRAY_TO_STRING(o.addresses, ',') AS a, CAST(o.value AS INT64) AS v, pos AS p
        FROM UNNEST(t.outputs) o WITH OFFSET pos WHERE o.value >= 10000000 ORDER BY pos) AS outs,
  (SELECT COUNT(*) FROM UNNEST(t.outputs) o WHERE o.value < 10000000) AS small_n,
  (SELECT CAST(IFNULL(SUM(o.value), 0) AS INT64) FROM UNNEST(t.outputs) o WHERE o.value < 10000000) AS small_v
FROM `bigquery-public-data.crypto_bitcoin.transactions` t
WHERE t.block_timestamp_month BETWEEN '{first}' AND '{last}'
  AND (SELECT SUM(o.value) FROM UNNEST(t.outputs) o) >= 9900000000
"""


def write_sql(first, last):
    os.makedirs(SQL_DIR, exist_ok=True)
    path = os.path.join(SQL_DIR, f"extract_{first}_{last}.sql")
    with open(path, "w") as f:
        f.write(TEMPLATE.format(first=first, last=last))
    return path


def main():
    a = sys.argv[1:]
    cmd = a[0]
    first = a[1] if len(a) > 1 else "2020-01-01"
    last = a[2] if len(a) > 2 else "2026-12-01"
    path = write_sql(first, last)
    bq = [sys.executable, os.path.join(HERE, "whale_bq.py")]
    if cmd == "sql":
        print(path)
    elif cmd == "dry":
        subprocess.run(bq + ["dry", path], check=True)
    elif cmd == "run":
        dest, label = a[3], a[4]
        subprocess.run(bq + ["run", path, label, "--dest", dest], check=True)


if __name__ == "__main__":
    main()
