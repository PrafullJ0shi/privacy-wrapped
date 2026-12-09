"""Build the three anonymised sample sets in docs/samples/ from the local Reservoir slice (19 Oct to 17 Nov 2026) and the
Herd screened cohort. Addresses are read from a local, git-ignored file (samples.local.json) and never written out."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from wrapped import cards as C, render, stats, copiers
from wrapped.cli import MARKET

FILLS = "/workspace/herd-of-top-traders/data/hf/fills_*.parquet"
DB = "/workspace/shieldtx-unlinkability/demand/local/demand.duckdb"
SNAPS = ["/workspace/privacy-wrapped-data/hf/positions_2026-11-01.parquet", "/workspace/privacy-wrapped-data/hf/positions_2026-11-17.parquet"]
WINDOW = "30 days, 19 Oct to 17 Nov 2026"
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
picks = json.load(open(os.path.join(root, "samples.local.json")))
con = copiers.connect(db=DB)
index = []
for label, addr in picks.items():
    s = stats.from_reservoir(addr, FILLS, SNAPS)
    cop = copiers.detect(con, addr)
    spec = C.build(label, WINDOW, s, cop, MARKET)
    slug = label.lower().replace(" ", "-")
    out = os.path.join(root, "docs", "samples", slug)
    os.makedirs(out, exist_ok=True)
    for i, c in enumerate(spec, 1):
        render.draw_card(c, os.path.join(out, f"card-{i:02d}.png"))
    for k in ("first_ms", "last_ms"):
        s.pop(k, None)
    rec = {"label": label, "window": WINDOW, "stats": s, "copiers": cop, "cards": spec}
    json.dump(rec, open(os.path.join(out, "wrapped.json"), "w"), indent=1, default=str)
    index.append({"label": label, "slug": slug, "volume_usd": s["volume_usd"], "mirrored": cop["mirrored_entries"],
                  "copiers": cop["copiers"], "fastest_s": cop["fastest_copier_median_lag_s"]})
    print(label, json.dumps(rec["stats"], default=str)[:300], cop)
json.dump(index, open(os.path.join(root, "docs", "samples", "index.json"), "w"), indent=1)
