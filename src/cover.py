"""Cover: three front concepts, thumbnails, and the full wrap of the winner. All sizes in points; front trim is 432 x 648."""
import json, math, os, random, subprocess, sys
from PIL import Image, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import config as cfg
from content import BLURB_TITLE
from book import FONTS
from rig import _path, box
from flatfig import side, INK, CORAL, CREAM, TEAL, WHITE

HY, AY = 50.3, 3.3; B = 9.0; W, H = 432.0, 648.0; SPINE = .225 * 72; NS = "Nunito Sans"
FILES = {600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}


def width(s, size, wt=900, ls=0): return ImageFont.truetype(f"{ROOT}/build/fonts/NunitoSans-{FILES[wt]}.ttf", 1000).getlength(s) * size / 1000 + ls * len(s)


def T(x, y, s, size, fill=INK, wt=900, anchor="start", ls=0, extra=""):
    s = s.replace("&", "&amp;")
    return f'<text x="{x:.2f}" y="{y:.2f}" font-family="{NS}" font-weight="{wt}" font-size="{size:.2f}" fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}" {extra}>{s}</text>'


def fit(s, w, wt=900): return w / width(s, 1, wt)


def R(x, y, w, h, fill, r=0, extra=""): return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{fill}" {extra}/>'


def fig(x, floor, k, **a):
    flip = a.pop("flip", False)
    return f'<g transform="translate({x:.2f} {floor:.2f}) scale({-k if flip else k:.4f} {k:.4f})">{side(**a)}</g>'


def walk(stride=21, lean=86, swing=36, bend=52, lift=6, **k):
    return dict(hip=(0, HY - stride * .13 - .8), torso=lean, leg=dict(to=(stride * .98, AY + 1.6), end=16, bend=1), leg2=dict(to=(-stride * 1.1, AY + lift), end=-38, bend=1), arm=(-90 - swing, -90 - swing + bend), arm2=(-90 + swing, -90 + swing + bend + 6), **k)


SKIN = [("#c98a63", "#a96c48"), ("#7d4a2f", "#613722"), ("#edbf9b", "#cf9b75"), ("#a5673f", "#84502f")]


def ribbon(top, thick, fill, edge, x0=-20, x1=460): return R(x0, top, x1 - x0, thick, fill) + R(x0, top + thick, x1 - x0, 3.2, edge)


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


def cta(y, fg, bg, size=12.4):
    t = BLURB_TITLE; a = [s.strip() for s in t.rstrip(".").split(".")]
    s = "  \u00b7  ".join(a); return R(-B, y, W + 2 * B, 648 + B - y, bg) + T(W / 2, y + (H - y) / 2 + 1.5, s, size, fg, 800, "middle")


# ------------------------------------------------------------------ concepts

def concept_a():
    """Figure steps off the feed, which turns into a path of puzzles."""
    o = R(-B, -B, W + 3 * B, H + 2 * B, CORAL); m = 30; w = W - 2 * m
    o += T(m - 1, 63, "Scroll Less,", 43, CREAM, 900)
    f = fit("MOVE", w); f2 = fit("MORE", w); h1 = .705 * f; y1 = 78 + h1; y2 = y1 + 14 + .705 * f2
    o += T(m - 5, y1, "MOVE", f * 1.015, CREAM) + T(m - 5, y2, "MORE", f2 * 1.015, CREAM)
    s = cfg.SUBTITLE; fs = fit(s, w, 800); o += T(m, y2 + 29, s, fs, INK, 800)
    fl = 530
    o += R(-B, 592, W + 3 * B, H + B - 592, INK)
    o += R(-B, fl, W + 3 * B, 62, CREAM)
    o += f'<g transform="translate(76 {fl + 2}) rotate(-7)"><rect x="-47" y="-176" width="94" height="190" rx="15" fill="{INK}"/><path d="M-39 -158a8 8 0 0 1 8 -8h62a8 8 0 0 1 8 8V14h-78Z" fill="{CREAM}"/>'
    for i in range(3): o += f'<circle cx="-27" cy="{-148 + i * 50}" r="6" fill="{TEAL}"/>' + R(-16, -153 + i * 50, 44, 4, INK, 2) + R(-16, -146 + i * 50, 28, 4, INK, 2) + R(-33, -137 + i * 50, 66, 24, ["#e6d7bd", CORAL, "#e6d7bd"][i], 3)
    o += "</g>" + "".join(tile(k, 9 + i * 53, fl + 9, 45, INK, WHITE) for i, k in enumerate(["word", "maze", "sudoku", "nono", "dots", "sudoku", "maze", "word"]))
    o += fig(270, fl, 2.0, **walk(24, 85, 40, 60, 7, hair="bun", head=93))
    t = [s.strip() for s in BLURB_TITLE.rstrip(".").split(".")]
    return o + T(W / 2, 624, "  \u00b7  ".join(t), 12.6, CREAM, 800, "middle")


def maze_o(cx, cy, r, th, c, CREAM=CREAM):
    """The letter O as a round maze. Uses the verified maze of Day 23, thinned to three rings."""
    o = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}"/>'
    rng = [(r * .80, 200, 500), (r * .575, 20, 315), (r * .35, 235, 540)]
    for q, a, b in rng:
        P = [(cx + q * math.cos(math.radians(t)), cy + q * math.sin(math.radians(t))) for t in range(a, b + 1, 4)]
        o += '<path d="M' + "L".join(f"{x:.2f} {y:.2f}" for x, y in P) + f'" fill="none" stroke="{CREAM}" stroke-width="{th}" stroke-linecap="round"/>'
    for a, q1, q2 in ((200, .80, 1.05), (315, .575, .80), (90, .35, .575), (235, .35, .12)):
        c1, s1 = math.cos(math.radians(a)), math.sin(math.radians(a)); o += f'<path d="M{cx + r * q1 * c1:.2f} {cy + r * q1 * s1:.2f}L{cx + r * q2 * c1:.2f} {cy + r * q2 * s1:.2f}" stroke="{CREAM}" stroke-width="{th}" stroke-linecap="round"/>'
    return o


def concept_b(warm=False):
    """Type first. The two Os are a maze and a five-minute clock. Four people move along the bottom."""
    bg, band, pop = (CORAL, CREAM, CREAM) if warm else (CREAM, CORAL, CORAL); red, red2 = (CREAM, "#e6d7bd") if warm else (CORAL, "#cf4a2c")
    o = R(-B, -B, W + 3 * B, H + 2 * B, bg); m = 27; w = W - 2 * m
    o += T(m, 65, "Scroll Less,", 46, INK, 900)
    f = 158; gap = 3.0
    def ink(t):
        from fontTools.ttLib import TTFont
        F = TTFont(f"{ROOT}/build/fonts/NunitoSans-Black.ttf"); n = [F.getBestCmap()[ord(c)] for c in t]; u = 1000 / F["head"].unitsPerEm; g, h = F["glyf"], F["hmtx"]
        return g[n[0]].xMin * u, 0, (sum(h[i][0] for i in n[:-1]) + g[n[-1]].xMax) * u, 0
    cap = .705 * f; y1 = 84 + cap; y2 = y1 + 17 + cap; r = cap / 2 + 1.5
    for y, a, b, kind in ((y1, "M", "VE", "maze"), (y2, "M", "RE", "clock")):
        ba, bb = ink(a), ink(b); wa, wb = (ba[2] - ba[0]) / 1000, (bb[2] - bb[0]) / 1000
        sq = (w - 2 * r - 2 * gap) / (wa + wb) / f  # narrow the letters so each round O gets its own space
        o += f'<g transform="translate({m} {y}) scale({sq:.4f} 1)">' + T(-ba[0] * f / 1000, 0, a, f, INK) + "</g>"
        xb = W - m - wb * f * sq; o += f'<g transform="translate({xb:.2f} {y}) scale({sq:.4f} 1)">' + T(-bb[0] * f / 1000, 0, b, f, INK) + "</g>"
        cx = m + wa * f * sq + gap + r; cy = y - cap / 2
        if kind == "maze": o += maze_o(cx, cy, r, 5.6, pop, bg)
        else:
            o += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{TEAL}"/><circle cx="{cx}" cy="{cy}" r="{r * .74}" fill="{CREAM}"/>'
            o += f'<path d="M{cx} {cy}V{cy - r * .74:.2f}A{r * .74:.2f} {r * .74:.2f} 0 0 1 {cx + r * .37:.2f} {cy - r * .641:.2f}Z" fill="{CORAL}"/>'
            for i in range(12):
                c1, s1 = math.cos(i * math.pi / 6), math.sin(i * math.pi / 6); o += f'<path d="M{cx + r * .6 * c1:.2f} {cy + r * .6 * s1:.2f}L{cx + r * .68 * c1:.2f} {cy + r * .68 * s1:.2f}" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>'
            o += f'<path d="M{cx} {cy}L{cx + r * .26:.2f} {cy - r * .45:.2f}M{cx} {cy}V{cy - r * .36:.2f}" stroke="{INK}" stroke-width="5" stroke-linecap="round"/><circle cx="{cx}" cy="{cy}" r="4.5" fill="{INK}"/>'
    s = cfg.SUBTITLE; fs = fit(s, w, 800); o += T(m, y2 + 32, s, fs, INK, 800)
    fl = 572; o += R(-B, fl, W + 3 * B, H + B - fl, band)
    k = 1.72; S = SKIN
    o += fig(62, fl, k, hip=(0, HY), torso=90, leg=(4, -92, -8), leg2=(-90, -90, 0), arm=(-94, -84), arm2=(84, 88), hair="curly", skin=S[1][0], dark=S[1][1], shirt=red, shirt2=red2)
    ch = lambda q: "".join(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>' for d in q)
    o += ch([f"M133 {fl - 3}L137 {fl - 38}H168L172 {fl - 3}M137 {fl - 38}L131 {fl - 80}"])
    o += fig(172, fl, k, hip=(-6, 31), torso=62, neck=70, head=80, leg=dict(to=(9, AY), bend=1), leg2=dict(to=(6, AY), bend=1), arm=(2, 6), hair="bob", skin=S[2][0], dark=S[2][1], shirt=TEAL, shirt2="#0a3f3f", shorts=INK, shorts2="#000")
    o += fig(270, fl, k, hip=(0, HY), torso=90, leg=(-89, -90, 0), leg2=(-93, -91, 0), arm=(80, 88), arm2=(72, 84), hair="short", skin=S[3][0], dark=S[3][1], shirt="#f4b740", shirt2="#d99a1f")
    o += fig(360, fl, k, **walk(21, 86, 36, 58, 6, hair="bun", skin=S[0][0], dark=S[0][1], shirt=red, shirt2=red2))
    t = [s.strip() for s in BLURB_TITLE.rstrip(".").split(".")]
    return o + T(W / 2, fl + 42, "  \u00b7  ".join(t), 12.6, INK, 800, "middle")


def concept_c():
    """Flat lay: sneakers, pencil, puzzle page."""
    o = R(-B, -B, W + 3 * B, H + 2 * B, TEAL); m = 30; w = W - 2 * m
    o += T(W / 2, 62, "Scroll Less,", 40, CREAM, 900, "middle"); f = fit("MOVE MORE", w); o += T(W / 2, 62 + 17 + .705 * f, "MOVE MORE", f, CREAM, 900, "middle")
    s = cfg.SUBTITLE; o += T(W / 2, 170, s, fit(s, w, 800), CREAM, 800, "middle")
    o += f'<g transform="translate(150 370) rotate(-8)">' + R(-105, -150, 210, 290, CREAM, 6) + "".join(tile(k, -88 + 92 * (i % 2), -132 + 92 * (i // 2), 84, INK, WHITE) for i, k in enumerate(["sudoku", "maze", "word", "nono", "dots", "sudoku"])) + "</g>"
    o += f'<g transform="translate(240 520) rotate(-38)">' + R(-110, -8, 190, 16, CORAL) + R(-128, -8, 18, 16, "#e6d7bd", 3) + f'<path d="M80 -8L108 0L80 8Z" fill="#edbf9b"/><path d="M99 -2.6L108 0L99 2.6Z" fill="{INK}"/></g>'
    for x, rot in ((318, 6), (382, 14)):
        o += f'<g transform="translate({x} 330) rotate({rot}) scale(1.05)"><path d="M0 -92C24 -92 30 -60 27 -30C25 -8 24 20 25 50C26 78 14 88 0 88S-26 78 -25 50C-24 20 -25 -8 -27 -30C-30 -60 -24 -92 0 -92Z" fill="{CREAM}"/><path d="M0 -84C18 -84 23 -58 21 -32C19 -8 18 20 19 48C20 70 11 80 0 80S-20 70 -19 48C-18 20 -19 -8 -21 -32C-23 -58 -18 -84 0 -84Z" fill="{CORAL}"/><ellipse cx="0" cy="44" rx="13" ry="28" fill="{INK}"/>' + "".join(f'<path d="M-11 {y}L11 {y + 5}M11 {y}L-11 {y + 5}" stroke="{CREAM}" stroke-width="3" stroke-linecap="round"/>' for y in (-38, -25, -12, 1)) + "</g>"
    return o + cta(590, CREAM, INK)


C = dict(A=concept_a, B=lambda: concept_b(True), B_cream=concept_b, C=concept_c)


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
    lead=["One small phone rule. One five-minute move. One puzzle.", "That is the whole day. Then you do it 29 more times."],
    points=[("30 phone rules", "Each one lasts a single day. No quitting your phone."),
            ("30 five-minute moves", "Three drawings each, with an easier and a harder way."),
            ("60 puzzles and doodles", "Mazes, word searches, sudoku, codes, logic and more."),
            ("30 one-minute check-ins", "Tick boxes. No journaling, no essays."),
            ("No dates, no apps, no codes to scan", "Start on any day. Miss one. Carry on.")],
    inside=["Inside: 100 pages, 30 days, all the answers,", "and moves that need only a chair, a wall and", "a doorway. You bring the pencil."],
    note=["For general information and entertainment. Not medical", "advice. Talk to a doctor before you start if you have an", "injury or a health condition."])
BAR = (3.875 * 72, 7.675 * 72, 144.0, 86.4)  # KDP barcode box measured from the sheet corner


def back_svg():
    """Back cover in sheet coordinates (bleed included)."""
    x = B + 33; end = B + W + SPINE + 1; o = R(0, 0, end, H + 2 * B, CORAL) + R(0, 581, end, 90, CREAM)
    o += f'<path d="M0 166H{B + W - 27}q18 0 18 18V600H0Z" fill="{CREAM}"/>'
    f = min(fit(t, W - 76) for t in BACK["hook"]); y = 64
    for t in BACK["hook"]: o += T(x, y, t, f, INK); y += f * 1.08
    o += T(x, y - 1, BACK["sub"], 19.5, INK, 700); y = 200
    for t in BACK["lead"]: o += T(x, y, t, 13.2, INK, 700); y += 18.5
    y += 17
    st = f'fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"'
    pic = [f'<rect x="10" y="4" width="15" height="27" rx="3.5" {st}/><path d="M15.5 26.5h4" {st}/>',
           fig(17, 32, .29, **walk(21, 86, 36, 58, 6, hair="bun", shirt=CORAL, shirt2="#cf4a2c")), tile("sudoku", 0, 0, 35, INK, WHITE),
           f'<rect x="6" y="6" width="23" height="23" rx="4" {st}/><path d="M11.5 18l5 5L24 12" {st.replace(INK, CORAL).replace("2.4", "3.6")}/>',
           f'<rect x="5" y="7" width="25" height="22" rx="3.5" {st}/><path d="M5 13.5h25M12 4v5M23 4v5" {st}/><path d="M13 18l9 7M22 18l-9 7" {st.replace(INK, CORAL).replace("2.4", "3")}/>']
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
    o += R(B + W + SPINE - 2, 581, 6, sh - 581, CREAM) + R(B + W + SPINE - 2, 0, 5, 581, CORAL)
    o += f'<g transform="translate({cx:.2f} {B + 30}) rotate(90)">' + T(0, 2.4, cfg.TITLE.upper(), 8.8, INK, 900, ls=1.1) + (T(H - 60, 2.4, cfg.AUTHOR.upper(), 8.8, INK, 700, "end", 1) if named else "") + "</g>"
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{sw + 3}pt" height="{sh}pt" viewBox="0 0 {sw + 3} {sh}">{o}</svg>', sw, sh


WINNER = "B"

if __name__ == "__main__":
    os.makedirs(f"{ROOT}/cover", exist_ok=True); out = f"{ROOT}/build/out"
    for k in C: shot(front_svg(k), W, H, f"{ROOT}/cover/concept_{k}.png", 2)
    shot(front_svg(WINNER), W, H, f"{out}/front.png", 1800 / 576); Image.open(f"{out}/front.png").convert("RGB").resize((1800, 2700)).save(f"{ROOT}/cover_front.jpg", quality=94, dpi=(300, 300))
    v, sw, sh = wrap_svg(WINNER); shot(v, sw + 3, sh, f"{out}/wrap.png", 2, f"{out}/wrap_rgb.pdf")
    subprocess.run(["gs", "-q", "-dNOPAUSE", "-dBATCH", "-sDEVICE=pdfwrite", "-dCompatibilityLevel=1.4", "-sColorConversionStrategy=CMYK", "-dProcessColorModel=/DeviceCMYK", "-dFIXEDMEDIA", f"-dDEVICEWIDTHPOINTS={sw}", f"-dDEVICEHEIGHTPOINTS={sh}", "-dEmbedAllFonts=true", "-dSubsetFonts=true", "-dAutoRotatePages=/None", f"-sOutputFile={ROOT}/cover_fullwrap.pdf", f"{out}/wrap_rgb.pdf"], check=True)
