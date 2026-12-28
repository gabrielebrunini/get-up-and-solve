"""Cover: the front in two color versions and the full wrap of the winner. All sizes in points; front trim is 432 x 648."""
import math, os, subprocess, sys
from PIL import Image, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import config as cfg
from content import BLURB_TITLE
from book import FONTS
from rig import _path, box
from flatfig import paint, scrolling, rising, reaching, walking, spaced, INK, CORAL, CREAM, TEAL, WHITE

B = 9.0; W, H = 432.0, 648.0; SPINE = cfg.PAGES * 0.002252 * 72; NS = "Nunito Sans"
FILES = {600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}


def width(s, size, wt=900, ls=0): return ImageFont.truetype(f"{ROOT}/build/fonts/NunitoSans-{FILES[wt]}.ttf", 1000).getlength(s) * size / 1000 + ls * len(s)


def T(x, y, s, size, fill=INK, wt=900, anchor="start", ls=0, extra=""):
    s = s.replace("&", "&amp;")
    return f'<text x="{x:.2f}" y="{y:.2f}" font-family="{NS}" font-weight="{wt}" font-size="{size:.2f}" fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}" {extra}>{s}</text>'


def fit(s, w, wt=900): return w / width(s, 1, wt)


def R(x, y, w, h, fill, r=0, extra=""): return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{fill}" {extra}/>'


def fig(x, floor, k, scene, **colors): return f'<g transform="translate({x:.2f} {floor:.2f}) scale({k:.4f})">{paint(scene, k=k, **colors)}</g>'


SKIN = [("#c98a63", "#a96c48"), ("#7d4a2f", "#613722"), ("#edbf9b", "#cf9b75"), ("#a5673f", "#84502f")]


def tile(kind, x, y, s, c=INK, bg=WHITE, sk=0):
    """One puzzle tile, s points square."""
    o = R(x, y, s, s, bg, s * .1); u = s / 6; g = lambda d, w=.07: f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{s * w:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
    P = lambda *q: "M" + "L".join(f"{x + a * s:.2f} {y + b * s:.2f}" for a, b in q)
    if kind == "sudoku": o += g("".join(P((.12, t), (.88, t)) + P((t, .12), (t, .88)) for t in (.12, .373, .627, .88)), .05) + T(x + .245 * s, y + .335 * s, "3", s * .24, c, 900, "middle") + T(x + .5 * s, y + .59 * s, "1", s * .24, c, 900, "middle") + T(x + .755 * s, y + .843 * s, "2", s * .24, c, 900, "middle")
    if kind == "maze": o += g(P((.36, .14), (.14, .14), (.14, .86), (.62, .86)) + P((.58, .14), (.86, .14), (.86, .86), (.8, .86)) + P((.36, .14), (.36, .4), (.62, .4), (.62, .62)) + P((.14, .62), (.4, .62)) + P((.86, .4), (.8, .4)), .06)
    if kind == "word": o += "".join(T(x + (.22 + .28 * i) * s, y + (.31 + .28 * j) * s, ch, s * .24, c, 900, "middle") for j, r in enumerate(["CAT", "OWL", "GEM"]) for i, ch in enumerate(r)) + f'<rect x="{x + .08 * s:.2f}" y="{y + .375 * s:.2f}" width="{.84 * s:.2f}" height="{.27 * s:.2f}" rx="{.13 * s:.2f}" fill="none" stroke="{CORAL if c == INK else c}" stroke-width="{.05 * s:.2f}"/>'
    if kind == "nono": o += "".join(R(x + (.14 + .144 * i) * s, y + (.14 + .144 * j) * s, .144 * s + .15, .144 * s + .15, c) for j, r in enumerate(["01010", "11111", "11111", "01110", "00100"]) for i, ch in enumerate(r) if ch == "1")
    if kind == "dots": o += "".join(f'<circle cx="{x + a * s:.2f}" cy="{y + b * s:.2f}" r="{.05 * s:.2f}" fill="{c}"/>' for a, b in [(.5, .14), (.62, .38), (.88, .4), (.68, .57), (.76, .84), (.5, .68), (.24, .84)]) + g(P((.5, .14), (.62, .38), (.88, .4), (.68, .57), (.76, .84), (.5, .68), (.24, .84)), .045)
    return o


def maze_o(cx, cy, r, th, c, CREAM=CREAM):
    """The letter O as a round maze. Decoration only."""
    o = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}"/>'
    rng = [(r * .80, 200, 500), (r * .575, 20, 315), (r * .35, 235, 540)]
    for q, a, b in rng:
        P = [(cx + q * math.cos(math.radians(t)), cy + q * math.sin(math.radians(t))) for t in range(a, b + 1, 4)]
        o += '<path d="M' + "L".join(f"{x:.2f} {y:.2f}" for x, y in P) + f'" fill="none" stroke="{CREAM}" stroke-width="{th}" stroke-linecap="round"/>'
    for a, q1, q2 in ((200, .80, 1.05), (315, .575, .80), (90, .35, .575), (235, .35, .12)):
        c1, s1 = math.cos(math.radians(a)), math.sin(math.radians(a)); o += f'<path d="M{cx + r * q1 * c1:.2f} {cy + r * q1 * s1:.2f}L{cx + r * q2 * c1:.2f} {cy + r * q2 * s1:.2f}" stroke="{CREAM}" stroke-width="{th}" stroke-linecap="round"/>'
    return o


def ink(t):
    """Left and right edge of the letters themselves, in thousandths of the font size."""
    from fontTools.ttLib import TTFont
    F = TTFont(f"{ROOT}/build/fonts/NunitoSans-Black.ttf"); n = [F.getBestCmap()[ord(c)] for c in t]; u = 1000 / F["head"].unitsPerEm; g, h = F["glyf"], F["hmtx"]
    return g[n[0]].xMin * u, (sum(h[i][0] for i in n[:-1]) + g[n[-1]].xMax) * u


def squeezed(t, x, y, f, sq):
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({sq:.4f} 1)">' + T(-ink(t)[0] * f / 1000, 0, t, f, INK, extra='style="font-kerning:none"') + "</g>"


def subtitle_lines():
    a, b = cfg.SUBTITLE.split(": ", 1) if ": " in cfg.SUBTITLE else (cfg.SUBTITLE, "")
    return [a + ":", b] if b else [a]


def front(warm=True):
    """GET UP and SOLVE at the same size. The O is a maze, the rule is a pencil, and someone puts the phone down and gets up."""
    bg, band, pop = (CORAL, CREAM, CREAM) if warm else (CREAM, CORAL, CORAL); red, red2 = (CREAM, "#e6d7bd") if warm else (CORAL, "#cf4a2c")
    o = R(-B, -B, W + 3 * B, H + 2 * B, bg); m = 27; w = W - 2 * m; f = 146; cap = .705 * f; em = lambda t: (ink(t)[1] - ink(t)[0]) / 1000 * f
    y1 = 36 + cap; o += squeezed("GET UP", m, y1, f, w / em("GET UP"))
    ya = y1 + 38; o += T(m - 1, ya, "AND", 35, INK, 900); x0, x1, yc = m + 92, W - m, ya - 12.3
    o += R(x0 + 14, yc - 6, x1 - x0 - 44, 12, "#f4b740") + R(x0, yc - 6, 10, 12, TEAL, 3) + R(x0 + 8, yc - 6, 7, 12, INK) + f'<path d="M{x1 - 30} {yc - 6}L{x1} {yc}L{x1 - 30} {yc + 6}Z" fill="#edbf9b"/><path d="M{x1 - 10} {yc - 2}L{x1} {yc}L{x1 - 10} {yc + 2}Z" fill="{INK}"/>'
    y2 = ya + 13 + cap; r = cap / 2 + 1.5; gap = 3.5; sq = (w - 2 * r - 2 * gap) / (em("S") + em("LVE"))
    o += squeezed("S", m, y2, f, sq) + squeezed("LVE", W - m - em("LVE") * sq, y2, f, sq) + maze_o(m + em("S") * sq + gap + r, y2 - cap / 2, r, 5.6, pop, bg)
    y = y2 + 8
    for t in subtitle_lines(): fs = min(fit(t, w, 800), 19.5); y += fs * 1.0 + 5; o += T(m, y, t, fs, INK, 800)
    fl = 580; o += R(-B, fl, W + 3 * B, H + B - fl, band); k = 1.76; S = SKIN
    sk = lambda i: dict(skin=S[i][0], dark=S[i][1]); wood = dict(prop="#8a5a34")
    scenes = [scrolling(), rising(), reaching(), walking()]
    xs = spaced(scenes, 24.0, 408.0, k)
    o += fig(xs[0], fl, k, scenes[0], shirt=red, shirt2=red2, **sk(0), **wood) + fig(xs[1], fl, k, scenes[1], shirt=TEAL, shirt2="#0a3f3f", shorts=INK, shorts2="#000", **sk(2), **wood)
    o += fig(xs[2], fl, k, scenes[2], shirt="#f4b740", shirt2="#d99a1f", **sk(3)) + fig(xs[3], fl, k, scenes[3], shirt=red, shirt2=red2, **sk(1))
    t = [q.strip() for q in BLURB_TITLE.rstrip(".").split(".")]
    return o + T(W / 2, fl + 24, "  \u00b7  ".join(t), 12.6, INK, 800, "middle") + T(W / 2, fl + 46, cfg.AUTHOR, 15, INK, 900, "middle")


C = dict(coral=front, cream=lambda: front(False))


def shot(svg, w, h, out, scale=None, pdf=None):
    from playwright.sync_api import sync_playwright
    page = f'<!doctype html><meta charset="utf-8"><style>{FONTS}@page{{size:{w}pt {h}pt;margin:0}}*{{margin:0}}svg{{display:block}}</style>{svg}'
    os.makedirs(f"{ROOT}/build/out", exist_ok=True); t = f"{ROOT}/build/out/cover.html"; open(t, "w").write(page)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/local/bin/google-chrome")); g = b.new_page(viewport=dict(width=math.ceil(w / .75), height=math.ceil(h / .75)), device_scale_factor=scale or 1)
        g.goto("file://" + t); g.evaluate("document.fonts.ready"); g.wait_for_timeout(200)
        if out: g.screenshot(path=out, clip=dict(x=0, y=0, width=w / .75, height=h / .75))
        if pdf: g.pdf(path=pdf, width=f"{w / 72}in", height=f"{h / 72}in", print_background=True, prefer_css_page_size=True)
        b.close()


def front_svg(k): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}pt" height="{H}pt" viewBox="0 0 {W} {H}">{C[k]()}</svg>'


BACK = dict(
    hook=["Your thumb has done", "enough today."], sub="Give the rest of you a turn.",
    lead=["One small phone rule. One five-minute move. One puzzle.", "That is a whole day, and there are 30 of them."],
    points=[("30 phone rules", "Each one lasts a single day. You keep your phone."),
            ("30 five-minute moves", "Three drawings each, with an easier and a harder way."),
            ("60 puzzles and doodles", "Mazes, word searches, sudoku, codes, logic and more."),
            ("30 one-minute check-ins", "Just check the boxes. There is no journaling."),
            ("No dates, no apps, no codes to scan", "Start on any day. If you miss one, keep going.")],
    inside=[f"Inside: {cfg.PAGES} pages, 30 days, all the answers,", "and moves that need only a chair, a table,", "a wall and a doorway. You bring the pencil."],
    note=["For general information and entertainment. Not medical", "advice. Talk to a doctor before you start if you have an", "injury or a health condition."])
BAR = (3.875 * 72, 7.675 * 72, 144.0, 86.4)  # KDP barcode box measured from the sheet corner


def back_svg():
    """Back cover in sheet coordinates (bleed included)."""
    x = B + 33; end = B + W + SPINE + 1; o = R(0, 0, end, H + 2 * B, CORAL) + R(0, 589, end, 90, CREAM)
    o += f'<path d="M0 166H{B + W - 27}q18 0 18 18V600H0Z" fill="{CREAM}"/>'
    f = min(fit(t, W - 76) for t in BACK["hook"]); y = 64
    for t in BACK["hook"]: o += T(x, y, t, f, INK); y += f * 1.08
    o += T(x, y - 1, BACK["sub"], 19.5, INK, 700); y = 200
    for t in BACK["lead"]: o += T(x, y, t, 13.2, INK, 700); y += 18.5
    y += 17
    st = f'fill="none" stroke="{INK}" stroke-width="2.15" stroke-linecap="round" stroke-linejoin="round"'
    pic = [
        f'<rect x="11.2" y="6.2" width="12.6" height="22.6" rx="2.6" {st}/><path d="M15.4 25.2h4.2" {st}/>',
        f'<circle cx="17.5" cy="9.2" r="3.1" {st}/><path d="M17.5 12.6v7.2M17.5 15.2l-4.6 2.2M17.5 15.2l4.8 1.6M17.5 19.8l-3.4 8.2M17.5 19.8l4.2 8.2" {st}/>',
        f'<rect x="7.2" y="7.2" width="20.6" height="20.6" rx="1.6" {st}/><path d="M14.1 7.2v20.6M20.9 7.2v20.6M7.2 14.1h20.6M7.2 20.9h20.6" {st}/>' + T(10.6, 13.2, "3", 5.4, INK, 800, "middle") + T(17.5, 19.9, "1", 5.4, INK, 800, "middle") + T(24.4, 26.6, "2", 5.4, INK, 800, "middle"),
        f'<rect x="7.4" y="7.4" width="20.2" height="20.2" rx="3.2" {st}/><path d="M12.2 17.6l3.6 3.6 7.2-8.2" fill="none" stroke="{CORAL}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>',
        f'<rect x="7.6" y="9.2" width="19.8" height="18.4" rx="2.4" {st}/><path d="M7.6 14.4h19.8M12.4 6.6v4.4M22.6 6.6v4.4" {st}/><path d="M13.4 18.6l8.2 6.2M21.6 18.6l-8.2 6.2" fill="none" stroke="{CORAL}" stroke-width="2.3" stroke-linecap="round"/>',
    ]
    for i, (h, d) in enumerate(BACK["points"]):
        o += f'<g transform="translate({x} {y - 14})">' + R(0, 0, 35, 35, WHITE, 5) + pic[i] + "</g>"
        o += T(x + 47, y + 1, h, 14.2, INK, 900) + T(x + 47, y + 17, d, 12.2, INK, 600); y += 47.5
    y = 527
    for t in BACK["inside"]: o += T(x, y, t, 11, INK, 800); y += 14.5
    y += 9
    for t in BACK["note"]: o += T(x, y, t, 8.4, INK, 600); y += 11.2
    return o + R(*BAR, WHITE)


def wrap_svg(k):
    named = not cfg.AUTHOR.startswith("["); sw = 2 * B + 2 * W + SPINE; sh = H + 2 * B; cx = B + W + SPINE / 2
    o = back_svg() + f'<svg x="{B + W + SPINE:.2f}" y="0" width="{W + B + 3:.2f}" height="{sh}" viewBox="0 {-B} {W + B + 3} {sh}">{C[k]()}</svg>' 
    o += R(B + W + SPINE - 2, 589, 6, sh - 589, CREAM) + R(B + W + SPINE - 2, 0, 5, 589, CORAL)
    o += f'<g transform="translate({cx:.2f} {B + 30}) rotate(90)">' + T(0, 2.4, cfg.TITLE.upper(), 8.8, INK, 900, ls=1.1) + (T(H - 60, 2.4, cfg.AUTHOR.upper(), 8.8, INK, 700, "end", 1) if named else "") + "</g>"
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{sw + 3}pt" height="{sh}pt" viewBox="0 0 {sw + 3} {sh}">{o}</svg>', sw, sh


WINNER = "coral"

if __name__ == "__main__":
    os.makedirs(f"{ROOT}/cover", exist_ok=True); out = f"{ROOT}/build/out"
    for k in C: shot(front_svg(k), W, H, f"{ROOT}/cover/front_{k}.png", 2)
    shot(front_svg(WINNER), W, H, f"{out}/front.png", 1800 / 576); Image.open(f"{out}/front.png").convert("RGB").resize((1800, 2700)).save(f"{ROOT}/cover_front.jpg", quality=94, dpi=(300, 300))
    v, sw, sh = wrap_svg(WINNER); shot(v, sw + 3, sh, f"{out}/wrap.png", 2, f"{out}/wrap_rgb.pdf")
    subprocess.run(["gs", "-q", "-dNOPAUSE", "-dBATCH", "-sDEVICE=pdfwrite", "-dCompatibilityLevel=1.4", "-sColorConversionStrategy=CMYK", "-dProcessColorModel=/DeviceCMYK", "-dFIXEDMEDIA", f"-dDEVICEWIDTHPOINTS={sw}", f"-dDEVICEHEIGHTPOINTS={sh}", "-dEmbedAllFonts=true", "-dSubsetFonts=true", "-dAutoRotatePages=/None", f"-sOutputFile={ROOT}/cover_fullwrap.pdf", f"{out}/wrap_rgb.pdf"], check=True)
