#!/usr/bin/env python3
"""Krayon Medias MOTION reel: visual motion graphics in the @krayon_medias house style (v2 reel format).

Usage:  python3 render_agency_motion.py posts/<slug>/spec.json [--silent] [--frames 2,5.5,9]
        -> reel.mp4 + reel-cover.jpg (1080x1920, 30 fps, original agency_music.py bed)
        --frames writes reel-frame-<t>.jpg stills only (fast preview, no video)

Same spec as render_agency.py. Every scene is drawn as a function of time, in code (no photos, no stock,
no other brands' assets):
  - a crayon-stroke wipe in the next accent colour between scenes (the "krayon" brand device)
  - eyebrow pill, headline lines rising out of masks, a hand-drawn scribble under the accent line
  - the slide's visual turned into a motion graphic:
      chat     -> a phone rises, typing dots, then each client message pops in
      compare  -> two cards slide in from opposite sides, the first is struck through, the second ticks
      bullets  -> checklist cards slide in and tick one by one
      steps    -> a timeline draws down with numbered nodes
      stat     -> the number counts up over a growing bar
      swatches -> colour discs pop in;  receipt -> a receipt prints out line by line
      apps     -> generic app tiles pop in, then go down one by one (grey, spinner, red alert badge)
      (none)   -> a CTA: a cursor taps a krayonmedias.com button
  - optional "art" per slide: an animated flat illustration sticker
      plate | phone | camera | chart | bulb | megaphone | house | cart | laptop | box
  - floating crayon squiggles, rings and dots; ends on an animated krayon end card
"""
import json, math, os, random, subprocess, sys, shutil, tempfile, zlib
from functools import lru_cache
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_agency as A
import render as R

W, H, FPS = 1080, 1920, 30
X0, MAXW = 80, 920
INK, PAPER = A.INK, A.PAPER
ACC = A.ACC
GOLD = "#f5b301"
CYCLE = [ACC["coral"], ACC["blue"], ACC["violet"], GOLD]
TR = 0.36            # half of a scene transition (s)
HEAD_Y = 470         # top of the headline block


# ---------- easing ----------
def cl(x): return max(0.0, min(1.0, x))
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def eio(x): x = cl(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def back(x):
    x = cl(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def P(t, s, d): return cl((t - s) / d)


# ---------- text ----------
@lru_cache(maxsize=4096)
def txt(text, font_key, size, fill, ls=0.0):
    """Text as an outlined path at the origin (baseline y=0). Returns (svg, width)."""
    f = {"b": A.BOLD, "r": A.REG, "m": A.MONO}[font_key]
    el, end = R.text_path(text, f, size, 0, 0, fill, ls)
    return el, end - 0


def put(el, x, y, op=1.0, extra=""):
    o = f' opacity="{op:.3f}"' if op < 0.999 else ""
    return f'<g transform="translate({x:.1f} {y:.1f}){extra}"{o}>{el}</g>'


def wrap(text, key, size, maxw, ls=0.0):
    f = {"b": A.BOLD, "r": A.REG, "m": A.MONO}[key]
    return R.wrap(text, f, size, maxw, ls)


def wavy(x0, y, w, amp=7, waves=None):
    waves = waves or max(3, int(w / 70))
    pts = [f"M {x0:.1f} {y:.1f}"]
    seg = w / waves
    for i in range(waves):
        xa = x0 + seg * (i + .5); xb = x0 + seg * (i + 1)
        pts.append(f"Q {xa:.1f} {y + (amp if i % 2 else -amp):.1f} {xb:.1f} {y:.1f}")
    return " ".join(pts), w * 1.08


def draw_on(d, length, p, col, w, extra=""):
    if p <= 0: return ""
    return (f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" '
            f'stroke-dasharray="{length:.1f} {length:.1f}" stroke-dashoffset="{length * (1 - p):.1f}"{extra}/>')


# ---------- art stickers (drawn in a 240 x 240 box centred on 0,0) ----------
def art(name, t, c, acc):
    s = []; fg = c["fg"]; card = c["card"]
    s.append(f'<circle r="128" fill="{acc}" opacity=".16"/><circle r="112" fill="{card}" stroke="{acc}" stroke-width="4"/>')
    if name == "plate":
        s.append(f'<ellipse cx="0" cy="22" rx="92" ry="40" fill="#ffffff" stroke="#d9d5cc" stroke-width="3"/>'
                 f'<ellipse cx="0" cy="18" rx="62" ry="24" fill="none" stroke="#e6e2d9" stroke-width="3"/>'
                 f'<path d="M -52 14 Q -40 -26 0 -28 Q 40 -26 52 14 Z" fill="{ACC["coral"]}"/>'
                 f'<path d="M -40 2 Q -20 -16 6 -12" fill="none" stroke="#ffb199" stroke-width="7" stroke-linecap="round"/>'
                 f'<circle cx="-14" cy="-6" r="5" fill="#3aa856"/><circle cx="12" cy="-14" r="5" fill="#3aa856"/><circle cx="26" cy="-2" r="4" fill="#3aa856"/>')
        for k, x in enumerate((-26, 0, 26)):
            ph = (t * 0.9 + k * 0.33) % 1.0
            y0 = -44 - ph * 40
            d = f"M {x} {y0 + 30:.1f} q -10 -10 0 -20 q 10 -10 0 -20"
            s.append(f'<path d="{d}" fill="none" stroke="{fg}" stroke-width="5" stroke-linecap="round" opacity="{0.6 * math.sin(math.pi * ph):.2f}"/>')
    elif name == "phone":
        s.append(f'<rect x="-50" y="-88" width="100" height="176" rx="18" fill="{INK}" stroke="{fg}" stroke-width="3"/>'
                 f'<rect x="-40" y="-72" width="80" height="140" rx="8" fill="{acc}"/>'
                 f'<rect x="-30" y="-58" width="60" height="44" rx="6" fill="#ffffff" opacity=".9"/>'
                 f'<rect x="-30" y="-6" width="44" height="8" rx="4" fill="#ffffff" opacity=".8"/>'
                 f'<rect x="-30" y="10" width="30" height="8" rx="4" fill="#ffffff" opacity=".6"/>')
        sc = 1 + 0.18 * max(0, math.sin(t * 3.2))
        s.append(f'<g transform="translate(54 -70) scale({sc:.3f})"><path d="M 0 10 C -26 -8 -14 -30 0 -16 C 14 -30 26 -8 0 10 Z" fill="{ACC["coral"]}"/></g>')
    elif name == "camera":
        s.append(f'<rect x="-82" y="-44" width="164" height="104" rx="18" fill="{INK}" stroke="{fg}" stroke-width="3"/>'
                 f'<rect x="-40" y="-62" width="56" height="22" rx="6" fill="{INK}" stroke="{fg}" stroke-width="3"/>'
                 f'<circle cx="0" cy="8" r="38" fill="#2a2a28" stroke="{fg}" stroke-width="4"/><circle cx="0" cy="8" r="22" fill="{acc}"/>'
                 f'<circle cx="-8" cy="0" r="7" fill="#ffffff" opacity=".8"/><circle cx="60" cy="-26" r="7" fill="{GOLD}"/>')
        ph = (t % 2.2) / 2.2
        if ph < 0.14:
            k = math.sin(ph / 0.14 * math.pi)
            s.append(f'<circle cx="60" cy="-26" r="{14 + 70 * k:.1f}" fill="{GOLD}" opacity="{0.5 * k:.2f}"/>')
    elif name == "chart":
        for k, (hgt, col) in enumerate(((50, ACC["blue"]), (84, ACC["violet"]), (124, ACC["coral"]))):
            h = hgt * eo(P(t, 0.3 + 0.18 * k, 0.7))
            s.append(f'<rect x="{-66 + k * 48}" y="{64 - h:.1f}" width="36" height="{h:.1f}" rx="6" fill="{col}"/>')
        d, L = "M -70 20 L -20 -10 L 10 6 L 66 -54", 175
        s.append(draw_on(d, L, P(t, 0.9, 0.8), fg, 7))
        if P(t, 1.6, .2) > 0: s.append(f'<path d="M 48 -56 L 68 -56 L 68 -36" fill="none" stroke="{fg}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
        s.append(f'<line x1="-80" y1="66" x2="80" y2="66" stroke="{fg}" stroke-width="4" stroke-linecap="round"/>')
    elif name == "bulb":
        glow = 0.5 + 0.5 * math.sin(t * 3)
        s.append(f'<circle cx="0" cy="-18" r="{70 + 8 * glow:.1f}" fill="{GOLD}" opacity="{.18 + .15 * glow:.2f}"/>'
                 f'<path d="M -44 -22 A 48 48 0 1 1 44 -22 C 44 4 22 16 22 34 L -22 34 C -22 16 -44 4 -44 -22 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>'
                 f'<rect x="-22" y="38" width="44" height="12" rx="4" fill="{fg}"/><rect x="-18" y="54" width="36" height="12" rx="4" fill="{fg}"/>'
                 f'<path d="M -12 14 L -6 -10 L 6 -10 L 12 14" fill="none" stroke="{INK}" stroke-width="4"/>')
    elif name == "megaphone":
        s.append(f'<path d="M -70 -20 L 30 -64 L 30 64 L -70 20 Z" fill="{acc}"/><rect x="-86" y="-24" width="22" height="48" rx="6" fill="{fg}"/>'
                 f'<path d="M -50 22 L -38 62 L -18 62 L -28 26" fill="{fg}"/>')
        for k in range(3):
            ph = (t * 0.8 + k / 3) % 1
            s.append(f'<path d="M {44 + ph * 40:.1f} -30 Q {64 + ph * 44:.1f} 0 {44 + ph * 40:.1f} 30" fill="none" stroke="{fg}" stroke-width="6" stroke-linecap="round" opacity="{1 - ph:.2f}"/>')
    elif name == "house":
        s.append(f'<path d="M -70 -4 L 0 -70 L 70 -4" fill="none" stroke="{acc}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'
                 f'<rect x="-52" y="-14" width="104" height="80" fill="{fg}"/><rect x="-14" y="22" width="28" height="44" fill="{acc}"/>'
                 f'<rect x="-40" y="2" width="20" height="20" fill="{GOLD}" opacity="{.5 + .5 * (math.sin(t * 2) > 0):.1f}"/><rect x="20" y="2" width="20" height="20" fill="{GOLD}"/>')
    elif name == "cart":
        bob = 4 * math.sin(t * 4)
        s.append(f'<g transform="translate(0 {bob:.1f})"><path d="M -86 -50 L -60 -50 L -40 30 L 56 30 L 74 -30 L -52 -30" fill="none" stroke="{fg}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
                 f'<rect x="-36" y="-64" width="34" height="34" rx="4" fill="{acc}"/><rect x="4" y="-78" width="40" height="48" rx="4" fill="{GOLD}"/></g>'
                 f'<circle cx="-30" cy="56" r="12" fill="{fg}"/><circle cx="46" cy="56" r="12" fill="{fg}"/>')
    elif name == "laptop":
        s.append(f'<rect x="-76" y="-60" width="152" height="100" rx="10" fill="{INK}" stroke="{fg}" stroke-width="3"/>'
                 f'<rect x="-64" y="-48" width="128" height="76" rx="4" fill="{acc}"/><path d="M -96 44 L 96 44 L 84 60 L -84 60 Z" fill="{fg}"/>')
        for k in range(3):
            w = 90 * eo(P(t % 3, 0.3 + 0.3 * k, 0.5)) * (1 - 0.6 * (k == 2))
            s.append(f'<rect x="-52" y="{-36 + 22 * k}" width="{w:.1f}" height="10" rx="5" fill="#ffffff" opacity=".85"/>')
    elif name == "box":
        lift = 14 * max(0, math.sin(t * 2.4))
        s.append(f'<path d="M -70 -10 L 0 -40 L 70 -10 L 70 60 L 0 90 L -70 60 Z" fill="{acc}"/><path d="M 0 -40 L 0 90" stroke="{INK}" stroke-width="3" opacity=".25"/>'
                 f'<path d="M -70 -10 L 0 20 L 70 -10" fill="none" stroke="{INK}" stroke-width="3" opacity=".25"/>'
                 f'<g transform="translate(0 {-lift:.1f})"><path d="M -70 -10 L 0 -40 L 70 -10 L 0 20 Z" fill="{GOLD}"/></g>')
    return "".join(s)


# ---------- scene layout ----------
def theme(spec, i):
    dark = A.is_dark(spec, i); c = A.theme_cols(dark); c["dark"] = dark
    return c


def build_header(s, c, acc):
    """Precompute headline lines etc. Returns dict with layout and y where content below may start."""
    size = 122
    while size > 70:
        l1 = wrap(s.get("line1", ""), "b", size, MAXW, -0.035 * size) if s.get("line1") else []
        l2 = wrap(s.get("line2", ""), "b", size, MAXW, -0.035 * size) if s.get("line2") else []
        if len(l1) + len(l2) <= 4: break
        size -= 4
    lines = [(ln, c["fg"]) for ln in l1] + [(ln, acc) for ln in l2]
    y = HEAD_Y + size * 0.82; out = []
    for ln, col in lines:
        el, w = txt(ln, "b", size, col, -0.035 * size)
        out.append((el, y, w, col)); y += size
    yb = y - size + size * 0.42
    body = []
    if s.get("body"):
        yb += 34
        for ln in wrap(s["body"], "r", 40, MAXW - 40):
            yb += 52; body.append((txt(ln, "r", 40, c["soft"])[0], yb))
    return dict(size=size, lines=out, body=body, bottom=yb + 70, n=len(out))


def header_svg(h, s, c, acc, lt, sid):
    o = []
    # eyebrow pill
    if s.get("eyebrow"):
        p = eo(P(lt, 0.05, 0.5))
        el, w = txt(s["eyebrow"], "m", 24, c["fg"], 3)
        pw = w + 74
        o.append(f'<g transform="translate({X0 - 40 * (1 - p):.1f} 330)" opacity="{p:.3f}">'
                 f'<rect x="0" y="-36" width="{pw:.0f}" height="54" rx="27" fill="none" stroke="{c["fg"]}" stroke-opacity=".28" stroke-width="2"/>'
                 f'<circle cx="28" cy="-9" r="8" fill="{acc}"/>{put(el, 50, 0)}</g>')
    size = h["size"]
    for k, (el, y, w, col) in enumerate(h["lines"]):
        p = eo(P(lt, 0.22 + 0.12 * k, 0.6))
        if p <= 0: continue
        o.append(f'<clipPath id="h{sid}_{k}"><rect x="0" y="{y - size * 0.98:.1f}" width="{W}" height="{size * 1.25:.1f}"/></clipPath>'
                 f'<g clip-path="url(#h{sid}_{k})">{put(el, X0 - 4, y + size * 1.05 * (1 - p))}</g>')
    # scribble under the last accent line
    acc_lines = [l for l in h["lines"] if l[3] == acc]
    if acc_lines:
        el, y, w, col = acc_lines[-1]
        d, L = wavy(X0, y + size * 0.2, min(w, MAXW), amp=8)
        o.append(draw_on(d, L, eio(P(lt, 0.5 + 0.12 * h["n"], 0.7)), acc, 9, ' opacity=".9"'))
    for k, (el, y) in enumerate(h["body"]):
        p = eo(P(lt, 0.75 + 0.08 * k, 0.6))
        o.append(put(el, X0, y + 24 * (1 - p), p))
    return "".join(o)


# ---------- visuals ----------
STRIKE = ("before", "myth", "old", "don't", "dont", "wrong", "instead of", "not this", "avoid")


def v_compare(v, c, acc, t, y0):
    """Two cards from opposite sides. Before/myth pairs: the first is crossed and struck, the second ticks.
    Any other pair (A is / B is, kitchen / phone): both stand, the second is highlighted."""
    o = []; items = v["items"][:2]; y = y0
    strike = str(items[0][0]).strip().lower().startswith(STRIKE) or v.get("mode") == "versus"
    for k, (lab, text) in enumerate(items):
        good = k == len(items) - 1
        lines = wrap(text, "b", 44, 680)
        hh = 64 + 34 + len(lines) * 54 + 20
        p = eo(P(t, 0.15 + 0.6 * k, 0.65))
        dx = (-1 if k == 0 else 1) * 1150 * (1 - p)
        dim = 1 - 0.5 * eo(P(t, 1.7, 0.4)) if (strike and not good) else 1
        fill = c["card"] if not good else acc
        tcol = c["fg"] if not good else "#ffffff"
        lcol = c["muted"] if not good else "#ffffff"
        g = [f'<rect x="{X0}" y="{y}" width="{MAXW}" height="{hh}" rx="28" fill="{fill}" stroke="{c["cardline"]}" stroke-width="{0 if good else 2}"/>']
        cx, cy = X0 + 70, y + hh / 2
        g.append(f'<circle cx="{cx}" cy="{cy:.1f}" r="38" fill="{"#ffffff" if good else c["bg"]}"/>')
        if strike and good:
            d = f"M {cx - 16} {cy:.1f} L {cx - 4} {cy + 13:.1f} L {cx + 18} {cy - 13:.1f}"
            g.append(draw_on(d, 52, eo(P(t, 1.1, .4)), acc, 8))
        elif strike:
            q = eo(P(t, 0.7, .4))
            g.append(f'<path d="M {cx - 13} {cy - 13:.1f} L {cx + 13} {cy + 13:.1f} M {cx + 13} {cy - 13:.1f} L {cx - 13} {cy + 13:.1f}" stroke="{ACC["coral"]}" stroke-width="8" stroke-linecap="round" opacity="{q:.2f}"/>')
        else:
            el, w = txt(str(k + 1), "b", 40, acc if good else c["fg"])
            g.append(put(el, cx - w / 2, cy + 14))
        g.append(put(txt(lab.upper(), "m", 24, lcol, 3)[0], X0 + 140, y + 62))
        ty = y + 62 + 26
        for ln in lines:
            ty += 54; g.append(put(txt(ln, "b", 44, tcol, -1)[0], X0 + 140, ty))
            if strike and not good:
                w = txt(ln, "b", 44, tcol, -1)[1]
                g.append(draw_on(f"M {X0 + 136} {ty - 15:.1f} L {X0 + 144 + w:.1f} {ty - 15:.1f}", w + 8, eo(P(t, 1.75, .45)), ACC["coral"], 6))
        sc = 1 + (0.04 * math.sin(math.pi * P(t, 1.3, .5)) if good else 0)
        o.append(f'<g transform="translate({dx:.1f} 0) translate(540 {y + hh / 2:.1f}) scale({sc:.3f}) translate(-540 {-(y + hh / 2):.1f})" opacity="{dim:.3f}">{"".join(g)}</g>')
        y += hh + 30
    return "".join(o)


def v_bullets(v, c, acc, t, y0):
    o = []; y = y0
    for k, it in enumerate(v["items"][:5]):
        lines = wrap(it, "b", 40, 740); hh = 46 + len(lines) * 50
        p = eo(P(t, 0.1 + 0.38 * k, 0.55)); col = CYCLE[k % 4]
        g = [f'<rect x="{X0}" y="{y}" width="{MAXW}" height="{hh}" rx="24" fill="{c["card"]}" stroke="{c["cardline"]}" stroke-width="2"/>']
        cx, cy = X0 + 56, y + hh / 2
        q = back(P(t, 0.35 + 0.38 * k, 0.45))
        g.append(f'<g transform="translate({cx} {cy:.1f}) scale({q:.3f})"><circle r="28" fill="{col}"/></g>')
        g.append(draw_on(f"M {cx - 12} {cy:.1f} L {cx - 3} {cy + 10:.1f} L {cx + 13} {cy - 9:.1f}", 40, eo(P(t, 0.55 + 0.38 * k, .35)), "#ffffff", 6))
        ty = y + 14
        for ln in lines:
            ty += 50; g.append(put(txt(ln, "b", 40, c["fg"], -1)[0], X0 + 112, ty))
        o.append(f'<g transform="translate({900 * (1 - p):.1f} 0)" opacity="{p:.3f}">{"".join(g)}</g>')
        y += hh + 20
    return "".join(o)


def v_chat(v, c, acc, t, y0):
    px, pw = 150, 780; top = y0 - 10
    p = eo(P(t, 0.0, 0.7)); dy = 700 * (1 - p)
    o = [f'<g transform="translate(0 {dy:.1f})">',
         f'<rect x="{px}" y="{top}" width="{pw}" height="1300" rx="70" fill="#1b1b1a" stroke="{c["fg"]}" stroke-opacity=".35" stroke-width="3"/>',
         f'<rect x="{px + 18}" y="{top + 18}" width="{pw - 36}" height="1300" rx="54" fill="#efe9df"/>',
         f'<rect x="{px + 18}" y="{top + 18}" width="{pw - 36}" height="120" rx="54" fill="#ffffff"/><rect x="{px + 18}" y="{top + 90}" width="{pw - 36}" height="48" fill="#ffffff"/>',
         f'<circle cx="{px + 92}" cy="{top + 82}" r="32" fill="{acc}"/>',
         put(txt("C", "b", 36, "#ffffff")[0], px + 81, top + 95),
         put(txt("Client", "b", 34, INK)[0], px + 140, top + 78),
         put(txt("online", "m", 20, "#6e6e68", 1)[0], px + 140, top + 108)]
    y = top + 180
    for k, (msg, tm) in enumerate(v["items"][:4]):
        tk = 0.6 + 1.05 * k
        lines = wrap(msg, "b", 34, pw - 220); bh = 34 + len(lines) * 44 + 30
        bw = max(txt(ln, "b", 34, INK)[1] for ln in lines) + 60
        bw = max(bw, 210); bx = px + 50
        if tk <= t < tk + 0.55:  # typing dots
            o.append(f'<rect x="{bx}" y="{y}" width="130" height="70" rx="30" fill="#ffffff"/>')
            for j in range(3):
                b = 8 * max(0, math.sin((t - tk) * 12 - j * 0.9))
                o.append(f'<circle cx="{bx + 38 + 27 * j}" cy="{y + 35 - b:.1f}" r="9" fill="#9b988f"/>')
        q = P(t, tk + 0.55, 0.4)
        if q > 0:
            sc = 0.7 + 0.3 * back(q)
            g = [f'<rect x="0" y="0" width="{bw:.0f}" height="{bh}" rx="30" fill="#ffffff"/>']
            ty = 12
            for ln in lines:
                ty += 44; g.append(put(txt(ln, "b", 34, INK, -0.5)[0], 30, ty))
            g.append(put(txt(tm, "m", 18, "#8a877f", 1)[0], bw - 30 - txt(tm, "m", 18, "#8a877f", 1)[1], bh - 16))
            o.append(f'<g transform="translate({bx} {y}) scale({sc:.3f})" opacity="{cl(q * 2):.3f}">{"".join(g)}</g>')
        y += bh + 22
    o.append("</g>")
    return "".join(o)


def v_steps(v, c, acc, t, y0):
    o = []; n = len(v["items"][:5]); gap = 120; x = X0 + 40
    L = gap * (n - 1)
    o.append(draw_on(f"M {x} {y0 + 30} L {x} {y0 + 30 + L}", L, eio(P(t, 0.1, 0.4 * n)), c["cardline"], 6))
    for k, it in enumerate(v["items"][:5]):
        y = y0 + 30 + gap * k; q = back(P(t, 0.15 + 0.4 * k, .45)); col = CYCLE[k % 4]
        o.append(f'<g transform="translate({x} {y}) scale({q:.3f})"><circle r="36" fill="{col}"/>{put(txt(str(k + 1), "b", 40, "#ffffff")[0], -11, 14)}</g>')
        p = eo(P(t, 0.3 + 0.4 * k, .5))
        o.append(put(txt(wrap(it, "b", 42, 760)[0], "b", 42, c["fg"], -1)[0], x + 70 + 30 * (1 - p), y + 15, p))
    return "".join(o)


def v_stat(v, c, acc, t, y0):
    big = str(v.get("big", "")); p = eio(P(t, 0.1, 1.4))
    import re
    m = re.match(r"^(\D*)([\d,.]+)(.*)$", big)
    if m:
        num = float(m.group(2).replace(",", "")); dec = len(m.group(2).split(".")[1]) if "." in m.group(2) else 0
        shown = f"{m.group(1)}{num * p:,.{dec}f}{m.group(3)}"
    else:
        shown = big
    o = [put(txt(shown, "b", 240, acc, -8)[0], X0 - 6, y0 + 210)]
    o.append(f'<rect x="{X0}" y="{y0 + 260}" width="{MAXW}" height="18" rx="9" fill="{c["cardline"]}"/>'
             f'<rect x="{X0}" y="{y0 + 260}" width="{MAXW * p:.1f}" height="18" rx="9" fill="{acc}"/>')
    yy = y0 + 270
    for ln in wrap(v.get("label", ""), "b", 44, MAXW):
        yy += 60; o.append(put(txt(ln, "b", 44, c["fg"], -1)[0], X0, yy, eo(P(t, .6, .5))))
    return "".join(o)


def v_swatches(v, c, acc, t, y0):
    o = []; items = v["items"][:4]; n = len(items); r = 100; gap = (MAXW - 2 * r * n) / max(1, n - 1) if n > 1 else 0
    for k, (hexc, lab) in enumerate(items):
        cx = X0 + r + k * (2 * r + gap); q = back(P(t, 0.15 + 0.3 * k, .5))
        o.append(f'<g transform="translate({cx:.1f} {y0 + r + 10}) scale({q:.3f})"><circle r="{r}" fill="{hexc}" stroke="{c["cardline"]}" stroke-width="3"/></g>')
        el, w = txt(lab, "m", 24, c["fg"], 1)
        o.append(put(el, cx - w / 2, y0 + 2 * r + 70, eo(P(t, .4 + .3 * k, .4))))
    return "".join(o)


def v_receipt(v, c, acc, t, y0):
    rows = v.get("rows", [])[:6]; hh = 150 + 64 * len(rows) + 110
    p = eo(P(t, 0.1, 0.4 + 0.25 * len(rows))); vis = hh * p; x = X0 + 110; w = MAXW - 220
    o = [f'<rect x="{x - 30}" y="{y0 - 14}" width="{w + 60}" height="28" rx="14" fill="{c["fg"]}" opacity=".85"/>',
         f'<clipPath id="rc"><rect x="{x}" y="{y0}" width="{w}" height="{vis:.1f}"/></clipPath><g clip-path="url(#rc)">',
         f'<rect x="{x}" y="{y0}" width="{w}" height="{hh}" fill="#ffffff"/>',
         put(txt(v.get("title", "").upper(), "m", 24, INK, 3)[0], x + 40, y0 + 80)]
    y = y0 + 150
    for lab, val in rows:
        o.append(put(txt(lab, "r", 34, INK)[0], x + 40, y)); el, ww = txt(val, "b", 34, INK); o.append(put(el, x + w - 40 - ww, y)); y += 64
    if v.get("total"):
        o.append(f'<line x1="{x + 40}" y1="{y - 30}" x2="{x + w - 40}" y2="{y - 30}" stroke="{INK}" stroke-dasharray="8 8" stroke-width="2"/>')
        el, ww = txt(v["total"][1], "b", 40, ACC["coral"])
        o.append(put(txt(v["total"][0], "b", 40, INK)[0], x + 40, y + 30) + put(el, x + w - 40 - ww, y + 30))
    o.append("</g>")
    return "".join(o)


def v_cta(v, c, acc, t, y0):
    el, w = txt("krayonmedias.com", "b", 48, "#ffffff", -1)
    bw = w + 120; bx = (W - bw) / 2; by = y0 + 40; bh = 120
    p = back(P(t, 0.1, .5)); click = P(t, 1.35, .35)
    sc = p * (1 - 0.05 * math.sin(math.pi * click))
    o = [f'<g transform="translate({W / 2} {by + bh / 2}) scale({sc:.3f}) translate({-W / 2} {-(by + bh / 2)})">',
         f'<rect x="{bx:.1f}" y="{by}" width="{bw:.1f}" height="{bh}" rx="60" fill="{acc}"/>', put(el, bx + 60, by + 76), "</g>"]
    if click > 0:
        o.append(f'<circle cx="{W / 2 + 120}" cy="{by + bh / 2 + 10}" r="{20 + 220 * eo(click):.1f}" fill="none" stroke="{acc}" stroke-width="5" opacity="{1 - click:.2f}"/>')
    # cursor
    cp = eio(P(t, 0.5, 0.85)); cx = 980 + (W / 2 + 120 - 980) * cp; cy = 1720 + (by + bh / 2 + 10 - 1720) * cp
    o.append(f'<g transform="translate({cx:.1f} {cy:.1f}) scale({1 - 0.12 * math.sin(math.pi * click):.3f})">'
             f'<path d="M 0 0 L 0 58 L 15 44 L 26 70 L 38 65 L 27 40 L 47 40 Z" fill="#ffffff" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/></g>')
    el2, w2 = txt("DM us  ·  hello@krayonmedias.com", "m", 26, c["muted"], 1)
    o.append(put(el2, (W - w2) / 2, by + bh + 90, eo(P(t, 1.8, .5))))
    return "".join(o)


def v_apps(v, c, acc, t, y0):
    """App tiles pop in alive, then each one goes down: greys out, spinner turns, red alert badge pops."""
    items = v["items"][:3]; n = len(items); size = 260
    gap = (MAXW - n * size) / max(1, n - 1) if n > 1 else 0
    o = []
    for k, (g, lab) in enumerate(items):
        pop = back(P(t, 0.1 + 0.22 * k, .5))
        if pop <= 0:
            continue
        down = eo(P(t, 1.2 + 0.3 * k, .45))
        o.append(A.app_tile(k, g, lab, v.get("status", "") if down > 0.5 else "", c, X0 + k * (size + gap), y0 + 40,
                            size, pop=pop, down=down, spin=t * 1.1))
    return "".join(o)


VIS = {"compare": (v_compare, lambda v: 2.4), "bullets": (v_bullets, lambda v: 0.9 + 0.38 * len(v["items"])),
       "chat": (v_chat, lambda v: 0.9 + 1.05 * len(v["items"])), "steps": (v_steps, lambda v: 0.8 + 0.4 * len(v["items"])),
       "stat": (v_stat, lambda v: 1.8), "swatches": (v_swatches, lambda v: 1.0 + 0.3 * len(v["items"])),
       "receipt": (v_receipt, lambda v: 1.0 + 0.25 * len(v.get("rows", []))), "cta": (v_cta, lambda v: 2.4),
       "apps": (v_apps, lambda v: 2.6)}


# ---------- decor ----------
def decor(sid, c, acc, lt):
    rnd = random.Random(sid * 7 + 3); o = []
    spots = [(rnd.uniform(860, 1010), rnd.uniform(1580, 1760)), (rnd.uniform(60, 200), rnd.uniform(1640, 1800)), (rnd.uniform(500, 700), rnd.uniform(1700, 1830))]
    kinds = ["squiggle", "ring", "dots"]; rnd.shuffle(kinds)
    for k, ((x, y), kind) in enumerate(zip(spots, kinds)):
        p = back(P(lt, 0.6 + 0.15 * k, .6)); col = CYCLE[(sid + k) % 4]
        dx = 10 * math.sin(lt * 0.9 + k); dy = 12 * math.cos(lt * 0.7 + k * 2); rot = 8 * math.sin(lt * 0.6 + k)
        if kind == "squiggle":
            d, L = wavy(-60, 0, 120, amp=14, waves=4); g = f'<path d="{d}" fill="none" stroke="{col}" stroke-width="10" stroke-linecap="round"/>'
        elif kind == "ring":
            g = f'<circle r="34" fill="none" stroke="{col}" stroke-width="8"/>'
        else:
            g = "".join(f'<circle cx="{(j % 3) * 26 - 26}" cy="{(j // 3) * 26 - 26}" r="6" fill="{col}"/>' for j in range(9))
        o.append(f'<g transform="translate({x + dx:.1f} {y + dy:.1f}) rotate({rot:.1f}) scale({p:.3f})" opacity=".85">{g}</g>')
    return "".join(o)


# ---------- scenes ----------
def prepare(spec):
    scenes = []
    for i, s in enumerate(spec["slides"]):
        c = theme(spec, i); acc = ACC.get(s.get("accent", "coral"), ACC["coral"])
        h = build_header(s, c, acc)
        v = s.get("visual") or {"type": "cta"}
        fn, vlen = VIS.get(v.get("type"), VIS["cta"])
        tv = 0.95 + 0.1 * h["n"]
        words = sum(len(str(s.get(k, "")).split()) for k in ("line1", "line2", "body"))
        words += sum(len(str(x if isinstance(x, str) else " ".join(map(str, x))).split()) for x in v.get("items", []))
        dur = min(max(tv + vlen(v) + 1.5, words / 5.5 + 1.2, 4.5), 7.5)
        scenes.append(dict(kind="s", s=s, c=c, acc=acc, h=h, v=v, fn=fn, tv=tv, dur=dur, sid=i))
    scenes.append(dict(kind="e", dur=3.6, acc=ACC["coral"], c=A.theme_cols(True), sid=99))
    t = 0
    for sc in scenes:
        sc["t0"] = t; t += sc["dur"]
    return scenes, t


def scene_svg(sc, lt):
    c, acc = sc["c"], sc["acc"]
    o = [f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>']
    dx = 30 * math.sin(lt * 0.4)
    o.append(f'<g transform="translate({dx:.1f} 0)">{A.arcs(c)}</g>')
    if sc["kind"] == "e":
        p = back(P(lt, 0.1, 0.7))
        o.append(f'<g transform="translate(540 1060) scale({p:.3f}) translate(-540 -1060)">{A.logo(True, 190, 960, 700)}</g>')
        d = "M 120 1000 C 260 840 860 830 970 1020 C 1050 1180 740 1275 500 1265 C 250 1255 80 1150 130 1030"
        o.append(draw_on(d, 2400, eio(P(lt, 0.5, 1.0)), acc, 12, ' opacity=".9"'))
        el, w = txt("Colouring ideas into reality.", "b", 54, PAPER)
        q = eo(P(lt, 1.0, .6)); o.append(put(el, (W - w) / 2, 1370 + 30 * (1 - q), q))
        el, w = txt("@KRAYON_MEDIAS  ·  KRAYONMEDIAS.COM", "m", 24, acc, 3)
        o.append(put(el, (W - w) / 2, 1450, eo(P(lt, 1.3, .6))))
        o.append(decor(7, c, acc, lt))
        return "".join(o)
    s = sc["s"]
    o.append(A.logo(c["dark"], X0, 232, 150))
    if s.get("art"):
        p = back(P(lt, 0.35, 0.6)); rot = 5 * math.sin(lt * 1.3)
        o.append(f'<g transform="translate(872 300) rotate({rot:.1f}) scale({0.82 * p:.3f})">{art(s["art"], lt, c, acc)}</g>')
    o.append(header_svg(sc["h"], s, c, acc, lt, sc["sid"]))
    o.append(decor(sc["sid"], c, acc, lt))
    y0 = max(sc["h"]["bottom"], 900)
    o.append(sc["fn"](sc["v"], c, acc, lt - sc["tv"], y0))
    return "".join(o)


WPTS = [(-320 if k % 2 == 0 else 1400, -260 + 330 * k) for k in range(8)]
WSEG = [math.hypot(WPTS[k + 1][0] - WPTS[k][0], WPTS[k + 1][1] - WPTS[k][1]) for k in range(len(WPTS) - 1)]
WL = sum(WSEG)


def wipe(col, a, b):
    """The crayon stroke from distance a to b along the zigzag (cut geometrically: rsvg mis-draws dashes
    on very wide strokes)."""
    if b - a < 1: return ""
    pts, acc = [], 0.0
    for k, L in enumerate(WSEG):
        (x0, y0), (x1, y1) = WPTS[k], WPTS[k + 1]
        s0, s1 = max(a, acc), min(b, acc + L)
        if s1 > s0:
            f0, f1 = (s0 - acc) / L, (s1 - acc) / L
            if not pts: pts.append((x0 + (x1 - x0) * f0, y0 + (y1 - y0) * f0))
            pts.append((x0 + (x1 - x0) * f1, y0 + (y1 - y0) * f1))
        acc += L
    d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="560" stroke-linecap="round" stroke-linejoin="round"/>'


def frame_svg(scenes, t):
    k = max(i for i, sc in enumerate(scenes) if sc["t0"] <= t + 1e-9)
    sc = scenes[k]; lt = t - sc["t0"]
    body = None
    if k + 1 < len(scenes) and t > sc["t0"] + sc["dur"] - TR:       # covering phase over this scene
        p = eio((t - (sc["t0"] + sc["dur"] - TR)) / TR)
        nxt = scenes[k + 1]
        body = scene_svg(sc, lt) + wipe(nxt["acc"], 0, WL * p)
    elif k > 0 and lt < TR:                                         # revealing phase of the new scene
        p = eio(lt / TR)
        body = scene_svg(sc, lt) + wipe(sc["acc"], WL * p, WL)
    else:
        body = scene_svg(sc, lt)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{body}</svg>'


_G = {}
def _init(spec_path):
    _G["scenes"], _G["T"] = prepare(json.load(open(spec_path)))


def _render(args):
    n, path = args
    svg = frame_svg(_G["scenes"], n / FPS)
    subprocess.run(["rsvg-convert", "-o", path], input=svg.encode(), check=True)
    return n


def still(spec_path, t, out):
    _init(spec_path)
    png = out.replace(".jpg", ".png")
    subprocess.run(["rsvg-convert", "-o", png], input=frame_svg(_G["scenes"], t).encode(), check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", png, "-q:v", "2", out], check=True); os.remove(png)


def main(path, silent=False):
    spec = json.load(open(path)); out = os.path.dirname(os.path.abspath(path))
    scenes, T = prepare(spec); n = int(T * FPS)
    tmp = tempfile.mkdtemp()
    with Pool(max(2, os.cpu_count() or 2), initializer=_init, initargs=(path,)) as pool:
        for _ in pool.imap_unordered(_render, [(i, f"{tmp}/{i:05d}.png") for i in range(n)], chunksize=8):
            pass
    # cover: the first scene fully built
    still(path, scenes[0]["dur"] - TR - 0.05, os.path.join(out, "reel-cover.jpg"))
    mp4 = os.path.join(out, "reel.mp4")
    if silent:
        audio = ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
    else:
        import agency_music
        wav = f"{tmp}/music.wav"
        agency_music.write_wav(wav, agency_music.compose(n / FPS, zlib.crc32(spec.get("slug", out).encode()) % 1000))
        audio = ["-i", wav]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/%05d.png", *audio, "-shortest",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", mp4], check=True)
    shutil.rmtree(tmp)
    print(f"{mp4}  ({n / FPS:.1f} s, {'silent' if silent else 'original music'}, {len(scenes) - 1} scenes + end card, motion v2)")


if __name__ == "__main__":
    if "--frames" in sys.argv:
        p = sys.argv[1]; d = os.path.dirname(os.path.abspath(p))
        for tt in sys.argv[sys.argv.index("--frames") + 1].split(","):
            still(p, float(tt), os.path.join(d, f"reel-frame-{tt}.jpg"))
    else:
        main(sys.argv[1], "--silent" in sys.argv)
