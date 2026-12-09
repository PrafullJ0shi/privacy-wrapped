# Hunted, episode 3: 10 October 2025, minute by minute

**Week of publishing:** 3 of 4 · **Chart:** `docs/hunted/charts/ep3-oct10-crash.png` · **Status:** ready, not posted

## X thread (7 posts)

**1/7**
Hunted, ep. 3.

At 20:50 UTC on 10 October 2025, a tariff post hit a market full of leverage. More than $19B of crypto positions were liquidated in the next 24 hours, a record (Galaxy Research).

Here is Hyperliquid's part, from its own public fills.

**2/7**
Rebuilt from Hyperliquid's public liquidation fills: $6.80B of positions were force-closed in the 24 hours after the post, across 38,455 addresses.

$6.66B of that came in the first hour. Longs were $6.64B of the total.

**3/7**
BTC on Hyperliquid went from a $116,422 one-minute average at 20:49 UTC to $102,788 at 21:20, down 11.7% in 31 minutes. In the worst five minutes, 21:15 to 21:20, more than $4B was liquidated.

[chart: ep3-oct10-crash.png]

**4/7**
Then auto-deleveraging. Between 21:16 and 21:42 UTC, 35,022 ADL fills hit 19,351 addresses, about $2.1B of notional. Profitable positions were closed to keep the exchange solvent. Galaxy says it was Hyperliquid's first ADL in more than two years.

**5/7**
One account had gone the other way. The Block reported it made more than $150M shorting BTC and ETH shortly before the post. Arkham labelled it a "Trump insider whale". Decrypt reported there was no direct evidence of prior knowledge, and the trader denied insider trading.

**6/7**
Within three days, analysts had linked the wallet to a named person, and he answered in public: "thanks for sharing my personal and private information ... this isn't insider trading." (Decrypt)

Each new short he opened afterwards was reported as it happened.

**7/7**
The lesson: on a public ledger your positions get read twice, once by the market in real time and again by the internet afterwards. Whoever you are, a big enough wallet ends up with your name attached.

Independent research by Prafull Joshi. Not an official Avail or ShieldTX post.

## Rebuilt figures (hunted/figures.json, ep3)

| Figure | Value | How |
| --- | --- | --- |
| Liquidated notional, 20:50 UTC 10 Oct to 20:50 UTC 11 Oct | $6,797,942,334 | Reservoir `liquidations_2025-10`, size x price, liquidated side only |
| of which first hour | $6,664,134,023 | same |
| of which longs | $6,637,961,996 | direction ends in "Long" |
| Addresses liquidated | 38,455 | distinct `address` |
| Liquidation fills | 374,688 | rows |
| ADL fills / addresses / notional | 35,022 / 19,351 / $2.10B, 21:16 to 21:42 UTC | Reservoir `adl_all` |
| BTC 1-minute VWAP | $116,422 at 20:49, $102,788 at 21:20 (low), -11.7% | Reservoir `crash_fills_2025-10-10`, BTC perp fills |

Hyperliquid's own leaderboard measure, as reported by CoinDesk, is different: about $1.23B of trader capital erased, more than 1,000 wallets fully liquidated. Notional force-closed is not money lost.

## Sources

1. Galaxy Research, "Crypto's Largest Flash Crash Yet: $19B Liquidated After Trump's Tariff Threat", 15 Oct 2025. https://www.galaxy.com/insights/research/cryptos-flash-crash-liquidation-binance-adl-auto-deleveraging
2. CoinDesk Research, "Market Spotlight: Inside Crypto's $19 Billion Liquidation Event", 17 Oct 2025 (Hyperliquid OI down 57%, $14B to $6B). https://www.coindesk.com/research/market-spotlight-the-19-billion-liquidation-that-shook-crypto
3. CoinDesk, "'Largest Ever' Crypto Liquidation Event Wipes Out 6,300 Wallets on Hyperliquid", 11 Oct 2025. https://www.coindesk.com/markets/2025/10/11/largest-ever-crypto-liquidation-event-wipes-out-6-300-wallets-on-hyperliquid
4. The Block, "Hyperliquid whale who made $150 million with short bet opens new $160 million short", 12 Oct 2025. https://www.theblock.co/news/markets/2025-10-12-hyperliquid-whale-who-made-150-million-with-short-bet-opens-new-160-million-short-374290
5. Decrypt, "Alleged 'Trump Insider Whale' Denies Insider Trading, Opens New $340 Million Bitcoin Short", 13 Oct 2025. https://decrypt.co/344137/alleged-trump-insider-whale-denies-insider-trading-opens-340-million-bitcoin-short
6. Hydromancer Reservoir, Hyperliquid market data (CC BY 4.0): `liquidations`, `adl`, `crash_fills`. https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir

## Notes for the editor

- Post 5 is the only place the insider label appears. Keep the attribution (Arkham) and the denial (Decrypt) in the same post, and don't add a view on whether it's true.
- The thread does not use the wallet's address and does not chart its trades.
