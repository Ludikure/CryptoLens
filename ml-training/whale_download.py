#!/usr/bin/env python3
"""Download a whale_flows table to a local gzipped CSV through tabledata.list (free: no query bytes).

  python3 whale_download.py <table> [workers]

Parallel workers page disjoint startIndex ranges; each writes its own part file, merged at the end in
range order. Access token from `gcloud auth print-access-token`, refreshed every 40 minutes.
"""
import concurrent.futures as cf, csv, gzip, os, subprocess, sys, threading, time
import requests

PROJECT = "gen-lang-client-0021406650"
DATASET = "whale_flows"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "flow_data", "ext", "whale", "local")
GCLOUD = "/opt/homebrew/share/google-cloud-sdk/bin/gcloud"
_tok = {"t": None, "at": 0}
_lock = threading.Lock()


def token():
    with _lock:
        if _tok["t"] is None or time.time() - _tok["at"] > 2400:
            _tok["t"] = subprocess.run([GCLOUD, "auth", "print-access-token"], capture_output=True,
                                       text=True, check=True).stdout.strip()
            _tok["at"] = time.time()
        return _tok["t"]


def url(table):
    return f"https://bigquery.googleapis.com/bigquery/v2/projects/{PROJECT}/datasets/{DATASET}/tables/{table}/data"


def meta(table):
    r = requests.get(f"https://bigquery.googleapis.com/bigquery/v2/projects/{PROJECT}/datasets/{DATASET}/tables/{table}",
                     headers={"Authorization": "Bearer " + token()}, timeout=60)
    r.raise_for_status()
    j = r.json()
    return int(j["numRows"]), [f["name"] for f in j["schema"]["fields"]]


def fetch(table, start, n):
    for attempt in range(8):
        try:
            r = requests.get(url(table), params={"startIndex": start, "maxResults": n},
                             headers={"Authorization": "Bearer " + token()}, timeout=180)
            if r.status_code == 200:
                return [[c["v"] for c in row["f"]] for row in r.json().get("rows", [])]
            if r.status_code in (401,):
                _tok["t"] = None
            time.sleep(2 ** attempt)
        except requests.RequestException:
            time.sleep(2 ** attempt)
    raise RuntimeError(f"failed {table} {start}")


def worker(table, lo, hi, page, path):
    done = 0
    with gzip.open(path, "wt", newline="") as f:
        w = csv.writer(f)
        s = lo
        while s < hi:
            rows = fetch(table, s, min(page, hi - s))
            if not rows:
                break
            w.writerows(rows)
            s += len(rows)
            done += len(rows)
    return done


def main():
    table = sys.argv[1]
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    page = int(sys.argv[3]) if len(sys.argv) > 3 else 40000
    os.makedirs(OUT, exist_ok=True)
    n, cols = meta(table)
    step = (n + workers - 1) // workers
    parts = [(i * step, min(n, (i + 1) * step), os.path.join(OUT, f"{table}.part{i:02d}.csv.gz")) for i in range(workers)]
    t0 = time.time()
    with cf.ThreadPoolExecutor(workers) as ex:
        got = sum(ex.map(lambda p: worker(table, p[0], p[1], page, p[2]), parts))
    final = os.path.join(OUT, f"{table}.csv.gz")
    with gzip.open(final, "wt", newline="") as out:
        out.write(",".join(cols) + "\n")
        for _, _, p in parts:
            with gzip.open(p, "rt") as f:
                for line in f:
                    out.write(line)
            os.remove(p)
    print(f"{table}: {got} of {n} rows in {time.time()-t0:.0f}s -> {final}")
    if got != n:
        raise SystemExit("ROW COUNT MISMATCH")


if __name__ == "__main__":
    main()
