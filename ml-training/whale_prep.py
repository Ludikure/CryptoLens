#!/usr/bin/env python3
"""Turn the downloaded flat_* tables into compact numpy caches (flow_data/ext/whale/cache/).

  tx_*      one row per transaction, sorted by block time (index = tx id used everywhere else)
  in_*      one row per (tx, input address): tx, addr, sats, n_inputs
  out_*     one row per kept output (>= 0.1 BTC): tx, addr, sats, position
  addr_*    address index -> string (addr_str.npy, bytes) and script-type code (addr_type.npy)

Address type codes: 0 P2PKH '1', 1 P2SH '3', 2 P2WPKH 'bc1q' (42 chars), 3 P2WSH 'bc1q' (62 chars),
4 P2TR 'bc1p', 5 other (multisig lists, nonstandard, empty).
"""
import gzip, os, sys, time
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "flow_data", "ext", "whale")
LOCAL, CACHE = os.path.join(W, "local"), os.path.join(W, "cache")


def addr_type(s):
    if s.startswith("bc1q"):
        return 2 if len(s) == 42 else 3
    if s.startswith("bc1p"):
        return 4
    if "," in s or not s:
        return 5
    if s[0] == "1":
        return 0
    if s[0] == "3":
        return 1
    return 5


def main():
    os.makedirs(CACHE, exist_ok=True)
    t0 = time.time()
    tx = pd.read_csv(os.path.join(LOCAL, "flat_txs.csv.gz"), dtype={"k": "int64", "txid": "string", "t": "int64",
                     "n_in": "int32", "n_out": "int32", "in_v": "int64", "out_v": "int64", "small_n": "int32", "small_v": "int64"})
    tx = tx.sort_values(["t", "k"], kind="stable").reset_index(drop=True)
    assert tx.k.is_unique, "tx fingerprint collision"
    for c in ["t", "n_in", "n_out", "in_v", "out_v", "small_n", "small_v"]:
        np.save(os.path.join(CACHE, f"tx_{c}.npy"), tx[c].to_numpy())
    np.save(os.path.join(CACHE, "tx_txid.npy"), tx.txid.to_numpy(dtype="S64"))
    korder = np.argsort(tx.k.to_numpy()); ksorted = tx.k.to_numpy()[korder]
    print("txs", len(tx), f"{time.time()-t0:.0f}s"); del tx

    d = pd.read_csv(os.path.join(LOCAL, "flat_dict.csv.gz"), dtype={"aid": "int64", "a": "string"}, keep_default_na=False)
    d = d.sort_values("aid").reset_index(drop=True)
    assert d.aid.is_unique, "address fingerprint collision"
    assert d.a.is_unique
    aids = d.aid.to_numpy()
    strs = d.a.to_numpy(dtype=object)
    np.save(os.path.join(CACHE, "addr_str.npy"), np.array(strs, dtype="S" + str(max(len(s) for s in strs))))
    np.save(os.path.join(CACHE, "addr_type.npy"), np.array([addr_type(s) for s in strs], dtype=np.int8))
    print("addresses", len(d), f"{time.time()-t0:.0f}s"); del d, strs

    def idx(sorted_keys, order, keys):
        p = np.searchsorted(sorted_keys, keys)
        assert (sorted_keys[p] == keys).all()
        return order[p] if order is not None else p

    for name, cols in [("ins", ("v", "n")), ("outs", ("v", "p"))]:
        f = pd.read_csv(os.path.join(LOCAL, f"flat_{name}.csv.gz"), dtype="int64")
        txi = idx(ksorted, korder, f.k.to_numpy()).astype(np.int32)
        ai = idx(aids, None, f.aid.to_numpy()).astype(np.int32)
        o = np.lexsort((ai, txi))
        pre = "in" if name == "ins" else "out"
        np.save(os.path.join(CACHE, f"{pre}_tx.npy"), txi[o])
        np.save(os.path.join(CACHE, f"{pre}_addr.npy"), ai[o])
        np.save(os.path.join(CACHE, f"{pre}_v.npy"), f[cols[0]].to_numpy()[o])
        np.save(os.path.join(CACHE, f"{pre}_{cols[1]}.npy"), f[cols[1]].to_numpy()[o].astype(np.int32))
        print(name, len(f), f"{time.time()-t0:.0f}s"); del f


if __name__ == "__main__":
    main()
