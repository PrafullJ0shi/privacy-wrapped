"""privacy-wrapped CLI.

  python -m wrapped.cli 0xYOURADDRESS                         # public info API: this year, live liquidation prices
  python -m wrapped.cli 0xYOURADDRESS --fills "fills_*.parquet" --snapshots positions_2026-11-17.parquet
                                                              # Reservoir files: adds the copier test (needs full-market fills)
Writes card PNGs (1080 x 1350) and wrapped.json to --out."""
import argparse, datetime as dt, json, os, time
from . import cards as C, render, stats

MARKET = {"copier_pairs": 1673, "median_lag_s": 7.406, "p10_lag_s": 0.5862}  # research/11 m3_value.json


def short(a):
    return a[:6] + "…" + a[-4:]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="privacy-wrapped", description="What the public saw of a Hyperliquid wallet.")
    ap.add_argument("address")
    ap.add_argument("--label", help="name printed on card 1 (default: shortened address)")
    ap.add_argument("--year", type=int, default=dt.date.today().year, help="API mode: calendar year to read (default this year)")
    ap.add_argument("--fills", help="parquet glob of Reservoir fills (full market) for the copier test")
    ap.add_argument("--db", help="DuckDB file with an `entries` table, instead of building it from --fills")
    ap.add_argument("--snapshots", nargs="*", default=[], help="Reservoir position snapshot parquet files")
    ap.add_argument("--window", nargs=2, metavar=("START", "END"), help="Reservoir mode: YYYY-MM-DD YYYY-MM-DD (UTC)")
    ap.add_argument("--out", default="wrapped-out")
    a = ap.parse_args(argv)
    addr = a.address.lower()
    if not (addr.startswith("0x") and len(addr) == 42):
        ap.error("address must be a 0x… Hyperliquid address")
    os.makedirs(a.out, exist_ok=True)
    cop = None
    if a.fills:
        s = stats.from_reservoir(addr, a.fills, a.snapshots, a.window)
        from . import copiers
        con = copiers.connect(db=a.db, fills_glob=None if a.db else a.fills)
        cop = copiers.detect(con, addr)
        f = lambda ms: dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime("%-d %b %Y")
        wl = f"{f(s['first_ms'])} to {f(s['last_ms'])}" if s["first_ms"] else "no fills in window"
    else:
        start = int(dt.datetime(a.year, 1, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)
        s = stats.from_api(addr, start)
        f = lambda ms: dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime("%-d %b %Y")
        wl = (f"{a.year}: public fills from {f(s['first_ms'])} to {f(s['last_ms'])}" if s["first_ms"] else f"{a.year}: no fills found")
        if s.get("capped"):
            wl += f" (first {s['fills']:,} fills only)"
    label = a.label or short(addr)
    spec = C.build(label, wl, s, cop, MARKET)
    paths = [render.draw_card(c, os.path.join(a.out, f"card-{i:02d}.png")) for i, c in enumerate(spec, 1)]
    json.dump({"label": label, "window": wl, "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
               "stats": s, "copiers": cop, "cards": spec}, open(os.path.join(a.out, "wrapped.json"), "w"), indent=1, default=str)
    print("\n".join(paths))


if __name__ == "__main__":
    main()
