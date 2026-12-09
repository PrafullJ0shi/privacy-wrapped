# Hunted, episode 1: The short everyone could see (March 2025)

**Week of publishing:** 1 of 4 · **Charts:** `docs/hunted/charts/ep1-hyperbear-short.png` · **Status:** ready, not posted

## X thread (7 posts)

**1/7**
Hunted, ep. 1.

On 16 March 2025 a wallet opened a 40x BTC short on Hyperliquid worth $368M. Its liquidation price, $85,592, was public. Within hours someone on X was recruiting a team to push BTC through it.

This is how a public liquidation price becomes a target.

**2/7**
The numbers, as reported: short opened at $84,043, more than 4,442 BTC, liquidation if BTC went above $85,592 (Cointelegraph, citing on-chain data). The position later grew to $524M.

Anyone with a browser could read all of it.

**3/7**
A trader called CBB posted a public call to "hunt" the position and said eight figures had been committed (BeInCrypto). 10x Research said BTC rose 2.5% within minutes on 16 March, partly because of the coordinated push.

**4/7**
We rebuilt the position from the wallet's public fills: 43,914 BTC fills from 14 to 19 March. The short peaked at 6,211 BTC at 18:13 UTC on 17 March, about $520M at the time. It was flat by 07:12 UTC on 18 March, with no liquidation fills.

[chart: ep1-hyperbear-short.png]

**5/7**
Four days earlier, the same wallet's 50x ETH long had reached 160,234 ETH ($306.85M), per Lookonchain via The Block. Its unwind left Hyperliquid's HLP vault about $4M down. Hyperliquid said there was no exploit; its liquidation engine couldn't handle the size.

**6/7**
10x Research's Markus Thielen called it stop-hunting "democratized": "This transparency opens the door for coordinated efforts, where groups of traders could intentionally target these stop levels to trigger liquidations."

The hunt failed. The method is still there.

**7/7**
The lesson: on a public ledger, a liquidation price is a published target.

Privacy can't hide that a big position exists. It can cut the link to your wallet's history and your next trade.

Independent research by Prafull Joshi. Not an official Avail or ShieldTX post.

## Rebuilt figures (hunted/figures.json, ep1)

| Figure | Value | How |
| --- | --- | --- |
| BTC fills, 14 to 19 Mar 2025 | 43,914 | info API `userFillsByTime`, wallet published by BeInCrypto (0xf3F4…057c) |
| Peak short | 6,210.9 BTC at 17 Mar 18:13 UTC | `startPosition` + signed fill size |
| Flat again | 18 Mar 07:12 UTC | same |
| Liquidation fills in the pull | 0 | fills with a `liquidation` field |

## Sources

1. Cointelegraph, "Hyperliquid opened doors to 'democratized' crypto whale hunting: Analyst", 18 Mar 2025. https://cointelegraph.com/news/traders-targeting-hyperliquid-whales-significant-positions-trigger-liquidations-10x-research
2. BeInCrypto, "Whale's $420 Million Bitcoin Short Sparks Public 'Hunt' on Hyperliquid", 17 Mar 2025. https://beincrypto.com/whale-hunt-hyperliquid-bitcoin/
3. The Block, "HYPE drops 8.5% amid $4 million HLP vault loss following Hyperliquid whale liquidation event", 12 Mar 2025. https://www.theblock.co/news/markets/2025-03-12-hype-drop-hlp-vault-loss-hyperliquid-whale-liquidation-345866
4. Hyperliquid info API, `userFillsByTime`. https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint
5. Binance public market data, BTCUSDT 15m klines. https://data-api.binance.vision/api/v3/klines

## Notes for the editor

- The press reporting includes speculation about who controls the wallet. This episode repeats none of it.
- One hedge-fund trader suggested the short could have been deliberate (Cointelegraph). Leave that out unless it's quoted in full with its source.
