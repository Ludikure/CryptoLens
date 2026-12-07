#!/usr/bin/env python3
"""Seed exchange labels from public sources -> flow_data/ext/whale/labels_seed.csv

Run with `python3 -I whale_labels.py <download_root>`: every input file is an untrusted download living in
its own directory under <download_root> (dl_*). Nothing in them is executed; JavaScript files are parsed as
text (comments stripped, address regex inside the `bitcoin` section of each entry only).

Sources (each row keeps entity, category, source, source_url, published/snapshot date):
  okx_por      OKX proof-of-reserves CSV, static.okx.com/cdn/okx/por/chain/por_csv_<date>.zip (signed list)
  binance_por  Binance PoR address API, www.binance.com/bapi/apex/v1/public/apex/market/por/address
               (createTime = the date Binance added the address to the list)
  bybit_por    Bybit monthly PoR CSV, api2.bybit.com/common-static/por/bybit_por_<YYYYMM>.csv
  htx_por      HTX (Huobi) PoR snapshots, github.com/huobiapi/Tool-Node.js-VerifyAddress (every commit)
  bitstamp_wt  Bitstamp wallet transparency API, www.bitstamp.net/api/v2/wallet_transparency/
  defillama    DefiLlama-Adapters CEX address book (commit-pinned), projects/helper/bitcoin-book/*.js,
               cex/*.js and projects/<cex>/index.js. Secondary: lists compiled from exchange PoR pages
               and community submissions; comments in the file are the only per-address provenance.
  bitwise_etf  Bitwise BITB "Bitcoin Holding Addresses", bitbetf.com via web.archive.org snapshots
               (category etf_custody; custodian Coinbase Custody)
"""
import csv, datetime as dt, glob, io, json, os, re, sys, zipfile

ADDR = re.compile(r'\b(bc1[a-z0-9]{39,59}|[13][a-km-zA-HJ-NP-Z1-9]{25,34})\b')
FULL = re.compile(r'(bc1[a-z0-9]{39,59}|[13][a-km-zA-HJ-NP-Z1-9]{25,34})')
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "flow_data", "ext", "whale", "labels_seed.csv")

# DefiLlama bitcoin-book keys -> (entity, category). Only keys used by a CEX adapter are exchanges.
DL_KEYS = {
    "binance": ("Binance", "exchange"), "binance2": ("Binance", "exchange"),
    "bitfinex": ("Bitfinex", "exchange"), "bitget": ("Bitget", "exchange"), "bitgetBtc": ("Bitget", "exchange"),
    "bybit": ("Bybit", "exchange"), "coinex": ("CoinEx", "exchange"), "cryptoCom": ("Crypto.com", "exchange"),
    "deribit": ("Deribit", "exchange"), "gateIo": ("Gate", "exchange"), "gateBtc": ("Gate", "exchange"),
    "huobi": ("HTX", "exchange"), "kraken": ("Kraken", "exchange"), "krakenBTC": ("Kraken", "exchange"),
    "kucoin": ("KuCoin", "exchange"), "okex": ("OKX", "exchange"), "okcoin": ("OKCoin", "exchange"),
    "bitmex": ("BitMEX", "exchange"), "mexcCex": ("MEXC", "exchange"), "robinhood": ("Robinhood", "exchange"),
    "swissborg": ("SwissBorg", "exchange"), "korbit": ("Korbit", "exchange"), "bitkub": ("Bitkub", "exchange"),
    "coinsquare": ("Coinsquare", "exchange"), "latoken": ("LATOKEN", "exchange"), "phemex": ("Phemex", "exchange"),
    "pionexCex": ("Pionex", "exchange"), "bitrue": ("Bitrue", "exchange"), "bigone": ("BigONE", "exchange"),
    "bingCex": ("BingX", "exchange"), "btse": ("BTSE", "exchange"), "coindcx": ("CoinDCX", "exchange"),
    "coinw": ("CoinW", "exchange"), "exmo": ("EXMO", "exchange"), "fastex": ("Fastex", "exchange"),
    "hashkey": ("HashKey", "exchange"), "hashkeyExchange": ("HashKey", "exchange"), "hibt": ("HIBT", "exchange"),
    "hotbit": ("Hotbit", "exchange"), "hotcoin": ("Hotcoin", "exchange"), "indodax": ("Indodax", "exchange"),
    "kleverExchange": ("Klever", "exchange"), "maskex": ("MaskEX", "exchange"), "nonkyc": ("NonKYC", "exchange"),
    "orangex": ("OrangeX", "exchange"), "probit": ("ProBit", "exchange"), "tapbit": ("Tapbit", "exchange"),
    "toobit": ("Toobit", "exchange"), "wooCEX": ("WOO X", "exchange"), "backpack": ("Backpack", "exchange"),
    "bitunixCex": ("Bitunix", "exchange"), "bitvenus": ("BitVenus", "exchange"), "blofinCex": ("BloFin", "exchange"),
    "coin8": ("Coin8", "exchange"), "bydfi": ("BYDFi", "exchange"), "bytedex": ("ByteDex", "exchange"),
    "weex": ("WEEX", "exchange"), "websea": ("Websea", "exchange"), "tothemoon": ("ToTheMoon", "exchange"),
    "arkhamExchange": ("Arkham Exchange", "exchange"), "bitmake": ("Bitmake", "exchange"),
    "bitmark": ("Bitmark", "exchange"), "biconomy": ("Biconomy.com", "exchange"), "flipster": ("Flipster", "exchange"),
    "lbank": ("LBank", "exchange"), "p2pb2b": ("P2B", "exchange"), "bitomato": ("Bitomato", "exchange"),
    "cakeDefi": ("Cake DeFi", "exchange"), "fire": ("Fire", "exchange"),
    # Not exchanges: kept for spot checks and to stop them being counted as "whales".
    "mtGox": ("Mt. Gox trustee", "other"), "fbiDprk": ("US government (FBI DPRK seizure)", "other"),
    "silkroadFBIEntities": ("US government (Silk Road)", "other"), "silkroad": ("US government (Silk Road)", "other"),
    "elSalvador": ("El Salvador government", "other"), "tronBTC": ("Tron/HTX BTC collateral", "other"),
    "twentyOneCo": ("21Shares (wrapped BTC custody)", "other"),
}
DL_URL = "https://github.com/DefiLlama/DefiLlama-Adapters/blob/{sha}/{path}"


def strip_js_comments(s):
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    return "\n".join(re.sub(r"(^|[^:])//.*$", r"\1", line) for line in s.splitlines())


def match_bracket(s, i):
    """s[i] is '[' or '{'; return index just past its match."""
    open_c, close_c = s[i], {"[": "]", "{": "}"}[s[i]]
    depth = 0; q = None
    for j in range(i, len(s)):
        c = s[j]
        if q:
            if c == q and s[j - 1] != "\\":
                q = None
            continue
        if c in "\"'`":
            q = c
        elif c == open_c:
            depth += 1
        elif c == close_c:
            depth -= 1
            if depth == 0:
                return j + 1
    return len(s)


def defillama(root, rows):
    d = os.path.join(root, "dl_defillama_files")
    sha = open(os.path.join(d, "COMMIT")).read().strip()
    book_path = "projects/helper/bitcoin-book/index.js"
    s = strip_js_comments(open(os.path.join(d, "projects_helper_bitcoin-book_index.js")).read())
    book = {}
    # module-level consts (lbank, p2pb2b, bitomato ...)
    for m in re.finditer(r"^const (\w+) = \[", s, flags=re.M):
        e = match_bracket(s, m.end() - 1)
        book[m.group(1)] = (FULL.findall(s[m.end() - 1:e]), book_path)
    start = s.index("module.exports = {")
    for m in re.finditer(r"^  (\w+): *\[", s[start:], flags=re.M):
        i = start + m.end() - 1
        e = match_bracket(s, i)
        book[m.group(1)] = (ADDR.findall(s[i:e]), book_path)
    for key, fname in [("bitmex", "bitmex.js"), ("kucoin", "kucoin.js"), ("okex", "okex.js"), ("bitkub", "bitkub-cex.js")]:
        t = strip_js_comments(open(os.path.join(d, "projects_helper_bitcoin-book_" + fname)).read())
        book[key] = (ADDR.findall(t), "projects/helper/bitcoin-book/" + fname)
    used = set()
    for key, (addrs, path) in book.items():
        if key not in DL_KEYS:
            continue
        ent, cat = DL_KEYS[key]
        used.add(key)
        for a in addrs:
            rows.append((a, ent, cat, "defillama", DL_URL.format(sha=sha, path=path) + f"#{key}", "", f"book key {key}"))
    # inline bitcoin owners in CEX adapters
    inline = [("cex_index.js", "cex/index.js"), ("projects_gemini_index.js", "projects/gemini/index.js"),
              ("cex_cex-io.js", "cex/cex-io.js"), ("cex_gate-us.js", "cex/gate-us.js"), ("cex_osl.js", "cex/osl.js")]
    for fname, path in inline:
        t = strip_js_comments(open(os.path.join(d, fname)).read())
        if fname == "cex_index.js":
            ents = [(m.group(1), m.end()) for m in re.finditer(r"^  '([^']+)': *\{", t, flags=re.M)]
            for k, (name, pos) in enumerate(ents):
                end = ents[k + 1][1] if k + 1 < len(ents) else len(t)
                blk = t[pos:end]
                mb = re.search(r"\bbitcoin: *\{", blk)
                if mb:
                    e = match_bracket(blk, mb.end() - 1)
                    for a in ADDR.findall(blk[mb.end() - 1:e]):
                        rows.append((a, name, "exchange", "defillama", DL_URL.format(sha=sha, path=path) + f"#{name}", "", "inline owners"))
        else:
            name = {"projects_gemini_index.js": "Gemini", "cex_cex-io.js": "CEX.IO", "cex_gate-us.js": "Gate US",
                    "cex_osl.js": "OSL"}[fname]
            mb = re.search(r"\bbitcoin: *\{", t)
            if mb:
                e = match_bracket(t, mb.end() - 1)
                for a in ADDR.findall(t[mb.end() - 1:e]):
                    rows.append((a, name, "exchange", "defillama", DL_URL.format(sha=sha, path=path), "", "inline owners"))
    return sorted(set(DL_KEYS) - used)


def okx(root, rows):
    for d in sorted(glob.glob(os.path.join(root, "dl_okx_por_2*"))):
        for zp in glob.glob(os.path.join(d, "*.zip")):
            name = os.path.basename(zp)
            date = re.search(r"(\d{8})", name).group(1)
            z = zipfile.ZipFile(zp)
            inner = [n for n in z.namelist() if n.endswith(".csv")][0]
            f = io.TextIOWrapper(z.open(inner), encoding="utf-8", errors="replace")
            for row in csv.reader(f):
                if len(row) > 5 and row[2] == "BTC" and FULL.fullmatch(row[4]):
                    rows.append((row[4], "OKX", "exchange", "okx_por",
                                 "https://static.okx.com/cdn/okx/por/chain/" + name, f"{date[:4]}-{date[4:6]}-{date[6:]}",
                                 f"snapshot height {row[3]} balance {row[5]}"))


def binance(root, rows):
    j = json.load(open(os.path.join(root, "dl_binance_por", "por_address.json")))
    for x in j["data"]:
        if x.get("network") == "BTC" and FULL.fullmatch(x["address"]):
            d = dt.datetime.fromtimestamp(x["createTime"] / 1000, dt.UTC).date().isoformat()
            rows.append((x["address"], "Binance", "exchange", "binance_por",
                         "https://www.binance.com/bapi/apex/v1/public/apex/market/por/address", d,
                         "custodian " + (x.get("thirdPartyCustodianName") or "-")))


def bybit(root, rows):
    for f in sorted(glob.glob(os.path.join(root, "dl_bybit_por", "*.csv"))):
        ym = re.search(r"(\d{6})", os.path.basename(f)).group(1)
        for row in csv.reader(open(f, errors="ignore")):
            if row and row[0].upper() == "BTC-BITCOIN" and len(row) > 3:
                for a in row[3].split():
                    if FULL.fullmatch(a):
                        rows.append((a, "Bybit", "exchange", "bybit_por",
                                     f"https://api2.bybit.com/common-static/por/bybit_por_{ym}.csv", f"{ym[:4]}-{ym[4:]}-01", ""))


def htx(root, rows):
    for f in sorted(glob.glob(os.path.join(root, "dl_htx_por_history", "por_*.csv"))):
        date = os.path.basename(f)[4:14]
        sha = os.path.basename(f).split("_")[-1].split(".")[0]
        for row in csv.reader(open(f, errors="ignore")):
            if len(row) >= 3 and row[0] == "BTC" and FULL.fullmatch(row[1] or ""):
                rows.append((row[1], "HTX", "exchange", "htx_por",
                             f"https://github.com/huobiapi/Tool-Node.js-VerifyAddress/blob/{sha}/snapshot/", date, ""))


def bitstamp(root, rows):
    for f in sorted(glob.glob(os.path.join(root, "dl_bitstamp_transparency", "page_*.json"))):
        j = json.load(open(f))
        d = dt.datetime.fromtimestamp(j.get("last_update", 0), dt.UTC).date().isoformat()
        for k, v in j.get("wallets", {}).items():
            for x in v:
                if x.get("network") == "bitcoin" and FULL.fullmatch(x["address"]):
                    rows.append((x["address"], "Bitstamp", "exchange", "bitstamp_wt",
                                 "https://www.bitstamp.net/api/v2/wallet_transparency/", d, f"asset {k}"))


def bitwise(root, rows):
    for f in sorted(glob.glob(os.path.join(root, "dl_bitwise_wayback", "*.html"))):
        s = open(f, errors="ignore").read()
        ts = re.search(r"(\d{14}|\d{8})", os.path.basename(f)).group(1)
        m = re.search(r"Data as of\s*(?:<[^>]+>\s*)*([0-9/]+)", s)
        for a in sorted(set(ADDR.findall(s))):
            rows.append((a, "Bitwise BITB ETF", "etf_custody", "bitwise_etf",
                         f"http://web.archive.org/web/{ts}/https://bitbetf.com/", m.group(1) if m else "",
                         "custodian Coinbase Custody"))


def main():
    root = sys.argv[1]
    rows = []
    missing = defillama(root, rows)
    okx(root, rows); binance(root, rows); bybit(root, rows); htx(root, rows); bitstamp(root, rows); bitwise(root, rows)
    # conflicts: one address claimed by two entities
    ents = {}
    for r in rows:
        ents.setdefault(r[0], set()).add(r[1])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["address", "entity", "category", "source", "source_url", "source_date", "note"])
        for r in sorted(set(rows)):
            w.writerow(r)
    import collections
    by = collections.Counter((r[1], r[3]) for r in set((r[0], r[1], r[2], r[3]) for r in rows))
    uniq = collections.Counter(r[1] for r in set((r[0], r[1]) for r in rows))
    print("unique addresses:", len(ents), " conflicts:", {a: e for a, e in ents.items() if len(e) > 1})
    for e, n in uniq.most_common():
        print(f"  {e:<34}{n:>6}   " + ", ".join(f"{s}:{c}" for (ee, s), c in by.items() if ee == e))
    print("DefiLlama keys mapped but not found:", missing)


if __name__ == "__main__":
    main()
