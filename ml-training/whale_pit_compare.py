#!/usr/bin/env python3
"""Full-history vs point-in-time event sets (>= 100 and >= 1,000 BTC): how many events change class.
Keys: inflows (txid, exchange), outflows (txid, exchange, amount). -> pit_compare.json"""
import collections, csv, gzip, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "flow_data", "ext", "whale")


def load(name):
    ev = collections.defaultdict(dict)
    with gzip.open(os.path.join(W, name), "rt") as f:
        for r in csv.DictReader(f):
            k = (r["txid"], r["exchange"]) if r["direction"] == "in" else (r["txid"], r["exchange"], r["btc"])
            ev[r["direction"]][k] = (float(r["btc"]), int(r["block_time"]), int(r["known_time"]))
    return ev


def main():
    F, P = load("events_full.csv.gz"), load("events_pit.csv.gz")
    res = {}
    for thr in (100, 1000):
        for d in ("in", "out"):
            f = {k for k, v in F[d].items() if v[0] >= thr}
            p = {k for k, v in P[d].items() if v[0] >= thr}
            both = f & p
            res[f"{d}_ge{thr}"] = {"full": len(f), "pit": len(p), "both": len(both), "full_only": len(f - p), "pit_only": len(p - f),
                                   "share_of_full_also_pit": round(len(both) / max(1, len(f)), 3),
                                   "share_of_pit_also_full": round(len(both) / max(1, len(p)), 3)}
        # an inflow in one set and an outflow in the other (same txid)
        fin = {k[0] for k, v in F["in"].items() if v[0] >= thr}; pout = {k[0] for k, v in P["out"].items() if v[0] >= thr}
        res[f"txs_full_inflow_but_pit_outflow_ge{thr}"] = len(fin & pout)
    json.dump(res, open(os.path.join(W, "pit_compare.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
