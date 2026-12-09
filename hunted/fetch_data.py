"""Download the public inputs for hunted/build_charts.py into $HUNTED_DATA (default ../privacy-wrapped-data).
Wallets are those named, with addresses, in the press coverage cited in each episode's sources."""
import json, os, time, urllib.request, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("HUNTED_DATA", os.path.join(os.path.dirname(ROOT), "privacy-wrapped-data"))
HF = "https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir/resolve/main/"
# Wallets as they appear in the cited coverage. Full addresses are not stored in this repo; put them in
# hunted/wallets.local.json (git-ignored) as {"hyperbear": "0x…", "wynn": "0x…", "machi": "0x…"} after checking the sources.
WALLETS = {  # key: (output file, start, end, where the address is published)
    "hyperbear": ("hyperbear_2025-03.json", "2025-03-10", "2025-03-21", "BeInCrypto, 17 Mar 2025 (0xf3F4…057c)"),
    "wynn": ("wynn_2025-05.json", "2025-05-18", "2025-06-02", "Arkham label cited by Decrypt, 30 May 2025 (0x5078…edb6)"),
    "machi": ("machi_2026-09-11.json", "2026-09-14", "2026-11-10", "trackers cited by CMZ, 17 Oct 2026 (0x020c…5872)"),
}


def ms(s):
    return int(dt.datetime.fromisoformat(s + "T00:00:00+00:00").timestamp() * 1000)


def post(body):
    for i in range(5):
        try:
            req = urllib.request.Request("https://api.hyperliquid.xyz/info", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception:
            time.sleep(2 * (i + 1))
    raise RuntimeError("info API failed")


def fills(user, s, e):
    out, seen, t, E = [], set(), ms(s), ms(e)
    while True:
        p = post({"type": "userFillsByTime", "user": user, "startTime": t, "endTime": E, "aggregateByTime": False})
        new = [x for x in p if x["tid"] not in seen]
        if not new:
            return out
        seen.update(x["tid"] for x in new); out += new; t = max(x["time"] for x in p)
        if len(p) < 2000:
            return out


def binance(sym, iv, s, e):
    out, t, E = [], ms(s), ms(e)
    while t < E:
        k = json.load(urllib.request.urlopen(f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval={iv}&startTime={t}&endTime={E}&limit=1000"))
        if not k:
            break
        out += k; t = k[-1][0] + 1
    return out


if __name__ == "__main__":
    for d in ("fills", "candles", "hf"):
        os.makedirs(os.path.join(DATA, d), exist_ok=True)
    addrs = json.load(open(os.path.join(ROOT, "hunted", "wallets.local.json")))
    for key, (name, s, e, _src) in WALLETS.items():
        json.dump(fills(addrs[key].lower(), s, e), open(os.path.join(DATA, "fills", name), "w"))
    json.dump(binance("BTCUSDT", "15m", "2025-03-13", "2025-03-21"), open(os.path.join(DATA, "candles", "binance_btc_15m_2025-03.json"), "w"))
    json.dump(binance("BTCUSDT", "1h", "2025-05-18", "2025-06-02"), open(os.path.join(DATA, "candles", "binance_btc_1h_2025-05.json"), "w"))
    for name, s, e in (("eth_1h_2026-09-10.json", "2026-09-14", "2026-10-20"), ("eth_1h_2026-10-11.json", "2026-10-20", "2026-11-10")):
        json.dump(post({"type": "candleSnapshot", "req": {"coin": "ETH", "interval": "1h", "startTime": ms(s), "endTime": ms(e)}}),
                  open(os.path.join(DATA, "candles", name), "w"))
    for f in ("liquidations/liquidations_2025-10.parquet", "adl/adl_all.parquet", "crash_fills/fills_2025-10-10.parquet"):
        dst = os.path.join(DATA, "hf", "crash_fills_2025-10-10.parquet" if "crash" in f else os.path.basename(f))
        urllib.request.urlretrieve(HF + f, dst)
    print("done:", DATA)
