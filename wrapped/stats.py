"""Per-wallet exposure figures from public Hyperliquid data. Two sources:
  reservoir: Hydromancer Reservoir fill parquet files (+ optional position snapshots with liquidation prices)
  api:       the public Hyperliquid info API (userFillsByTime, clearinghouseState); no key needed
Both return the same dict, which render.py turns into cards."""
import json, time, urllib.request, datetime as dt
import duckdb

API = "https://api.hyperliquid.xyz/info"


def _post(body, retries=4):
    for i in range(retries):
        try:
            req = urllib.request.Request(API, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            return json.load(urllib.request.urlopen(req, timeout=30))
        except Exception:
            if i == retries - 1:
                raise
            time.sleep(1.5 * (i + 1))


def _biggest(rows):
    """rows: (coin, t_ms, px, signed_size, start_position). Largest absolute position notional after any fill."""
    best = None
    for coin, t, px, ssz, start in rows:
        pos = start + ssz
        n = abs(pos) * px
        if best is None or n > best["notional_usd"]:
            best = {"coin": coin, "side": "long" if pos > 0 else "short", "notional_usd": n,
                    "month": dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).strftime("%b %Y")}
    return best


def from_reservoir(address, fills_glob, snapshots=(), window=None):
    a = address.lower()
    con = duckdb.connect()
    con.execute("SET threads=6")
    w = ""
    if window:
        w = f"AND timestamp >= TIMESTAMPTZ '{window[0]} 00:00:00+00' AND timestamp < TIMESTAMPTZ '{window[1]} 00:00:00+00' + INTERVAL 1 DAY"
    con.execute(f"""CREATE TEMP TABLE f AS SELECT coin, epoch_ms(timestamp) t, CAST(price AS DOUBLE) px, CAST(size AS DOUBLE) sz,
        side, direction, CAST(start_position AS DOUBLE) sp, is_liquidation, liquidation_mark_px
        FROM read_parquet('{fills_glob}') WHERE address='{a}' AND asset_class='perp' {w}""")
    r = con.execute("""SELECT count(*), sum(px*sz), count(DISTINCT coin), min(t), max(t),
        count(*) FILTER (WHERE is_liquidation AND direction LIKE 'Close%') FROM f""").fetchone()
    entries = con.execute("SELECT count(DISTINCT (coin, t)) FROM f WHERE direction IN ('Open Long','Open Short') AND sp=0").fetchone()[0]
    rows = con.execute("SELECT coin, t, px, CASE WHEN side='buy' THEN sz ELSE -sz END, sp FROM f").fetchall()
    out = {"source": "reservoir", "fills": int(r[0]), "volume_usd": round(float(r[1] or 0), 2), "coins": int(r[2]),
           "first_ms": r[3], "last_ms": r[4], "entries": int(entries), "liquidation_fills": int(r[5]),
           "biggest": _biggest(rows), "liq": None}
    if snapshots:
        snaps = []
        for path in snapshots:
            s = con.execute(f"""SELECT count(*) FILTER (WHERE liquidation_price>0), count(*), sum(notional) FILTER (WHERE liquidation_price>0),
                 min(abs(notional/abs(size) - liquidation_price)/(notional/abs(size))) FILTER (WHERE liquidation_price>0)
                 FROM read_parquet('{path}') WHERE user='{a}' AND size<>0 AND notional>=1000""").fetchone()
            snaps.append({"file": path.split("/")[-1], "with_liq_px": int(s[0]), "positions": int(s[1]),
                          "notional_usd": float(s[2] or 0), "closest_liq_pct": None if s[3] is None else float(s[3]) * 100})
        out["liq"] = {"snapshots": snaps, "with_liq_px": sum(x["with_liq_px"] for x in snaps),
                      "notional_usd": sum(x["notional_usd"] for x in snaps),
                      "closest_liq_pct": min([x["closest_liq_pct"] for x in snaps if x["closest_liq_pct"] is not None], default=None)}
    return out


def from_api(address, start_ms, end_ms=None, max_fills=60000):
    """Fills between start and end, paged forward 2,000 at a time. The API documents a 10,000 most-recent-fills limit;
    in practice it pages further back, so we page until it stops or max_fills is hit."""
    a = address.lower()
    end_ms = end_ms or int(time.time() * 1000)
    fills, seen, cursor = [], set(), start_ms
    while len(fills) < max_fills:
        page = _post({"type": "userFillsByTime", "user": a, "startTime": cursor, "endTime": end_ms, "aggregateByTime": False})
        new = [x for x in page if (x["tid"], x["oid"]) not in seen]
        if not new:
            break
        for x in new:
            seen.add((x["tid"], x["oid"]))
        fills += new
        cursor = max(x["time"] for x in page) + 1
        if len(page) < 2000:
            break
    perp = [x for x in fills if not x["coin"].startswith("@") and "/" not in x["coin"]]
    rows = [(x["coin"], x["time"], float(x["px"]), float(x["sz"]) * (1 if x["side"] == "B" else -1), float(x["startPosition"])) for x in perp]
    entries = {(x["coin"], x["oid"]) for x in perp if x["dir"] in ("Open Long", "Open Short") and float(x["startPosition"]) == 0}
    liqd = sum(1 for x in perp if x.get("liquidation") and x["liquidation"].get("liquidatedUser", "").lower() == a)
    st = _post({"type": "clearinghouseState", "user": a})
    pos = [p["position"] for p in st.get("assetPositions", []) if float(p["position"]["positionValue"]) >= 1000]
    with_liq = [p for p in pos if p.get("liquidationPx")]
    closest = None
    for p in with_liq:
        mark = float(p["positionValue"]) / abs(float(p["szi"]))
        d = abs(mark - float(p["liquidationPx"])) / mark * 100
        closest = d if closest is None else min(closest, d)
    return {"source": "api", "fills": len(perp), "volume_usd": sum(abs(r[3]) * r[2] for r in rows),
            "coins": len({r[0] for r in rows}), "first_ms": min((r[1] for r in rows), default=None),
            "last_ms": max((r[1] for r in rows), default=None), "entries": len(entries), "liquidation_fills": liqd,
            "capped": len(fills) >= max_fills, "biggest": _biggest(rows),
            "liq": {"snapshots": [{"file": "live clearinghouseState", "with_liq_px": len(with_liq), "positions": len(pos),
                                    "notional_usd": sum(float(p["positionValue"]) for p in with_liq), "closest_liq_pct": closest}],
                    "with_liq_px": len(with_liq), "notional_usd": sum(float(p["positionValue"]) for p in with_liq),
                    "closest_liq_pct": closest}}
