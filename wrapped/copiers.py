"""Copier detection for one leader address, using the rules fixed in shieldtx-unlinkability/research/11-marketing-data
(scripts demand_copy.py and m3_value.py), unchanged:

  leader entry   = the address opening a perp position from flat (coin, side, first-fill time of the order)
  follower match = another address opening the same coin and side from flat, 0 < lag <= 60 s after the leader
  copier         = >= 10 matched leader entries in the window AND matched-after >= 3 x max(matched-before, matched-shifted)
                   (before = follower 0-60 s *earlier*; shifted = leader times moved +1 h; both are chance baselines)
  placebo        = the mirrored test (before >= 10 and before >= 3 x max(after, shifted)); its count estimates false positives

Input is a DuckDB table or a parquet glob of Hyperliquid fills in the Hydromancer Reservoir schema
(huggingface.co/datasets/Hydromancer/hyperliquid-reservoir, CC BY 4.0). Only aggregates are returned."""
import duckdb

ENTRIES_SQL = """
SELECT address, coin, CASE WHEN direction='Open Long' THEN 'L' ELSE 'S' END AS side, order_id,
       min(epoch_ms(timestamp)) AS t
FROM read_parquet('{glob}')
WHERE asset_class='perp' AND direction IN ('Open Long','Open Short') AND start_position=0
GROUP BY ALL"""


def connect(db=None, fills_glob=None, threads=6, memory="5GB"):
    """Return a DuckDB connection with an `entries` relation (address, coin, side, order_id, t)."""
    if db:
        con = duckdb.connect(db, read_only=True)
    else:
        con = duckdb.connect()
        con.execute(f"SET memory_limit='{memory}'; SET preserve_insertion_order=false")
        con.execute(f"CREATE TEMP TABLE entries AS {ENTRIES_SQL.format(glob=fills_glob)}")
    con.execute(f"SET threads={threads}")
    return con


def detect(con, leader):
    leader = leader.lower()
    con.execute("CREATE OR REPLACE TEMP TABLE _le AS SELECT * FROM entries WHERE address=?", [leader])
    n_entries = con.execute("SELECT count(*) FROM _le").fetchone()[0]
    if n_entries == 0:
        return {"leader_entries": 0, "copiers": 0, "placebo": 0, "mirrored_entries": 0}

    def match(name, lo, hi, shift=0):
        con.execute(f"""CREATE OR REPLACE TEMP TABLE {name} AS
        SELECT f.address AS follower, count(DISTINCT l.order_id) AS n, median(f.t-(l.t+{shift}))/1000.0 AS med_lag_s,
               min(f.t-(l.t+{shift}))/1000.0 AS min_lag_s
        FROM _le l JOIN entries f ON f.coin=l.coin AND f.side=l.side
         AND f.t > l.t+{shift}+({lo}) AND f.t <= l.t+{shift}+({hi}) AND f.address<>l.address
        GROUP BY 1""")

    match("_after", 0, 60000)
    match("_before", -60000 - 1, -1)
    match("_shift", 0, 60000, 3600000)
    con.execute("""CREATE OR REPLACE TEMP TABLE _pairs AS
      SELECT a.follower, a.n AS after_n, a.med_lag_s, a.min_lag_s, coalesce(b.n,0) AS before_n, coalesce(s.n,0) AS shift_n
      FROM _after a LEFT JOIN _before b USING(follower) LEFT JOIN _shift s USING(follower)""")
    cop = con.execute("""SELECT count(*), coalesce(sum(after_n),0), min(med_lag_s), median(med_lag_s), min(min_lag_s)
      FROM _pairs WHERE after_n>=10 AND after_n>=3*greatest(before_n,shift_n)""").fetchone()
    plc = con.execute("""SELECT count(*) FROM _before b LEFT JOIN _after a USING(follower) LEFT JOIN _shift s USING(follower)
      WHERE b.n>=10 AND b.n>=3*greatest(coalesce(a.n,0),coalesce(s.n,0))""").fetchone()[0]
    return {
        "leader_entries": int(n_entries),
        "copiers": int(cop[0]),
        "placebo": int(plc),
        "copiers_net_of_placebo": max(int(cop[0]) - int(plc), 0),
        "mirrored_entries": int(cop[1]),
        "fastest_copier_median_lag_s": cop[2],
        "median_copier_lag_s": cop[3],
        "fastest_single_mirror_s": cop[4],
    }
