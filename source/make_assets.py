#!/usr/bin/env python3
"""Generate favicons, share images and the logo files, using Google Chrome to render them.

  python3 make_assets.py   -> src/assets/ (favicons, og/) and ../logo/ (logo files to share)

Needs Google Chrome installed and Pillow (pip install pillow). Run build.py afterwards.
"""
import subprocess, tempfile, time
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).parent
A = ROOT / "src" / "assets"
LOGO = ROOT.parent / "logo"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
NAVY, MIST = "#13233a", "#a9b6c7"
N = 30  # number of portfolio companies shown on the share image

P = "M300 0H100A100 100 0 0 0 0 100V204A100 100 0 0 0 100 304H300V249H100A45 45 0 0 1 55 204V100A45 45 0 0 1 100 55H300Z"
SQ = '<rect x="204" y="104" width="96" height="96"/>'


def mark(fill, extra=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 304" fill="{fill}" {extra}><path d="{P}"/>{SQ}</svg>'


FONTS = f"""@font-face{{font-family:"Libre Caslon Text";src:url("file://{A}/fonts/libre-caslon-text.woff2")}}
@font-face{{font-family:"Inter";src:url("file://{A}/fonts/inter.woff2");font-weight:400 600}}
html,body{{margin:0;padding:0;overflow:hidden}}"""


def shot(html, out, w, h, scale=1):
    """Render an HTML snippet to a PNG of exactly w*scale x h*scale pixels (transparent unless the HTML paints a background)."""
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "page.html"
        page.write_text(f"<!doctype html><meta charset='utf-8'><style>{FONTS}</style>{html}", encoding="utf-8")
        raw = Path(tmp) / "raw.png"
        # Chrome does not always quit by itself after the screenshot: wait for the file, then stop it
        proc = subprocess.Popen([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--no-first-run", f"--user-data-dir={tmp}/profile",
                                 f"--force-device-scale-factor={scale}", f"--window-size={max(w, 500)},{h + 200}", "--default-background-color=00000000",
                                 "--virtual-time-budget=3000", f"--screenshot={raw}", page.as_uri()],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(120):
            time.sleep(0.5)
            if proc.poll() is not None or (raw.exists() and raw.stat().st_size > 0):
                break
        time.sleep(0.5)
        proc.kill()
        proc.wait()
        Image.open(raw).crop((0, 0, w * scale, h * scale)).save(out)
    print("ok", out.relative_to(ROOT.parent))


def icon_svg(rx):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="{rx}" fill="{NAVY}"/>'
            f'<g transform="translate(14 13.8) scale(0.12)" fill="#fff"><path d="{P}"/>{SQ}</g></svg>')


def stacked(color, sub, bg="transparent"):
    """Mark above the name, as on the original logo."""
    return f"""<div style="width:1024px;height:1024px;background:{bg};color:{color};display:flex;flex-direction:column;align-items:center;justify-content:center">
{mark(color, 'style="width:330px"')}
<div style="font:400 150px/1 'Libre Caslon Text';letter-spacing:-.01em;margin-top:56px">C Square</div>
<div style="font:600 62px/1 Inter;letter-spacing:.26em;margin:30px -0.26em 0 0;color:{sub}">CAPITAL</div></div>"""


def horizontal(color, sub):
    """Mark to the left of the name, as in the site header."""
    return f"""<div style="width:1400px;height:400px;color:{color};display:flex;align-items:center;justify-content:center;gap:56px">
{mark(color, 'style="width:230px"')}
<div><div style="font:400 176px/1 'Libre Caslon Text';letter-spacing:-.005em">C Square</div>
<div style="font:600 50px/1 Inter;letter-spacing:.26em;margin-top:26px;color:{sub}">CAPITAL</div></div></div>"""


OG = {
    "index": ("Smart Capital", "from Builders", "Family office backing B2B technology and AI founders, pre-seed to Series A"),
    "portfolio": ("Portfolio", "Companies", f"{N} B2B technology and AI companies"),
    "our-team": ("Meet the", "Team", "Founders, operators and industry veterans"),
    "contact": ("Let's Build", "Together", "contact@csquarecap.com, Paris, investing globally"),
}


OG_FR = {
    "fr-index": ("Des entrepreneurs", "qui investissent", "Family office aux côtés des fondateurs de la tech B2B et de l’IA, du pre-seed à la série A"),
    "fr-portfolio": ("Notre", "portfolio", f"{N} entreprises de la tech B2B et de l’IA"),
    "fr-our-team": ("Notre", "équipe", "Des fondateurs et des dirigeants"),
    "fr-contact": ("Parlons", "de votre projet", "contact@csquarecap.com, Paris"),
}


def og_html(l1, l2, sub):
    return f"""<div style="width:1200px;height:630px;background:{NAVY};color:#fff;position:relative;overflow:hidden;font-family:Inter">
<svg style="position:absolute;right:-40px;bottom:-70px;width:520px" viewBox="-2 -2 304 308"><path d="{P}" fill="none" stroke="#3c5576" stroke-width="2"/><rect x="204" y="104" width="96" height="96" fill="#1c3150"/></svg>
<div style="position:absolute;left:80px;top:72px;display:flex;align-items:center;gap:18px">{mark('#fff', 'style="width:44px"')}
<div><div style="font:400 32px/1 'Libre Caslon Text'">C Square</div><div style="font:500 13px/1 Inter;letter-spacing:.24em;color:{MIST};margin-top:7px">CAPITAL</div></div></div>
<div style="position:absolute;left:80px;top:205px;font:400 96px/1.04 'Libre Caslon Text';letter-spacing:-.015em">{l1}<br><span style="color:{MIST}">{l2}</span></div>
<div style="position:absolute;left:80px;bottom:72px;font-size:26px;color:#d3dbe5;max-width:700px">{sub}</div></div>"""


def main():
    (A / "og").mkdir(parents=True, exist_ok=True)
    LOGO.mkdir(exist_ok=True)
    (A / "favicon.svg").write_text(icon_svg(12))
    for size, name, rx in [(32, "favicon-32.png", 12), (180, "apple-touch-icon.png", 0), (512, "logo-512.png", 0)]:
        shot(icon_svg(rx).replace("<svg ", f'<svg width="{size}" height="{size}" style="display:block" '), A / name, size, size)
    for k, v in {**OG, **OG_FR}.items():
        shot(og_html(*v), A / "og" / f"{k}.png", 1200, 630)

    shot(stacked("#fff", MIST, NAVY), LOGO / "c-square-capital-logo-navy-background.png", 1024, 1024)
    shot(stacked(NAVY, "#4a586b"), LOGO / "c-square-capital-logo-navy.png", 1024, 1024, 2)
    shot(stacked("#fff", MIST), LOGO / "c-square-capital-logo-white.png", 1024, 1024, 2)
    shot(horizontal(NAVY, "#4a586b"), LOGO / "c-square-capital-horizontal-navy.png", 1400, 400, 2)
    shot(horizontal("#fff", MIST), LOGO / "c-square-capital-horizontal-white.png", 1400, 400, 2)
    (LOGO / "c-square-mark-navy.svg").write_text(mark(NAVY))
    (LOGO / "c-square-mark-white.svg").write_text(mark("#fff"))


if __name__ == "__main__":
    main()
