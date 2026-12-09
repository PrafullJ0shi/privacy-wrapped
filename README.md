<p align="center"><img src="docs/banner.png" alt="Privacy Wrapped: your trading, as everyone else saw it" width="100%"></p>

<p align="center">
  <a href="https://prafullj0shi.github.io/privacy-wrapped/"><img alt="Live page" src="https://img.shields.io/badge/page-live-E8462A"></a>
  <img alt="Data" src="https://img.shields.io/badge/data-public%20only-141413">
  <img alt="Python" src="https://img.shields.io/badge/python-3.10%2B-5E5A52">
  <a href="hunted/README.md"><img alt="Hunted" src="https://img.shields.io/badge/Hunted-4%20episodes-5E5A52"></a>
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/badge/license-MIT-5E5A52"></a>
</p>

# Privacy Wrapped: Hyperliquid wallet exposure cards and the Hunted whale-hunt series

**Paste a Hyperliquid address and get seven shareable story cards showing what anyone could see about it: public volume, how often copy-traders mirrored it within 60 seconds, the fastest copier, the liquidation prices on display, and the biggest exposed position.**

It works like Spotify Wrapped, but for what the public saw rather than what you did. A static web page runs in your browser against the public Hyperliquid info API. A Python CLI does the same from the command line, and with full-market fill files it adds the copier test. The repo also holds **Hunted**, four ready-to-post X threads about well-reported Hyperliquid whale hunts, with charts rebuilt from public fills.

Independent research by Prafull Joshi ([github.com/PrafullJ0shi](https://github.com/PrafullJ0shi)). Not an official Avail or ShieldTX asset, and not financial advice.

**Live page:** https://prafullj0shi.github.io/privacy-wrapped/

## Samples

Three wallets from a screened group of 1,915 profitable Hyperliquid traders, with public fills from 19 Oct to 17 Nov 2026. The wallets are not named. Cards: [`docs/samples/`](docs/samples).

| | Wallet A | Wallet B | Wallet C |
| --- | --- | --- | --- |
| Public volume | $491.4M | $60.4M | $11.9M |
| Fills / positions opened | 49,071 / 921 | 50,339 / 3,467 | 1,625 / 41 |
| Entries mirrored by repeat copiers within 60 s | **2,250** | **1,883** | **552** |
| Repeat copiers (placebo flags) | 100 (0) | 90 (6) | 24 (0) |
| Fastest copier, median lag | 0.14 s | 0.27 s | 1.09 s |
| Median lag across copiers | 18.0 s | 0.60 s | 4.16 s |
| Biggest exposed position | $7.9M ETH long | $606K kPEPE short | $1.0M HYPE long |

<p align="center"><img src="docs/samples/wallet-c/card-03.png" width="30%" alt="Wallet C, card 3: 552 entries mirrored"> <img src="docs/samples/wallet-a/card-04.png" width="30%" alt="Wallet A, card 4: fastest copier 0.14 s"> <img src="docs/samples/wallet-a/card-07.png" width="30%" alt="Card 7: Trade without the audience"></p>

Wallet C opened only 41 positions in 30 days and still had 24 wallets copying it repeatedly.

## Install on Windows

```powershell
git clone https://github.com/PrafullJ0shi/privacy-wrapped.git
cd privacy-wrapped
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m wrapped.cli 0xYOUR_ADDRESS --out my-wrapped
```

If PowerShell blocks the activate script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use `.venv\Scripts\activate.bat` from `cmd`.

## Install on macOS or Linux

```bash
git clone https://github.com/PrafullJ0shi/privacy-wrapped.git && cd privacy-wrapped
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
python -m wrapped.cli 0xYOUR_ADDRESS --out my-wrapped
```

## Usage

| Mode | Command | What you get |
| --- | --- | --- |
| Public API (default) | `python -m wrapped.cli 0x…` | This year's fills, volume, positions, live liquidation prices, biggest position. Copier cards show the market-wide study. |
| Full-market files | `python -m wrapped.cli 0x… --fills "fills_*.parquet" --snapshots positions_2026-11-17.parquet` | Adds your own copier count, placebo check and fastest copier. Needs [Hydromancer Reservoir](https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir) daily fill files (CC BY 4.0). |
| Browser | [the live page](https://prafullj0shi.github.io/privacy-wrapped/) | Same as public API mode. Load a CLI `wrapped.json` to see your copier cards. |

Output: `card-01.png` … `card-07.png` (1080 × 1350) and `wrapped.json`.

## How it works

- `wrapped/stats.py` reads fills from the info API or Reservoir files and computes volume, positions opened, forced closes, the biggest position and the liquidation prices on display.
- `wrapped/copiers.py` runs the copier test fixed in [shieldtx-unlinkability](https://github.com/PrafullJ0shi/shieldtx-unlinkability) research/11 for one leader: a copier opens the same coin and side within 60 s at least 10 times, and at least 3× more often than two chance baselines. A mirrored placebo test estimates false positives.
- `wrapped/cards.py` writes the card text and `wrapped/render.py` draws it. `docs/app.js` does both in the browser.
- `hunted/` holds the episodes, `fetch_data.py` and `build_charts.py`.

Full method and caveats: [`docs/method.md`](docs/method.md). Design rules: [`DESIGN.md`](DESIGN.md).

## Docs

- [`docs/method.md`](docs/method.md): every figure, its rule and its limits
- [`hunted/README.md`](hunted/README.md): the series, its rules and a posting checklist
- [`hunted/episodes/`](hunted/episodes): four threads with sources
- [`CHANGELOG.md`](CHANGELOG.md)

## Roadmap

- [x] CLI and browser card generator
- [x] Copier test for any address with Reservoir files
- [x] Three anonymised sample sets
- [x] Hunted episodes 1 to 4 with rebuilt charts
- [ ] A small hosted copier index, so the browser can show a personal copier count without full-market files (aggregates only, opt-in)
- [ ] Year-long Reservoir window for "this year" figures on the samples
- [ ] Hunted episodes 5 and 6
- [ ] A short video version of each card set

## Privacy and data

Everything here is computed from public data. The page sends addresses only to the public Hyperliquid API, from your browser. Sample wallets are anonymised and their addresses are not in this repo. Hunted names people only where the cited press named them, and stores no full addresses.

## License

MIT for code. Fonts: Bricolage Grotesque and IBM Plex Mono, SIL Open Font License 1.1 (`wrapped/fonts/`). Data: Hydromancer Reservoir, CC BY 4.0.
