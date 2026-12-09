# Hunted, episode 2: A $1.25B long, in public, to the last fill (May 2025)

**Week of publishing:** 2 of 4 · **Charts:** `docs/hunted/charts/ep2-wynn-long.png`, `docs/hunted/charts/ep2-wynn-liquidations.png` · **Status:** ready, not posted

## X thread (8 posts)

**1/8**
Hunted, ep. 2.

In May 2025, James Wynn ran a $1.25B 40x BTC long on Hyperliquid. Every add, every price level and every forced close was public as it happened.

One trader made about $17M in a week by doing the opposite.

**2/8**
As reported by The Block: on 21 May he went long 7,764 BTC ($830M) at $105,033. By 24 May it was 11,588 BTC ($1.25B) at an average of $108,243.

DL News says he started with about $20M at stake, as shown on Hyperdash.

**3/8**
We rebuilt it from his public fills: 295,999 BTC fills from 18 to 31 May. The long peaked at 11,588.49 BTC at 09:30 UTC on 24 May, about $1.26B.

That matches The Block to the coin. Anyone could have drawn this chart live.

[chart: ep2-wynn-long.png]

**4/8**
Then BTC slipped. On 23 May, Trump said 50% tariffs on EU imports were coming (DL News). On 30 May, Hypurrscan showed 527.29 BTC liquidated at $104,950 and 421.8 BTC at $104,150 (The Block).

**5/8**
The public fills show more forced closes than the headlines: 10 liquidation events from 27 to 31 May, 2,914 BTC in total, about $308M of notional. The largest was 1,445.5 BTC at 01:23 UTC on 27 May.

[chart: ep2-wynn-liquidations.png]

**6/8**
Meanwhile, per DL News using Hyperdash data, one trader shorted when Wynn went long and went long when he went short. That trader was up about $17M in a week.

A counter-trade like that only works if the target is readable.

**7/8**
Wynn, afterwards: "The perps casino was fun. Zero regrets." (DL News)

Pentoshi, quoted by Decrypt: "It's best to trade large positions quietly."

**8/8**
The lesson: a public wallet doesn't just show your trade. It shows your size, your adds and your pain point, to people who are paid to use them.

Privacy is how you trade large positions quietly.

Independent research by Prafull Joshi. Not an official Avail or ShieldTX post.

## Rebuilt figures (hunted/figures.json, ep2)

| Figure | Value |
| --- | --- |
| BTC fills, 18 to 31 May 2025 | 295,999 |
| Peak long | 11,588.49 BTC at 24 May 09:30 UTC, about $1.258B at the fill price |
| Liquidation events (minutes with fills where `liquidatedUser` is the wallet) | 10 |
| BTC force-closed, 27 to 31 May | 2,914.31 BTC, $308.1M notional |
| Largest event | 27 May 01:23 UTC, 1,445.5 BTC at an average of $107,104 |
| 30 May events matching The Block | 527.29 BTC at $104,946 avg; 421.83 BTC at $104,155 avg |

"Notional force-closed" is size times fill price. It is not the loss.

## Sources

1. The Block, "Hyperliquid trader James Wynn hit with over $100 million loss as leveraged bitcoin trade unravels", 30 May 2025. https://www.theblock.co/news/ecosystems/2025-05-30-hyperliquid-trader-james-wynn-hit-with-over-100-million-loss-as-leveraged-bitcoin-trade-unravels-356341
2. DL News, "How a Hyperliquid whale lost $100m on leveraged Bitcoin bet", 30 May 2025. https://www.dlnews.com/articles/defi/hyperliquid-whale-loses-100m-on-leveraged-bitcoin-bet/
3. Decrypt, "Hyperliquid trader liquidated on $100 million Bitcoin bet", 30 May 2025. https://decrypt.co/322938/hyperliquid-trader-liquidated-100-million-bitcoin-bet-unravels
4. Hyperliquid info API, `userFillsByTime`, wallet 0x5078…edb6 (Arkham label, as cited by Decrypt). https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint
5. Binance public market data, BTCUSDT 1h klines. https://data-api.binance.vision/api/v3/klines

## Notes for the editor

- James Wynn identifies himself publicly as the trader, so naming him follows the press.
- His later public claims about market corruption are his opinion. This episode doesn't repeat them.
