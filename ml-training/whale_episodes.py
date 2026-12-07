#!/usr/bin/env python3
"""Episode counts for the eventual test: point-in-time events aggregated by (counterparty CIOH cluster,
exchange, hour of known_time), then thresholded on the aggregate. Counterparty = largest input's cluster for
inflows, the recipient's cluster for outflows. (The cluster key uses full-history CIOH components, so the
aggregation itself carries a little look-ahead; the event times and labels are point-in-time.)
"in_nohop" drops inflows whose sender any labelled exchange paid in the previous 7 days (point-in-time).
-> episodes_summary.json"""
import collections, csv, datetime as dt, gzip, json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "flow_data", "ext", "whale"); C = os.path.join(W, "cache")
g = lambda n: np.load(os.path.join(C, n + ".npy"))


def main():
    txid = g("tx_txid"); in_tx, in_addr, in_v = g("in_tx"), g("in_addr"), g("in_v")
    out_tx, out_addr, out_v = g("out_tx"), g("out_addr"), g("out_v"); root = g("cioh_root"); A = g("addr_str")
    N = len(txid); ist = np.searchsorted(in_tx, np.arange(N + 1)); ost = np.searchsorted(out_tx, np.arange(N + 1))
    rows = list(csv.DictReader(gzip.open(os.path.join(W, "events_pit.csv.gz"), "rt")))
    need = {r["txid"].encode() for r in rows}
    pos = {t: i for i, t in enumerate(txid.tolist()) if t in need}
    # senders paid by any labelled exchange in the 7 days before (point-in-time labels at the paying tx)
    L1, tau1 = g("lab_pit"), g("tau_pit"); tx_t = g("tx_t")
    ents = list(csv.DictReader(open(os.path.join(W, "entities.csv"))))
    is_ex = np.array([e["category"] == "exchange" for e in ents])
    il = L1[in_addr].astype(np.int64)
    m = (il >= 0) & is_ex[np.where(il >= 0, il, 0)] & (tau1[in_addr] <= tx_t[in_tx])
    exin = np.zeros(N, bool); exin[in_tx[m]] = True
    paid = collections.defaultdict(list)
    mm = exin[out_tx]
    for a, t in zip(out_addr[mm].tolist(), tx_t[out_tx[mm]].tolist()):
        paid[a].append(t)
    good = {"Binance", "Deribit", "Crypto.com", "Gemini", "OKX", "Bitfinex", "HTX", "Bybit", "Bitstamp"}
    agg = collections.defaultdict(float)
    for r in rows:
        T = pos[r["txid"].encode()]
        hop = False
        if r["direction"] == "in":
            j = ist[T] + int(np.argmax(in_v[ist[T]:ist[T + 1]])); cp = int(root[in_addr[j]])
            t = int(tx_t[T])
            hop = any(t - 7 * 86400 <= tf <= t for a in in_addr[ist[T]:ist[T + 1]].tolist() for tf in paid.get(a, ()))
        else:
            o = ost[T] + np.flatnonzero(np.isclose(out_v[ost[T]:ost[T + 1]] / 1e8, float(r["btc"])))
            cp = int(root[out_addr[o[0]]]) if len(o) else -1
        agg[(r["direction"], r["exchange"], cp, int(r["known_time"]) // 3600)] += float(r["btc"])
        if r["direction"] == "in" and not hop:
            agg[("in_nohop", r["exchange"], cp, int(r["known_time"]) // 3600)] += float(r["btc"])
    res = {}
    for thr in (500, 1000, 5000):
        for d in ("in", "in_nohop", "out"):
            for scope in ("all", "major9"):
                hrs = [(h, ex) for (dd, ex, cp, h), v in agg.items() if dd == d and v >= thr and (scope == "all" or ex in good)]
                yrs = collections.Counter(dt.datetime.fromtimestamp(h * 3600, dt.UTC).year for h, _ in hrs)
                days = len({h // 24 for h, _ in hrs}); weeks = len({h // 168 for h, _ in hrs})
                res[f"{d}|{scope}|ge{thr}"] = {"episodes": len(hrs), "distinct_days": days, "distinct_weeks": weeks,
                                               "per_year": dict(sorted(yrs.items()))}
    json.dump(res, open(os.path.join(W, "episodes_summary.json"), "w"), indent=1)
    for k, v in res.items():
        print(k, v)


if __name__ == "__main__":
    main()
