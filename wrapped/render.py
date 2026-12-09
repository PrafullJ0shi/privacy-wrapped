"""Draw card specs to 1080 x 1350 PNGs with Pillow, following DESIGN.md."""
import os
from PIL import Image, ImageDraw, ImageFont

W, H, M = 1080, 1350, 88
INK, PAPER, ACCENT = "#141413", "#F1EDE4", "#E8462A"
MUTED = {"ink": "#9A958B", "paper": "#5E5A52", "accent": "#141413"}
FD = os.path.join(os.path.dirname(__file__), "fonts")


def brico(size, weight=800):
    f = ImageFont.truetype(os.path.join(FD, "BricolageGrotesque.ttf"), size)
    f.set_variation_by_axes([96 if size > 40 else 12, weight, 100])
    return f


def mono(size, medium=False):
    return ImageFont.truetype(os.path.join(FD, "IBMPlexMono-Medium.ttf" if medium else "IBMPlexMono-Regular.ttf"), size)


def wrap(draw, text, font, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def tracked(draw, xy, text, font, fill, spacing):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + spacing


def draw_card(c, path):
    bg = {"ink": INK, "paper": PAPER, "accent": ACCENT}[c["bg"]]
    fg = PAPER if c["bg"] == "ink" else INK
    muted = MUTED[c["bg"]]
    hi = ACCENT if c["bg"] != "accent" else INK
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    lab = mono(22, True)
    tracked(d, (M, M), "PRIVACY WRAPPED", lab, fg, 2.6)
    d.text((W - M, M), c["index"], font=lab, fill=fg, anchor="ra")
    y = 300 if not c.get("final") else 260
    tracked(d, (M, y), c["kicker"].upper(), mono(26, True), hi, 3)
    y += 70
    col = W - 2 * M
    if c.get("final"):
        hf = brico(150)
        for line in wrap(d, c["hero"], hf, col):
            d.text((M, y), line, font=hf, fill=ACCENT)
            y += 150
        y += 40
    else:
        size = 250
        while size > 90:
            hf = brico(size)
            if d.textlength(c["hero"], font=hf) <= col:
                break
            size -= 6
        lines = [c["hero"]] if d.textlength(c["hero"], font=hf) <= col else wrap(d, c["hero"], hf, col)
        for line in lines:
            d.text((M, y), line, font=hf, fill=hi if c["bg"] == "ink" else fg)
            y += int(size * 1.0)
        y += 30
    if c.get("headline"):
        f = brico(62, 700)
        for line in wrap(d, c["headline"], f, col)[:3]:
            d.text((M, y), line, font=f, fill=fg)
            y += 68
        y += 28
    bf = mono(30)
    for line in wrap(d, c["body"], bf, col)[:7]:
        d.text((M, y), line, font=bf, fill=muted if c["bg"] != "accent" else INK)
        y += 42
    fy = 1150
    d.rectangle([M, fy, W - M, fy + 2], fill=fg)
    sf = mono(22)
    yy = fy + 26
    for line in wrap(d, c["source"], sf, col)[:2]:
        d.text((M, yy), line, font=sf, fill=muted if c["bg"] != "accent" else INK)
        yy += 32
    ff = mono(22, True)
    for line in wrap(d, c["footer"], ff, col)[:2]:
        d.text((M, yy + 8), line, font=ff, fill=fg)
        yy += 32
    if y > fy - 10:
        print(f"warning: content overflows footer on {path} (y={y})")
    im.save(path, optimize=True)
    return path
