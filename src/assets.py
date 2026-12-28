"""Exports the illustrations, the manuscript and the mockup images from the same data as the book."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import config as cfg, moves, icons
from config import first_page
from book import FONTS, P, ROOT, solpage
from content import *


def illustrations():
    from playwright.sync_api import sync_playwright
    d = f"{ROOT}/illustrations"; [os.makedirs(f"{d}/{k}", exist_ok=True) for k in ("svg", "png")]; todo = []
    slug = lambda s: "".join(c if c.isalnum() else "-" for c in s.lower()).replace("--", "-").strip("-")
    for n in range(1, 31):
        v = moves.panel_svg(n, 351, 186); v = v[0] if isinstance(v, tuple) else v; todo.append((f"day{n:02d}-{slug(DAYS[n]['move'])}", v))
        v = icons.icon(n, 54); v = v if "xmlns" in v else v.replace("<svg", '<svg xmlns="http://www.w3.org/2000/svg"', 1); todo.append((f"day{n:02d}-rule-icon", v))
    for kind in ("svg", "png"):
        for old in set(os.listdir(f"{d}/{kind}")) - {f"{name}.{kind}" for name, _ in todo}: os.remove(f"{d}/{kind}/{old}")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/local/bin/google-chrome")); g = b.new_page(viewport=dict(width=600, height=400), device_scale_factor=300 / 96)
        for name, v in todo:
            open(f"{d}/svg/{name}.svg", "w").write(v); f = f"{ROOT}/build/out/i.html"; open(f, "w").write(f"<meta charset=utf-8><style>{FONTS}*{{margin:0}}svg{{display:block}}</style>{v}")
            g.goto("file://" + f); g.evaluate("document.fonts.ready"); g.locator("svg").first.screenshot(path=f"{d}/png/{name}.png")
            Image.open(f"{d}/png/{name}.png").convert("L").save(f"{d}/png/{name}.png", dpi=(300, 300), optimize=True)
        b.close()
    print(len(todo), "illustrations")


def manuscript():
    o = [f"# {cfg.TITLE}", f"## {cfg.SUBTITLE}", "", "Every word in the interior, page by page. Generated from `src/content.py` by `src/assets.py`. Puzzle contents are in `puzzles/puzzles.json`.", ""]
    pg = lambda n, t: o.extend(["", f"### Page {n}: {t}", ""]); add = lambda *x: [o.extend([str(i), ""]) for i in x]
    tick = lambda xs: o.extend([f"- [ ] {i}" for i in xs] + [""])
    pg(1, "Title"); add(cfg.TITLE, cfg.SUBTITLE, cfg.AUTHOR)
    pg(2, "Copyright and safety"); add(*[c.format(year=cfg.YEAR, author=cfg.AUTHOR) for c in COPYRIGHT], f"**{SAFETY_TITLE}**", *SAFETY)
    pg(f"{cfg.CONTENTS} and {cfg.CONTENTS + 1}", CONTENTS_TITLE); o.extend(["| Day | Rule | Movement | Page |", "|---|---|---|---|"] + [f"| {d} | {DAYS[d]['short']} | {DAYS[d]['move']} | {first_page(d)} |" for d in DAYS] + [""]); add(CONTENTS_NOTE)
    pg(cfg.WELCOME, WELCOME_TITLE); add(*WELCOME, *[f"**{a}. {b}.** {c}" for a, b, c in WELCOME_PARTS], f"**{WELCOME_NEED[0]}:** {WELCOME_NEED[1]}", *[f"**{a}** {b}" for a, b in WELCOME_RULES], WELCOME_CARE)
    pg(cfg.HOW, HOW_TITLE); add(HOW_INTRO, *[f"**{n}. {t}.** {s}" for n, t, s in HOW_STEPS], *[f"**{a}.** {b}" for a, b in HOW_LEVELS], HOW_END)
    pg(cfg.ONE_DAY, DAY_TITLE); add(DAY_INTRO, *[f"**{a}.** {b}" for a, b in DAY_BLOCKS], *[f"**{a}.** {b}" for a, b in DAY_WEEKS], f"**{DAY_TRY[0]}.** {DAY_TRY[1]}", DAY_NOTE)
    pg(cfg.START, START_TITLE); add(START_INTRO)
    for a, b, c in START: add(f"**{a}**", b); tick(c)
    add(f"**{START_BASE[0]}**", START_BASE[1], START_BASE[2], f"*{START_END}*")
    pg(cfg.SWAPS, SWAP_TITLE); add(SWAP_INTRO); tick(SWAPS)
    for d in range(1, 31):
        x = DAYS[d]; m, q = P["main"][d], P["quick"][d]; w = week(d)
        pg(first_page(d), f"Day {d}, rule and movement"); add(f"DAY {d:02d} | WEEK {w}: {WEEKS[w]}")
        if d in (1, 8, 15, 22): add(WEEK_LINE[w])
        add(f"**Today's screen rule:** {x['rule']}", f"**Why it helps.** {x['why']}"); o.extend([f"- {i}" for i in x["how"]] + [""])
        if x["menu"]: tick(x["menu"])
        add(f"**5-minute movement break: {x['move']}**", f"Where: {x['where']}. Level: {x['level']}. Good for: {x['good']}"); o.extend([f"{i}. {s}" for i, s in enumerate(x["steps"], 1)] + [""])
        add(f"**{x['dose']}**", f"Easier: {x['easier']}", f"Harder: {x['harder']}", f"Take care: {x['safety']}", f"Illustration: `illustrations/svg/day{d:02d}-*.svg`")
        pg(first_page(d) + 1, f"Day {d}, Brain Break"); add(f"**{x['title']}** ({m['type']})", x["instr"], *([" ".join(GRID_KEY)] if m["type"] == "nonogram" else []), f"*{x['quip']}*", "There are no wrong answers here." if m["type"] in ("symmetry", "doodle") else f"Answer on page {solpage(d)}")
        pg(first_page(d) + 2, f"Day {d}, check-in"); add(" / ".join(CHECKS), "My urge to scroll today: 1 2 3 4 5 (1 = very weak, 5 = very strong). My energy today: low, okay, full", "Screen time: ____ h ____ m. Today in one word: ____")
        if d % 7 == 0: add(f"**Week {d // 7}.** Fill in a circle for each day you kept your window. (7 circles)")
        add(x["cheer"], f"**Quick Break: {x['qtitle']}** ({q['type']})", x["qinstr"].format(goal=GOALS.get(d, "")), f"Answer on page {solpage(d)}")
    pg(cfg.KEEPERS, KEEP_TITLE); add(KEEP_INTRO, f"**{KEEP_PICK[0]}** {KEEP_PICK[1]}"); tick(KEEP_MENU); add(f"**{KEEP_MOVE[0]}** {KEEP_MOVE[1]}"); tick(KEEP_MOVES); add(f"**{KEEP_LINE[0]}** {KEEP_LINE[1]}. {KEEP_LINE[2]}: ____ h ____ m. {KEEP_LINE[3]}: ____ h ____ m", f"**{KEEP_WORTH[0]}**"); tick(KEEP_WORTH[1]); add(f"*{KEEP_END}*")
    pg(cfg.TRACKER, TRACK_TITLE); add(TRACK_INTRO, *[f"{t}: ____" for t in TRACK_RULES], "Thirty numbered boxes, each with three small boxes to check.", TRACK_END + "____")
    pg(cfg.CLOSING, CLOSE_TITLE); add(*CLOSE, f"**{CLOSE_SIGN}**", cfg.AUTHOR)
    for n in range(cfg.SOLUTIONS, cfg.PAGES + 1): pg(n, SOL_TITLE); add("Answers drawn from the puzzle data.")
    open(f"{ROOT}/manuscript.md", "w").write("\n".join(o).replace("\n\n\n", "\n\n") + "\n"); print("manuscript.md", len(o))


def warp(im, quad, size):
    """Perspective-paste im into a canvas of the given size at the four corners tl, tr, br, bl."""
    import cv2
    a = np.array(im.convert("RGBA")); h, w = a.shape[:2]
    m = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(quad))
    return Image.fromarray(cv2.warpPerspective(a, m, size, flags=cv2.INTER_AREA))


def mockup():
    import subprocess
    S = (2000, 2000); bg = Image.new("RGBA", S, "#efe6d6"); d = ImageDraw.Draw(bg); d.rectangle((0, 1560, 2000, 2000), fill="#e2d5bf")
    front = Image.open(f"{ROOT}/cover_front.jpg"); wrap = Image.open(f"{ROOT}/build/out/wrap.png").convert("RGB"); k = wrap.width / ((12.25 + cfg.PAGES * 0.002252) * 72 + 3)
    sp = wrap.crop((int(441 * k), int(9 * k), int((441 + cfg.PAGES * 0.002252 * 72) * k), int(657 * k))).resize((60, 2700)); sp = sp.point(lambda v: int(v * .78))
    fq = [(560, 250), (1500, 330), (1500, 1650), (560, 1790)]; sq = [(515, 275), (560, 250), (560, 1790), (515, 1750)]
    sh = Image.new("L", S, 0); ImageDraw.Draw(sh).polygon([(520, 1745), (560, 1790), (1500, 1650), (1790, 1690), (1500, 1800), (640, 1880)], fill=120); bg.paste(Image.new("RGBA", S, "#3a2f22"), (0, 0), sh.filter(ImageFilter.GaussianBlur(32)))
    for im, qd in ((sp, sq), (front, fq)): bg.alpha_composite(warp(im, qd, S))
    bg.convert("RGB").save(f"{ROOT}/cover/mockup_book.jpg", quality=92)
    f = first_page; one = [f(1), f(1) + 1, f(1) + 2]; four = [f(13) + 1, f(18) + 1, f(26) + 1, f(26) + 2]; pages = dict.fromkeys(one + four)
    for n in pages:
        subprocess.run(["pdftoppm", "-r", "150", "-f", str(n), "-l", str(n), "-singlefile", "-gray", "-png", f"{ROOT}/interior.pdf", f"{ROOT}/build/out/pg{n}"], check=True); pages[n] = Image.open(f"{ROOT}/build/out/pg{n}.png").convert("RGB")

    def lay(ns, w, name, bgc, cols=None):
        cols = cols or len(ns); hh = int(w * 1.5); g = 50; rows = math.ceil(len(ns) / cols); c = Image.new("RGB", (cols * w + (cols + 1) * g, rows * hh + (rows + 1) * g), bgc)
        for i, n in enumerate(ns):
            x, y = g + (i % cols) * (w + g), g + (i // cols) * (hh + g); s = Image.new("L", c.size, 0); ImageDraw.Draw(s).rectangle((x + 8, y + 12, x + w + 8, y + hh + 12), fill=90); c.paste("#1d1b1a", (0, 0), s.filter(ImageFilter.GaussianBlur(10))); c.paste(pages[n].resize((w, hh), Image.LANCZOS), (x, y))
        c.save(f"{ROOT}/cover/{name}.jpg", quality=92)
    lay(one, 620, "inside_one_day", "#f2603f"); lay(four, 620, "inside_puzzles", "#fbf1df", 2)


if __name__ == "__main__":
    illustrations(); manuscript(); mockup()
