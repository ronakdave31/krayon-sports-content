#!/usr/bin/env python3
"""Free-form Krayon Medias creatives: design each post as hand-written HTML/CSS/SVG, render it here.

Use this when a post should NOT look like the render_agency.py template (Ronak, 2026-12-16: "it shouldn't look
like a template"). You design the layout from scratch for the idea; this script only supplies the brand basics
and turns the page into images or a video.

STILLS  python3 render_html.py stills posts/<slug>/design.html [--w 1080 --h 1350]
        Every <section class="slide"> in the page becomes slide-1.jpg, slide-2.jpg ... next to the HTML file
        (one section = a single post, several = a carousel). Each section is rendered at W x H.

VIDEO   python3 render_html.py video posts/<slug>/motion.html --seconds 20 [--w 1080 --h 1920] [--silent] [--seed N]
        The page must define  window.render = (t) => { ... }  that draws the frame for time t (seconds), using the
        DOM, CSS transforms or canvas, with no timers or CSS animations (frames are captured deterministically).
        Output: reel.mp4 (30 fps, h264 + aac with the original agency_music.py bed) and reel-cover.jpg (frame at
        --cover seconds, default 1.5).

Injected into every page automatically (do not load web fonts or CDNs; the render runs offline):
  fonts   'Bricolage' (400, 700) and 'DM Mono'
  colours CSS variables --ink #0E0E0E, --paper #F2F0EA, --coral #FF5436, --blue #3D63FF, --violet #7C3AED,
          --muted #8F8D86, plus --w / --h (canvas size in px)
  logo    <img src="krayon-white.svg"> or "krayon-black.svg" works (copied next to the page while rendering)
  reset   margin 0, box-sizing border-box, sections sized W x H with overflow hidden
"""
import argparse, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")


def base_css(w, h):
    f = lambda n: "file://" + os.path.join(FONTS, n)
    return f"""
@font-face{{font-family:'Bricolage';font-weight:400;src:url('{f("BricolageGrotesque-Regular.ttf")}')}}
@font-face{{font-family:'Bricolage';font-weight:700;src:url('{f("BricolageGrotesque-Bold.ttf")}')}}
@font-face{{font-family:'DM Mono';font-weight:400;src:url('{f("DMMono-Regular.ttf")}')}}
:root{{--ink:#0E0E0E;--paper:#F2F0EA;--coral:#FF5436;--blue:#3D63FF;--violet:#7C3AED;--muted:#8F8D86;--w:{w}px;--h:{h}px}}
*{{box-sizing:border-box}} html,body{{margin:0;padding:0;background:#0E0E0E}}
body{{font-family:'Bricolage',sans-serif;-webkit-font-smoothing:antialiased}}
section.slide{{width:{w}px;height:{h}px;overflow:hidden;position:relative;display:block}}
"""


def prepare(html_path):
    """Copy the logos next to the page so <img src="krayon-white.svg"> resolves."""
    d = os.path.dirname(os.path.abspath(html_path))
    made = []
    for src, dst in (("krayon-logo-white.svg", "krayon-white.svg"), ("krayon-logo-black.svg", "krayon-black.svg")):
        p = os.path.join(d, dst)
        if not os.path.exists(p):
            shutil.copy(os.path.join(HERE, "brand", src), p); made.append(p)
    return made


def open_page(pw, html_path, w, h):
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
    pg.goto("file://" + os.path.abspath(html_path))
    pg.add_style_tag(content=base_css(w, h))
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(300)
    return b, pg


def stills(a):
    from playwright.sync_api import sync_playwright
    out_dir = os.path.dirname(os.path.abspath(a.html))
    made = prepare(a.html)
    with sync_playwright() as pw:
        b, pg = open_page(pw, a.html, a.w, a.h)
        secs = pg.query_selector_all("section.slide")
        if not secs:
            sys.exit("no <section class=\"slide\"> found")
        for i, s in enumerate(secs, 1):
            png = os.path.join(out_dir, f"slide-{i}.png")
            s.screenshot(path=png)
            subprocess.run(["python3", "-c", "from PIL import Image;import sys;Image.open(sys.argv[1]).convert('RGB').save(sys.argv[2],quality=93)",
                            png, os.path.join(out_dir, f"slide-{i}.jpg")], check=True)
            os.remove(png)
            print(os.path.join(out_dir, f"slide-{i}.jpg"))
        # overflow check: any element sticking out of its slide
        bad = pg.evaluate("""() => { const out=[]; document.querySelectorAll('section.slide').forEach((s,i)=>{
            const r=s.getBoundingClientRect(); s.querySelectorAll('*').forEach(e=>{const q=e.getBoundingClientRect();
            if(q.width&&q.height&&(q.right>r.right+2||q.bottom>r.bottom+2||q.left<r.left-2)&&getComputedStyle(e).position!=='absolute')
              out.push(`slide ${i+1}: <${e.tagName.toLowerCase()}> "${(e.textContent||'').trim().slice(0,40)}"`)})}); return out.slice(0,10) }""")
        for m in bad:
            print("WARNING overflow:", m)
        b.close()
    if len(secs) > 1:
        print(f"{len(secs)} slides (carousel)")
    for p in made:
        os.remove(p)


def video(a):
    from playwright.sync_api import sync_playwright
    out_dir = os.path.dirname(os.path.abspath(a.html))
    made = prepare(a.html)
    tmp = tempfile.mkdtemp()
    n = int(round(a.seconds * 30))
    with sync_playwright() as pw:
        b, pg = open_page(pw, a.html, a.w, a.h)
        if not pg.evaluate("typeof window.render === 'function'"):
            sys.exit("the page must define window.render(t)")
        for i in range(n):
            pg.evaluate(f"window.render({i / 30:.4f})")
            pg.screenshot(path=os.path.join(tmp, f"f{i:05d}.png"))
        pg.evaluate(f"window.render({a.cover})")
        pg.screenshot(path=os.path.join(tmp, "cover.png"))
        b.close()
    subprocess.run(["python3", "-c", "from PIL import Image;import sys;Image.open(sys.argv[1]).convert('RGB').save(sys.argv[2],quality=92)",
                    os.path.join(tmp, "cover.png"), os.path.join(out_dir, "reel-cover.jpg")], check=True)
    mp4 = os.path.join(out_dir, "reel.mp4")
    vid = ["-framerate", "30", "-i", os.path.join(tmp, "f%05d.png")]
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30"]
    if a.silent:
        cmd = ["ffmpeg", "-v", "error", "-y", *vid, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
               *enc, "-c:a", "aac", "-shortest", mp4]
    else:
        wav = os.path.join(tmp, "music.wav")
        subprocess.run(["python3", os.path.join(HERE, "agency_music.py"), str(a.seconds), wav, str(a.seed)], check=True)
        cmd = ["ffmpeg", "-v", "error", "-y", *vid, "-i", wav, *enc, "-c:a", "aac", "-b:a", "160k",
               "-af", f"afade=t=out:st={max(0, a.seconds - 1.5)}:d=1.5", "-shortest", mp4]
    subprocess.run(cmd, check=True)
    shutil.rmtree(tmp)
    for p in made:
        os.remove(p)
    print(mp4, f"({a.seconds:.1f} s, {'silent' if a.silent else 'original music'})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["stills", "video"])
    ap.add_argument("html")
    ap.add_argument("--w", type=int)
    ap.add_argument("--h", type=int)
    ap.add_argument("--seconds", type=float, default=20)
    ap.add_argument("--cover", type=float, default=1.5)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--silent", action="store_true")
    a = ap.parse_args()
    a.w = a.w or 1080
    a.h = a.h or (1350 if a.mode == "stills" else 1920)
    stills(a) if a.mode == "stills" else video(a)
