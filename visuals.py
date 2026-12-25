#!/usr/bin/env python3
"""Moving picture scenes that play behind the text in Krayon Sports reels (used by render_kinetic.py).

Built-in scenes (drawn in code, no people, no logos, free of any licence):
  stadium   floodlit ground with crowd and camera flashes (football or cricket, by sport)
  goal      the ball flies from the spot into the net and the net bulges
  wicket    the ball hits the stumps and the bails fly
  six       the ball climbs out of the ground into the stand
  trophy    gold cup in spotlights with confetti
  race      night track at speed behind an open-wheel car
  medal     gold medal swinging on its ribbon
  coins     gold coin stacks growing
  chess     pieces drop onto a board in spotlight, then a pawn advances
Or a real clip / photo: "media": "media/<file>.mp4|jpg|png" on the slide (generic footage only, see RUNBOOK).

Test every scene as one contact sheet:  python3 visuals.py /tmp/visuals.jpg
"""
import math, os, subprocess, sys
import cairocffi as cairo
import cv2
import numpy as np

W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = ("stadium", "goal", "wicket", "six", "trophy", "race", "medal", "coins", "chess")
# seconds of pure picture before the text comes in
LEAD = {"stadium": 0.5, "goal": 1.15, "wicket": 1.15, "six": 1.2, "trophy": 0.7, "race": 0.6, "medal": 0.6, "coins": 0.7, "chess": 0.9}


def defaults(sport, slides):
    """A sensible scene for each slide when the spec does not name one."""
    order = {"football": ["goal", "stadium"], "cricket": ["wicket", "stadium", "six"],
             "f1": ["race"], "motorsport": ["race"], "business": ["coins", "stadium"]}.get(sport, ["medal", "stadium"])
    return [order[i % len(order)] for i in range(len(slides))]


# moment of impact in each scene (thud + crowd swell in the soundtrack)
IMPACT = {"goal": 0.92, "wicket": 0.92, "six": 1.6}


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def eo(p):
    return 1 - (1 - clamp(p)) ** 3


# ---------------- cairo helpers ----------------
def ctx_of(arr):
    s = cairo.ImageSurface.create_for_data(arr.reshape(-1).data, cairo.FORMAT_ARGB32, W, H, W * 4)
    return cairo.Context(s)


def blank(col=(0, 0, 0)):
    a = np.zeros((H, W, 4), np.uint8)
    a[..., 0], a[..., 1], a[..., 2], a[..., 3] = col[2], col[1], col[0], 255
    return a


def lin(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, c in stops:
        g.add_color_stop_rgba(o, *c) if len(c) == 4 else g.add_color_stop_rgb(o, *c)
    return g


def poly(c, pts, close=True):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    if close:
        c.close_path()


def glow(c, x, y, r, col, a=1.0):
    if a <= 0 or r <= 0:
        return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a)
    g.add_color_stop_rgba(0.25, *col, a * 0.4)
    g.add_color_stop_rgba(1, *col, 0)
    c.save()
    c.set_operator(cairo.OPERATOR_ADD)
    c.set_source(g)
    c.arc(x, y, r, 0, 7)
    c.fill()
    c.restore()


def beam(c, x, y, ang, length, spread, col, a):
    pts = [(x, y)]
    for s in (-spread, spread):
        pts.append((x + length * math.cos(ang + s), y + length * math.sin(ang + s)))
    c.save()
    c.set_operator(cairo.OPERATOR_ADD)
    ex, ey = x + length * math.cos(ang), y + length * math.sin(ang)
    c.set_source(lin(x, y, ex, ey, [(0, (*col, a)), (1, (*col, 0))]))
    poly(c, pts)
    c.fill()
    c.restore()


def grain(a, amt=5, seed=3):
    """Breaks up banding in dark gradients."""
    n = np.random.default_rng(seed).integers(-amt, amt + 1, (H, W, 1), np.int16)
    a[..., :3] = np.clip(a[..., :3].astype(np.int16) + n, 0, 255).astype(np.uint8)
    return a


# ---------------- 3D balls (ray-shaded sprites, pre-rendered through one turn) ----------------
_balls = {}


def ball_frames(kind, size=380, n=36):
    if (kind, size) in _balls:
        return _balls[(kind, size)]
    v = np.linspace(-1.02, 1.02, size)
    x, y = np.meshgrid(v, v)
    r2 = x * x + y * y
    z = np.sqrt(np.clip(1 - r2, 0, 1))
    P = np.stack([x, y, z], -1)
    light = np.array([-0.45, -0.7, 0.55]); light /= np.linalg.norm(light)
    lam = np.clip(P @ light, 0, 1)
    spec = np.clip(P @ ((light + [0, 0, 1]) / np.linalg.norm(light + [0, 0, 1])), 0, 1) ** 40
    alpha = np.clip((1 - np.sqrt(r2)) * size / 2.04 + 0.5, 0, 1)
    phi = (1 + 5 ** .5) / 2
    ico = np.array([(0, s1, s2 * phi) for s1 in (1, -1) for s2 in (1, -1)])
    ico = np.concatenate([ico, ico[:, [2, 0, 1]], ico[:, [1, 2, 0]]]) / math.sqrt(1 + phi * phi)
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        ca, sa = math.cos(a), math.sin(a)
        Rx = np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])
        t = 0.5
        Rz = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]])
        Q = P @ (Rz @ Rx)
        if kind == "football":
            d = np.sort(Q @ ico.T, -1)
            near, sec, third = d[..., -1], d[..., -2], d[..., -3]
            pent = np.clip((near + 0.32 * (near - sec) - 0.955) * 60, 0, 1)
            seam = np.clip(1 - np.abs(sec - third) * 26, 0, 1) * (1 - pent) * (near < 0.93)
            col = np.array([0.96, 0.96, 0.98]) * (1 - pent[..., None]) + np.array([0.07, 0.07, 0.10]) * pent[..., None]
            col = col * (1 - 0.55 * seam[..., None])
            amb, gl = 0.34, 0.22
        else:
            q = Q[..., 0]
            col = np.ones(Q.shape) * np.array([0.74, 0.07, 0.08])
            band = np.clip((0.15 - np.abs(q)) * 60, 0, 1)
            col = col * (1 - 0.25 * band[..., None])
            ang = np.arctan2(Q[..., 1], Q[..., 2])
            for off in (-0.11, -0.055, 0.055, 0.11):
                st = np.clip((0.017 - np.abs(q - off)) * 90, 0, 1) * (np.sin(ang * 46 + off * 60) > -0.35)
                col = col * (1 - st[..., None]) + np.array([0.95, 0.9, 0.82]) * st[..., None]
            groove = np.clip((0.008 - np.abs(q)) * 160, 0, 1)
            col = col * (1 - 0.6 * groove[..., None])
            amb, gl = 0.25, 0.5
        rim = (1 - z) ** 3 * 0.25
        c = col * (amb + 0.85 * lam)[..., None] + (gl * spec)[..., None] + rim[..., None] * np.array([1, 0.45, 0.3])
        c = np.clip(c, 0, 1) * alpha[..., None]
        bgra = np.dstack([c[..., 2], c[..., 1], c[..., 0], alpha])
        out.append((bgra * 255).astype(np.uint8).copy())
    surf = [cairo.ImageSurface.create_for_data(f.reshape(-1).data, cairo.FORMAT_ARGB32, size, size, size * 4) for f in out]
    _balls[(kind, size)] = (surf, out, size)
    return _balls[(kind, size)]


def draw_ball(c, kind, x, y, d, turn, a=1.0):
    surf, _, size = ball_frames(kind)
    s = surf[int(turn * len(surf)) % len(surf)]
    c.save()
    c.translate(x - d / 2, y - d / 2)
    c.scale(d / size, d / size)
    c.set_source_surface(s, 0, 0)
    c.get_source().set_filter(cairo.FILTER_GOOD)
    c.paint_with_alpha(a)
    c.restore()


def ball_shadow(c, x, y, d, a=0.45):
    c.save()
    c.translate(x, y); c.scale(1, 0.22)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, d * 0.62)
    g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.arc(0, 0, d * 0.62, 0, 7); c.fill()
    c.restore()


def trail(c, pts, col=(1, 0.42, 0.25)):
    """pts: newest first [(x, y, width)]"""
    c.save()
    c.set_operator(cairo.OPERATOR_ADD)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(len(pts) - 1):
        (x0, y0, w0), (x1, y1, _) = pts[i], pts[i + 1]
        k = 1 - i / len(pts)
        c.set_source_rgba(*col, 0.16 * k)
        c.set_line_width(max(1, w0 * 0.8 * k))
        c.move_to(x0, y0); c.line_to(x1, y1); c.stroke()
    c.restore()


# ---------------- the ground ----------------
def ground(kind, seed=5, horizon=1010):
    """Static floodlit stadium. kind: football | cricket. Returns (BGRA array, crowd points)."""
    a = blank()
    c = ctx_of(a)
    c.set_source(lin(0, 0, 0, horizon, [(0, (.02, .03, .08)), (.55, (.05, .08, .19)), (1, (.12, .17, .32))]))
    c.paint()
    rng = np.random.default_rng(seed)
    curve = lambda x, y, k: y - k * ((x - 540) / 540) ** 2
    crowd = []
    # two tiers, back one first
    for top, bot, kt, kb, lum in ((470, 690, 150, 95, 0.6), (715, 950, 100, 30, 0.95)):
        xs = np.linspace(-20, W + 20, 60)
        pts = [(x, curve(x, top, kt)) for x in xs] + [(x, curve(x, bot, kb)) for x in xs[::-1]]
        c.set_source(lin(0, top - kt, 0, bot, [(0, (.03, .04, .09)), (1, (.09, .11, .2))]))
        poly(c, pts); c.fill()
        rows = int((bot - top) / 11)
        for r in range(rows):
            f = (r + .5) / rows
            y0, k = top + (bot - top) * f, kt + (kb - kt) * f
            step = 8.5 + 3 * f
            for x in np.arange(-10, W + 10, step):
                if rng.random() < 0.12 or abs((x - 540) % 216 - 108) < 5:   # empty seats and aisles
                    continue
                xx = x + rng.normal(0, 1.4); yy = curve(xx, y0, k) + rng.normal(0, 1.4)
                pick = rng.random()
                base = ((.93, .5, .3) if pick < .22 else (.45, .55, .95) if pick < .42 else
                        (.95, .93, .9) if pick < .62 else (.5, .42, .4))
                b = lum * rng.uniform(.25, .85)
                c.set_source_rgb(*[v * b for v in base])
                c.arc(xx, yy, 3.0 + 1.3 * f, 0, 7); c.fill()
                crowd.append((xx, yy))
        # front rail
        c.set_source_rgba(.75, .8, 1, .35); c.set_line_width(3)
        poly(c, [(x, curve(x, bot, kb)) for x in xs], False); c.stroke()
    # roof
    xs = np.linspace(-20, W + 20, 60)
    pts = [(x, curve(x, 455, 160)) for x in xs] + [(x, curve(x, 395, 190)) for x in xs[::-1]]
    c.set_source(lin(0, 220, 0, 460, [(0, (.16, .19, .3)), (1, (.05, .06, .12))])); poly(c, pts); c.fill()
    for x in np.linspace(60, 1020, 17):
        y = curve(x, 452, 160)
        glow(c, x, y, 60, (.8, .88, 1), .8)
        c.set_source_rgb(1, 1, 1); c.rectangle(x - 15, y - 4, 30, 7); c.fill()
    # light towers
    for x, s in ((120, 1), (960, -1)):
        c.set_source_rgb(.09, .11, .18); c.rectangle(x - 7, 190, 14, 120); c.fill()
        for i in range(4):
            for j in range(3):
                lx, ly = x - 60 + i * 40, 120 + j * 34
                glow(c, lx, ly, 90, (.75, .86, 1), .5)
                c.set_source_rgb(1, 1, 1); c.arc(lx, ly, 11, 0, 7); c.fill()
        beam(c, x, 150, math.pi / 2 - s * .42, 1300, .2, (.55, .7, 1), .20)
    # LED boards
    yb = 955
    c.set_source(lin(0, 0, W, 0, [(0, (.35, .13, .75)), (.5, (.95, .3, .18)), (1, (.35, .13, .75))]))
    c.rectangle(0, yb, W, horizon - yb); c.fill()
    c.select_font_face("Liberation Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(33); c.set_source_rgb(1, 1, 1)
    for x in (-150, 215, 580, 945):
        c.move_to(x, yb + 39); c.show_text("KRAYON SPORTS")
    # pitch
    c.set_source(lin(0, horizon, 0, H, [(0, (.10, .40, .19)), (.4, (.08, .34, .16)), (1, (.03, .15, .08))]))
    c.rectangle(0, horizon, W, H - horizon); c.fill()
    vx, vy = 540, 700
    at = lambda u, y: vx + u * (y - vy) / (H - vy)
    for i in range(-14, 14, 2):
        poly(c, [(at(i * 230, horizon), horizon), (at((i + 1) * 230, horizon), horizon), (at((i + 1) * 230, H), H), (at(i * 230, H), H)])
        c.set_source_rgba(.5, 1, .55, .09); c.fill()
    if kind == "football":
        c.set_source_rgba(1, 1, 1, .85)
        c.set_line_width(7); c.move_to(0, 1016); c.line_to(W, 1016); c.stroke()
        c.set_line_width(7); poly(c, [(at(-1150, 1018), 1018), (at(-1150, 1180), 1180), (at(1150, 1180), 1180), (at(1150, 1018), 1018)], False); c.stroke()
        c.save(); c.translate(540, 1690); c.scale(1, .28); c.arc(0, 0, 24, 0, 7); c.fill(); c.restore()
        c.set_line_width(9); poly(c, [(at(-2300, 1800), 1800), (at(2300, 1800), 1800)], False); c.stroke()
    else:
        poly(c, [(at(-230, 1090), 1090), (at(230, 1090), 1090), (at(420, H), H), (at(-420, H), H)])
        c.set_source(lin(0, 1090, 0, H, [(0, (.72, .60, .42)), (1, (.40, .31, .2))])); c.fill()
        c.set_source_rgba(1, 1, 1, .8)
        for y, w, lw in ((1130, 330, 4), (1165, 430, 5), (1700, 560, 10)):
            c.set_line_width(lw); c.move_to(at(-w, y), y); c.line_to(at(w, y), y); c.stroke()
    grain(a)
    return a, np.array(crowd)


def small_stumps(c, x=540, y=1136, h=74):
    for dx in (-13, 0, 13):
        c.set_source_rgb(.96, .84, .6); c.rectangle(x + dx - 3, y - h, 6, h); c.fill()
    c.set_source_rgb(1, .4, .25); c.rectangle(x - 18, y - h - 4, 36, 5); c.fill()


class Visual:
    def __init__(self, name, sport="football", dur=6.0):
        self.name, self.sport, self.dur = name, sport, dur
        self.rng = np.random.default_rng(17)
        self.kind = "cricket" if sport == "cricket" else "football"
        self.lead = LEAD.get(name, .5)
        self.zoom = (1.0, 1.10)
        self.focus = (540, 960)
        r = self.rng
        self.crowd = None
        if name in ("stadium", "goal", "wicket", "six"):
            k = "football" if name == "goal" else "cricket" if name in ("wicket", "six") else self.kind
            self.kind = k
            self.base, self.crowd = ground(k)
            if name in ("goal", "wicket"):          # shallow focus: soft stands, sharp subject
                s = cv2.GaussianBlur(cv2.resize(self.base, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), 2.6 if name == "goal" else 5)
                s = cv2.resize(s, (W, H), interpolation=cv2.INTER_CUBIC)
                keep = 1005 if name == "goal" else H
                self.base[:keep] = s[:keep]
            if name == "goal":
                self.focus = (700, 800)
            self.flash = [(r.uniform(0, dur), *self.crowd[r.integers(len(self.crowd))]) for _ in range(int(dur * 9))]
        elif name == "trophy":
            self.base = self._stage((.10, .05, .16), (.34, .13, .10))
        elif name == "medal":
            self.base = self._stage((.04, .07, .16), (.35, .16, .06))
        elif name == "coins":
            self.base = self._stage((.09, .07, .04), (.36, .24, .06))
        elif name == "race":
            self.base = self._night()
        elif name == "chess":
            self.base = self._stage((.05, .05, .13), (.30, .12, .08))
        else:
            raise ValueError(f"unknown visual '{name}' (use one of {', '.join(SCENES)})")
        self.conf = [(r.uniform(-60, W + 60), r.uniform(-H, 0), r.uniform(260, 520), r.uniform(0, 6.3), r.uniform(2, 7),
                      [(1, .33, .21), (.49, .23, .93), (.18, .36, 1), (1, .82, .3), (1, 1, 1)][r.integers(5)], r.uniform(9, 20))
                     for _ in range(150)]

    # ---- static backdrops ----
    def _stage(self, top, low):
        a = blank(); c = ctx_of(a)
        c.set_source(lin(0, 0, 0, H, [(0, tuple(v * .4 for v in top)), (.55, top), (.78, low), (1, (.03, .02, .03))])); c.paint()
        glow(c, 540, 900, 900, low, .9)
        c.save(); c.translate(540, 1480); c.scale(1, .2)
        g = cairo.RadialGradient(0, 0, 50, 0, 0, 760)
        g.add_color_stop_rgba(0, 1, .85, .6, .5); g.add_color_stop_rgba(1, 1, .5, .3, 0)
        c.set_source(g); c.arc(0, 0, 760, 0, 7); c.fill(); c.restore()
        return grain(a)

    def _night(self):
        a = blank(); c = ctx_of(a)
        c.set_source(lin(0, 0, 0, 900, [(0, (.02, .02, .07)), (.7, (.10, .06, .22)), (1, (.55, .2, .2))])); c.paint()
        r = np.random.default_rng(4)
        for side in (0, 1):                                # grandstands
            pts = [(0, 520), (430, 850), (430, 900), (0, 1010)]
            if side:
                pts = [(W - x, y) for x, y in pts]
            poly(c, pts); c.set_source_rgb(.06, .06, .13); c.fill()
            for _ in range(2600):
                u = r.random() ** .7; x = 430 * (1 - u)
                y0, y1 = 850 - 330 * u, 900 + 110 * u
                y = r.uniform(y0 + 8, y1 - 14); b = r.uniform(.2, .8)
                col = [(1, .5, .3), (.5, .6, 1), (1, 1, 1)][r.integers(3)]
                c.set_source_rgb(*[v * b for v in col]); c.arc(W - x if side else x, y, 1.2 + 2.4 * u, 0, 7); c.fill()
        c.set_source_rgb(.09, .09, .11); c.rectangle(0, 898, W, H); c.fill()
        return grain(a)

    # ---- one frame ----
    def frame(self, t):
        p = clamp(t / max(.1, self.dur))
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * p
        if self.name == "goal":
            z += .05 * eo((t - .35) / .7)
        shake = 0
        if self.name in ("goal", "wicket"):
            k = t - .92
            shake = 14 * math.exp(-k * 7) * math.sin(k * 60) if k > 0 else 0
        fx, fy = self.focus
        tx, ty = fx - fx * z + shake, fy - fy * z + shake * .6
        # reflect at the edges so a shake never shows a black border
        a = cv2.warpAffine(self.base, np.float32([[z, 0, tx], [0, z, ty]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        c = ctx_of(a)
        c.translate(tx, ty); c.scale(z, z)
        getattr(self, "_" + self.name)(c, t)
        return a

    def _flashes(self, c, t, boost=1.0):
        for ft, x, y in self.flash:
            d = t - ft
            if 0 <= d < .16:
                k = 1 - d / .16
                glow(c, x, y, 52 * boost, (.9, .95, 1), k)
                c.set_source_rgba(1, 1, 1, k); c.arc(x, y, 4, 0, 7); c.fill()

    def _beams(self, c, t, col=(1, .8, .6), n=5, a=.20):
        for i in range(n):
            x = 540 + (i - (n - 1) / 2) * 230
            beam(c, x, -40, math.pi / 2 + .32 * math.sin(t * .9 + i * 1.7) - (x - 540) / 2600, 1700, .085, col, a)

    def _confetti(self, c, t, start=0.0):
        t = t - start
        if t <= 0:
            return
        for x, y, v, ph, sp, col, s in self.conf:
            yy = (y + v * t * 1.5 + 700) % (H + 700) - 60
            xx = x + 34 * math.sin(t * 1.6 + ph)
            c.save(); c.translate(xx, yy); c.rotate(ph + t * sp * .6); c.scale(1, .25 + .75 * abs(math.cos(t * sp + ph)))
            c.set_source_rgba(*col, .92); c.rectangle(-s / 2, -s * .35, s, s * .7); c.fill(); c.restore()

    # ---- scenes ----
    def _stadium(self, c, t):
        self._flashes(c, t)
        if self.kind == "cricket":
            small_stumps(c)
            ball_shadow(c, 540, 1640, 250); x = 540
        else:
            x = 540
            ball_shadow(c, x, 1692, 260)
        roll = eo(t / 1.6)
        draw_ball(c, self.kind, x, 1575, 250, .1 + roll * .45 + t * .015)

    def _goal(self, c, t):
        self._flashes(c, t, 1.3)
        hit, start = .92, .35
        L, R_, T, B = 95, 985, 560, 1016          # goal mouth
        bl, br, bt, bb = 165, 915, 625, 975       # back net
        ix, iy = 775, 705
        k = t - hit
        push = (math.exp(-k * 2.6) * math.cos(k * 9) * .55 + .45 * math.exp(-k * 1.2)) if k > 0 else 0

        def net(x, y):
            dx, dy = x - ix, y - iy
            g = math.exp(-(dx * dx + dy * dy) / (2 * 120 ** 2)) * push
            return x + dx * .75 * g + 26 * g, y + dy * .75 * g - 34 * g
        c.set_line_width(2.2); c.set_source_rgba(.92, .95, 1, .5)
        nx, ny = 26, 13
        for i in range(nx + 1):
            x = bl + (br - bl) * i / nx
            poly(c, [net(x, bt + (bb - bt) * j / 24) for j in range(25)], False)
        for j in range(ny + 1):
            y = bt + (bb - bt) * j / ny
            poly(c, [net(bl + (br - bl) * i / 40, y) for i in range(41)], False)
        for i in range(nx + 1):                     # roof of the net
            f = i / nx
            c.move_to(L + (R_ - L) * f, T); c.line_to(*net(bl + (br - bl) * f, bt))
        for j in range(ny + 1):                     # sides
            f = j / ny
            c.move_to(L, T + (B - T) * f); c.line_to(*net(bl, bt + (bb - bt) * f))
            c.move_to(R_, T + (B - T) * f); c.line_to(*net(br, bt + (bb - bt) * f))
        for f in (.25, .5, .75):
            c.move_to(L + (bl - L) * f, T + (bt - T) * f); c.line_to(R_ + (br - R_) * f, T + (bt - T) * f)
            c.move_to(L + (bl - L) * f, T + (bt - T) * f); c.line_to(L + (bl - L) * f, B + (bb - B) * f)
            c.move_to(R_ + (br - R_) * f, T + (bt - T) * f); c.line_to(R_ + (br - R_) * f, B + (bb - B) * f)
        c.stroke()

        def at(tt):
            p = clamp((tt - start) / (hit - start))
            q = p ** .8
            return 540 + (ix - 540) * p ** 1.25, 1590 + (iy - 1590) * q, 300 + (92 - 300) * q
        if t < hit:
            x, y, d = at(t)
            if t <= start:
                ball_shadow(c, 540, 1722, 300)
            else:
                ball_shadow(c, x, 1722 - 640 * (t - start) / (hit - start), d, .3)
                trail(c, [at(t - i * .012) for i in range(14)])
            draw_ball(c, "football", x, y, d, .1 + max(0, t - start) * 2.4)
        else:
            fall = max(0, k - .16)
            y = iy + 900 * fall * fall
            fl = 945
            if y > fl:
                tb = fall - math.sqrt((fl - iy) / 900)
                y = fl - abs(math.sin(min(tb, .9) * 6.0)) * 60 * math.exp(-tb * 4)
            x = ix + 24 * math.exp(-k * 3) + 20 * min(k, 1)
            draw_ball(c, "football", x, y, 88, .5 + min(k, 1.2) * .5)
            glow(c, ix, iy, 420, (1, .9, .8), .8 * math.exp(-k * 9))
        # frame in front
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        for lw, col in ((22, (.62, .66, .75)), (15, (1, 1, 1))):
            c.set_line_width(lw); c.set_source_rgb(*col)
            c.move_to(L, B); c.line_to(L, T); c.line_to(R_, T); c.line_to(R_, B); c.stroke()

    def _wicket(self, c, t):
        hit = .92
        k = max(0, t - hit)
        slow = .10 * (1 - math.exp(-k * 16)) + .42 * k                # speed ramp: snap, then slow motion
        base, h, w = 1650, 760, 46
        self._flashes(c, t, 1.4)
        ball_shadow(c, 540, base + 6, 560, .6)

        def stump(x, ang, ox=0, oy=0):
            c.save(); c.translate(x + ox, base + oy); c.rotate(ang)
            c.set_source(lin(-w / 2, 0, w / 2, 0, [(0, (.55, .38, .2)), (.35, (1, .88, .62)), (.6, (.93, .74, .46)), (1, (.42, .27, .13))]))
            c.move_to(-w / 2, 0); c.line_to(-w / 2, -h + 14); c.arc(0, -h + 14, w / 2, math.pi, 0); c.line_to(w / 2, 0); c.close_path(); c.fill()
            c.set_source(lin(-w / 2, 0, w / 2, 0, [(0, (.5, .12, .05)), (.4, (1, .42, .26)), (1, (.45, .1, .05))]))
            c.rectangle(-w / 2, -h + 90, w, 78); c.fill()
            c.restore()
        s = slow
        stump(410, -.22 * min(1, s * 2.4), -46 * s)
        stump(670, .30 * min(1, s * 2.4), 60 * s)
        stump(540, .95 * min(1.3, s * 2.0), 60 * s, -430 * s + 420 * s * s)
        for x0, vx, vr in ((475, -330, -5), (605, 390, 6)):            # lit bails
            x = x0 + vx * s; y = base - h - 6 - 900 * s + 700 * s * s
            c.save(); c.translate(x, y); c.rotate(vr * s)
            if k > 0:
                glow(c, 0, 0, 230, (1, .3, .15), .85)
            c.set_source_rgb(*((1, .85, .75) if k > 0 else (.95, .8, .55)))
            c.rectangle(-62, -11, 124, 22); c.fill()
            c.set_source_rgb(1, .3, .18) if k > 0 else c.set_source_rgb(.8, .6, .35)
            c.rectangle(-40, -15, 80, 30); c.fill(); c.restore()

        def at(tt):
            p = clamp((tt - .25) / (hit - .25))
            return -140 + 640 * p, 1330 - 210 * p - 120 * math.sin(math.pi * p), 150 + 60 * p
        if t < hit:
            x, y, d = at(t)
            trail(c, [at(t - i * .012) for i in range(14)], (1, .25, .2))
            draw_ball(c, "cricket", x, y, d, t * 2.2)
        else:
            glow(c, 520, 1120, 620, (1, .8, .6), .9 * math.exp(-k * 9))
            r = np.random.default_rng(2)
            for _ in range(34):                                       # splinters and dust
                an, v, z = r.uniform(-3.0, .4), r.uniform(200, 900), r.uniform(3, 9)
                c.set_source_rgba(1, .85, .6, clamp(1 - s * .9))
                c.arc(530 + math.cos(an) * v * s * 1.3, 1120 + math.sin(an) * v * s * 1.3 + 500 * s * s, z, 0, 7); c.fill()
            draw_ball(c, "cricket", 520 + 330 * s, 1120 - 60 * s + 520 * s * s, 210, .3 + s * .8)

    def _six(self, c, t):
        self._flashes(c, t, 1.2)
        small_stumps(c)

        def at(tt):
            p = clamp((tt - .1) / 1.5)
            return 420 + 420 * p, 1560 - 1950 * p + 1080 * p * p, 330 * (1 - p) ** 1.4 + 34
        x, y, d = at(t)
        if t < 1.6:
            trail(c, [at(t - i * .016) for i in range(18)])
            draw_ball(c, "cricket", x, y, d, t * 1.6)
        else:
            k = t - 1.6
            glow(c, *at(9)[:2], 300, (1, .8, .5), math.exp(-k * 4))
            self._confetti(c, t, 1.6)

    def _trophy(self, c, t):
        self._beams(c, t)
        glow(c, 540, 900, 640, (1, .6, .25), .38 + .05 * math.sin(t * 2))
        c.save(); c.translate(540, 0)
        gold = lin(-260, 0, 260, 0, [(0, (.45, .25, .05)), (.22, (1, .82, .36)), (.38, (1, .97, .78)), (.55, (.93, .66, .2)), (.8, (.6, .35, .08)), (1, (.98, .74, .32))])
        for s in (-1, 1):                                             # handles
            c.set_line_width(34); c.set_source(gold); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(s * 205, 690); c.curve_to(s * 400, 640, s * 390, 960, s * 130, 985); c.stroke()

        def cup():
            c.move_to(-240, 610); c.curve_to(-235, 860, -170, 1010, -46, 1060)
            c.curve_to(-26, 1120, -30, 1190, -96, 1250); c.line_to(96, 1250)
            c.curve_to(30, 1190, 26, 1120, 46, 1060); c.curve_to(170, 1010, 235, 860, 240, 610); c.close_path()
        cup(); c.set_source(gold); c.fill_preserve()
        c.set_source(lin(0, 610, 0, 1250, [(0, (1, 1, 1, .12)), (.6, (0, 0, 0, .05)), (.75, (0, 0, 0, .38)), (1, (0, 0, 0, .1))])); c.fill()
        c.save(); cup(); c.clip()                                      # sweeping shine
        x = -420 + ((t * .55) % 1.4) * 760
        c.set_source(lin(x, 0, x + 150, 40, [(0, (1, 1, 1, 0)), (.5, (1, 1, 1, .7)), (1, (1, 1, 1, 0))])); c.rectangle(-300, 600, 600, 660); c.fill(); c.restore()
        c.save(); c.translate(0, 610); c.scale(1, .16)
        c.arc(0, 0, 246, 0, 7); c.set_source_rgb(1, .9, .58); c.fill()
        c.arc(0, 8, 220, 0, 7); c.set_source_rgb(.36, .2, .05); c.fill(); c.restore()
        c.set_source(gold); c.rectangle(-130, 1250, 260, 40); c.fill()
        c.set_source(lin(-190, 0, 190, 0, [(0, (.05, .04, .05)), (.35, (.32, .28, .3)), (1, (.05, .04, .05))]))
        poly(c, [(-160, 1290), (160, 1290), (195, 1470), (-195, 1470)]); c.fill()
        c.set_source(gold); c.rectangle(-95, 1345, 190, 62); c.fill()
        c.restore()
        self._confetti(c, t)

    def _medal(self, c, t):
        self._beams(c, t, (.6, .75, 1))
        ang = .30 * math.exp(-t * .45) * math.cos(t * 2.6)
        c.save(); c.translate(540, -60); c.rotate(ang)
        for x0, x1, col in ((-250, 0, (1, .45, .2)), (250, 0, (.9, .3, .16))):
            poly(c, [(x0 - 62, 0), (x0 + 62, 0), (x1 + 48, 900), (x1 - 48, 900)]); c.set_source_rgb(*col); c.fill()
            poly(c, [(x0 - 20, 0), (x0 + 20, 0), (x1 + 15, 900), (x1 - 15, 900)]); c.set_source_rgb(1, .95, .9); c.fill()
        glow(c, 0, 1130, 560, (1, .65, .25), .45)
        for r, st in ((262, [(0, (1, .9, .55)), (.5, (.8, .5, .12)), (1, (1, .82, .4))]), (226, [(0, (.72, .43, .1)), (.5, (1, .86, .46)), (1, (.78, .48, .12))])):
            c.set_source(lin(-r, 1130 - r, r, 1130 + r, st)); c.arc(0, 1130, r, 0, 7); c.fill()
        pts = [((150 if i % 2 == 0 else 64) * math.cos(-math.pi / 2 + i * math.pi / 5), 1130 + (150 if i % 2 == 0 else 64) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
        poly(c, pts); c.set_source(lin(-120, 1000, 120, 1260, [(0, (1, .97, .8)), (1, (.85, .55, .15))])); c.fill()
        c.arc(0, 1130, 262, 0, 7); c.clip()
        x = -500 + ((t * .5) % 1.5) * 760
        c.set_source(lin(x, 900, x + 170, 980, [(0, (1, 1, 1, 0)), (.5, (1, 1, 1, .6)), (1, (1, 1, 1, 0))])); c.paint()
        c.restore()

    def _coins(self, c, t):
        self._beams(c, t, (1, .85, .45), 4, .15)
        for i, (x, n) in enumerate(((190, 7), (423, 11), (657, 16), (890, 23))):
            for j in range(n):
                p = (t - .05 - i * .10 - j * .035) / .3
                if p <= 0:
                    break
                y = 1560 - j * 40 - 500 * (1 - eo(p))
                a = clamp(p * 3)
                for dy, st in ((0, [(0, (.42, .24, .04)), (.3, (1, .84, .4)), (.6, (.86, .57, .14)), (1, (.4, .22, .03))]),):
                    c.set_source(lin(x - 98, 0, x + 98, 0, [(o, (*col, a)) for o, col in st]))
                    c.save(); c.translate(x, y); c.scale(1, .3); c.arc(0, 0, 98, 0, math.pi); c.restore()
                    c.line_to(x - 98, y - 32); c.save(); c.translate(x, y - 32); c.scale(1, .3); c.arc_negative(0, 0, 98, math.pi, 0); c.restore(); c.close_path(); c.fill()
                c.save(); c.translate(x, y - 32); c.scale(1, .3)
                c.arc(0, 0, 98, 0, 7); c.set_source_rgba(1, .88, .48, a); c.fill()
                c.arc(0, 0, 74, 0, 7); c.set_source_rgba(.88, .62, .2, a); c.fill(); c.restore()

    # ---- chess: board in perspective, pieces drop in, a pawn steps forward ----
    @staticmethod
    def _bpt(u, v):
        """board coords (u: -4..4 across, v: 0 near .. 8 far) -> screen"""
        z = 1 + v * .13
        return 540 + u * 128 / z, 560 + 1180 / z

    def _piece(self, c, u, v, kind, white, drop=1.0, a=1.0):
        x, y = self._bpt(u, v)
        k = 1 / (1 + v * .13)
        y -= 700 * (1 - eo(drop))
        a *= clamp(drop * 2.5)
        if a <= 0:
            return
        s = 1.85 * k
        body = (.96, .92, .84) if white else (.13, .12, .15)
        rim = (1, .75, .45) if not white else (.75, .62, .45)
        c.save(); c.translate(x, y); c.scale(s, s)
        c.save(); c.translate(0, 0); c.scale(1, .3); c.arc(0, 0, 50, 0, 7); c.restore()
        c.set_source_rgba(0, 0, 0, .45 * a); c.fill()
        def shape():
            c.save(); c.translate(0, -8); c.scale(1, .32); c.arc(0, 0, 46, 0, 7); c.restore()
            if kind == "pawn":
                poly(c, [(-44, -8), (44, -8), (30, -26), (17, -40), (12, -86), (-12, -86), (-17, -40), (-30, -26)])
                c.new_sub_path(); c.arc(0, -104, 27, 0, 7)
            else:                                   # king
                poly(c, [(-50, -8), (50, -8), (34, -30), (20, -48), (15, -128), (30, -146), (-30, -146), (-15, -128), (-20, -48), (-34, -30)])
                c.new_sub_path(); c.rectangle(-7, -200, 14, 52); c.new_sub_path(); c.rectangle(-22, -186, 44, 13)
        shape()
        c.set_source(lin(-50, 0, 50, 0, [(0, (*[v * .55 for v in body], a)), (.35, (*body, a)), (.8, (*[v * .8 for v in body], a)), (1, (*rim, a))]))
        c.fill()
        c.restore()

    def _chess(self, c, t):
        self._beams(c, t, (1, .85, .65), 3, .14)
        for i in range(8):                                             # board squares
            for j in range(8):
                pts = [self._bpt(i - 4, j), self._bpt(i - 3, j), self._bpt(i - 3, j + 1), self._bpt(i - 4, j + 1)]
                poly(c, pts)
                light = (i + j) % 2
                fade = 1 - j * .06
                c.set_source_rgb(*([.86 * fade, .78 * fade, .64 * fade] if light else [.30 * fade, .19 * fade, .12 * fade])); c.fill()
        poly(c, [self._bpt(-4, 0), self._bpt(4, 0), (self._bpt(4, 0)[0], self._bpt(4, 0)[1] + 34), (self._bpt(-4, 0)[0], self._bpt(-4, 0)[1] + 34)])
        c.set_source_rgb(.16, .09, .05); c.fill()
        glow(c, 540, 1500, 620, (1, .7, .4), .25)
        # pawn advance: highlight two squares, then slide
        mv = eo((t - 1.35) / .55)
        if t > 1.1:
            ha = clamp((t - 1.1) / .3) * .5
            for vv in (2, 3):
                pts = [self._bpt(.0, vv), self._bpt(1, vv), self._bpt(1, vv + 1), self._bpt(0, vv + 1)]
                poly(c, pts); c.set_source_rgba(1, .55, .25, ha); c.fill()
        pieces = [  # u, v, kind, white, drop start
            (-3.5, 6.5, "pawn", False, .30), (-1.5, 6.5, "pawn", False, .38), (2.5, 6.5, "pawn", False, .46),
            (-.5, 7.5, "king", False, .54), (-2.5, 1.5, "pawn", True, .10), (2.5, 1.5, "pawn", True, .20),
            (-.5, .5, "king", True, .62)]
        for u, v, kind, wh, st in sorted(pieces, key=lambda q: -q[1]):
            self._piece(c, u, v, kind, wh, (t - st) / .45)
        self._piece(c, .5, 2.5 + mv, "pawn", True, (t - .05) / .45)

    def _race(self, c, t):
        hz, vx = 898, 540 + 40 * math.sin(t * .7)
        sp = t * 9
        at = lambda u, z: (vx + u / z, hz + 900 / z)
        for i in range(46, 0, -1):                                    # kerbs and grass, far to near
            z0, z1 = i * .5 - (sp % 1) * .5 + .55, i * .5 - (sp % 1) * .5 + 1.05
            odd = (i + int(sp)) % 2
            for s in (-1, 1):
                poly(c, [at(s * 640, z0), at(s * 800, z0), at(s * 800, z1), at(s * 640, z1)])
                c.set_source_rgb(*((.93, .2, .14) if odd else (.95, .95, .95))); c.fill()
                poly(c, [at(s * 800, z0), at(s * 6000, z0), at(s * 6000, z1), at(s * 800, z1)])
                c.set_source_rgb(*((.05, .2, .1) if odd else (.06, .24, .12))); c.fill()
            if odd:
                poly(c, [at(-10, z0), at(10, z0), at(10, z1), at(-10, z1)]); c.set_source_rgba(1, 1, 1, .5); c.fill()
        c.save(); c.set_operator(cairo.OPERATOR_ADD); c.set_line_cap(cairo.LINE_CAP_ROUND)
        r = np.random.default_rng(8)
        for _ in range(46):                                           # light streaks
            an, off, v = r.uniform(3.3, 6.1), r.random(), r.uniform(.8, 1.7)
            q = ((off + t * v) % 1) ** 2.4
            r0, r1 = 60 + 1300 * q, 60 + 1300 * q * 1.22 + 10
            col = [(1, .5, .3), (.6, .7, 1), (1, 1, 1)][r.integers(3)]
            c.set_source_rgba(*col, .55 * min(1, q * 3)); c.set_line_width(1 + 7 * q)
            c.move_to(vx + r0 * math.cos(an), hz + r0 * .8 * math.sin(an)); c.line_to(vx + r1 * math.cos(an), hz + r1 * .8 * math.sin(an)); c.stroke()
        c.restore()
        # generic open-wheel car from behind
        x, y = 540 + 70 * math.sin(t * 1.1), 1630 + 5 * math.sin(t * 38)
        c.save(); c.translate(x, y); c.rotate(.02 * math.cos(t * 1.1))
        ball_shadow(c, 0, 14, 640, .8)
        for s in (-1, 1):
            c.save(); c.scale(s, 1)
            c.set_source(lin(150, 0, 290, 0, [(0, (.03, .03, .04)), (.5, (.2, .2, .23)), (1, (.02, .02, .03))]))
            c.move_to(168, -168); c.curve_to(160, -190, 288, -190, 284, -168); c.line_to(288, 6); c.curve_to(286, 24, 160, 24, 164, 6); c.close_path(); c.fill()
            c.restore()
        c.set_source(lin(0, -250, 0, 0, [(0, (.95, .32, .2)), (1, (.35, .08, .3))]))
        poly(c, [(-62, -250), (62, -250), (118, -70), (150, -20), (-150, -20), (-118, -70)]); c.fill()
        c.set_source_rgb(.05, .05, .07); poly(c, [(-150, -30), (150, -30), (128, 16), (-128, 16)]); c.fill()
        c.set_source_rgb(.09, .09, .12); c.rectangle(-222, -262, 14, 160); c.rectangle(208, -262, 14, 160); c.fill()
        c.set_source(lin(-220, 0, 220, 0, [(0, (.5, .2, .9)), (.5, (1, .36, .22)), (1, (.5, .2, .9))])); c.rectangle(-222, -262, 444, 40); c.fill()
        c.set_source_rgb(.12, .12, .15); c.rectangle(-222, -214, 444, 14); c.fill()
        c.set_source_rgb(.07, .07, .1); c.arc(0, -268, 40, math.pi, 0); c.fill()
        on = 1 if (t * 7) % 1 < .55 else .25
        glow(c, 0, -52, 170, (1, .08, .05), on); c.set_source_rgba(1, .3, .25, on); c.rectangle(-17, -80, 34, 56); c.fill()
        c.restore()


class Media:
    """A real clip or photo as the backdrop, cropped to 9:16. Clips loop, photos get a slow push-in."""

    def __init__(self, path, dur, start=0.0):
        self.lead, self.dur = 0.7, dur
        if not os.path.exists(path):
            raise FileNotFoundError(path)
        still = path.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
        if still:
            im = cv2.imread(path)
            s = max(W / im.shape[1], H / im.shape[0])
            im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
            y, x = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2
            self.still, self.frames = im[max(0, y):max(0, y) + H, max(0, x):max(0, x) + W].copy(), None
        else:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(dur + .5), "-i", path, "-an", "-vf",
                                  f"scale={W//2}:{H//2}:force_original_aspect_ratio=increase,crop={W//2}:{H//2},fps=30",
                                  "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
            self.still, self.frames = None, np.frombuffer(raw, np.uint8).reshape(-1, H // 2, W // 2, 3)
            if not len(self.frames):
                raise ValueError(f"no frames in {path}")

    def frame(self, t):
        if self.frames is not None:
            n = len(self.frames); i = int(t * 30) % (2 * n)
            im = cv2.resize(self.frames[i if i < n else 2 * n - 1 - i], (W, H), interpolation=cv2.INTER_CUBIC)
        else:
            z = 1.02 + .12 * clamp(t / self.dur)
            im = cv2.warpAffine(self.still, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        return cv2.cvtColor(im, cv2.COLOR_BGR2BGRA)


def make(slide, sport, dur, fallback):
    if slide.get("media"):
        return Media(os.path.join(HERE, slide["media"]), dur, float(slide.get("media_start", 0)))
    return Visual(slide.get("visual") or fallback, sport, dur)


if __name__ == "__main__":
    import time
    rows = []
    for n in SCENES:
        t0 = time.time(); v = Visual(n, "cricket" if n == "stadium" else "football"); t1 = time.time()
        ts = (.2, .7, 1.0, 1.4, 3.0)
        rows.append(np.hstack([cv2.resize(v.frame(t)[..., :3], (216, 384), interpolation=cv2.INTER_AREA) for t in ts]))
        print(n, f"setup {t1-t0:.2f}s  frame {(time.time()-t1)/len(ts)*1000:.0f}ms")
    half = [np.hstack(rows[i:i + 2]) for i in range(0, len(rows), 2)]
    cv2.imwrite(sys.argv[1] if len(sys.argv) > 1 else "/tmp/visuals.jpg", np.vstack(half))
