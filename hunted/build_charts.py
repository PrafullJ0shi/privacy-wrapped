"""Hunted: rebuild charts and figures for four episodes from public price and fill data.

Inputs (downloaded by hunted/fetch_data.py into $HUNTED_DATA, default ../privacy-wrapped-data):
  fills/*.json          public fills from the Hyperliquid info API (userFillsByTime) for wallets named in press coverage
  candles/*.json        Binance BTCUSDT klines (2025 dates) and Hyperliquid candleSnapshot (2026 dates)
  hf/liquidations_*.parquet, hf/adl_all.parquet, hf/crash_fills_2025-10-10.parquet
                        Hydromancer Reservoir (huggingface.co/datasets/Hydromancer/hyperliquid-reservoir, CC BY 4.0)
Outputs: docs/hunted/charts/*.png (1200 x 675) and hunted/figures.json. Times are UTC."""
import json, os, datetime as dt
import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib import font_manager as fm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("HUNTED_DATA", os.path.join(os.path.dirname(ROOT), "privacy-wrapped-data"))
OUT = os.path.join(ROOT, "docs", "hunted", "charts")
FD = os.path.join(ROOT, "wrapped", "fonts")
for f in ("BricolageGrotesque.ttf", "IBMPlexMono-Regular.ttf", "IBMPlexMono-Medium.ttf"):
    fm.fontManager.addfont(os.path.join(FD, f))
INK, PAPER, ACCENT, MUTED, RULE = "#141413", "#F1EDE4", "#E8462A", "#5E5A52", "#D6D0C4"
plt.rcParams.update({"font.family": "IBM Plex Mono", "font.size": 11, "axes.edgecolor": INK, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.facecolor": PAPER, "figure.facecolor": PAPER,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 1})
UTC = dt.timezone.utc
FIG = {}
WALLET = {k: v.lower() for k, v in json.load(open(os.path.join(ROOT, "hunted", "wallets.local.json"))).items()}


def ts(ms):
    return dt.datetime.fromtimestamp(ms / 1000, UTC)


def frame(title, sub, source, panels=1, ratios=None):
    fig = plt.figure(figsize=(12, 6.75), dpi=100)
    fig.text(0.045, 0.93, title, fontfamily="Bricolage Grotesque", fontweight=800, fontsize=24, color=INK)
    fig.text(0.045, 0.885, sub, fontsize=12, color=MUTED)
    fig.text(0.045, 0.03, source, fontsize=9.5, color=MUTED)
    fig.text(0.955, 0.945, "Prafull Joshi · independent research", fontsize=10, color=INK, ha="right", fontweight="medium")
    gs = fig.add_gridspec(panels, 1, left=0.085, right=0.955, top=0.84, bottom=0.12, hspace=0.12, height_ratios=ratios)
    axes = [fig.add_subplot(gs[i]) for i in range(panels)]
    for ax in axes:
        ax.tick_params(length=0, labelsize=10)
        ax.grid(False)
    return fig, axes


def save(fig, name):
    p = os.path.join(OUT, name)
    fig.savefig(p, dpi=100, facecolor=PAPER)
    plt.close(fig)
    print("wrote", p)


def position_series(fills, coin):
    xs, ys = [], []
    for x in fills:
        if x["coin"] != coin:
            continue
        sz = float(x["sz"]) * (1 if x["side"] == "B" else -1)
        xs.append(ts(x["time"]))
        ys.append(float(x["startPosition"]) + sz)
    return xs, ys


def klines(path):
    k = json.load(open(path))
    return [ts(r[0]) for r in k], [float(r[4]) for r in k]


def hl_candles(path):
    k = json.load(open(path))
    return [ts(r["t"]) for r in k], [float(r["c"]) for r in k]


def fmt_time(ax, fmt="%d %b"):
    ax.xaxis.set_major_formatter(mdates.DateFormatter(fmt, tz=UTC))


# ---------------- Episode 1: March 2025, the public hunt of a 40x BTC short ----------------
def ep1():
    fills = json.load(open(os.path.join(DATA, "fills", "hyperbear_2025-03.json")))
    px_t, px = klines(os.path.join(DATA, "candles", "binance_btc_15m_2025-03.json"))
    pt, pos = position_series(fills, "BTC")
    lo, hi = dt.datetime(2025, 3, 14, 12, tzinfo=UTC), dt.datetime(2025, 3, 19, 0, tzinfo=UTC)
    sel = [(t, p) for t, p in zip(pt, pos) if lo <= t <= hi]
    peak = min(sel, key=lambda r: r[1])
    pxi = [(t, p) for t, p in zip(px_t, px) if lo <= t <= hi]
    FIG["ep1"] = {"peak_short_btc": round(-peak[1], 1), "peak_short_time_utc": peak[0].strftime("%d %b %H:%M"),
                  "fills_btc_14_19_mar": sum(1 for x in fills if x["coin"] == "BTC"),
                  "btc_high_15m_close": max(p for _, p in pxi), "btc_low_15m_close": min(p for _, p in pxi),
                  "closed_flat_by_utc": next((t.strftime("%d %b %H:%M") for t, p in sel if t > peak[0] and abs(p) < 1), None)}
    fig, (a1, a2) = frame("The short everyone could see", "BTC price, and one wallet's BTC short rebuilt from its public fills, 14 to 19 Mar 2025 (UTC)",
                          "Price: Binance BTCUSDT 15m closes. Position: Hyperliquid info API userFillsByTime. Liquidation level as reported by Cointelegraph, 18 Mar 2025.",
                          panels=2, ratios=[1.15, 1])
    a1.plot([t for t, _ in pxi], [p for _, p in pxi], color=INK, lw=1.6)
    a1.axhline(85592, color=ACCENT, lw=1.4, ls=(0, (4, 3)))
    a1.text(lo, 85592 + 150, "reported liquidation level at open: $85,592", color=ACCENT, fontsize=10, va="bottom")
    a1.set_ylabel("BTC, USD")
    a1.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v/1000:.0f}k"))
    a1.set_xlim(lo, hi); a1.set_xticklabels([])
    a2.step([t for t, _ in sel], [-p for _, p in sel], where="post", color=ACCENT, lw=2)
    a2.set_ylabel("short, BTC")
    a2.set_xlim(lo, hi); a2.set_ylim(0, None)
    a2.annotate(f"peak {FIG['ep1']['peak_short_btc']:,.0f} BTC", (peak[0], -peak[1]), xytext=(-150, -8), textcoords="offset points",
                fontsize=10, color=INK)
    fmt_time(a2, "%d %b %H:%M")
    save(fig, "ep1-hyperbear-short.png")


# ---------------- Episode 2: May 2025, James Wynn ----------------
def ep2():
    W = WALLET["wynn"]
    fills = [x for x in json.load(open(os.path.join(DATA, "fills", "wynn_2025-05.json"))) if x["coin"] == "BTC"]
    px_t, px = klines(os.path.join(DATA, "candles", "binance_btc_1h_2025-05.json"))
    pt, pos = position_series(fills, "BTC")
    liq = [x for x in fills if x.get("liquidation") and x["liquidation"]["liquidatedUser"].lower() == W]
    ev = {}
    for x in liq:
        k = x["time"] // 60000
        e = ev.setdefault(k, {"t": ts(x["time"]), "btc": 0.0, "usd": 0.0})
        e["btc"] += float(x["sz"]); e["usd"] += float(x["sz"]) * float(x["px"])
    ev = sorted(ev.values(), key=lambda e: e["t"])
    peak_i = max(range(len(pos)), key=lambda i: pos[i])
    FIG["ep2"] = {"peak_long_btc": round(pos[peak_i], 2), "peak_time_utc": pt[peak_i].strftime("%d %b %H:%M"),
                  "peak_notional_usd": round(pos[peak_i] * float(fills[peak_i]["px"])),
                  "btc_fills_18_31_may": len(fills), "liquidation_events": len(ev),
                  "liquidated_btc": round(sum(e["btc"] for e in ev), 2), "liquidated_usd": round(sum(e["usd"] for e in ev)),
                  "events": [{"utc": e["t"].strftime("%d %b %H:%M"), "btc": round(e["btc"], 2), "usd": round(e["usd"]),
                              "avg_px": round(e["usd"] / e["btc"])} for e in ev]}
    lo, hi = dt.datetime(2025, 5, 19, tzinfo=UTC), dt.datetime(2025, 6, 1, tzinfo=UTC)
    fig, (a1, a2) = frame("A $1.25B long, in public, to the last fill", "BTC price, and James Wynn's BTC long rebuilt from public fills, 19 to 31 May 2025 (UTC). Dots: forced closes.",
                          "Price: Binance BTCUSDT 1h closes. Position and liquidations: Hyperliquid info API fills, wallet as attributed by Decrypt/Arkham, 30 May 2025.",
                          panels=2, ratios=[1.15, 1])
    pxi = [(t, p) for t, p in zip(px_t, px) if lo <= t <= hi]
    a1.plot([t for t, _ in pxi], [p for _, p in pxi], color=INK, lw=1.6)
    a1.scatter([e["t"] for e in ev], [e["usd"] / e["btc"] for e in ev], s=[18 + e["btc"] / 8 for e in ev], color=ACCENT, zorder=3)
    a1.set_ylabel("BTC, USD"); a1.set_xlim(lo, hi); a1.set_xticklabels([])
    a1.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v/1000:.0f}k"))
    sel = [(t, p) for t, p in zip(pt, pos) if lo <= t <= hi]
    a2.step([t for t, _ in sel], [p for _, p in sel], where="post", color=ACCENT, lw=2)
    a2.set_ylabel("long, BTC"); a2.set_xlim(lo, hi); a2.set_ylim(0, None)
    a2.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v/1000:.0f}k"))
    a2.annotate(f"peak {FIG['ep2']['peak_long_btc']:,.0f} BTC, {FIG['ep2']['peak_time_utc']}", (pt[peak_i], pos[peak_i]), xytext=(-250, -4),
                textcoords="offset points", fontsize=10, color=INK)
    fmt_time(a2)
    save(fig, "ep2-wynn-long.png")
    fig, (a,) = frame("Ten forced closes, one public wallet", "BTC force-closed per liquidation event, from James Wynn's public fills, 27 to 31 May 2025 (UTC)",
                      "Source: Hyperliquid info API userFillsByTime, fills where liquidatedUser is the wallet. Labels: average fill price.")
    xs = range(len(ev))
    a.bar(xs, [e["btc"] for e in ev], color=[ACCENT if e["btc"] == max(x["btc"] for x in ev) else INK for e in ev], width=0.62)
    a.set_xticks(list(xs)); a.set_xticklabels([e["t"].strftime("%d %b\n%H:%M") for e in ev], fontsize=9)
    for i, e in enumerate(ev):
        a.text(i, e["btc"] + 20, f"${e['usd']/e['btc']/1000:,.1f}k", ha="center", fontsize=9, color=MUTED)
    a.set_ylabel("BTC force-closed")
    save(fig, "ep2-wynn-liquidations.png")


# ---------------- Episode 3: 10 Oct 2025, the tariff-day crash ----------------
def ep3():
    hf = os.path.join(DATA, "hf")
    c = duckdb.connect(); c.execute("SET TimeZone='UTC'")
    post = dt.datetime(2025, 10, 10, 20, 50, tzinfo=UTC)
    px = c.execute(f"""SELECT epoch_ms(timestamp)//60000*60000 m, sum(CAST(price AS DOUBLE)*CAST(size AS DOUBLE))/sum(CAST(size AS DOUBLE)) FROM '{hf}/crash_fills_2025-10-10.parquet'
        WHERE coin='BTC' AND timestamp >= '2025-10-10 18:00:00+00' GROUP BY 1 ORDER BY 1""").fetchall()
    L = f"'{hf}/liquidations_2025-10.parquet'"
    W = "timestamp >= '2025-10-10 20:50:00+00' AND timestamp < '2025-10-11 20:50:00+00'"
    tot = c.execute(f"""SELECT sum(CAST(price AS DOUBLE)*CAST(size AS DOUBLE)), count(DISTINCT address), sum(CAST(price AS DOUBLE)*CAST(size AS DOUBLE)) FILTER (WHERE direction LIKE '%Long'),
        count(*) FROM {L} WHERE {W}""").fetchone()
    first_hour = c.execute(f"SELECT sum(CAST(price AS DOUBLE)*CAST(size AS DOUBLE)) FROM {L} WHERE timestamp >= '2025-10-10 20:50:00+00' AND timestamp < '2025-10-10 21:50:00+00'").fetchone()[0]
    bars = c.execute(f"""SELECT epoch_ms(timestamp)//300000*300000 b, sum(CAST(price AS DOUBLE)*CAST(size AS DOUBLE)) FROM {L}
        WHERE timestamp >= '2025-10-10 19:00:00+00' AND timestamp < '2025-10-11 00:00:00+00' GROUP BY 1 ORDER BY 1""").fetchall()
    adl = c.execute(f"""SELECT count(*), count(DISTINCT address), sum(CAST(price AS DOUBLE)*CAST(size AS DOUBLE)), min(timestamp), max(timestamp) FROM '{hf}/adl_all.parquet'
        WHERE {W}""").fetchone()
    lows = min(px, key=lambda r: r[1])
    pre = [p for m, p in px if ts(m) <= post][-1]
    FIG["ep3"] = {"liquidated_usd_24h_after_post": round(tot[0]), "liquidated_addresses": tot[1], "liquidated_long_usd": round(tot[2]),
                  "liquidation_fills": tot[3], "liquidated_usd_first_hour": round(first_hour),
                  "adl_fills": adl[0], "adl_addresses": adl[1], "adl_usd": round(adl[2]),
                  "adl_window_utc": f"{adl[3]:%H:%M}–{adl[4]:%H:%M} 10 Oct", "btc_vwap_2049": round(pre), "btc_low_1m_vwap": round(lows[1]),
                  "btc_low_time_utc": ts(lows[0]).strftime("%H:%M"), "btc_drop_pct": round((lows[1] / pre - 1) * 100, 1)}
    fig, (a1, a2) = frame("10 October 2025: the crash, minute by minute", "Hyperliquid BTC 1-minute VWAP and liquidated notional per 5 minutes, 19:00 to 24:00 UTC, 10 Oct 2025",
                          "Source: Hydromancer Reservoir crash_fills and liquidations (CC BY 4.0), Hyperliquid public fills. Post time: Galaxy Research, 15 Oct 2025.",
                          panels=2, ratios=[1, 1])
    a1.plot([ts(m) for m, _ in px], [p for _, p in px], color=INK, lw=1.4)
    a1.axvline(post, color=ACCENT, lw=1.4)
    a1.text(post, max(p for _, p in px), "  20:50 tariff post", color=ACCENT, fontsize=10, va="top")
    a1.set_ylabel("BTC, USD"); a1.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v/1000:.0f}k"))
    lo, hi = dt.datetime(2025, 10, 10, 19, tzinfo=UTC), dt.datetime(2025, 10, 11, 0, tzinfo=UTC)
    a1.set_xlim(lo, hi); a1.set_xticklabels([])
    a2.bar([ts(b) + dt.timedelta(minutes=2.5) for b, _ in bars], [v / 1e9 for _, v in bars], width=0.0031, color=ACCENT)
    a2.axvline(post, color=ACCENT, lw=1.4)
    a2.set_ylabel("liquidated, $B / 5 min"); a2.set_xlim(lo, hi)
    fmt_time(a2, "%H:%M")
    save(fig, "ep3-oct10-crash.png")


# ---------------- Episode 4: Oct-Nov 2026, Machi Big Brother ----------------
def ep4():
    M = WALLET["machi"]
    fills = [x for x in json.load(open(os.path.join(DATA, "fills", "machi_2026-09-11.json"))) if x["coin"] == "ETH"]
    t1, p1 = hl_candles(os.path.join(DATA, "candles", "eth_1h_2026-09-10.json"))
    t2, p2 = hl_candles(os.path.join(DATA, "candles", "eth_1h_2026-10-11.json"))
    px_t, px = t1 + t2, p1 + p2
    liq = [x for x in fills if x.get("liquidation") and x["liquidation"]["liquidatedUser"].lower() == M]
    ev = {}
    for x in liq:
        k = x["time"] // 60000
        e = ev.setdefault(k, {"t": ts(x["time"]), "eth": 0.0, "usd": 0.0})
        e["eth"] += float(x["sz"]); e["usd"] += float(x["sz"]) * float(x["px"])
    ev = sorted(ev.values(), key=lambda e: e["t"])
    pt, pos = position_series(fills, "ETH")
    lo, hi = dt.datetime(2026, 9, 29, tzinfo=UTC), dt.datetime(2026, 11, 9, tzinfo=UTC)
    o15 = [x for x in liq if dt.datetime(2026, 10, 15, 2, 20, tzinfo=UTC) <= ts(x["time"]) <= dt.datetime(2026, 10, 15, 2, 30, tzinfo=UTC)]
    FIG["ep4"] = {"eth_fills_29sep_9nov": len(fills), "liquidation_minutes": len(ev), "liquidated_eth": round(sum(e["eth"] for e in ev), 1),
                  "liquidated_usd": round(sum(e["usd"] for e in ev)), "start_long_eth": round(pos[0], 0),
                  "oct15_forced_eth": round(sum(float(x["sz"]) for x in o15), 1), "oct15_fills": len(o15),
                  "oct15_first_utc": ts(o15[0]["time"]).strftime("%H:%M:%S") if o15 else None,
                  "oct15_last_utc": ts(o15[-1]["time"]).strftime("%H:%M:%S") if o15 else None}
    fig, (a1, a2) = frame("Liquidated in public, again and again", "ETH price with each forced close (dots), and his ETH long rebuilt from fills, 29 Sep to 8 Nov 2026 (UTC)",
                          "Price: Hyperliquid ETH 1h candles. Fills: Hyperliquid info API, wallet 0x020c…5872 as attributed by trackers (CMZ, 17 Oct 2026).",
                          panels=2, ratios=[1.15, 1])
    pxi = [(t, p) for t, p in zip(px_t, px) if lo <= t <= hi]
    a1.plot([t for t, _ in pxi], [p for _, p in pxi], color=INK, lw=1.4)
    a1.scatter([e["t"] for e in ev], [e["usd"] / e["eth"] for e in ev], s=[14 + e["eth"] / 12 for e in ev], color=ACCENT, zorder=3)
    a1.set_ylabel("ETH, USD"); a1.set_xlim(lo, hi); a1.set_xticklabels([])
    sel = [(t, p) for t, p in zip(pt, pos) if lo <= t <= hi]
    a2.step([t for t, _ in sel], [p for _, p in sel], where="post", color=ACCENT, lw=1.8)
    a2.set_ylabel("long, ETH"); a2.set_xlim(lo, hi); a2.set_ylim(0, None)
    a2.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v/1000:.0f}k"))
    fmt_time(a2)
    save(fig, "ep4-machi-liquidations.png")
    blocks = {}
    for x in o15:
        k = x["time"] // 1000
        bl = blocks.setdefault(k, {"t": ts(x["time"]), "eth": 0.0, "usd": 0.0})
        bl["eth"] += float(x["sz"]); bl["usd"] += float(x["sz"]) * float(x["px"])
    bl = sorted(blocks.values(), key=lambda e: e["t"])
    FIG["ep4"]["oct15_blocks"] = [{"utc": e["t"].strftime("%H:%M:%S"), "eth": round(e["eth"], 1), "avg_px": round(e["usd"] / e["eth"], 1)} for e in bl]
    fig, (a,) = frame("Two minutes on 15 October", "Forced-sale blocks of the account, 02:22 to 02:25 UTC, 15 Oct 2026. Label: average fill price.",
                      "Fills: Hyperliquid info API, liquidatedUser 0x020c…5872. CMZ (17 Oct 2026) reports the same four blocks via Lookonchain.")
    xs = range(len(bl))
    a.bar(xs, [e["eth"] for e in bl], color=[ACCENT if e["eth"] == max(x["eth"] for x in bl) else INK for e in bl], width=0.55)
    a.set_xticks(list(xs)); a.set_xticklabels([e["t"].strftime("%H:%M:%S") for e in bl])
    for i, e in enumerate(bl):
        a.text(i, e["eth"] + 15, f"{e['eth']:,.0f} ETH at ${e['usd']/e['eth']:,.0f}", ha="center", fontsize=11, color=INK)
    a.set_ylabel("ETH force-sold")
    save(fig, "ep4-oct15-forced-sale.png")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (ep1, ep2, ep3, ep4):
        f()
    json.dump(FIG, open(os.path.join(ROOT, "hunted", "figures.json"), "w"), indent=1, default=str)
    print(json.dumps(FIG, indent=1, default=str))
