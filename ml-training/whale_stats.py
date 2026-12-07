#!/usr/bin/env python3
"""Extra feasibility statistics (no price data): independence of events, sender concentration, recognition
delay by exchange and size, destination kinds, ETF (Bitwise BITB) flows. -> flow_data/ext/whale/stats_summary.json"""
import collections, csv, datetime as dt, gzip, json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "flow_data", "ext", "whale")
C = os.path.join(W, "cache")
g = lambda n: np.load(os.path.join(C, n + ".npy"))
SAT = 100_000_000
INF = np.iinfo(np.int64).max


def main():
    tx_t = g("tx_t"); N = len(tx_t)
    in_tx, in_addr, in_v = g("in_tx"), g("in_addr"), g("in_v")
    out_tx, out_addr, out_v = g("out_tx"), g("out_addr"), g("out_v")
    Lf, L1, tau1, seed, depf, root = g("lab_full"), g("lab_pit"), g("tau_pit"), g("lab_seed"), g("dep_full"), g("cioh_root")
    txid = g("tx_txid")
    ents = list(csv.DictReader(open(os.path.join(W, "entities.csv"))))
    names = [e["entity"] for e in ents]; cats = [e["category"] for e in ents]
    is_ex = np.array([c == "exchange" for c in cats])
    ex = lambda L: (L >= 0) & is_ex[np.where(L >= 0, L, 0)]
    il = Lf[in_addr].astype(np.int64); m = ex(il)
    Ein = np.full(N, -1, np.int64); Ein[in_tx[m]] = il[m]
    ol = Lf[out_addr].astype(np.int64)
    ist = np.searchsorted(in_tx, np.arange(N + 1))
    first_in = in_addr[np.minimum(ist[:-1], len(in_addr) - 1)]
    res = {}
    year = lambda t: dt.datetime.fromtimestamp(int(t), dt.UTC).year

    # inflow events (full) per (tx, E) and outflow rows
    inrow = ex(ol) & (Ein[out_tx] < 0)
    key = out_tx[inrow].astype(np.int64) * 1000 + ol[inrow]
    u, inv = np.unique(key, return_inverse=True)
    amt = np.bincount(inv, weights=out_v[inrow]) / SAT
    ev_tx, ev_E = u // 1000, u % 1000
    # destination kind of the largest output in the event
    dest = np.zeros(len(u), np.int64); best = np.zeros(len(u))
    for a, v, k in zip(out_addr[inrow], out_v[inrow], inv):
        if v > best[k]:
            best[k] = v; dest[k] = a
    dkind = np.where(seed[dest] >= 0, "seed", np.where(depf[dest], "deposit", "cioh"))
    outrow = (Ein[out_tx] >= 0) & ~ex(ol)

    for thr in (100, 500, 1000):
        mi = amt >= thr
        mo = outrow & (out_v >= thr * SAT)
        # sender / recipient concentration by CIOH cluster
        s_in = root[first_in[ev_tx[mi]]]
        r_out = root[out_addr[mo]]
        ci = collections.Counter(s_in.tolist()); co = collections.Counter(r_out.tolist())
        res[f"concentration_ge{thr}"] = {
            "inflow_events": int(mi.sum()), "inflow_distinct_sender_clusters": len(ci),
            "inflow_top10_sender_share": sum(v for _, v in ci.most_common(10)) / max(1, mi.sum()),
            "outflow_events": int(mo.sum()), "outflow_distinct_recipient_clusters": len(co),
            "outflow_top10_recipient_share": sum(v for _, v in co.most_common(10)) / max(1, mo.sum())}
        res[f"inflow_destination_kind_ge{thr}"] = dict(collections.Counter(dkind[mi].tolist()))
        pe = collections.Counter((names[E], year(tx_t[T])) for E, T in zip(ev_E[mi], ev_tx[mi]))
        po = collections.Counter((names[Ein[T]], year(tx_t[T])) for T in out_tx[mo])
        top = [n for n, _ in collections.Counter(names[E] for E in ev_E[mi]).most_common(8)]
        res[f"inflow_by_exchange_year_ge{thr}"] = {n: {y: pe[(n, y)] for y in range(2020, 2027)} for n in top}
        topo = [n for n, _ in collections.Counter(names[Ein[T]] for T in out_tx[mo]).most_common(8)]
        res[f"outflow_by_exchange_year_ge{thr}"] = {n: {y: po[(n, y)] for y in range(2020, 2027)} for n in topo}

    # PIT recognition delay of full-history inflow events, by size and exchange
    ev_r = np.zeros(len(u), np.int64)
    rr = np.maximum(tx_t[out_tx[inrow]], tau1[out_addr[inrow]])
    np.maximum.at(ev_r, inv, rr)
    dly = (ev_r - tx_t[ev_tx]) / 3600.0
    never = tau1[dest] == INF
    for thr in (100, 1000):
        mi = amt >= thr
        d = dly[mi & ~never]
        res[f"pit_delay_hours_ge{thr}"] = {
            "events": int(mi.sum()), "never_recognised_in_pit": int((mi & never).sum()),
            "at_block": float((d <= 0).mean()), "within_1h": float((d <= 1).mean()), "within_24h": float((d <= 24).mean()),
            "within_7d": float((d <= 168).mean()), "median_if_late_h": float(np.median(d[d > 0])) if (d > 0).any() else None}
        byex = {}
        for n in ["Binance", "Kraken", "OKX", "Gemini", "HTX", "Bitfinex", "Bybit", "Bitstamp", "Deribit", "Crypto.com"]:
            code = names.index(n); mm = mi & (ev_E == code)
            dd = dly[mm & ~never]
            if mm.sum():
                byex[n] = {"events": int(mm.sum()), "at_block": round(float((dd <= 0).mean()), 3) if len(dd) else None,
                           "within_24h": round(float((dd <= 24).mean()), 3) if len(dd) else None,
                           "never": int((mm & never).sum()),
                           "deposit_dest_share": round(float((dkind[mm] == "deposit").mean()), 3)}
        res[f"pit_delay_by_exchange_ge{thr}"] = byex

    # ETF: Bitwise BITB addresses (category etf_custody) - where do their coins come from / go to
    code = names.index("Bitwise BITB ETF")
    to_etf = ol == code
    src_lab = Ein[out_tx[to_etf]]
    src_root = root[first_in[out_tx[to_etf]]]
    res["etf_bitwise"] = {
        "btc_received_by_year": {y: round(float(out_v[to_etf][np.array([year(t) for t in tx_t[out_tx[to_etf]]]) == y].sum() / SAT))
                                 for y in range(2024, 2027)},
        "sender_exchange_labels": dict(collections.Counter(names[x] if x >= 0 else "unlabelled" for x in src_lab.tolist())),
        "distinct_sender_clusters": len(set(src_root.tolist())),
        "addresses_in_extract": int((Lf == code).sum())}
    # inflow senders recently paid by an exchange (possible internal hop / round trip / cross-venue move)
    funded = collections.defaultdict(list)
    mm = Ein[out_tx] >= 0
    for a, e, t in zip(out_addr[mm].tolist(), Ein[out_tx[mm]].tolist(), tx_t[out_tx[mm]].tolist()):
        funded[a].append((t, e))
    for thr in (100, 1000):
        c = collections.Counter(); sel = np.flatnonzero(amt >= thr)
        for i in sel:
            T = ev_tx[i]; E = ev_E[i]; t = tx_t[T]; same = other = False
            for a in in_addr[ist[T]:ist[T + 1]].tolist():
                for tf, e in funded.get(a, ()):
                    if t - 7 * 86400 <= tf <= t:
                        same |= e == E; other |= e != E
            c["hop_same_exchange_7d" if same else ("from_other_exchange_7d" if other else "neither")] += 1
        res[f"inflow_sender_funding_ge{thr}"] = {k: [v, round(v / len(sel), 3)] for k, v in c.items()}
    json.dump(res, open(os.path.join(W, "stats_summary.json"), "w"), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
