#!/usr/bin/env python3
"""Classify every extracted transaction with the full-history and point-in-time labels and build the
large-transfer event lists and hourly series.  Reads only flow_data/ext/whale/{cache,entities.csv}.
NO PRICE DATA.

Definitions
  inflow   a transaction whose inputs carry no exchange label sends value to exchange E: one event per
           (transaction, E), amount = sum of its outputs to E.
  outflow  a transaction whose inputs carry exchange label E pays an address with no exchange label: one
           event per output, amount = that output.
  internal E -> E (removed).  cross  E1 -> E2 (reported separately, not counted as in or out).
  'other' labels (government seizures, Mt. Gox trustee, ETF custody) count as non-exchange counterparties.
  Full history: final labels, event at block time t.
  Point in time: an address's label counts from tau1 on. Outflows are stamped at t with labels known at t.
           An inflow is stamped at r = max(t, tau1 of its exchange outputs) - the first moment the chain
           shows the destination is an exchange - provided the inputs are still not known exchange
           addresses at r.
Outputs: events_full.csv.gz, events_pit.csv.gz, hourly_events.csv.gz, daily_totals.csv, summary json.
"""
import collections, csv, datetime as dt, gzip, json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "flow_data", "ext", "whale")
C = os.path.join(W, "cache")
SAT = 100_000_000
NONE = -1
INF = np.iinfo(np.int64).max
THR = (100, 500, 1000)


def g(n):
    return np.load(os.path.join(C, n + ".npy"))


def per_tx_exchange_label(tx_of_row, lab_row, is_ex, N):
    """Per transaction: the single exchange label among its rows, -1 if none, -2 if two different ones."""
    ex = is_ex[np.where(lab_row >= 0, lab_row, 0)] & (lab_row >= 0)
    lo = np.full(N, np.iinfo(np.int32).max, np.int64); hi = np.full(N, -1, np.int64)
    np.minimum.at(lo, tx_of_row[ex], lab_row[ex]); np.maximum.at(hi, tx_of_row[ex], lab_row[ex])
    out = np.where(hi < 0, NONE, np.where(lo == hi, hi, -2))
    return out


def classify(tx_t, in_tx, in_lab, out_tx, out_lab, out_v, is_ex, N):
    E_in = per_tx_exchange_label(in_tx, in_lab, is_ex, N)
    e_in_row = E_in[out_tx]
    o_ex = (out_lab >= 0) & is_ex[np.where(out_lab >= 0, out_lab, 0)]
    kind = np.zeros(len(out_tx), np.int8)  # 0 none, 1 inflow, 2 outflow, 3 internal, 4 cross, 5 mixed-input
    kind[(e_in_row == NONE) & o_ex] = 1
    kind[(e_in_row >= 0) & ~o_ex] = 2
    kind[(e_in_row >= 0) & o_ex & (out_lab == e_in_row)] = 3
    kind[(e_in_row >= 0) & o_ex & (out_lab != e_in_row)] = 4
    kind[e_in_row == -2] = 5
    return E_in, kind


def main():
    t0 = time.time()
    tx_t = g("tx_t"); N = len(tx_t)
    in_tx, in_addr = g("in_tx"), g("in_addr")
    out_tx, out_addr, out_v, out_p = g("out_tx"), g("out_addr"), g("out_v"), g("out_p")
    n_out = g("tx_n_out"); atype = g("addr_type"); fo = g("first_out")
    Lf, L1, tau1 = g("lab_full"), g("lab_pit"), g("tau_pit")
    ents = list(csv.DictReader(open(os.path.join(W, "entities.csv"))))
    names = [e["entity"] for e in ents]
    is_ex = np.array([e["category"] == "exchange" for e in ents])
    txid = g("tx_txid")

    # ---------------- full history
    in_lab_f = Lf[in_addr].astype(np.int64); out_lab_f = Lf[out_addr].astype(np.int64)
    Ef, kf = classify(tx_t, in_tx, in_lab_f, out_tx, out_lab_f, out_v, is_ex, N)

    # ---------------- point in time
    t_in = tx_t[in_tx]
    in_lab_p = np.where(tau1[in_addr] <= t_in, L1[in_addr], NONE).astype(np.int64)
    t_out = tx_t[out_tx]
    out_lab_now = np.where(tau1[out_addr] <= t_out, L1[out_addr], NONE).astype(np.int64)
    Ep, kp_now = classify(tx_t, in_tx, in_lab_p, out_tx, out_lab_now, out_v, is_ex, N)
    # inflow recognised later: output's eventual PIT label is an exchange, inputs not exchange-known then
    ex_in_row = (L1[in_addr] >= 0) & is_ex[np.where(L1[in_addr] >= 0, L1[in_addr], 0)]
    tin_min = np.full(N, INF, np.int64)
    np.minimum.at(tin_min, in_tx[ex_in_row], np.maximum(tau1[in_addr[ex_in_row]], tx_t[in_tx[ex_in_row]]))
    o_lab1 = L1[out_addr].astype(np.int64)
    o_ex1 = (o_lab1 >= 0) & is_ex[np.where(o_lab1 >= 0, o_lab1, 0)]
    r_out = np.maximum(t_out, tau1[out_addr])
    pit_in_row = o_ex1 & (tau1[out_addr] < INF) & (tin_min[out_tx] > r_out) & (Ep[out_tx] == NONE)
    pit_out_row = (kp_now == 2)

    # ---------------- events
    def inflow_events(mask, lab, rtime):
        tx = out_tx[mask]; E = lab[mask]; v = out_v[mask]; r = rtime[mask]
        key = tx.astype(np.int64) * 1000 + E
        u, inv = np.unique(key, return_inverse=True)
        amt = np.bincount(inv, weights=v); rmax = np.zeros(len(u), np.int64); np.maximum.at(rmax, inv, r)
        nrow = np.bincount(inv)
        return dict(tx=(u // 1000), E=(u % 1000), amt=amt / SAT, r=rmax, n=nrow)

    fin = inflow_events(kf == 1, out_lab_f, t_out)
    pin = inflow_events(pit_in_row, o_lab1, r_out)
    fout_m = kf == 2
    fout = dict(tx=out_tx[fout_m], E=Ef[out_tx[fout_m]], amt=out_v[fout_m] / SAT, r=t_out[fout_m], row=np.flatnonzero(fout_m))
    pout_m = pit_out_row
    pout = dict(tx=out_tx[pout_m], E=Ep[out_tx[pout_m]], amt=out_v[pout_m] / SAT, r=t_out[pout_m], row=np.flatnonzero(pout_m))

    summ = {}
    # full vs PIT comparison for >= 100 BTC
    def key_in(ev):
        return {(int(a), int(b)): (float(c), int(r)) for a, b, c, r in zip(ev["tx"], ev["E"], ev["amt"], ev["r"])}
    FI = {k: v for k, v in key_in(fin).items() if v[0] >= 100}
    PI = key_in(pin)
    delays = []; status = collections.Counter()
    for (tx, E), (amt, r) in FI.items():
        p = PI.get((tx, E))
        if p is None:
            # what PIT made of it
            status["full_inflow_never_pit_inflow"] += 1
        else:
            dly = p[1] - tx_t[tx]
            delays.append(dly)
            status["recognised_at_block" if dly <= 0 else "recognised_later"] += 1
    delays = np.array(delays)
    summ["full_inflows_ge100"] = len(FI)
    summ["inflow_pit_status"] = dict(status)
    if len(delays):
        late = delays[delays > 0] / 3600
        summ["inflow_delay_hours_if_late"] = {q: float(np.percentile(late, q)) for q in (10, 25, 50, 75, 90)} if len(late) else {}
        summ["inflow_share_recognised_within"] = {f"{h}h": float((delays <= h * 3600).mean()) for h in (0, 1, 6, 24, 72, 168)}
    # PIT outflows >= 100 and what full history says about the recipient
    big = pout["amt"] >= 100
    rows = pout["row"][big]
    Ein = pout["E"][big]
    fl = Lf[out_addr[rows]].astype(np.int64)
    fex = (fl >= 0) & is_ex[np.where(fl >= 0, fl, 0)]
    st = collections.Counter()
    st["still_outflow"] = int((~fex).sum())
    st["change_trap_internal"] = int((fex & (fl == Ein)).sum())
    st["actually_cross_exchange"] = int((fex & (fl != Ein)).sum())
    summ["pit_outflows_ge100"] = int(big.sum())
    summ["pit_outflow_full_status"] = dict(st)
    # same for full outflows >= 100: were they PIT outflows at the time?
    fo100 = fout["amt"] >= 100
    frow = fout["row"][fo100]
    summ["full_outflows_ge100"] = int(fo100.sum())
    summ["full_outflow_was_pit_outflow"] = int(np.isin(frow, pout["row"]).sum())
    # change heuristic at PIT, judged against full history
    tmaxv = np.zeros(N, np.int64); np.maximum.at(tmaxv, out_tx, out_v)
    # majority input script type of the exchange inputs
    in_type = atype[in_addr]
    tt_cnt = np.zeros((N, 6), np.int32)
    np.add.at(tt_cnt, (in_tx, in_type), 1)
    maj = tt_cnt.argmax(1)
    tx_r = out_tx[rows]
    fresh = fo[out_addr[rows]] >= tx_t[tx_r]
    same = atype[out_addr[rows]] == maj[tx_r]
    largest = out_v[rows] == tmaxv[tx_r]
    batch = n_out[tx_r] >= 3
    truth = fex & (fl == Ein)
    heur = {}
    for nm, pred in [("fresh", fresh), ("fresh&same_type", fresh & same), ("fresh&same_type&largest", fresh & same & largest),
                     ("fresh&same_type&largest&batch>=3", fresh & same & largest & batch), ("same_type&largest", same & largest)]:
        tp = int((pred & truth).sum()); fp = int((pred & ~truth).sum()); fn = int((~pred & truth).sum())
        heur[nm] = dict(flagged=int(pred.sum()), precision=tp / max(1, tp + fp), recall=tp / max(1, tp + fn))
    summ["change_heuristic_on_pit_outflows_ge100"] = heur
    summ["change_heuristic_truth_count"] = int(truth.sum())

    # ---------------- write events (>= 100 BTC)
    def write(ev, path, direction, mode):
        with gzip.open(path, "at", newline="") as f:
            w = csv.writer(f)
            m = ev["amt"] >= 100
            for tx, E, amt, r in zip(ev["tx"][m], ev["E"][m], ev["amt"][m], ev["r"][m]):
                w.writerow([mode, direction, txid[tx].decode(), int(tx_t[tx]), int(r),
                            dt.datetime.fromtimestamp(int(tx_t[tx]), dt.UTC).strftime("%Y-%m-%d %H:%M"),
                            names[E] if E >= 0 else "?", f"{amt:.8f}"])
    for nm in ("events_full.csv.gz", "events_pit.csv.gz"):
        with gzip.open(os.path.join(W, nm), "wt", newline="") as f:
            csv.writer(f).writerow(["mode", "direction", "txid", "block_time", "known_time", "block_time_utc", "exchange", "btc"])
    write(fin, os.path.join(W, "events_full.csv.gz"), "in", "full")
    write(fout, os.path.join(W, "events_full.csv.gz"), "out", "full")
    write(pin, os.path.join(W, "events_pit.csv.gz"), "in", "pit")
    write(pout, os.path.join(W, "events_pit.csv.gz"), "out", "pit")

    # ---------------- hourly series and per-year counts
    hourly = collections.defaultdict(lambda: [0, 0.0])
    years = collections.Counter(); years_btc = collections.Counter()
    per_ex = collections.Counter()
    for mode, evs in (("full", (("in", fin), ("out", fout))), ("pit", (("in", pin), ("out", pout)))):
        for direction, ev in evs:
            for thr in THR:
                m = ev["amt"] >= thr
                hrs = ev["r"][m] // 3600
                for E, h, a in zip(ev["E"][m], hrs, ev["amt"][m]):
                    for ex in ("ALL", names[E]):
                        c = hourly[(mode, direction, thr, ex, int(h))]; c[0] += 1; c[1] += a
                    y = dt.datetime.fromtimestamp(int(h) * 3600, dt.UTC).year
                    years[(mode, direction, thr, y)] += 1; years_btc[(mode, direction, thr, y)] += a
                    if thr == 100:
                        per_ex[(mode, direction, names[E])] += 1
    with gzip.open(os.path.join(W, "hourly_events.csv.gz"), "wt", newline="") as f:
        w = csv.writer(f); w.writerow(["hour_utc", "mode", "direction", "threshold_btc", "exchange", "n_events", "btc"])
        for (mode, direction, thr, ex, h), (n, a) in sorted(hourly.items(), key=lambda x: (x[0][4], x[0][:4])):
            w.writerow([dt.datetime.fromtimestamp(h * 3600, dt.UTC).strftime("%Y-%m-%d %H:00"), mode, direction, thr, ex, n, f"{a:.4f}"])
    summ["events_per_year"] = {f"{m}|{d}|{t}|{y}": n for (m, d, t, y), n in sorted(years.items())}
    summ["btc_per_year"] = {f"{m}|{d}|{t}|{y}": round(v) for (m, d, t, y), v in sorted(years_btc.items())}
    summ["events_ge100_per_exchange"] = {f"{m}|{d}|{e}": n for (m, d, e), n in sorted(per_ex.items(), key=lambda x: -x[1])}

    # independence: distinct hours / days / episodes (gap > 24h) per series at >= 100
    indep = {}
    for mode, evs in (("full", (("in", fin), ("out", fout))), ("pit", (("in", pin), ("out", pout)))):
        for direction, ev in evs:
            for thr in THR:
                m = ev["amt"] >= thr
                r = np.sort(ev["r"][m])
                if not len(r):
                    continue
                hrs = np.unique(r // 3600); days = np.unique(r // 86400)
                ep = 1 + int((np.diff(r) > 86400).sum())
                indep[f"{mode}|{direction}|{thr}"] = dict(events=int(m.sum()), hours=int(len(hrs)), days=int(len(days)), episodes_gap24h=ep)
    summ["independence"] = indep

    # ---------------- daily totals (all classified rows, any size) for the Coin Metrics comparison
    def daily(mask, times, vals):
        dd = times[mask] // 86400
        u, inv = np.unique(dd, return_inverse=True)
        return dict(zip(u.tolist(), np.bincount(inv, weights=vals[mask]).tolist()))
    dly = {}
    for nm, mask in [("full_in_all", kf == 1), ("full_out_all", kf == 2), ("full_internal", kf == 3), ("full_cross", kf == 4),
                     ("pit_out_all", pit_out_row)]:
        dly[nm] = daily(mask, t_out, out_v / SAT)
    dly["pit_in_all"] = daily(pit_in_row, r_out, out_v / SAT)
    for thr in THR:
        for nm, ev in (("full_in", fin), ("full_out", fout), ("pit_in", pin), ("pit_out", pout)):
            m = ev["amt"] >= thr
            dly[f"{nm}_ge{thr}"] = daily(m, ev["r"], ev["amt"])
    days = sorted(set().union(*[set(v) for v in dly.values()]))
    with open(os.path.join(W, "daily_totals.csv"), "w", newline="") as f:
        w = csv.writer(f); cols = sorted(dly)
        w.writerow(["date"] + cols)
        for dday in days:
            w.writerow([dt.datetime.fromtimestamp(dday * 86400, dt.UTC).strftime("%Y-%m-%d")] + [f"{dly[c].get(dday, 0.0):.4f}" for c in cols])
    summ["row_kind_counts_full"] = {["none","in","out","internal","cross","mixed"][int(k)]: int(v) for k, v in zip(*np.unique(kf, return_counts=True))}
    summ["mixed_input_label_txs_full"] = int((Ef == -2).sum())
    json.dump(summ, open(os.path.join(W, "events_summary.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in summ.items() if k not in ("events_per_year", "btc_per_year", "events_ge100_per_exchange")}, indent=1))
    print(f"done {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
