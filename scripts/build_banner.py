"""Banner (1280 x 400) and social preview (1280 x 640) per DESIGN.md. Hero figure from the Wallet A sample."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image, ImageDraw
from wrapped.render import brico, mono, INK, PAPER, ACCENT

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = json.load(open(os.path.join(root, "docs", "samples", "wallet-a", "wrapped.json")))
hero = f"{a['copiers']['mirrored_entries']:,}"


def make(w, h, path, big):
    im = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(im)
    split = int(w * 0.36)
    d.rectangle([0, 0, split, h], fill=ACCENT)
    pad = 56
    d.text((pad, pad), "WALLET A, 30 DAYS", font=mono(20, True), fill=INK)
    hf = brico(150 if big else 120)
    d.text((pad, h // 2 - (95 if big else 75)), hero, font=hf, fill=INK)
    for i, line in enumerate(["entries mirrored by", "repeat copiers within 60 s"]):
        d.text((pad, h // 2 + (85 if big else 60) + i * 30), line, font=mono(21), fill=INK)
    x = split + pad
    d.text((x, pad), "PRIVACY WRAPPED · HUNTED", font=mono(20, True), fill=INK)
    tf = brico(84 if big else 66, 800)
    y = pad + (90 if big else 60)
    for line in (["Your trading,", "as everyone", "else saw it."] if big else ["Your trading, as", "everyone else saw it."]):
        d.text((x, y), line, font=tf, fill=INK)
        y += (88 if big else 70)
    d.rectangle([x, h - pad - 52, w - pad, h - pad - 50], fill=INK)
    d.text((x, h - pad - 34), "Exposure cards and whale-hunt stories, public Hyperliquid data", font=mono(18), fill=INK)
    d.text((x, h - pad - 8), "Independent research by Prafull Joshi · not an official Avail or ShieldTX asset", font=mono(15, True), fill="#5E5A52")
    im.save(path, optimize=True)
    print(path)


make(1280, 400, os.path.join(root, "docs", "banner.png"), False)
make(1280, 640, os.path.join(root, "docs", "social-preview.png"), True)
