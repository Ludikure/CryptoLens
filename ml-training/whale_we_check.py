#!/usr/bin/env python3
"""Independent check of labels and events against WalletExplorer (walletexplorer.com, public JSON API, no key;
its info page invites API use and asks only for a longer delay on errors). Run with `python3 -I`.

  python3 -I whale_we_check.py <cache_dir_for_responses>

Samples (fixed seed):
  A. 120 addresses from each of our large exchange clusters -> WE label / wallet id
  B. 400 full-history inflow and 400 outflow events >= 100 BTC, plus 200 + 200 events >= 1,000 BTC:
     the counterparty (largest input for inflows, the output for outflows) and our exchange-side address.
     Same WE wallet id on both sides = one owner by WE's whole-chain clustering = an internal move we
     counted as a flow.
Requests: one batch of <= 50 addresses every 3 s; responses cached so a rerun sends nothing.
"""
import csv, collections, datetime as dt, json, os, sys, time
import numpy as np, requests

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "flow_data", "ext", "whale")
C = os.path.join(W, "cache")
SAT = 100_000_000
g = lambda n: np.load(os.path.join(C, n + ".npy"))


def lookup(addrs, cache_dir):
    os.makedirs(cache_dir, exist_ok=True)
    cpath = os.path.join(cache_dir, "we_cache.json")
    cache = json.load(open(cpath)) if os.path.exists(cpath) else {}
    todo = [a for a in dict.fromkeys(addrs) if a not in cache]
    for i in range(0, len(todo), 50):
        batch = todo[i:i + 50]
        for attempt in range(5):
            r = requests.get("https://www.walletexplorer.com/api/1/addresses-lookup",
                             params={"addresses": ",".join(batch), "caller": "research-feasibility"},
                             headers={"User-Agent": "research-feasibility-script"}, timeout=60)
            if r.status_code == 200:
                break
            time.sleep(15 * (attempt + 1))
        j = r.json()
        found = j.get("existing_addresses_to_wallet_id", {})
        for a in batch:
            x = found.get(a)
            cache[a] = {"wallet_id": x.get("wallet_id"), "label": x.get("label")} if x else {"wallet_id": None, "label": None}
        json.dump(cache, open(cpath, "w"))
        time.sleep(3)
    return cache


def main():
    cache_dir = sys.argv[1]
    rng = np.random.default_rng(20261207)
    A = g("addr_str"); tx_t = g("tx_t"); N = len(tx_t)
    in_tx, in_addr, in_v = g("in_tx"), g("in_addr"), g("in_v")
    out_tx, out_addr, out_v = g("out_tx"), g("out_addr"), g("out_v")
    Lf, seed, depf = g("lab_full"), g("lab_seed"), g("dep_full")
    ents = list(csv.DictReader(open(os.path.join(W, "entities.csv"))))
    names = [e["entity"] for e in ents]
    is_ex = np.array([e["category"] == "exchange" for e in ents])
    ex = lambda L: (L >= 0) & is_ex[np.where(L >= 0, L, 0)]
    s = lambda a: A[a].decode()
    # ---- A. cluster samples
    sampleA = []
    for name in ["Binance", "Kraken", "HTX", "Bybit", "OKX", "Bitfinex", "Gemini", "SwissBorg", "bitvavo", "Gate", "Deribit", "Bitstamp"]:
        code = names.index(name)
        pool = np.flatnonzero((Lf == code) & (seed < 0))
        for kind, sub in (("cioh", pool[~depf[pool]]), ("deposit", pool[depf[pool]])):
            if len(sub):
                for a in rng.choice(sub, min(60, len(sub)), replace=False):
                    sampleA.append((name, kind, s(a)))
    # ---- B. event samples
    il = Lf[in_addr].astype(np.int64); m = ex(il)
    Ein = np.full(N, -1, np.int64); Ein[in_tx[m]] = il[m]
    ol = Lf[out_addr].astype(np.int64)
    ist = np.searchsorted(in_tx, np.arange(N + 1))
    top_in = np.array([in_addr[ist[T] + np.argmax(in_v[ist[T]:ist[T + 1]])] if ist[T + 1] > ist[T] else -1 for T in range(N)])
    inflow = np.flatnonzero(ex(ol) & (Ein[out_tx] < 0))
    outflow = np.flatnonzero((Ein[out_tx] >= 0) & ~ex(ol))
    sampleB = []
    for direction, rows in (("in", inflow), ("out", outflow)):
        for thr, n in ((100, 400), (1000, 200)):
            r = rows[out_v[rows] >= thr * SAT]
            for i in rng.choice(r, min(n, len(r)), replace=False):
                T = out_tx[i]
                ex_side = out_addr[i] if direction == "in" else top_in[T]
                cp_side = top_in[T] if direction == "in" else out_addr[i]
                E = ol[i] if direction == "in" else Ein[T]
                sampleB.append((direction, thr, int(T), names[E], s(ex_side), s(cp_side), out_v[i] / SAT,
                                dt.datetime.fromtimestamp(int(tx_t[T]), dt.UTC).year))
    addrs = [x[2] for x in sampleA] + [x[4] for x in sampleB] + [x[5] for x in sampleB]
    res = lookup(addrs, cache_dir)
    out = {}
    # A summary
    a_sum = collections.defaultdict(collections.Counter)
    for name, kind, a in sampleA:
        lab = res[a]["label"] or ("unnamed" if res[a]["wallet_id"] else "not found")
        a_sum[(name, kind)][lab] += 1
    out["A_cluster_samples"] = {f"{k[0]}|{k[1]}": dict(v.most_common(5)) for k, v in a_sum.items()}
    # B summary
    b_sum = collections.defaultdict(collections.Counter)
    with open(os.path.join(W, "we_event_sample.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["direction", "threshold", "tx_index", "exchange", "exchange_side_addr", "counterparty_addr", "btc", "year",
                    "we_ex_side_label", "we_ex_side_wallet", "we_cp_label", "we_cp_wallet", "verdict"])
        for direction, thr, T, E, xa, ca, v, y in sampleB:
            rx, rc = res[xa], res[ca]
            if rx["wallet_id"] and rx["wallet_id"] == rc["wallet_id"]:
                verdict = "same_WE_wallet(internal)"
            elif rc["label"]:
                verdict = "counterparty_named:" + rc["label"]
            else:
                verdict = "counterparty_unnamed"
            b_sum[(direction, thr)][verdict.split(":")[0]] += 1
            if verdict.startswith("counterparty_named"):
                b_sum[(direction, thr, "names")][rc["label"]] += 1
            w.writerow([direction, thr, T, E, xa, ca, f"{v:.4f}", y, rx["label"], rx["wallet_id"], rc["label"], rc["wallet_id"], verdict])
    out["B_event_samples"] = {"|".join(map(str, k)): dict(v.most_common(8)) for k, v in b_sum.items()}
    json.dump(out, open(os.path.join(W, "we_check_summary.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
