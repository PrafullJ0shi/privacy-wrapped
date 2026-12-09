# Method

Every figure on the cards and in Hunted comes from public data. This page lists each one, the rule behind it and what it can't tell you.

## Data

| Source | Used for | Notes |
| --- | --- | --- |
| Hyperliquid info API `userFillsByTime` | Browser and CLI default mode, Hunted wallet rebuilds | Pages forward 2,000 fills at a time. The API documents a 10,000-fill limit, but in practice it pages further back. The card states the real first and last fill date. |
| Hyperliquid info API `clearinghouseState` | Live liquidation prices | Positions of $1,000 or more with a `liquidationPx`. |
| Hydromancer Reservoir daily fills (Hugging Face, CC BY 4.0) | Samples and the copier test | Full market, perps only. The samples use 19 Oct to 17 Nov 2026. |
| Reservoir position snapshots, 1 and 17 Nov 2026 | Sample liquidation prices | Point-in-time, so a wallet that rarely holds overnight may show none. |
| Reservoir `liquidations`, `adl`, `crash_fills` | Hunted episodes 3 and 4 | Liquidated side only. "Notional force-closed" is size × fill price, not money lost. |
| Binance public klines | Hunted price lines for 2025 dates | Hyperliquid's candle endpoint serves only recent history at 15m and 1h. |

## Card figures

1. **Volume in public:** the sum of price × size over the wallet's perp fills in the window.
2. **Mirrored within 60 seconds:** for each detected copier, the number of your entries it matched, summed over copiers.
   - A leader entry is an order that opens a position from flat; its time is the first fill.
   - A follower match is another address opening the same coin and side from flat, 0 to 60 s later.
   - A copier needs at least 10 matched entries, and at least 3 × the larger of two chance baselines: matches 0 to 60 s before you, and matches after your times are shifted by one hour.
   - The placebo test runs the rule backwards (before beats after). Its count estimates how many copiers could be chance. On the three samples it flags 0, 6 and 0 against 100, 90 and 24 copiers.
   - Across the whole 1,915-wallet study the placebo count is large: 892 pairs against 1,673 copier pairs. On busy coins, copiers and chance overlap a lot. Treat any single wallet's count as an estimate.
3. **Fastest copier:** the lowest median lag among the wallet's copiers. The card also gives the fastest single mirror and the median across copiers.
4. **Liquidation prices:** in API mode, the live count from `clearinghouseState`. Otherwise, the count of positions opened, each of which exposed its liquidation price while open, plus what the two snapshots caught.
5. **Biggest exposed position:** the largest absolute position after any fill (start position + signed size), times the fill price.

## Limits

- Mirroring isn't proof of intent. A copier by this rule is a wallet whose entries repeatedly and unusually follow yours. It could be a bot reading your fills, a shared signal, or chance that survived the test.
- The browser can't download full-market fills, so pasted addresses get market-wide copier cards.
- The samples cover 30 days, not a calendar year.
- ShieldTX and other privacy layers hide the link between a depositor and a trading wallet. They don't hide that a position exists on Hyperliquid. The final card says what they do, and nothing more.

## Reproduce the samples

```bash
python scripts/build_samples.py   # needs samples.local.json (git-ignored) with the three addresses, plus the Reservoir files
```
