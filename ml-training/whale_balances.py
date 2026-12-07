#!/usr/bin/env python3
"""Current BTC balance of labelled exchange addresses, for comparison with Coin Metrics SplyExNtv.
Run with `python3 -I whale_balances.py <response_cache_dir>`.

Addresses: every seed found in labels_seed.csv, plus the 1,000 non-seed labelled addresses that received
the most value in the extract over the last 180 days. Balances from blockchain.info/balance (public,
no key), 100 addresses per request, one request every 10 s; responses cached.
A balance sum over a SAMPLE of a cluster is a lower bound for that exchange.
"""
import csv, collections, json, os, sys, time
import numpy as np, requests

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "flow_data", "ext", "whale")
C = os.path.join(W, "cache")
g = lambda n: np.load(os.path.join(C, n + ".npy"))


def main():
    cache_dir = sys.argv[1]
    os.makedirs(cache_dir, exist_ok=True)
    cpath = os.path.join(cache_dir, "balances.json")
    cache = json.load(open(cpath)) if os.path.exists(cpath) else {}
    A = g("addr_str"); Lf, seed = g("lab_full"), g("lab_seed")
    tx_t = g("tx_t"); out_tx, out_addr, out_v = g("out_tx"), g("out_addr"), g("out_v")
    ents = list(csv.DictReader(open(os.path.join(W, "entities.csv"))))
    names = [e["entity"] for e in ents]; cats = [e["category"] for e in ents]
    seeds = {}; okx_por_bal = {}
    rows = list(csv.DictReader(open(os.path.join(W, "labels_seed.csv"))))
    srcs = collections.defaultdict(set)
    for r in rows:
        srcs[r["address"]].add(r["source"])
        if r["source"] == "okx_por":
            okx_por_bal[r["address"]] = float(r["note"].split("balance ")[1])
    for r in rows:
        a = r["address"]
        # OKX dust deposit addresses (< 1 BTC in OKX's own snapshot, listed only by OKX): use OKX's figure
        if srcs[a] == {"okx_por"} and okx_por_bal.get(a, 0) < 1:
            continue
        seeds.setdefault(a, r["entity"].replace("OKCoin", "OKX").replace("coinstore", "Coin8"))
    recent = tx_t[out_tx] >= tx_t.max() - 180 * 86400
    m = recent & (Lf[out_addr] >= 0) & (seed[out_addr] < 0)
    recv = np.bincount(out_addr[m], weights=out_v[m], minlength=len(A))
    top = np.argsort(-recv)[:1000]
    top = [a for a in top if recv[a] > 0]
    import re
    ok = re.compile(r"(bc1[a-z0-9]{39,59}|[13][a-km-zA-HJ-NP-Z1-9]{25,34})")
    others = {A[a].decode(): names[Lf[a]] for a in top if ok.fullmatch(A[a].decode())}
    todo = [a for a in list(seeds) + list(others) if a not in cache]
    print(f"{len(seeds)} seeds + {len(others)} active labelled; {len(todo)} to fetch", flush=True)
    def fetch(batch):
        """One request; on 'invalid address' split the batch so one bad string cannot block the rest."""
        for attempt in range(4):
            r = requests.get("https://blockchain.info/balance", params={"active": "|".join(batch)},
                             headers={"User-Agent": "research-feasibility-script"}, timeout=60)
            time.sleep(10)
            if r.status_code == 200:
                j = r.json()
                for a in batch:
                    x = j.get(a)
                    cache[a] = x["final_balance"] if x else None
                return
            if r.status_code == 400 and "invalid address" in r.text:
                if len(batch) == 1:
                    cache[batch[0]] = "invalid"; return
                h = len(batch) // 2
                fetch(batch[:h]); fetch(batch[h:]); return
            time.sleep(30 * (attempt + 1))

    for i in range(0, len(todo), 100):
        fetch(todo[i:i + 100])
        json.dump(cache, open(cpath, "w"))
        print(f"  {i+100}/{len(todo)}", flush=True)
    by = collections.Counter(); by_seed = collections.Counter(); cnt = collections.Counter()
    for a, e in seeds.items():
        b = cache.get(a)
        if isinstance(b, int) and b:
            by_seed[e] += b / 1e8; by[e] += b / 1e8
    for a, e in others.items():
        b = cache.get(a)
        if isinstance(b, int) and b:
            by[e] += b / 1e8; cnt[e] += 1
    cat = dict(zip(names, cats))
    res = {"seed_balance_btc": dict(by_seed.most_common()), "seed_plus_active_balance_btc": dict(by.most_common()),
           "total_exchange_btc": sum(v for e, v in by.items() if cat.get(e) == "exchange"),
           "total_exchange_seed_btc": sum(v for e, v in by_seed.items() if cat.get(e) == "exchange"),
           "n_seed": len(seeds), "n_active": len(others),
           "invalid_strings": sorted(a for a in list(seeds) + list(others) if cache.get(a) == "invalid"),
           "okx_dust_deposit_addresses_por_balance_btc": sum(v for a, v in okx_por_bal.items() if v < 1 and srcs[a] == {"okx_por"})}
    json.dump(res, open(os.path.join(W, "balances_summary.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
