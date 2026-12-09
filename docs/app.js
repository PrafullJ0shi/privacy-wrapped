// Privacy Wrapped, browser version. Reads the public Hyperliquid info API directly from your browser; nothing is sent
// anywhere else. Card text mirrors wrapped/cards.py, drawing mirrors wrapped/render.py and DESIGN.md.
const API = "https://api.hyperliquid.xyz/info";
const MARKET = { copier_pairs: 1673, median_lag_s: 7.406, p10_lag_s: 0.5862 }; // research/11 m3_value.json
const FOOTER = "Independent research by Prafull Joshi · not an official Avail or ShieldTX asset";
const METHOD_URL = "prafullj0shi.github.io/privacy-wrapped";
const C = { ink: "#141413", paper: "#F1EDE4", accent: "#E8462A" };
const MUTED = { ink: "#9A958B", paper: "#5E5A52", accent: "#141413" };
const $ = (s) => document.querySelector(s);

async function post(body) {
  for (let i = 0; i < 4; i++) {
    try {
      const r = await fetch(API, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
      if (r.ok) return r.json();
    } catch (e) {}
    await new Promise((res) => setTimeout(res, 1500 * (i + 1)));
  }
  throw new Error("The Hyperliquid info API did not answer. Try again in a minute.");
}

const money = (x) => {
  x = Number(x || 0);
  for (const [d, s] of [[1e9, "B"], [1e6, "M"], [1e3, "K"]]) {
    if (Math.abs(x) >= d) { const v = x / d; return "$" + (v < 100 ? v.toFixed(1) : Math.round(v).toLocaleString("en-US")) + s; }
  }
  return "$" + Math.round(x).toLocaleString("en-US");
};
const num = (x) => Math.round(x).toLocaleString("en-US");
const secs = (s) => (s == null ? "n/a" : s < 10 ? s.toFixed(2) + " s" : s.toFixed(1) + " s");
const day = (ms) => new Date(ms).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });

async function statsFromApi(addr, status) {
  const year = new Date().getUTCFullYear();
  let cursor = Date.UTC(year, 0, 1), fills = [], seen = new Set();
  const end = Date.now();
  while (fills.length < 60000) {
    const page = await post({ type: "userFillsByTime", user: addr, startTime: cursor, endTime: end, aggregateByTime: false });
    const fresh = page.filter((x) => !seen.has(x.tid + ":" + x.oid));
    if (!fresh.length) break;
    fresh.forEach((x) => seen.add(x.tid + ":" + x.oid));
    fills = fills.concat(fresh);
    status(`Read ${num(fills.length)} public fills…`);
    cursor = Math.max(...page.map((x) => x.time)) + 1;
    if (page.length < 2000) break;
  }
  const perp = fills.filter((x) => !x.coin.startsWith("@") && !x.coin.includes("/"));
  let vol = 0, best = null; const coins = new Set(), entries = new Set(); let liqd = 0;
  for (const x of perp) {
    const px = +x.px, sz = +x.sz, ss = x.side === "B" ? sz : -sz, pos = +x.startPosition + ss;
    vol += sz * px; coins.add(x.coin);
    if ((x.dir === "Open Long" || x.dir === "Open Short") && +x.startPosition === 0) entries.add(x.coin + ":" + x.oid);
    if (x.liquidation && (x.liquidation.liquidatedUser || "").toLowerCase() === addr) liqd++;
    const n = Math.abs(pos) * px;
    if (!best || n > best.notional_usd)
      best = { coin: x.coin, side: pos > 0 ? "long" : "short", notional_usd: n,
               month: new Date(x.time).toLocaleDateString("en-GB", { month: "short", year: "numeric", timeZone: "UTC" }) };
  }
  const st = await post({ type: "clearinghouseState", user: addr });
  const pos = (st.assetPositions || []).map((p) => p.position).filter((p) => +p.positionValue >= 1000);
  const wl = pos.filter((p) => p.liquidationPx);
  let closest = null;
  for (const p of wl) {
    const mark = +p.positionValue / Math.abs(+p.szi);
    const d = (Math.abs(mark - +p.liquidationPx) / mark) * 100;
    closest = closest == null ? d : Math.min(closest, d);
  }
  const times = perp.map((x) => x.time);
  return {
    source: "api", fills: perp.length, volume_usd: vol, coins: coins.size, entries: entries.size, liquidation_fills: liqd,
    first_ms: times.length ? Math.min(...times) : null, last_ms: times.length ? Math.max(...times) : null,
    capped: fills.length >= 60000, biggest: best || {},
    liq: { with_liq_px: wl.length, notional_usd: wl.reduce((a, p) => a + +p.positionValue, 0), closest_liq_pct: closest },
    year,
  };
}

function buildCards(label, windowLabel, s, cop) {
  const srcFills = "Source: public Hyperliquid fills" + (s.source === "reservoir" ? " (Hydromancer Reservoir, CC BY 4.0)" : " (info API)");
  const cards = [];
  cards.push({ bg: "accent", kicker: "Hyperliquid, public view", hero: label, headline: "Your trading, as everyone else saw it.",
    body: `${windowLabel}. Every number on the next five cards was readable by anyone, for free, while it happened.`, source: `Method: ${METHOD_URL}` });
  cards.push({ bg: "ink", kicker: "Volume in public", hero: money(s.volume_usd),
    headline: `traded in plain sight across ${num(s.coins)} market${s.coins !== 1 ? "s" : ""}.`,
    body: `${num(s.fills)} fills. Each one printed with price, size, side and your address the moment it filled.`, source: srcFills });
  if (cop && cop.leader_entries) {
    cards.push({ bg: "paper", kicker: "Mirrored within 60 seconds", hero: num(cop.mirrored_entries),
      headline: "times a repeat copier opened your trade right after you.",
      body: `${num(cop.copiers)} wallets matched your coin and side within 60 s at least 10 times, and at least 3x more often than chance. The mirrored placebo test flags ${num(cop.placebo)}, so about ${num(cop.copiers_net_of_placebo)} are beyond chance.`,
      source: "Copier test: shieldtx-unlinkability research/11, rules fixed before results" });
    cards.push({ bg: "ink", kicker: "Fastest copier", hero: secs(cop.fastest_copier_median_lag_s), headline: "median reaction of your fastest repeat copier.",
      body: `Its single fastest mirror landed ${secs(cop.fastest_single_mirror_s)} after you. Across all your copiers the median was ${secs(cop.median_copier_lag_s)}.`,
      source: "Lag = follower first fill minus your first fill, same coin and side" });
  } else {
    cards.push({ bg: "paper", kicker: "Mirrored within 60 seconds", hero: num(MARKET.copier_pairs),
      headline: "repeat copier pairs found on 175 profitable wallets in 30 days.",
      body: "Your own count needs full-market fills, which the browser cannot download. Run the CLI with --fills to get it. This card shows the market-wide study instead.",
      source: "Market study: 1,915 screened wallets, 19 Oct to 17 Nov 2026" });
    cards.push({ bg: "ink", kicker: "Fastest copiers", hero: secs(MARKET.median_lag_s), headline: "median reaction of a repeat copier on Hyperliquid.",
      body: `One in ten reacted within ${secs(MARKET.p10_lag_s)}. Copy bots read the same public feed you trade on.`, source: "Market study: research/11 m3_value.json" });
  }
  const liq = s.liq || {};
  let hero, head, body;
  if (s.source === "api" && liq.with_liq_px) {
    hero = num(liq.with_liq_px || 0); head = "liquidation prices on public display right now.";
    body = `Worth ${money(liq.notional_usd)} in open positions. ` + (liq.closest_liq_pct != null ? `The nearest sits ${liq.closest_liq_pct.toFixed(1)}% from the mark price. ` : "") +
      `Over this period you opened ${num(s.entries)} positions, each readable the same way while open.`;
  } else if (s.source === "api") {
    hero = num(s.entries); head = "positions opened with their risk on show.";
    body = "While open, each one exposed entry, size, leverage and its liquidation price on a free public endpoint. None is open right now, so nothing is on display today.";
  } else {
    hero = num(s.entries); head = "positions opened with their risk on show.";
    body = `While open, each one exposed entry, size, leverage and its liquidation price on a free public endpoint. Two public snapshots (1 and 17 Nov) caught ${num(liq.with_liq_px || 0)} with a liquidation price set` +
      (liq.closest_liq_pct != null ? `, the nearest ${Math.round(liq.closest_liq_pct)}% away.` : ".");
  }
  cards.push({ bg: "paper", kicker: "Liquidation prices", hero, headline: head, body, source: "Source: Hyperliquid clearinghouseState; Reservoir position snapshots" });
  const b = s.biggest || {};
  cards.push({ bg: "ink", kicker: "Biggest exposed position", hero: money(b.notional_usd), headline: `${b.coin || ""} ${b.side || ""}, ${b.month || ""}.`,
    body: "Size, entry and direction were public while it was open. On Hyperliquid, the bigger the position, the more people are watching it.",
    source: "Largest absolute position after any fill, rebuilt from public fills" });
  cards.push({ bg: "ink", kicker: "The point", hero: "Trade without the audience.", headline: "",
    body: "Privacy layers for Hyperliquid, such as ShieldTX, open each position from a fresh wallet with no public link to your deposit, so a copier can't tell which trades are yours. Independent research by Prafull Joshi, not an official Avail asset.",
    source: `Method, code and data: ${METHOD_URL}`, final: true });
  cards.forEach((c, i) => { c.index = `${String(i + 1).padStart(2, "0")} / ${String(cards.length).padStart(2, "0")}`; c.footer = FOOTER; });
  return cards;
}

function wrapText(ctx, text, width) {
  const out = []; let cur = "";
  for (const w of String(text).split(/\s+/)) {
    const t = cur ? cur + " " + w : w;
    if (ctx.measureText(t).width <= width) cur = t; else { if (cur) out.push(cur); cur = w; }
  }
  if (cur) out.push(cur);
  return out;
}

function drawCard(c) {
  const W = 1080, H = 1350, M = 88, col = W - 2 * M;
  const cv = document.createElement("canvas"); cv.width = W; cv.height = H;
  const x = cv.getContext("2d");
  const bg = C[c.bg], fg = c.bg === "ink" ? C.paper : C.ink, muted = MUTED[c.bg], hi = c.bg !== "accent" ? C.accent : C.ink;
  x.fillStyle = bg; x.fillRect(0, 0, W, H); x.textBaseline = "top";
  const mono = (s, w = 400) => `${w} ${s}px "IBM Plex Mono"`, brico = (s, w = 800) => `${w} ${s}px "Bricolage Grotesque"`;
  x.font = mono(22, 500); x.fillStyle = fg; x.letterSpacing = "2.6px"; x.fillText("PRIVACY WRAPPED", M, M);
  x.letterSpacing = "0px"; x.textAlign = "right"; x.fillText(c.index, W - M, M); x.textAlign = "left";
  let y = c.final ? 260 : 300;
  x.font = mono(26, 500); x.fillStyle = hi; x.letterSpacing = "3px"; x.fillText(c.kicker.toUpperCase(), M, y); x.letterSpacing = "0px";
  y += 70;
  if (c.final) {
    x.font = brico(150); x.fillStyle = C.accent;
    for (const l of wrapText(x, c.hero, col)) { x.fillText(l, M, y); y += 150; }
    y += 40;
  } else {
    let size = 250; x.font = brico(size);
    while (size > 90 && x.measureText(c.hero).width > col) { size -= 6; x.font = brico(size); }
    x.fillStyle = c.bg === "ink" ? hi : fg;
    for (const l of wrapText(x, c.hero, col)) { x.fillText(l, M, y); y += size; }
    y += 30;
  }
  if (c.headline) {
    x.font = brico(62, 700); x.fillStyle = fg;
    for (const l of wrapText(x, c.headline, col).slice(0, 3)) { x.fillText(l, M, y); y += 68; }
    y += 28;
  }
  x.font = mono(30); x.fillStyle = c.bg !== "accent" ? muted : C.ink;
  for (const l of wrapText(x, c.body, col).slice(0, 7)) { x.fillText(l, M, y); y += 42; }
  const fy = 1150; x.fillStyle = fg; x.fillRect(M, fy, col, 2);
  let yy = fy + 26; x.font = mono(22); x.fillStyle = c.bg !== "accent" ? muted : C.ink;
  for (const l of wrapText(x, c.source, col).slice(0, 2)) { x.fillText(l, M, yy); yy += 32; }
  x.font = mono(22, 500); x.fillStyle = fg;
  for (const l of wrapText(x, c.footer, col).slice(0, 2)) { x.fillText(l, M, yy + 8); yy += 32; }
  return cv;
}

function show(cards) {
  const row = $("#cards"); row.innerHTML = "";
  cards.forEach((c, i) => {
    const cv = drawCard(c); cv.title = `Card ${i + 1}: click to download`;
    cv.addEventListener("click", () => download(cv, i + 1)); row.appendChild(cv);
  });
  $("#dl").hidden = false;
  $("#dl").onclick = () => [...row.querySelectorAll("canvas")].forEach((cv, i) => setTimeout(() => download(cv, i + 1), i * 250));
}
function download(cv, i) {
  const a = document.createElement("a"); a.download = `privacy-wrapped-${String(i).padStart(2, "0")}.png`; a.href = cv.toDataURL("image/png"); a.click();
}

async function run(e) {
  e.preventDefault();
  const addr = $("#addr").value.trim().toLowerCase();
  const st = (m) => ($("#status").textContent = m);
  if (!/^0x[0-9a-f]{40}$/.test(addr)) return st("That is not a 0x… address with 40 hex characters.");
  try {
    await document.fonts.ready;
    st("Reading public fills from the Hyperliquid info API…");
    const s = await statsFromApi(addr, st);
    if (!s.fills) return st("No perp fills found for this address this year.");
    const wl = `${s.year}: public fills from ${day(s.first_ms)} to ${day(s.last_ms)}` + (s.capped ? ` (first ${num(s.fills)} fills only)` : "");
    show(buildCards(addr.slice(0, 6) + "…" + addr.slice(-4), wl, s, null));
    st(`Done. ${num(s.fills)} fills read. Copier cards show the market-wide study; run the CLI for your own copier count. Click a card to save it.`);
  } catch (err) { st(err.message); }
}

async function loadJson(ev) {
  const f = ev.target.files[0]; if (!f) return;
  const d = JSON.parse(await f.text()); await document.fonts.ready;
  show(d.cards || buildCards(d.label, d.window, d.stats, d.copiers));
  $("#status").textContent = `Loaded ${d.label} from ${f.name}.`;
}

$("#form").addEventListener("submit", run);
$("#json").addEventListener("change", loadJson);
