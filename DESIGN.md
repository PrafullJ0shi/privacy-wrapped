# Design

Two pieces share one look: **Privacy Wrapped**, story cards a Hyperliquid trader can post about their own wallet, and **Hunted**, a weekly thread series about public whale hunts. Both are independent research by Prafull Joshi (@paradotsol). Neither is an official Avail or ShieldTX asset, and every card and chart says so.

## Direction

**A receipt, not a party.** Spotify Wrapped celebrates what you listened to. This one shows what other people saw. The tone is flat and factual: one number per card, set very large, with one line saying what it means and one line saying where it came from. No adjectives the number does not earn.

**The number is the picture.** No illustrations, icons, avatars, maps or decorative shapes. The only graphic devices are type, one horizontal rule and a solid colour field.

## Avoid

- Gradients, glows, shadows, blur, glass, textures, emoji, icon sets.
- More than one accent colour. No second highlight, no red/green PnL colouring.
- Inter, Roboto, Space Grotesk, Geist, Arial, system UI faces.
- Words that accuse: "insider", "manipulated", "scam", "exploit". Hunted quotes those words only when a named publication used them, with the link.
- Any figure that is not produced by a script in this repo or quoted from a linked source.
- Wallet addresses in samples. Sample sets are labelled Wallet A, B and C. A user's own address appears only on cards they generate for themselves, shortened to `0x1234…abcd`.

## Type

Two families, both SIL Open Font License, bundled in `wrapped/fonts/` for the CLI and loaded from Google Fonts on the page.

| Role | Family | Card size (px at 1080 wide) |
| --- | --- | --- |
| Hero number | Bricolage Grotesque, ExtraBold 800, tight tracking | 200–260 |
| Card headline | Bricolage Grotesque, Bold 700 | 64 / 1.05 |
| Body line | IBM Plex Mono, Regular 400 | 30 / 1.4 |
| Labels, card index, footer, sources | IBM Plex Mono, Medium 500, uppercase for labels | 22–24 |

Page scale: 13 · 16 · 20 · 28 · 48 · 72. Charts (Hunted): titles 30 px Bricolage Bold, labels 15 px Plex Mono.

## Colour

| Token | Hex | Use |
| --- | --- | --- |
| ink | `#141413` | dark card background, text on light |
| paper | `#F1EDE4` | light card background, text on dark |
| muted-dark | `#9A958B` | secondary text on ink |
| muted-light | `#5E5A52` | secondary text on paper |
| accent | `#E8462A` | the one highlighted element per card or chart: the kicker, the hero number on dark cards, the highlighted series |

The accent is also a full background on the opening card (ink text on accent). Nothing else uses colour.

## Card grid (1080 × 1350, Instagram/X portrait)

- Outer margin 88 px. Content column 904 px.
- Top bar at y 88: left `PRIVACY WRAPPED`, right `NN / 07`, Plex Mono 22 px uppercase, letter-spacing 0.12em.
- Kicker at y ~300: Plex Mono 26 px uppercase, accent (ink on the accent card).
- Hero number below kicker, Bricolage 800. Shrinks until it fits the column.
- Headline under the number, Bricolage 700 64 px, up to 3 lines.
- Body under the headline, Plex Mono 30 px, up to 5 lines, muted.
- Footer from y 1150: 2 px rule, then the source line and `Independent research by @paradotsol · not an official Avail or ShieldTX asset`, Plex Mono 22 px.
- Cards alternate ink and paper. Card 1 is accent. Card 7 is ink with the line "Trade without the audience." set as the hero.

## Charts (Hunted, 1200 × 675)

matplotlib, paper background, ink lines 2 px, one accent series or marker per chart, no gridlines except a faint baseline, direct labels instead of legends, source line bottom left in Plex Mono, `@paradotsol · independent research` bottom right. Times in UTC on the axis, because the sources report UTC.

## Page

`docs/index.html`: one column, max 1120 px. Title, a one-paragraph explainer, the address box, the generated cards in a horizontal row that scrolls, the three sample sets, a method section, a Hunted index. Plain HTML, one stylesheet, one script. No framework, no tracking, no analytics, no cookies. Address lookups go straight from the reader's browser to the public Hyperliquid info API; nothing is sent anywhere else.

## Banner and social preview

`docs/banner.png` (1280 × 400) and `docs/social-preview.png` (1280 × 640), drawn by `scripts/build_banner.py` with the bundled fonts so they render the same everywhere: accent field on the left third with the hero number from the Wallet A sample, title in Bricolage on paper, one line in Plex Mono.
