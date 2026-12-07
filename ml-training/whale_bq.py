#!/usr/bin/env python3
"""BigQuery wrapper with a hard byte budget and a ledger, for the whale exchange-flow feasibility.

Every query is DRY-RUN first; the run is refused if the ledger's billed total plus the dry-run
estimate would exceed BUDGET_BYTES; the run itself carries --maximum_bytes_billed so BigQuery also
refuses anything over the estimate (+5%). Billed bytes are read back from the job and appended to
flow_data/ext/whale/bq_ledger.csv.

  python3 whale_bq.py dry  <sql_file>
  python3 whale_bq.py run  <sql_file> <label> [--dest whale_flows.table] [--csv out.csv]
  python3 whale_bq.py ledger
"""
import csv, datetime as dt, json, math, os, subprocess, sys, uuid

PROJECT = "gen-lang-client-0021406650"
BUDGET_BYTES = 500 * 10**9
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "flow_data", "ext", "whale")
LEDGER = os.path.join(OUT_DIR, "bq_ledger.csv")
BQ = ["bq", f"--project_id={PROJECT}", "--headless"]
ENV = dict(os.environ, PATH="/opt/homebrew/share/google-cloud-sdk/bin:" + os.environ.get("PATH", ""))


def ledger_rows():
    if not os.path.exists(LEDGER):
        return []
    with open(LEDGER) as f:
        return list(csv.DictReader(f))


def billed_total():
    return sum(int(r["bytes_billed"] or 0) for r in ledger_rows())


def dry(sql):
    p = subprocess.run(BQ + ["query", "--use_legacy_sql=false", "--dry_run", "--format=prettyjson", sql],
                       capture_output=True, text=True, env=ENV)
    if p.returncode != 0:
        raise SystemExit("dry run failed:\n" + p.stdout + p.stderr)
    j = json.loads(p.stdout)
    return int(j["statistics"]["totalBytesProcessed"])


def run(sql, label, dest=None, csv_out=None, sql_file=""):
    est = dry(sql)
    used = billed_total()
    # BigQuery bills a minimum of 10 MB per referenced table; round the estimate up for the check.
    est_billed = max(est, 10 * 2**20)
    if used + est_billed > BUDGET_BYTES:
        raise SystemExit(f"REFUSED: ledger {used/1e9:.2f} GB + estimate {est_billed/1e9:.2f} GB "
                         f"> budget {BUDGET_BYTES/1e9:.0f} GB")
    cap = int(math.ceil(est_billed * 1.05)) + 20 * 2**20
    job = "whale_" + dt.datetime.now(dt.UTC).strftime("%Y%m%d_%H%M%S_") + uuid.uuid4().hex[:6]
    cmd = BQ + ["query", "--use_legacy_sql=false", f"--job_id={job}", f"--maximum_bytes_billed={cap}"]
    if dest:
        cmd += [f"--destination_table={PROJECT}:{dest}", "--replace", "--allow_large_results"]
    if csv_out:
        cmd += ["--format=csv", "--max_rows=2000000"]
    else:
        cmd += ["--format=none"]
    cmd.append(sql)
    p = subprocess.run(cmd, capture_output=True, text=True, env=ENV)
    # Record whatever was billed even if the job failed.
    s = subprocess.run(BQ + ["show", "--format=prettyjson", "-j", job], capture_output=True, text=True, env=ENV)
    billed = processed = 0
    if s.returncode == 0:
        st = json.loads(s.stdout).get("statistics", {})
        q = st.get("query", {})
        billed = int(q.get("totalBytesBilled", 0) or 0)
        processed = int(q.get("totalBytesProcessed", 0) or 0)
    new = not os.path.exists(LEDGER)
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(LEDGER, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["utc", "label", "job_id", "bytes_dry", "bytes_processed", "bytes_billed",
                        "cum_billed", "dest", "sql_file", "ok"])
        w.writerow([dt.datetime.now(dt.UTC).isoformat(timespec="seconds"), label, job, est, processed, billed,
                    used + billed, dest or "", sql_file, p.returncode == 0])
    if p.returncode != 0:
        raise SystemExit("query failed:\n" + p.stdout[-3000:] + p.stderr[-3000:])
    if csv_out:
        with open(csv_out, "w") as f:
            f.write(p.stdout)
    print(f"{label}: dry {est/1e9:.3f} GB, billed {billed/1e9:.3f} GB, cumulative {(used+billed)/1e9:.2f} GB")
    return billed


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); return
    if a[0] == "ledger":
        for r in ledger_rows():
            print(f"{r['utc']}  {r['label']:<34} dry {int(r['bytes_dry'])/1e9:8.3f}  billed "
                  f"{int(r['bytes_billed'])/1e9:8.3f}  cum {int(r['cum_billed'])/1e9:8.2f} GB  ok={r['ok']}")
        print(f"total billed {billed_total()/1e9:.2f} GB of {BUDGET_BYTES/1e9:.0f} GB")
        return
    sql_file = a[1]
    sql = open(sql_file).read()
    if a[0] == "dry":
        b = dry(sql)
        print(f"{os.path.basename(sql_file)}: {b} bytes = {b/1e9:.3f} GB (ledger so far {billed_total()/1e9:.2f} GB)")
    elif a[0] == "run":
        label = a[2]
        dest = a[a.index("--dest") + 1] if "--dest" in a else None
        csv_out = a[a.index("--csv") + 1] if "--csv" in a else None
        run(sql, label, dest, csv_out, os.path.basename(sql_file))


if __name__ == "__main__":
    main()
