"""Turn exposure figures into seven card specs (plain text + layout hints). The page script builds the same specs in
JavaScript (docs/app.js, function buildCards) so CLI and browser cards match."""
import datetime as dt

FOOTER = "Independent research by Prafull Joshi · not an official Avail or ShieldTX asset"
METHOD_URL = "prafullj0shi.github.io/privacy-wrapped"


def money(x):
    x = float(x or 0)
    for div, suf in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(x) >= div:
            v = x / div
            return f"${v:,.1f}{suf}" if v < 100 else f"${v:,.0f}{suf}"
    return f"${x:,.0f}"


def num(x):
    return f"{int(x):,}"


def secs(s):
    if s is None:
        return "n/a"
    return f"{s:.2f} s" if s < 10 else f"{s:.1f} s"


def _snaps(n):
    return {1: "One public position snapshot", 2: "Two public position snapshots"}.get(n, f"{n} public position snapshots")


def build(label, window_label, s, cop, market):
    """s: stats dict, cop: copier dict or None, market: aggregate study figures (used when cop is None)."""
    src_fills = "Source: public Hyperliquid fills" + (" (Hydromancer Reservoir, CC BY 4.0)" if s["source"] == "reservoir" else " (info API)")
    cards = []
    cards.append(dict(bg="accent", kicker="Hyperliquid, public view", hero=label,
                      headline="Your trading, as everyone else saw it.",
                      body=f"{window_label}. Every number on the next five cards was readable by anyone, for free, while it happened.",
                      source=f"Method: {METHOD_URL}"))
    cards.append(dict(bg="ink", kicker="Volume in public", hero=money(s["volume_usd"]),
                      headline=f"traded in plain sight across {num(s['coins'])} market{'s' if s['coins'] != 1 else ''}.",
                      body=f"{num(s['fills'])} fills. Each one printed with price, size, side and your address the moment it filled.",
                      source=src_fills))
    if cop and cop.get("leader_entries"):
        net = cop["copiers_net_of_placebo"]
        cards.append(dict(bg="paper", kicker="Mirrored within 60 seconds", hero=num(cop["mirrored_entries"]),
                          headline=f"times a repeat copier opened your trade right after you.",
                          body=(f"{num(cop['copiers'])} wallets matched your coin and side within 60 s at least 10 times, and at least 3x more often "
                                f"than chance. The mirrored placebo test flags {num(cop['placebo'])}, so about {num(net)} are beyond chance."),
                          source="Copier test: shieldtx-unlinkability research/11, rules fixed before results"))
        cards.append(dict(bg="ink", kicker="Fastest copier", hero=secs(cop["fastest_copier_median_lag_s"]),
                          headline="median reaction of your fastest repeat copier.",
                          body=(f"Its single fastest mirror landed {secs(cop['fastest_single_mirror_s'])} after you. "
                                f"Across all your copiers the median was {secs(cop['median_copier_lag_s'])}."),
                          source="Lag = follower first fill minus your first fill, same coin and side"))
    else:
        cards.append(dict(bg="paper", kicker="Mirrored within 60 seconds", hero=num(market["copier_pairs"]),
                          headline="repeat copier pairs found on 175 profitable wallets in 30 days.",
                          body=("Your own count needs full-market fills, which the browser cannot download. Run the CLI with "
                                "--fills to get it. This card shows the market-wide study instead."),
                          source="Market study: 1,915 screened wallets, 19 Oct to 17 Nov 2026"))
        cards.append(dict(bg="ink", kicker="Fastest copiers", hero=secs(market["median_lag_s"]),
                          headline="median reaction of a repeat copier on Hyperliquid.",
                          body=f"One in ten reacted within {secs(market['p10_lag_s'])}. Copy bots read the same public feed you trade on.",
                          source="Market study: research/11 m3_value.json"))
    liq = s.get("liq") or {}
    if s["source"] == "api" and liq.get("with_liq_px"):
        hero = num(liq.get("with_liq_px", 0))
        head = "liquidation prices on public display right now."
        cl = liq.get("closest_liq_pct")
        body = (f"Worth {money(liq.get('notional_usd'))} in open positions. "
                + (f"The nearest sits {cl:.1f}% from the mark price. " if cl is not None else "")
                + f"Over this period you opened {num(s['entries'])} positions, each readable the same way while open.")
    elif s["source"] == "api":
        hero = num(s["entries"])
        head = "positions opened with their risk on show."
        body = ("While open, each one exposed entry, size, leverage and its liquidation price on a free public endpoint. "
                "None is open right now, so nothing is on display today.")
    else:
        hero = num(s["entries"])
        head = "positions opened with their risk on show."
        snap = liq.get("with_liq_px", 0)
        body = ("While open, each one exposed entry, size, leverage and its liquidation price on a free public endpoint. "
                f"{_snaps(len(liq.get('snapshots', [])))} caught {num(snap)} open with a liquidation price set"
                + (f", the nearest {liq['closest_liq_pct']:.0f}% away." if liq.get("closest_liq_pct") is not None else "."))
    cards.append(dict(bg="paper", kicker="Liquidation prices", hero=hero, headline=head, body=body,
                      source="Source: Hyperliquid clearinghouseState; Reservoir position snapshots"))
    b = s.get("biggest") or {}
    cards.append(dict(bg="ink", kicker="Biggest exposed position", hero=money(b.get("notional_usd")),
                      headline=f"{b.get('coin', '')} {b.get('side', '')}, {b.get('month', '')}.",
                      body=("Size, entry and direction were public while it was open. On Hyperliquid, the bigger the position, "
                            "the more people are watching it."),
                      source="Largest absolute position after any fill, rebuilt from public fills"))
    cards.append(dict(bg="ink", kicker="The point", hero="Trade without the audience.", headline="",
                      body=("Privacy layers for Hyperliquid, such as ShieldTX, open each position from a fresh wallet with no "
                            "public link to your deposit, so a copier can't tell which trades are yours. "
                            "Independent research by Prafull Joshi, not an official Avail asset."),
                      source=f"Method, code and data: {METHOD_URL}", final=True))
    for i, c in enumerate(cards, 1):
        c["index"] = f"{i:02d} / {len(cards):02d}"
        c["footer"] = FOOTER
    return cards
