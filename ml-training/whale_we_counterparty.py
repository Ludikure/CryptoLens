#!/usr/bin/env python3
"""How whale-like are the counterparties of our >= 1,000 BTC events? For each counterparty's WalletExplorer
wallet (from we_event_sample.csv), fetch the wallet's total transaction count (one request per wallet,
every 3 s, cached). A wallet with thousands of transactions is a service (exchange, custodian, OTC desk,
payment processor), not a single holder. Run with `python3 -I whale_we_counterparty.py <cache_dir>`."""
import collections, csv, json, os, sys, time
import numpy as np, requests

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "flow_data", "ext", "whale")


def main():
    cache_dir = sys.argv[1]
    cpath = os.path.join(cache_dir, "we_wallet_txcount.json")
    cache = json.load(open(cpath)) if os.path.exists(cpath) else {}
    rows = [r for r in csv.DictReader(open(os.path.join(W, "we_event_sample.csv"))) if r["threshold"] == "1000"]
    # at most 80 events per direction (the wallet endpoint is slow for large wallets); fixed order = the sample's
    rows = [r for r in rows if r["direction"] == "in"][:80] + [r for r in rows if r["direction"] == "out"][:80]
    wallets = [r["we_cp_wallet"] for r in rows if r["we_cp_wallet"]]
    for wid in dict.fromkeys(wallets):
        if wid in cache:
            continue
        for attempt in range(5):
            r = requests.get("https://www.walletexplorer.com/api/1/wallet",
                             params={"wallet": wid, "from": 0, "count": 1, "caller": "research-feasibility"},
                             headers={"User-Agent": "research-feasibility-script"}, timeout=60)
            if r.status_code == 200:
                break
            time.sleep(15 * (attempt + 1))
        j = r.json() if r.status_code == 200 else {}
        cache[wid] = j.get("txs_count")
        json.dump(cache, open(cpath, "w"))
        time.sleep(2)
    out = {}
    for d in ("in", "out"):
        n = [cache.get(r["we_cp_wallet"]) for r in rows if r["direction"] == d]
        n = [x for x in n if x is not None]
        a = np.array(n)
        out[d] = {"events": len(a), "median_wallet_txs": float(np.median(a)),
                  "share_wallet_ge_1000_txs": float((a >= 1000).mean()), "share_ge_10000_txs": float((a >= 10000).mean()),
                  "share_le_20_txs": float((a <= 20).mean())}
    json.dump(out, open(os.path.join(W, "we_counterparty_summary.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
