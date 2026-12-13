"""Inline-SVG cars, the animated night-street landing scene and animated page headers."""
from __future__ import annotations

import itertools
import json
import random
from html import escape

import streamlit as st
import streamlit.components.v1 as components

_uid = itertools.count()


def render_html(html: str, height: int) -> None:
    """Embed a self-contained HTML document (st.iframe on new Streamlit, components.html on older)."""
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:
        components.html(html, height=height)

# (body path, window path) in a 230x90 viewBox; front of the car is on the right.
BODIES = {
    "sedan": ("M8 66 L8 52 Q8 46 16 44 L52 38 L72 20 Q76 16 84 16 L138 16 Q146 16 152 22 L168 38 L206 44 Q214 46 214 54 L214 66 Z",
              "M78 24 L136 24 L150 37 L62 39 Z"),
    "hatch": ("M8 66 L8 48 Q8 42 16 40 L40 36 L58 18 Q62 15 70 15 L150 15 Q158 15 162 22 L174 38 L204 44 Q212 46 212 54 L212 66 Z",
              "M64 22 L150 22 L162 36 L50 37 Z"),
    "suv": ("M8 66 L8 44 Q8 38 16 36 L26 34 L40 14 Q44 10 52 10 L156 10 Q164 10 168 16 L182 34 L206 40 Q214 42 214 52 L214 66 Z",
            "M48 17 L158 17 L172 33 L36 34 Z"),
    "sport": ("M6 66 L6 56 Q6 52 14 50 L60 44 L96 24 Q100 22 108 22 L140 22 Q148 22 154 28 L174 44 L208 50 Q216 52 216 58 L216 66 Z",
              "M100 28 L140 28 L156 42 L84 44 Z"),
    "truck": ("M8 66 L8 18 L112 18 L112 34 L132 34 L152 16 L182 16 Q192 16 196 24 L208 44 Q214 48 214 56 L214 66 Z",
              "M136 36 L154 21 L180 21 L192 38 Z"),
}

COLORS = ["#00e5ff", "#ff2e93", "#ffb800", "#7c4dff", "#00e676", "#ff6e40", "#e040fb", "#40c4ff"]

CAR_CSS = """
.drive{position:absolute;left:0;will-change:transform}
.drive svg{display:block;overflow:visible}
.rtl svg{transform:scaleX(-1)}
.spin{animation:spin .45s linear infinite;transform-box:fill-box;transform-origin:center}
.bounce{animation:bounce .5s ease-in-out infinite}
.beam{animation:beam 1.6s ease-in-out infinite}
.tl{animation:tl 1s ease-in-out infinite}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes bounce{50%{transform:translateY(-1.2px)}}
@keyframes beam{50%{opacity:.55}}
@keyframes tl{50%{opacity:.55}}
@keyframes ltr{from{transform:translateX(-30vw)}to{transform:translateX(112vw)}}
@keyframes rtl{from{transform:translateX(112vw)}to{transform:translateX(-30vw)}}
@keyframes float{50%{transform:translateY(-8px)}}
@media (prefers-reduced-motion:reduce){*{animation-duration:.01ms!important;animation-iteration-count:1!important}}
"""


def _shade(hex_color: str, f: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))


def car_svg(kind: str = "sedan", color: str = "#00e5ff", width: int = 220, beam: bool = True) -> str:
    """One inline SVG car with spinning wheels, glowing headlight beam and neon tail light."""
    n = next(_uid)
    body, window = BODIES.get(kind, BODIES["sedan"])
    wheels = "".join(
        f'<g transform="translate({x},68)"><g class="spin"><circle r="14" fill="#0b0b12" stroke="#3b3f5c" stroke-width="2"/>'
        f'<circle r="6" fill="#aab3d6"/><path d="M-9 0H9M0 -9V9M-6 -6L6 6M-6 6L6 -6" stroke="#2a2d44" stroke-width="2"/></g></g>'
        for x in (56, 170))
    beam_svg = ('<polygon class="beam" points="212,52 340,30 340,78" fill="url(#bm%d)"/>' % n) if beam else ""
    return (
        f'<svg viewBox="0 0 230 90" width="{width}" xmlns="http://www.w3.org/2000/svg" class="carsvg">'
        f'<defs><linearGradient id="g{n}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{color}"/>'
        f'<stop offset="1" stop-color="{_shade(color, .45)}"/></linearGradient>'
        f'<linearGradient id="bm{n}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff6b0" stop-opacity=".75"/>'
        f'<stop offset="1" stop-color="#fff6b0" stop-opacity="0"/></linearGradient></defs>'
        f'<ellipse cx="112" cy="82" rx="100" ry="4" fill="#000" opacity=".35"/>'
        f'{beam_svg}<g class="bounce"><path d="{body}" fill="url(#g{n})" stroke="{color}" stroke-width="1.2" '
        f'style="filter:drop-shadow(0 0 6px {color})"/>'
        f'<path d="{window}" fill="#0b1b33" opacity=".9"/>'
        f'<rect x="204" y="48" width="9" height="6" rx="2" fill="#fff7c2" style="filter:drop-shadow(0 0 6px #fff7c2)"/>'
        f'<rect x="5" y="50" width="7" height="5" rx="2" class="tl" fill="#ff2442" style="filter:drop-shadow(0 0 5px #ff2442)"/>'
        f'<path d="M20 60H200" stroke="#000" stroke-opacity=".25" stroke-width="2"/></g>{wheels}</svg>')


def _skyline(seed: int, hmin: int, hmax: int, color: str, lit: bool) -> str:
    r = random.Random(seed)
    x, parts = 0, []
    while x < 1600:
        w = min(r.randint(40, 95), 1600 - x)
        h = r.randint(hmin, hmax)
        parts.append(f'<rect x="{x}" y="{220 - h}" width="{w}" height="{h}" fill="{color}"/>')
        if lit:
            for wx in range(x + 8, x + w - 10, 16):
                for wy in range(220 - h + 10, 210, 20):
                    if r.random() < .35:
                        parts.append(f'<rect x="{wx}" y="{wy}" width="6" height="9" fill="#ffd76a" opacity="{r.uniform(.4, .95):.2f}"/>')
        x += w
    svg = f'<svg width="1600" height="220" viewBox="0 0 1600 220">{"".join(parts)}</svg>'
    return svg + svg


def _lamps() -> str:
    parts = []
    for x in (180, 580, 980, 1380):
        parts.append(
            f'<rect x="{x}" y="40" width="5" height="110" fill="#2a2f55"/><rect x="{x}" y="40" width="46" height="4" fill="#2a2f55"/>'
            f'<circle cx="{x + 46}" cy="48" r="7" fill="#ffe9a8" style="filter:drop-shadow(0 0 12px #ffd54a)"/>'
            f'<polygon points="{x + 46},52 {x + 6},150 {x + 86},150" fill="#ffd54a" opacity=".07"/>')
    svg = f'<svg width="1600" height="150" viewBox="0 0 1600 150">{"".join(parts)}</svg>'
    return svg + svg


LANDING = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@600;800&family=Inter:wght@400;600&display=swap');
html,body{margin:0;background:transparent;font-family:Inter,'Segoe UI',sans-serif;overflow:hidden;color:#e6f1ff}
.scene{position:relative;height:430px;border-radius:22px;overflow:hidden;border:1px solid rgba(0,229,255,.28);
 background:linear-gradient(180deg,#05071a 0%,#0b1240 42%,#2a1458 74%,#5b1f6e 100%);box-shadow:0 0 60px rgba(0,229,255,.18)}
.stars i{position:absolute;border-radius:50%;background:#fff;animation:tw 3s ease-in-out infinite}
@keyframes tw{0%,100%{opacity:.12}50%{opacity:1}}
.moon{position:absolute;right:9%;top:11%;width:68px;height:68px;border-radius:50%;animation:float 6s ease-in-out infinite;
 background:radial-gradient(circle at 35% 35%,#fffbe6,#ffe9a8 60%,#e8c76a);box-shadow:0 0 50px 12px rgba(255,236,170,.33)}
.cloud{position:absolute;height:24px;border-radius:20px;background:rgba(170,190,255,.11);filter:blur(7px);animation:cl linear infinite}
@keyframes cl{from{transform:translateX(-30vw)}to{transform:translateX(125vw)}}
.track{position:absolute;left:0;display:flex;width:3200px;animation:slide linear infinite}
@keyframes slide{to{transform:translateX(-1600px)}}
.far{bottom:134px;opacity:.6;animation-duration:80s}.near{bottom:134px;animation-duration:42s}.lamps{bottom:132px;animation-duration:15s}
.road{position:absolute;left:0;right:0;bottom:0;height:140px;background:linear-gradient(#1b1d33,#0b0c18);border-top:4px solid #3a3f78;
 box-shadow:0 -6px 24px rgba(0,229,255,.22)}
.dash{position:absolute;left:0;right:0;top:68px;height:5px;animation:dash 1s linear infinite;
 background:repeating-linear-gradient(90deg,#ffd54a 0 46px,transparent 46px 92px)}
@keyframes dash{to{background-position:-92px 0}}
.hero{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;padding-top:34px;text-align:center;pointer-events:none}
.eyebrow{letter-spacing:6px;font-size:12px;color:#7fe9ff;text-transform:uppercase;animation:fade 1.2s both}
h1{margin:8px 12px 6px;font-family:Orbitron,Inter,sans-serif;font-weight:800;font-size:clamp(26px,5.2vw,54px);min-height:1.2em;
 background:linear-gradient(90deg,#00e5ff,#ff2e93,#ffb800,#00e5ff);background-size:300% 100%;-webkit-background-clip:text;background-clip:text;
 color:transparent;animation:grad 6s linear infinite;filter:drop-shadow(0 0 16px rgba(0,229,255,.45))}
@keyframes grad{to{background-position:300% 0}}
.caret{display:inline-block;width:4px;height:.9em;background:#00e5ff;margin-left:4px;vertical-align:-.1em;animation:bl .8s steps(1) infinite}
@keyframes bl{50%{opacity:0}}
.sub{max-width:720px;color:#c3d6ff;font-size:clamp(13px,1.7vw,17px);animation:fade 2s .6s both}
.chips{display:flex;gap:10px;margin-top:14px;flex-wrap:wrap;justify-content:center;animation:fade 2s 1s both}
.chips span{padding:6px 14px;border-radius:999px;font-size:12px;border:1px solid rgba(0,229,255,.5);background:rgba(0,229,255,.1);
 animation:glow 2.6s ease-in-out infinite}
@keyframes glow{50%{box-shadow:0 0 16px rgba(255,46,147,.6);border-color:#ff2e93}}
@keyframes fade{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
.stats{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;margin-top:16px}
.stat{background:rgba(255,255,255,.05);border:1px solid rgba(0,229,255,.25);border-radius:16px;padding:14px;text-align:center;animation:fade .9s both}
.stat b{display:block;font-family:Orbitron,sans-serif;font-size:clamp(18px,2.6vw,28px);color:#fff;text-shadow:0 0 16px #00e5ff}
.stat span{font-size:12px;color:#9fb6e0;text-transform:uppercase;letter-spacing:.8px}
@media(max-width:760px){.stats{grid-template-columns:repeat(2,1fr)}.scene{height:400px}}
__CARCSS__
</style></head><body>
<div class="scene">
 <div class="stars">__STARS__</div><div class="moon"></div>
 <div class="cloud" style="top:16%;width:220px;animation-duration:70s"></div>
 <div class="cloud" style="top:30%;width:160px;animation-duration:95s;animation-delay:-40s"></div>
 <div class="track far">__FAR__</div><div class="track near">__NEAR__</div><div class="track lamps">__LAMPS__</div>
 <div class="road"><div class="dash"></div>__CARS__</div>
 <div class="hero"><div class="eyebrow">Machine-learning market intelligence</div>
  <h1><span id="tw"></span><span class="caret"></span></h1>
  <div class="sub">Explore __N__ used-car listings across __CITIES__ Indian cities, uncover what drives resale value, and price any car with an AI engine.</div>
  <div class="chips"><span>Random Forest R&sup2; __R2__</span><span>SVM accuracy __ACC__%</span><span>__BRANDS__ brands</span></div></div>
</div>
<div class="stats">__STATS__</div>
<script>
const txt="Car Resale Intelligence";let i=0;const tw=document.getElementById('tw');
(function t(){tw.textContent=txt.slice(0,i++);if(i<=txt.length)setTimeout(t,85)})();
document.querySelectorAll('[data-t]').forEach((el,k)=>{const T=+el.dataset.t,D=+el.dataset.d,P=el.dataset.p||'',S=el.dataset.s||'';let s=null;
 function f(ts){s=s||ts;const p=Math.min((ts-s)/1900,1),e=1-Math.pow(1-p,3);let v=(T*e).toFixed(D);
 if(D===0)v=v.replace(/\\B(?=(\\d{3})+(?!\\d))/g,',');el.textContent=P+v+S;if(p<1)requestAnimationFrame(f)}requestAnimationFrame(f)});
</script></body></html>"""


def landing(stats: dict) -> None:
    """Render the cinematic landing scene. stats: n, brands, cities, r2, acc."""
    rnd = random.Random(11)
    stars = "".join(
        f'<i style="left:{rnd.random() * 100:.1f}%;top:{rnd.random() * 52:.1f}%;width:{rnd.choice([1, 2, 2, 3])}px;'
        f'height:{rnd.choice([1, 2, 2, 3])}px;animation-delay:{rnd.random() * 4:.1f}s"></i>' for _ in range(90))
    cars, specs = [], [
        # kind, color, width, lane-bottom, direction, duration, delay
        ("suv", COLORS[1], 190, 82, "rtl", 15, -2), ("hatch", COLORS[2], 170, 82, "rtl", 11, -8),
        ("truck", COLORS[3], 200, 82, "rtl", 19, -13), ("sport", COLORS[0], 230, 14, "ltr", 8, -1),
        ("sedan", COLORS[4], 215, 14, "ltr", 12, -6), ("suv", COLORS[5], 220, 14, "ltr", 14, -10),
        ("hatch", COLORS[6], 200, 14, "ltr", 10, -3)]
    for kind, col, w, bottom, d, dur, delay in specs:
        cars.append(f'<div class="drive {d}" style="bottom:{bottom}px;animation:{d} {dur}s linear {delay}s infinite">'
                    f'{car_svg(kind, col, w)}</div>')
    items = [(stats["n"], 0, "", "", "Listings analysed"), (stats["brands"], 0, "", "", "Car brands"),
             (stats["cities"], 0, "", "", "Cities"), (stats["r2"], 3, "", "", "Best model R&sup2;"),
             (stats["acc"], 1, "", "%", "Best classifier accuracy")]
    stat_html = "".join(
        f'<div class="stat" style="animation-delay:{.2 * k:.1f}s"><b data-t="{v}" data-d="{d}" data-p="{p}" data-s="{s}">0</b><span>{l}</span></div>'
        for k, (v, d, p, s, l) in enumerate(items))
    html = (LANDING.replace("__CARCSS__", CAR_CSS).replace("__STARS__", stars)
            .replace("__FAR__", _skyline(3, 50, 120, "#0d1240", False)).replace("__NEAR__", _skyline(9, 40, 100, "#070a26", True))
            .replace("__LAMPS__", _lamps()).replace("__CARS__", "".join(cars)).replace("__STATS__", stat_html)
            .replace("__N__", f'{stats["n"]:,}').replace("__CITIES__", str(stats["cities"]))
            .replace("__BRANDS__", str(stats["brands"])).replace("__R2__", f'{stats["r2"]:.3f}')
            .replace("__ACC__", f'{stats["acc"]:.1f}'))
    render_html(html, 590)


HEADER = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@600;800&family=Inter:wght@400&display=swap');
html,body{margin:0;background:transparent;overflow:hidden;font-family:Inter,sans-serif}
.t{font-family:Orbitron,sans-serif;font-weight:800;font-size:clamp(22px,3.4vw,34px);color:#fff;text-shadow:0 0 18px __ACC__}
.s{color:#a9bde6;font-size:14px;margin:4px 0 10px}
.road{position:relative;height:50px;border-radius:14px;overflow:hidden;background:linear-gradient(#1b1d33,#0b0c18);border:1px solid rgba(0,229,255,.25)}
.dash{position:absolute;left:0;right:0;top:24px;height:3px;animation:dash 1s linear infinite;
 background:repeating-linear-gradient(90deg,#ffd54a 0 30px,transparent 30px 60px)}
@keyframes dash{to{background-position:-60px 0}}
__CARCSS__
</style></head><body><div class="t">__ICON__ __TITLE__</div><div class="s">__SUB__</div>
<div class="road"><div class="dash"></div>__CARS__</div></body></html>"""


def page_header(title: str, subtitle: str, icon: str = "🏎️", accent: str = "#00e5ff") -> None:
    cars = (f'<div class="drive ltr" style="bottom:3px;animation:ltr 7s linear infinite">{car_svg("sport", accent, 92, False)}</div>'
            f'<div class="drive rtl" style="bottom:3px;animation:rtl 10s linear -4s infinite">{car_svg("suv", "#ff2e93", 88, False)}</div>')
    html = (HEADER.replace("__CARCSS__", CAR_CSS).replace("__ACC__", accent).replace("__ICON__", icon)
            .replace("__TITLE__", escape(title)).replace("__SUB__", escape(subtitle)).replace("__CARS__", cars))
    render_html(html, 128)


def loader_html(text: str) -> str:
    return f'<div class="loader"><div class="ring"></div><div>{escape(text)}</div></div>'


def driving_loader() -> str:
    """Small road with a car driving across - shown while a prediction is computed."""
    return (
        '<div style="position:relative;height:84px;border-radius:14px;overflow:hidden;background:#0d0f1f;border:1px solid rgba(0,229,255,.3)">'
        '<style>' + CAR_CSS + '.dr{position:absolute;bottom:6px;left:0;animation:ltr 1.3s ease-in infinite}</style>'
        f'<div class="dr">{car_svg("sport", "#ff2e93", 130)}</div></div>')
