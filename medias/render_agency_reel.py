#!/usr/bin/env python3
"""Krayon Medias AGENCY reel (not the Krayon Sports kinetic/news format): 1080x1920, 30 fps, original music bed.

Usage:  python3 render_agency_reel.py posts/<slug>/spec.json   -> reel.mp4 + reel-cover.jpg

Each slide of the agency spec becomes a calm, editorial scene in the @krayon_medias house style:
the background panel wipes up from the bottom, the eyebrow, headline lines, body and visual rise in
one by one, the corner arcs drift slowly, then the next panel wipes over it. It ends on a krayon end card.
Audio: an original calm lo-fi bed composed in code by agency_music.py (no licensed or trending tracks).
The slug picks the key and chord progression. Pass --silent for a silent track.
"""
import io, json, math, os, subprocess, sys, shutil, tempfile
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_agency as A
import render as R

W, H, FPS = 1080, 1920, 30
TOP = 560


def svg_png(svg):
    return Image.open(io.BytesIO(subprocess.run(["rsvg-convert"], input=svg.encode(), capture_output=True, check=True).stdout)).convert("RGBA")


def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3


def scene_assets(spec, i):
    dark = A.is_dark(spec, i)
    c = A.theme_cols(dark)
    bg = Image.new("RGBA", (W, H), c["bg"])
    arcs = svg_png(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W+200}" height="{H}" viewBox="0 0 {W+200} {H}"><g transform="translate(100 0)">{A.arcs(c)}</g></svg>')
    A.slide_svg(spec, i, HH=H, top=TOP, content_only=True, footer=False)   # measure first
    lo, hi = min(b[0] for b in A.BANDS), max(b[1] for b in A.BANDS)
    top = int(TOP + (840 - (lo + hi) / 2))          # centre the block in the Instagram-safe area
    content = svg_png(A.slide_svg(spec, i, HH=H, top=top, content_only=True, footer=False))
    bands = sorted(A.BANDS, key=lambda b: b[0])
    words = sum(len(str(spec["slides"][i].get(k, "")).split()) for k in ("line1", "line2", "body"))
    dur = max(3.2, min(6.5, 1.0 + 0.28 * len(bands) + words / 3.2))
    foot = svg_png(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
                   f'{A.logo(dark, A.X0, 1440, 170)}{A.T("krayonmedias.com", A.MONO, 22, A.XR, 1485, c["muted"], 1, "end")}</svg>')
    return dict(bg=bg, arcs=arcs, content=content, bands=bands, dur=dur, foot=foot, col=c["bg"])


def scene_frame(a, lt):
    fr = a["bg"].copy()
    dx = int(30 * math.sin(lt * 0.4)); fr.alpha_composite(a["arcs"], (-100 + dx, 0))
    for k, (y0, y1) in enumerate(a["bands"]):
        p = ease((lt - 0.35 - 0.16 * k) / 0.6)
        if p <= 0:
            continue
        y0, y1 = max(0, int(y0)), min(H, int(y1))
        piece = a["content"].crop((0, y0, W, y1))
        off = int((1 - p) * (y1 - y0) * 0.6)
        vis = piece.crop((0, 0, W, (y1 - y0) - off)) if off < (y1 - y0) else None
        if vis is not None and vis.height > 0:
            if p < 1:
                al = vis.getchannel("A").point(lambda v: int(v * p)); vis.putalpha(al)
            fr.alpha_composite(vis, (0, y0 + off))
    fr.alpha_composite(a["foot"])
    return fr


def end_assets():
    c = A.theme_cols(True)
    bg = Image.new("RGBA", (W, H), c["bg"])
    lg = svg_png(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{A.logo(True, 170, 820, 740)}</svg>')
    tag = svg_png(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
                  f'{A.T("Colouring ideas into reality.", A.BOLD, 50, 540, 1170, "#f2f0ea", 0, "middle")}'
                  f'{A.T("@KRAYON_MEDIAS  ·  KRAYONMEDIAS.COM", A.MONO, 24, 540, 1240, "#ff5436", 3, "middle")}</svg>')
    return dict(bg=bg, logo=lg, tag=tag, dur=3.4, col=c["bg"])


def end_frame(a, lt):
    fr = a["bg"].copy()
    p = ease(lt / 0.8)
    lg = a["logo"]
    if p < 1:
        lg = lg.copy(); lg.putalpha(lg.getchannel("A").point(lambda v: int(v * p)))
    fr.alpha_composite(lg, (0, int(40 * (1 - p))))
    q = ease((lt - 0.6) / 0.6)
    if q > 0:
        t = a["tag"].copy(); t.putalpha(t.getchannel("A").point(lambda v: int(v * q))); fr.alpha_composite(t)
    return fr


def main(path, silent=False):
    spec = json.load(open(path)); out = os.path.dirname(os.path.abspath(path))
    scenes = [("s", scene_assets(spec, i)) for i in range(len(spec["slides"]))] + [("e", end_assets())]
    for w in A.warnings:
        print("WARNING", w, file=sys.stderr)
    tmp = tempfile.mkdtemp(); n = 0; WIPE = 0.45
    for k, (kind, a) in enumerate(scenes):
        frames = int(a["dur"] * FPS)
        for f in range(frames):
            lt = f / FPS
            fr = scene_frame(a, lt) if kind == "s" else end_frame(a, lt)
            if k > 0 and lt < WIPE:  # previous scene stays underneath while this panel wipes up
                pk, pa = scenes[k - 1]
                prev = scene_frame(pa, pa["dur"]) if pk == "s" else end_frame(pa, pa["dur"])
                h = int(H * ease(lt / WIPE))
                prev.paste(fr.crop((0, H - h, W, H)), (0, H - h)) if h > 0 else None
                fr = prev
            fr.convert("RGB").save(f"{tmp}/{n:05d}.jpg", quality=92); n += 1
        if k == 0:
            scene_frame(a, a["dur"]).convert("RGB").save(os.path.join(out, "reel-cover.jpg"), quality=92)
    mp4 = os.path.join(out, "reel.mp4")
    if silent:
        audio = ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
    else:
        import agency_music, zlib
        wav = f"{tmp}/music.wav"
        agency_music.write_wav(wav, agency_music.compose(n / FPS, zlib.crc32(spec.get("slug", out).encode()) % 1000))
        audio = ["-i", wav]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/%05d.jpg",
                    *audio, "-shortest",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", mp4], check=True)
    shutil.rmtree(tmp)
    print(f"{mp4}  ({n / FPS:.1f} s, {'silent' if silent else 'original music'}, {len(scenes) - 1} scenes + end card)")


if __name__ == "__main__":
    main(sys.argv[1], "--silent" in sys.argv)
