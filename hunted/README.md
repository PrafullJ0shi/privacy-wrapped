# Hunted

A weekly X thread series about public, well-reported Hyperliquid whale hunts and liquidations. Each episode retells one case from the press, rebuilds one or two charts from public price and fill data, lists every source, and ends with what the case says about visibility and privacy.

Independent research by Prafull Joshi (@paradotsol). Not an official Avail or ShieldTX series. Nothing here has been posted.

| # | Episode | Case | Charts |
| --- | --- | --- | --- |
| 1 | [The short everyone could see](episodes/ep01-the-short-everyone-could-see.md) | 40x BTC short publicly "hunted", 16 to 18 Mar 2025 | [ep1](../docs/hunted/charts/ep1-hyperbear-short.png) |
| 2 | [A $1.25B long, in public, to the last fill](episodes/ep02-a-billion-dollar-long-in-public.md) | James Wynn, 21 to 31 May 2025 | [long](../docs/hunted/charts/ep2-wynn-long.png), [liquidations](../docs/hunted/charts/ep2-wynn-liquidations.png) |
| 3 | [10 October 2025, minute by minute](episodes/ep03-ten-october.md) | Tariff-day crash and the short the press named | [ep3](../docs/hunted/charts/ep3-oct10-crash.png) |
| 4 | [Liquidated in public, again and again](episodes/ep04-liquidated-in-public.md) | Machi Big Brother, Oct to Nov 2026 | [series](../docs/hunted/charts/ep4-machi-liquidations.png), [15 Oct](../docs/hunted/charts/ep4-oct15-forced-sale.png) |

## Rules

- Only cases reported by named publications, with links. Wallets are named only where the press names them, and full addresses are not stored here.
- No new accusations. Where the press used a loaded label, the episode keeps the attribution and the subject's denial in the same post.
- Charts are rebuilt from public data (Hyperliquid info API fills and candles, Binance public klines, Hydromancer Reservoir on Hugging Face, CC BY 4.0). Every chart figure is in `figures.json`.
- "Notional force-closed" means size times fill price. It is not the money lost.
- 1200 x 675 charts, one accent colour, no gradients. See `DESIGN.md`.

## Rebuild

```bash
python hunted/fetch_data.py      # needs hunted/wallets.local.json with the three addresses from the cited coverage
python hunted/build_charts.py    # writes docs/hunted/charts/*.png and hunted/figures.json
```

## Posting checklist (for whoever posts)

1. Post one episode a week, the same weekday each week.
2. Attach the chart named in `[chart: …]` to that post.
3. Put the source list in a reply under the last post.
4. Don't edit figures by hand. Re-run the scripts if anything changes.
