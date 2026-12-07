#!/usr/bin/env python3
"""Exchange labelling + large-transfer events from the >= 99 BTC transaction extract.

  python3 whale_flows.py            # labels, both passes, events, hourly series -> flow_data/ext/whale/

NO PRICE DATA IS READ HERE. This is the feasibility step: counts, sizes, timing, coverage only.

Label expansion, run as a CHRONOLOGICAL pass over every extracted transaction (so every label carries the
time it first became knowable from the chain):
  seeds      public lists (labels_seed.csv). OKX addresses with a snapshot balance < 1 BTC are treated as
             deposit addresses, every other seed as an internal wallet.
  cioh       common-input ownership: all input addresses of a transaction share an owner. Skipped for
             CoinJoin-like transactions; a transaction whose inputs already carry two different exchange
             labels is NOT merged (recorded as a conflict).
  deposit    a transaction whose inputs are unlabelled and whose outputs ALL go to internal wallets of one
             exchange (internal = seed wallet or an exchange address that has paid out to someone else,
             never one flagged as a deposit) is a sweep; its inputs become that exchange's deposit
             addresses. Guards: the input never paid anyone else before, and was first funded <= 30 days
             earlier (or never seen as a >= 0.1 BTC output in the extract).
  chain      an unlabelled output of an exchange transaction (candidate change) that later spends into a
             >= 10-output batch is that exchange's hot wallet (peel chain), recognised at that later spend.

Pass 1 (point-in-time, PIT): rules use only labels known at each transaction's time. Every union is
recorded in a Kruskal reconstruction tree, so each address gets tau1 = the time it became labelled.
Pass 2 (full history): rerun with pass-1 final labels known from the start and with every address's
eventual pay-out behaviour known; the result is the full-history label set.
"""
import array, csv, collections, datetime as dt, gzip, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "flow_data", "ext", "whale")
C = os.path.join(W, "cache")
SAT = 100_000_000
THRESH = (100, 500, 1000)
DAY = 86400
NONE, INF = -1, np.iinfo(np.int64).max
CHAIN = os.environ.get("WHALE_CHAIN", "off")   # off | strict | loose
ALLOW_CHANGE = os.environ.get("WHALE_SWEEP_CHANGE", "1") == "1"   # sweep may carry one change output
GUARD30 = os.environ.get("WHALE_GUARD30", "0") == "1"             # sweep inputs first funded <= 30 days


def load():
    g = lambda n: np.load(os.path.join(C, n + ".npy"))
    d = {k: g(k) for k in ["tx_t", "tx_n_in", "tx_n_out", "tx_in_v", "tx_out_v", "tx_small_n", "tx_small_v",
                           "in_tx", "in_addr", "in_v", "out_tx", "out_addr", "out_v", "out_p", "addr_type"]}
    N = len(d["tx_t"])
    d["in_start"] = np.searchsorted(d["in_tx"], np.arange(N + 1))
    d["out_start"] = np.searchsorted(d["out_tx"], np.arange(N + 1))
    return d


def coinjoin_flags(d):
    """CoinJoin-like: >= 3 distinct input addresses and >= 3 equal-valued kept outputs making up >= 25% of
    all outputs; or a Wasabi-2-like round (>= 30 distinct inputs AND >= 30 outputs)."""
    N = len(d["tx_t"])
    nin_addr = np.diff(d["in_start"])
    ot, ov = d["out_tx"], d["out_v"]
    o = np.lexsort((ov, ot))
    ot2, ov2 = ot[o], ov[o]
    new = np.ones(len(ot2), bool); new[1:] = (ot2[1:] != ot2[:-1]) | (ov2[1:] != ov2[:-1])
    grp = np.cumsum(new) - 1
    cnt = np.bincount(grp)
    gtx = ot2[new]
    maxeq = np.zeros(N, np.int64)
    np.maximum.at(maxeq, gtx, cnt)
    n_out = d["tx_n_out"]
    cj_eq = (nin_addr >= 3) & (maxeq >= 3) & (maxeq * 4 >= n_out)
    cj_w2 = (nin_addr >= 30) & (n_out >= 30)
    return cj_eq | cj_w2, cj_eq, cj_w2


def seeds(d):
    addr_str = np.load(os.path.join(C, "addr_str.npy"))
    order = np.argsort(addr_str)
    srt = addr_str[order]
    rows = list(csv.DictReader(open(os.path.join(W, "labels_seed.csv"))))
    merge = {"OKCoin": "OKX", "coinstore": "Coin8"}
    ents, cats = [], []
    eidx = {}
    A = len(addr_str)
    lab = np.full(A, NONE, np.int16)
    big = np.zeros(A, bool)
    dep = np.zeros(A, bool)
    src = {}
    okx_small = set()
    found = collections.Counter(); listed = collections.Counter()
    for r in rows:
        e = merge.get(r["entity"], r["entity"])
        if e not in eidx:
            eidx[e] = len(ents); ents.append(e); cats.append(r["category"])
        if r["source"] == "okx_por":
            bal = float(r["note"].split("balance ")[1])
            if bal < 1:
                okx_small.add(r["address"])
    byaddr = {}
    for r in rows:
        byaddr.setdefault(r["address"], []).append(r)
    keys = np.array([a.encode() for a in byaddr], dtype=srt.dtype)
    p = np.searchsorted(srt, keys).clip(0, A - 1)
    hit = srt[p] == keys
    for (a, rs), ok, pi in zip(byaddr.items(), hit, p):
        e = merge.get(rs[0]["entity"], rs[0]["entity"])
        listed[e] += 1
        if not ok:
            continue
        i = order[pi]
        lab[i] = eidx[e]
        found[e] += 1
        src[i] = "+".join(sorted(set(x["source"] for x in rs)))
        # an OKX deposit address is one that only the OKX list knows, with a dust balance
        if a in okx_small and all(x["source"] == "okx_por" for x in rs):
            dep[i] = True
        else:
            big[i] = True
    return lab, big, dep, ents, cats, src, found, listed, addr_str


class Pass:
    """One chronological pass. CIOH merges components (union-find + reconstruction tree for tau).
    Deposit labels are TERMINAL: they mark the swept inputs as the exchange's deposit addresses but never
    merge components, so a wrong deposit call cannot spread through common-input links."""

    def __init__(self, d, cj, seed_lab, seed_big, seed_dep, cats, hot_known=None, dep_known=None, record_krt=True):
        self.d, self.cj = d, cj
        A = len(seed_lab)
        self.A = A
        self.parent = array.array("i", range(A))
        self.size = array.array("i", [1]) * A
        self.lab = array.array("h", seed_lab.tolist())
        self.node = array.array("i", range(A))
        self.node_parent = array.array("i", [-1]) * A
        self.node_time = array.array("q", [0]) * A
        self.record = record_krt
        self.big = bytearray(seed_big.astype(np.uint8).tobytes())
        self.dep = bytearray(seed_dep.astype(np.uint8).tobytes())          # known deposit address (any rule)
        self.depE = array.array("h", [NONE]) * A                            # deposit label (terminal)
        self.dep_t = array.array("q", [INF]) * A
        if dep_known is not None:                                           # full-history passes
            E0, t0 = dep_known
            for a in np.flatnonzero(E0 >= 0).tolist():
                self.depE[a] = int(E0[a]); self.dep_t[a] = -INF; self.dep[a] = 1
        # spent_other: paid someone outside its component BEFORE the current transaction (sweep-input guard)
        # hot: has been an input of a >= 3-output transaction (hot-wallet behaviour). Pass 1: before t.
        # Full-history passes: eventual behaviour, known from the start.
        self.spent_other = bytearray(A)
        self.hot = bytearray(A) if hot_known is None else bytearray(hot_known.astype(np.uint8).tobytes())
        self.hot_dynamic = hot_known is None
        self.cand_E = array.array("h", [NONE]) * A
        self.cand_src = array.array("i", [-1]) * A
        self.is_exch = [c == "exchange" for c in cats]
        self.stats = collections.Counter()
        self.conflicts = []
        self.deposit_txs = []
        self.chain_txs = []

    def find(self, x):
        p = self.parent
        while p[x] != x:
            p[x] = p[p[x]]
            x = p[x]
        return x

    def union(self, roots, t, kind):
        labs = {self.lab[r] for r in roots if self.lab[r] != NONE}
        if len(labs) > 1:
            return None
        L = labs.pop() if labs else NONE
        R = max(roots, key=lambda r: self.size[r])
        if self.record:
            v = len(self.node_parent)
            self.node_parent.append(-1); self.node_time.append(t)
            for r in roots:
                self.node_parent[self.node[r]] = v
            self.node[R] = v
        for r in roots:
            if r != R:
                self.parent[r] = R
                self.size[R] += self.size[r]
        self.lab[R] = L
        return R

    def run(self):
        d = self.d
        tt = d["tx_t"].tolist(); nout = d["tx_n_out"].tolist()
        sn = d["tx_small_n"].tolist(); sv = d["tx_small_v"].tolist(); ov_tot = d["tx_out_v"].tolist()
        ist = d["in_start"].tolist(); ost = d["out_start"].tolist()
        ia = array.array("i", d["in_addr"].astype(np.int32).tobytes())
        oa = array.array("i", d["out_addr"].astype(np.int32).tobytes())
        cj = self.cj.tolist()
        ovl = array.array("q", d["out_v"].astype(np.int64).tobytes())
        atype = d["addr_type"].tolist()
        first_out = self.first_out
        find, lab, dep, depE, dep_t, big, so, hot = (self.find, self.lab, self.dep, self.depE, self.dep_t,
                                                      self.big, self.spent_other, self.hot)
        cand_E, cand_src, is_exch = self.cand_E, self.cand_src, self.is_exch
        st = self.stats
        N = len(tt)
        t0 = time.time()
        for T in range(N):
            t = tt[T]
            ins = ia[ist[T]:ist[T + 1]]
            outs = oa[ost[T]:ost[T + 1]]
            # (1) optional peel-chain rule (OFF by default: see the write-up for why)
            if CHAIN != "off" and nout[T] >= 10 and ins:
                for a in ins:
                    E = cand_E[a]
                    if E != NONE:
                        r = find(a)
                        if lab[r] == NONE:
                            s = find(cand_src[a])
                            if lab[s] == E and self.union([r, s], t, "chain") is not None:
                                self.chain_txs.append(T); st["chain_unions"] += 1
            # (2) CIOH
            if len(ins) >= 2 and not cj[T]:
                roots = list({find(a) for a in ins})
                if len(roots) > 1:
                    if self.union(roots, t, "cioh") is None:
                        st["cioh_conflict_tx"] += 1
                        self.conflicts.append(T)
            if not ins:
                continue
            # (3) input label: component label, else a deposit label
            in_labs = set()
            for a in ins:
                L = lab[find(a)]
                if L == NONE:
                    L = depE[a]
                if L != NONE:
                    in_labs.add(L)
            E_in = in_labs.pop() if len(in_labs) == 1 else (NONE if not in_labs else -2)
            if E_in == -2:
                st["mixed_input_labels_tx"] += 1
            # (4) sweep: unlabelled inputs; every output goes to internal wallets of ONE exchange, except at
            #     most one change output (a never-seen address of the inputs' script type) and dust.
            #     Customers deposit to deposit addresses, never to an exchange's internal wallets, so value
            #     sent to an internal wallet is the exchange moving its own coins.
            if E_in == NONE and outs:
                E = None; ok = True; v_E = 0; v_other = sv[T]; chg = []
                ity = atype[ins[0]]
                for j, o in enumerate(outs):
                    L = lab[find(o)]
                    v = ovl[ost[T] + j]
                    if L != NONE and is_exch[L] and not dep[o] and (big[o] or hot[o]):
                        if E is None:
                            E = L
                        elif L != E:
                            ok = False; break
                        v_E += v
                    elif L == NONE and depE[o] == NONE and first_out[o] >= t and atype[o] == ity:
                        chg.append(o)
                    else:
                        v_other += v
                if ok and (E is None or len(chg) > 1 or v_other * 1000 > ov_tot[T]):
                    ok = False
                if ok and len(chg) == 1 and not ALLOW_CHANGE:
                    ok = False
                if ok:
                    for a in ins:
                        if so[a] or (GUARD30 and first_out[a] < t - 30 * DAY):
                            ok = False; st["sweep_rejected_by_input_guard"] += 1; break
                if ok:
                    for a in ins:
                        if depE[a] == NONE:
                            depE[a] = E; dep_t[a] = t
                        dep[a] = 1
                    for o in chg:
                        depE[o] = E; dep_t[o] = t; dep[o] = 1
                        st["sweep_change_labelled"] += 1
                    self.deposit_txs.append(T); st["deposit_sweeps"] += 1
                    E_in = E
            # (5) bookkeeping
            rin = find(ins[0])
            if E_in == NONE and (sn[T] > 0 or any(find(o) != rin and lab[find(o)] == NONE and depE[o] == NONE for o in outs)):
                for a in ins:
                    so[a] = 1
            if self.hot_dynamic and nout[T] >= 3:
                for a in ins:
                    hot[a] = 1
            if CHAIN != "off" and E_in >= 0 and is_exch[E_in] and len(outs) + sn[T] >= 2:
                ity = atype[ins[0]]
                vmax = max(ovl[ost[T]:ost[T + 1]]) if outs else 0
                for j, o in enumerate(outs):
                    if ((CHAIN == "loose" or (first_out[o] >= t and atype[o] == ity and ovl[ost[T] + j] == vmax))
                            and lab[find(o)] == NONE and cand_E[o] == NONE):
                        cand_E[o] = E_in; cand_src[o] = ins[0]
            if T % 1000000 == 0:
                print(f"    tx {T:>9,}/{N:,}  {time.time()-t0:.0f}s", flush=True)
        st["txs"] = N

    def final_labels(self):
        """(cioh_label, deposit_label) per address."""
        A = self.A
        out = np.empty(A, np.int16)
        find, lab = self.find, self.lab
        for a in range(A):
            out[a] = lab[find(a)]
        return out, np.frombuffer(self.depE, dtype=np.int16).copy(), np.frombuffer(self.dep_t, dtype=np.int64).copy()

    def tau(self, seed_lab):
        """Time each address's CIOH label became knowable, from the reconstruction tree (seeds: -inf)."""
        A = self.A
        npar = np.frombuffer(self.node_parent, dtype=np.int32).copy()
        ntime = np.frombuffer(self.node_time, dtype=np.int64).copy()
        M = len(npar)
        hl = np.zeros(M, bool); hl[:A] = seed_lab != NONE
        hl = hl.tolist(); pl = npar.tolist(); tl = ntime.tolist()
        for v in range(M):
            if hl[v] and pl[v] >= 0:
                hl[pl[v]] = True
        low = [INF] * M
        for v in range(M - 1, A - 1, -1):
            if hl[v]:
                low[v] = tl[v]
            elif pl[v] >= 0:
                low[v] = low[pl[v]]
        tau = np.full(A, INF, np.int64)
        sl = seed_lab.tolist()
        for a in range(A):
            if sl[a] != NONE:
                tau[a] = -INF
            elif pl[a] >= 0:
                tau[a] = low[pl[a]]
        return tau


def first_out_times(d):
    A = len(d["addr_type"])
    fo = np.full(A, INF, np.int64)
    np.minimum.at(fo, d["out_addr"], d["tx_t"][d["out_tx"]])
    return fo


def main():
    t0 = time.time()
    d = load()
    print(f"loaded {len(d['tx_t']):,} txs, {len(d['addr_type']):,} addresses  {time.time()-t0:.0f}s", flush=True)
    cj, cj_eq, cj_w2 = coinjoin_flags(d)
    print(f"coinjoin-like: {cj.sum():,} (equal-output {cj_eq.sum():,}, wasabi2-like {cj_w2.sum():,})", flush=True)
    seed_lab, seed_big, seed_dep, ents, cats, src, found, listed, addr_str = seeds(d)
    print(f"seeds in extract: {(seed_lab!=NONE).sum():,} of {sum(listed.values()):,} listed", flush=True)
    fo = first_out_times(d)

    # ---- pass 1: point in time
    P1 = Pass(d, cj, seed_lab, seed_big, seed_dep, cats)
    P1.first_out = fo
    print(f"pass 1 (PIT), chain rule {CHAIN} ...", flush=True)
    P1.run()
    C1, D1, Dt1 = P1.final_labels()
    np.save(os.path.join(C, "cioh_root.npy"), np.array([P1.find(a) for a in range(P1.A)], dtype=np.int32))
    tauc = P1.tau(seed_lab)
    # PIT label: CIOH label (from tau_cioh) else deposit label (from the sweep time)
    L1 = np.where(C1 >= 0, C1, D1).astype(np.int16)
    tau1 = np.where(C1 >= 0, tauc, Dt1)
    hot1 = np.frombuffer(bytes(P1.hot), dtype=np.uint8).astype(bool)
    print("pass 1 stats", dict(P1.stats), f"cioh labels {(C1>=0).sum():,} deposit-only {((C1<0)&(D1>=0)).sum():,}  {time.time()-t0:.0f}s", flush=True)

    # ---- full history: CIOH labels + deposit labels known from the start, eventual hot-wallet behaviour
    Dprev = D1.copy()
    for k in (2, 3, 4):
        Pk = Pass(d, cj, C1, (C1 >= 0) & ~np.isin(np.arange(len(C1)), np.flatnonzero(seed_dep)), seed_dep | (Dprev >= 0), cats,
                  hot_known=hot1, dep_known=(Dprev, None), record_krt=False)
        Pk.first_out = fo
        print(f"pass {k} (full history) ...", flush=True)
        Pk.run()
        Ck, Dk, _ = Pk.final_labels()
        new = int(((Dk >= 0) & (Dprev < 0)).sum())
        print(f"pass {k} stats", dict(Pk.stats), f"new deposit labels {new:,}  {time.time()-t0:.0f}s", flush=True)
        Dprev = Dk
        if new < 100:
            break
    Lf = np.where(Ck >= 0, Ck, Dprev).astype(np.int16)
    depf = (Dprev >= 0) | seed_dep
    dep1 = (D1 >= 0) | seed_dep
    np.save(os.path.join(C, "lab_cioh_pit.npy"), C1)
    np.save(os.path.join(C, "tau_cioh_pit.npy"), tauc)

    np.save(os.path.join(C, "lab_seed.npy"), seed_lab)
    np.save(os.path.join(C, "lab_pit.npy"), L1)
    np.save(os.path.join(C, "tau_pit.npy"), tau1)
    np.save(os.path.join(C, "lab_full.npy"), Lf)
    np.save(os.path.join(C, "dep_full.npy"), depf)
    np.save(os.path.join(C, "dep_pit.npy"), dep1)
    np.save(os.path.join(C, "cj.npy"), cj)
    np.save(os.path.join(C, "first_out.npy"), fo)
    with open(os.path.join(W, "entities.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["code", "entity", "category", "seeds_listed", "seeds_in_extract",
                                       "labels_pit_final", "labels_full", "deposit_full"])
        cp = np.bincount(L1[L1 >= 0], minlength=len(ents)); cf = np.bincount(Lf[Lf >= 0], minlength=len(ents))
        cd = np.bincount(Lf[(Lf >= 0) & depf], minlength=len(ents))
        for i, (e, c) in enumerate(zip(ents, cats)):
            w.writerow([i, e, c, listed[e], found[e], cp[i], cf[i], cd[i]])
    with open(os.path.join(W, "pass1_conflicts.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["tx_index"]); [w.writerow([x]) for x in P1.conflicts]
    np.save(os.path.join(C, "pass1_deposit_txs.npy"), np.array(P1.deposit_txs, np.int64))
    np.save(os.path.join(C, "pass1_chain_txs.npy"), np.array(P1.chain_txs, np.int64))
    print(f"done {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
