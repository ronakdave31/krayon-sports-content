#!/usr/bin/env python3
"""Krayon Medias AGENCY post renderer: the @krayon_medias house style (not the Krayon Sports theme).

Usage:  python3 render_agency.py posts/<slug>/spec.json   -> slide-1.jpg ... (1080x1350) + preview.jpg

House style (taken from the live @krayon_medias grid):
  - near-black #0E0E0E or paper #F2F0EA background (spec "theme": "dark" | "light", or per slide)
  - tiny DM Mono eyebrow label top-left, thin concentric arcs in the top-right corner
  - a big Bricolage headline: line1 in ink/paper, line2 in an accent colour (coral, blue or violet)
  - one short body paragraph, then ONE visual idea (bullets, chat, compare, stat, swatches, receipt, steps)
  - "krayon." logo bottom-left, krayonmedias.com bottom-right; slide counter on carousels

Spec:
{ "slug": "...", "pillar": "tips|trend|lab|festival", "theme": "dark|light",
  "slides": [ { "eyebrow": "FIRST PRINCIPLE", "line1": "Nobody reads.", "line2": "Everybody looks.",
                "accent": "coral|blue|violet", "body": "...", "theme": "light" (optional override),
                "visual": {...} } ],
  "concept": "...", "caption": "...", "linkedin": "...", "sources": [] }
Visual types:
  {"type":"bullets","items":["...","..."]}                       coloured dots + bold lines
  {"type":"chat","items":[["message","10:05 AM"],...]}            client chat bubbles (POV posts)
  {"type":"compare","items":[["A logo is","a signature."],["A brand is","everything people expect."]]}
  {"type":"stat","big":"60%","label":"of people decide in 2 seconds"}
  {"type":"swatches","items":[["#2E5BFF","Main 60%"],["#F2F0EA","Second 30%"],["#FF5436","Accent 10%"]]}
  {"type":"receipt","title":"CLIENT REQUIREMENTS","rows":[["Logo","₹2,00,000"],...],"total":["TOTAL","₹5,000"]}
  {"type":"steps","items":["Open the tool","Pick a size","Download"]}
"""
import json, os, re, subprocess, sys, io
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render as R  # text-to-outline helpers (measure, text_path, wrap) and fonts

W, H, X0, XR = 1080, 1350, 80, 1000
INK, PAPER = "#0e0e0e", "#f2f0ea"
ACC = {"coral": "#ff5436", "blue": "#3d63ff", "violet": "#7c3aed"}
BOLD, REG, MONO = R.BOLD, R.REG, R.MONO
warnings = []
BANDS = []

def band(a, b):
    BANDS.append((a, b))


def T(text, font, size, x, y, fill, ls=0.0, anchor="start"):
    return R.text_path(text, font, size, x, y, fill, ls, anchor)[0]


def theme_cols(dark):
    return dict(bg=INK if dark else PAPER, fg=PAPER if dark else INK, muted="#8f8d86" if dark else "#6e6e68",
                line="#ffffff" if dark else "#0e0e0e", card="#1a1a19" if dark else "#ffffff",
                cardline="#2a2a28" if dark else "#dedbd3", soft="#d8d6cf" if dark else "#3a3a37")


def arcs(c):
    out = []
    for i, r in enumerate(range(160, 640, 52)):
        out.append(f'<circle cx="{W+40}" cy="-40" r="{r}" fill="none" stroke="{c["line"]}" stroke-opacity="{0.10 - i*0.008:.3f}" stroke-width="2"/>')
    return "".join(out)


def headline(parts, line1, line2, acc, c, y, maxw=900):
    """Two-colour headline, auto-sized. Returns new y."""
    size = 118
    while size > 64:
        l1 = R.wrap(line1, BOLD, size, maxw, -0.035 * size) if line1 else []
        l2 = R.wrap(line2, BOLD, size, maxw, -0.035 * size) if line2 else []
        if len(l1) + len(l2) <= 4:
            break
        size -= 4
    lh = size * 1.0
    y += size * 0.82
    for ln in l1:
        band(y - size * 0.9, y + size * 0.22)
        parts.append(T(ln, BOLD, size, X0 - 4, y, c["fg"], -0.035 * size)); y += lh
    for ln in l2:
        band(y - size * 0.9, y + size * 0.22)
        parts.append(T(ln, BOLD, size, X0 - 4, y, acc, -0.035 * size)); y += lh
    return y - lh + size * 0.35


def visual(parts, v, c, acc, y):
    y0 = y - 60
    yb = _visual(parts, v, c, acc, y)
    band(y0, yb + 10)
    return yb


def _visual(parts, v, c, acc, y):
    t = v.get("type")
    if t == "bullets":
        cols = ["#ff5436", "#3d63ff", "#7c3aed", "#f5b301"]
        for i, it in enumerate(v["items"]):
            for j, ln in enumerate(R.wrap(it, BOLD, 36, 820)):
                if j == 0:
                    parts.append(f'<circle cx="{X0+10}" cy="{y-12}" r="9" fill="{cols[i % 4]}"/>')
                parts.append(T(ln, BOLD, 36, X0 + 40, y, c["fg"])); y += 46
            y += 18
        return y
    if t == "steps":
        for i, it in enumerate(v["items"]):
            parts.append(f'<rect x="{X0}" y="{y-40}" width="{XR-X0}" height="74" rx="18" fill="{c["card"]}" stroke="{c["cardline"]}" stroke-width="2"/>')
            parts.append(T(f"0{i+1}", MONO, 24, X0 + 28, y + 6, acc, 2))
            parts.append(T(it, BOLD, 32, X0 + 100, y + 8, c["fg"]))
            y += 92
        return y
    if t == "chat":
        for msg, tm in v["items"]:
            lines = R.wrap(msg, BOLD, 32, 600)
            bw = max(R.measure(l, BOLD, 32) for l in lines) + 56
            bh = 40 * len(lines) + 54
            parts.append(f'<rect x="{X0}" y="{y}" width="{bw:.0f}" height="{bh}" rx="22" fill="#ffffff" stroke="#dedbd3" stroke-width="2"/>')
            for k, l in enumerate(lines):
                parts.append(T(l, BOLD, 32, X0 + 28, y + 46 + k * 40, INK))
            parts.append(T(tm, MONO, 16, X0 + bw - 20, y + bh - 14, "#8f8d86", 1, "end"))
            y += bh + 18
        return y
    if t == "compare":
        for i, (a, b) in enumerate(v["items"]):
            col = ["#3d63ff", "#ff5436"][i % 2]
            parts.append(T(a, BOLD, 38, X0, y, col)); y += 46
            for ln in R.wrap(b, REG, 30, 820):
                parts.append(T(ln, REG, 30, X0, y, c["soft"])); y += 40
            y += 28
        return y
    if t == "stat":
        big = str(v["big"])
        size = 230
        while R.measure(big, BOLD, size, -8) > 900 and size > 120:
            size -= 10
        y += size * 0.8
        end = R.text_path(big, BOLD, size, X0 - 8, y, acc, -0.04 * size)
        parts.append(end[0])
        y += 30
        for ln in R.wrap(v.get("label", ""), BOLD, 36, 820):
            y += 44; parts.append(T(ln, BOLD, 36, X0, y, c["fg"]))
        return y + 20
    if t == "swatches":
        n = len(v["items"]); w = (XR - X0 - 24 * (n - 1)) / n
        for i, (hexc, lab) in enumerate(v["items"]):
            x = X0 + i * (w + 24)
            parts.append(f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="200" rx="22" fill="{hexc}" stroke="{c["cardline"]}" stroke-width="2"/>')
            parts.append(T(lab, BOLD, 28, x, y + 244, c["fg"]))
            parts.append(T(hexc.upper(), MONO, 20, x, y + 276, c["muted"], 1))
        return y + 300
    if t == "receipt":
        rows = v["rows"]; rh = 50; hgt = 110 + rh * len(rows) + 90
        parts.append(f'<g transform="rotate(-3 540 {y+hgt/2:.0f})"><rect x="{X0+40}" y="{y}" width="{XR-X0-80}" height="{hgt}" fill="#ffffff" stroke="#dedbd3" stroke-width="2"/>')
        parts.append(T(v.get("title", "").upper(), MONO, 26, 540, y + 64, INK, 3, "middle"))
        yy = y + 120
        for a, b in rows:
            parts.append(T(a, MONO, 24, X0 + 80, yy, "#3a3a37")); parts.append(T(b, MONO, 24, XR - 80, yy, "#3a3a37", 0, "end")); yy += rh
        if v.get("total"):
            parts.append(f'<rect x="{X0+80}" y="{yy-24}" width="{XR-X0-160}" height="2" fill="#0e0e0e"/>')
            parts.append(T(v["total"][0], BOLD, 30, X0 + 80, yy + 30, INK)); parts.append(T(v["total"][1], BOLD, 30, XR - 80, yy + 30, acc, 0, "end"))
        parts.append("</g>")
        return y + hgt + 20
    return y


def logo(dark, x, y, width):
    svg = open(os.path.join(HERE, "brand/krayon-logo-white.svg" if dark else "brand/krayon-logo-black.svg")).read()
    inner = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1).replace('id="kdot"', 'id="ldot"').replace("url(#kdot)", "url(#ldot)")
    sc = width / 316.59
    return f'<g transform="translate({x - 44.64*sc:.1f} {y - 150.71*sc:.1f}) scale({sc:.4f})">{inner}</g>'


def is_dark(spec, i):
    return (spec["slides"][i].get("theme") or spec.get("theme", "dark")) == "dark"


def slide_svg(spec, i, HH=None, top=230, content_only=False, footer=True):
    global H
    H0 = H
    if HH:
        H = HH
    s = spec["slides"][i]; n = len(spec["slides"])
    dark = is_dark(spec, i)
    c = theme_cols(dark); acc = ACC.get(s.get("accent", "coral"), ACC["coral"])
    BANDS.clear()
    p = [] if content_only else [f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>', arcs(c)]
    ey = top - 118
    band(ey - 30, ey + 12)
    p.append(T((s.get("eyebrow") or "").upper(), MONO, 22, X0, ey, c["muted"], 4))
    y = headline(p, s.get("line1", ""), s.get("line2", ""), acc, c, top)
    if s.get("body"):
        y += 34
        for ln in R.wrap(s["body"], REG, 32, 780)[:5]:
            y += 42; band(y - 34, y + 12); p.append(T(ln, REG, 32, X0, y, c["soft"]))
    if s.get("visual"):
        y = visual(p, s["visual"], c, acc, y + 70)
    lim = H - 210
    if y > lim:
        warnings.append(f"slide {i+1}: content runs to y={y:.0f} (limit {lim}): shorten text or the visual")
    if not footer:
        H = H0
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {HH or H0}" width="{W}" height="{HH or H0}">{"".join(p)}</svg>'
    p.append(logo(dark, X0, 1218, 150))
    p.append(T("krayonmedias.com", MONO, 20, XR, 1258, c["muted"], 1, "end"))
    if n > 1:
        p.append(T(f"{i+1:02d} / {n:02d}", MONO, 20, 540, 1258, c["muted"], 2, "middle"))
        if i < n - 1:
            p.append(T("SWIPE", MONO, 20, XR - 40, 112, c["muted"], 3, "end"))
            p.append(f'<path d="M{XR-28},105 H{XR} M{XR-9},96 L{XR},105 L{XR-9},114" stroke="{c["muted"]}" stroke-width="2.5" fill="none"/>')
    out = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{"".join(p)}</svg>'
    H = H0
    return out


def main(path):
    spec = json.load(open(path)); out = os.path.dirname(os.path.abspath(path))
    files = []
    for i in range(len(spec["slides"])):
        png = subprocess.run(["rsvg-convert"], input=slide_svg(spec, i).encode(), capture_output=True, check=True).stdout
        f = os.path.join(out, f"slide-{i+1}.jpg"); Image.open(io.BytesIO(png)).convert("RGB").save(f, quality=93); files.append(f)
    ims = [Image.open(f).resize((432, 540)) for f in files]
    sheet = Image.new("RGB", (432 * len(ims), 540), "#777777")
    for k, im in enumerate(ims):
        sheet.paste(im, (k * 432, 0))
    sheet.save(os.path.join(out, "preview.jpg"), quality=85)
    for w in warnings:
        print("WARNING", w, file=sys.stderr)
    print("\n".join(files))





def thumbnail(path):
    """YouTube thumbnail (1280x720) in the house style, from the first slide."""
    spec = json.load(open(path)); out = os.path.dirname(os.path.abspath(path))
    s = spec["slides"][0]; dark = is_dark(spec, 0); c = theme_cols(dark); acc = ACC.get(s.get("accent", "coral"))
    TW, TH = 1280, 720
    p = [f'<rect width="{TW}" height="{TH}" fill="{c["bg"]}"/>']
    for i, r in enumerate(range(140, 620, 52)):
        p.append(f'<circle cx="{TW+40}" cy="-40" r="{r}" fill="none" stroke="{c["line"]}" stroke-opacity="{0.10 - i*0.008:.3f}" stroke-width="2"/>')
    p.append(T((s.get("eyebrow") or "").upper(), MONO, 26, 70, 90, c["muted"], 4))
    size = 132
    while size > 70:
        l1 = R.wrap(s.get("line1", ""), BOLD, size, 1120, -0.035 * size); l2 = R.wrap(s.get("line2", ""), BOLD, size, 1120, -0.035 * size)
        if len(l1) + len(l2) <= 3:
            break
        size -= 4
    y = 200 + size * 0.8
    for ln in l1:
        p.append(T(ln, BOLD, size, 64, y, c["fg"], -0.035 * size)); y += size
    for ln in l2:
        p.append(T(ln, BOLD, size, 64, y, acc, -0.035 * size)); y += size
    p.append(logo(dark, 70, 615, 170))
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {TW} {TH}" width="{TW}" height="{TH}">{"".join(p)}</svg>'
    png = subprocess.run(["rsvg-convert"], input=svg.encode(), capture_output=True, check=True).stdout
    f = os.path.join(out, "yt-thumbnail.jpg"); Image.open(io.BytesIO(png)).convert("RGB").save(f, quality=93); print(f)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "--thumb":
        thumbnail(sys.argv[1])
    else:
        main(sys.argv[1])
