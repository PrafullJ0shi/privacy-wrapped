# Hunted, episode 4: Liquidated in public, again and again (Oct to Nov 2026)

**Week of publishing:** 4 of 4 · **Charts:** `docs/hunted/charts/ep4-machi-liquidations.png`, `docs/hunted/charts/ep4-oct15-forced-sale.png` · **Status:** ready, not posted

## X thread (7 posts)

**1/7**
Hunted, ep. 4.

At 02:22 UTC on 15 October 2026, Hyperliquid's liquidation engine began selling ETH belonging to Jeffrey Huang, known as Machi Big Brother. Two minutes later, an account once worth about $12.25M held $21,787.78 (CMZ, via Lookonchain).

**2/7**
We rebuilt it from the account's public fills. 1,650 ETH force-sold in 232 fills between 02:22:25 and 02:24:32 UTC, in four blocks:

380 ETH at $2,380
270 at $2,374
200 at $2,356
800 at $2,331

That matches the press report block for block.

[chart: ep4-oct15-forced-sale.png]

**3/7**
Seven minutes later the same account was buying ETH again, on 25x (CMZ). By 17 October it held a 3,400 ETH long with a liquidation price of $2,385, about 1.3% below the market. Anyone could read that number.

**4/7**
From 29 September to 8 November 2026, the public fills show forced closes in 20 separate minutes: 6,641 ETH, about $15.5M of notional. The long went from about 34,900 ETH at the start to zero after a forced close on 8 November.

[chart: ep4-machi-liquidations.png]

**5/7**
On 5 November it happened again. At 23:00 UTC, ETH touched $2,209 and the engine took 136 ETH (Base Camp, citing Lookonchain). His all-time result on Hyperliquid was minus $37.4M.

**6/7**
Trackers post every one of these as it happens. Lookonchain's running count passed 335 liquidations and gave him the nickname "King of Liquidations" (CMZ).

When every liquidation is public, it stops being a private loss and turns into a show.

**7/7**
The lesson: privacy wouldn't have saved these trades. It would have stopped one account's liquidation prices, re-entries and margin top-ups being broadcast to everyone on the other side.

Independent research by Prafull Joshi. Not an official Avail or ShieldTX post.

## Rebuilt figures (hunted/figures.json, ep4)

| Figure | Value |
| --- | --- |
| ETH fills, 29 Sep to 9 Nov 2026 | 47,251 |
| Minutes with forced closes (fills where `liquidatedUser` is the account) | 20 |
| ETH force-closed | 6,641.3 ETH, $15.51M notional |
| 15 Oct forced sale | 1,650 ETH in 232 fills, 02:22:25 to 02:24:32 UTC |
| Blocks | 380 ETH at $2,379.9 avg; 270 at $2,374.5; 200 at $2,355.9; 800 at $2,331.5 |
| ETH long at the first fill in the pull | about 34,870 ETH (29 Sep) |

## Sources

1. CMZ (cryptomediazone.com), "Machi Big Brother: $12.25M to $21,000 on Hyperliquid, Then a New 25x Bet Minutes Later", 17 Oct 2026. https://cryptomediazone.com/crash-chronicles/machi-big-brother-hyperliquid-wipeout/
2. Base Camp, "Machi Big Brother Liquidated Again, Down $37.4M on Hyperliquid", 6 Nov 2026. https://basecamp.markets/machi-big-brother-liquidated/
3. Hyperliquid info API, `userFillsByTime` and `candleSnapshot`, account 0x020c…5872 as attributed by trackers (CMZ). https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint
4. Hydromancer Reservoir `liquidations_2026-10` and `liquidations_2026-11` (CC BY 4.0), used to cross-check the same fills. https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir

## Notes for the editor

- Coverage of Huang includes older allegations from 2022 that were later amended, and no court has ruled on them. This episode doesn't mention them.
- He is a public figure who trades under his own name, so naming him follows the press.
