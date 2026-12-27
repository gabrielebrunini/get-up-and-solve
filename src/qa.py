"""Automated checks on the finished files. Writes docs/qa_results.json and prints a table. Exit code 1 on any failure."""
import json, os, re, subprocess, sys
import cmudict, pymupdf
import numpy as np
from PIL import Image
import config as cfg, poses_check
from config import first_page
from book import P, ROOT, SPLIT, solpage
from content import *
import content

R = []
def ok(name, good, note=""): R.append(dict(check=name, result="PASS" if good else "FAIL", detail=str(note))); print("PASS" if good else "FAIL", "|", name, "|", note)


doc = pymupdf.open(f"{ROOT}/interior.pdf"); N = len(doc); pages = [p.get_text() for p in doc]; flat = [re.sub(r"\s+", " ", t).replace("\u2019", "'") for t in pages]
ok(f"Interior has exactly {cfg.PAGES} pages", N == cfg.PAGES, N)
ok("Every page is 6 x 9 in", all(abs(p.rect.width - 432) < .2 and abs(p.rect.height - 648) < .2 for p in doc), {tuple(round(v, 1) for v in (p.rect.width, p.rect.height)) for p in doc})

# ink inside the margins, from pixels at 150 dpi
subprocess.run(["pdftoppm", "-r", "150", "-gray", f"{ROOT}/interior.pdf", f"{ROOT}/build/out/qa"], check=True); bad = []; tones = []
for i in range(1, N + 1):
    a = np.array(Image.open(f"{ROOT}/build/out/qa-{i:03d}.pgm")); y, x = np.where(a < 200); l, r = (.625, .5) if i % 2 else (.5, .625)
    m = [x.min() / 150 - l, 6 - (x.max() + 1) / 150 - r, y.min() / 150 - .6, 9 - (y.max() + 1) / 150 - .6]
    if min(m) < -.012: bad.append((i, [round(v, 3) for v in m]))
ok("No ink outside the margins (150 dpi pixel scan, tolerance 0.012 in)", not bad, bad or f"{N} pages clean")

fonts = {(f[3], f[2]) for p in doc for f in p.get_fonts()}; emb = all(doc.extract_font(f[0])[3] for p in doc for f in p.get_fonts())
ok("All interior fonts embedded", emb, sorted({n.split("+")[-1] for n, _ in fonts}))
ok("No raster images in the interior (vector art, so 300 dpi rule is met)", not any(p.get_images() for p in doc), sum(len(p.get_images()) for p in doc))
sizes, colors, thin = {}, set(), {}
for i, p in enumerate(doc, 1):
    for b in p.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if s["text"].strip(" \u00b7."): sizes.setdefault(round(s["size"], 1), set()).add(i)
    for g in p.get_drawings():
        for c in (g["color"], g["fill"]):
            if c: colors.add(tuple(round(v, 2) for v in c))
        if g["color"] and g["width"] and g["width"] < .985: thin.setdefault(round(g["width"], 2), set()).add(i)
ok("Smallest text is 9 pt or more", min(sizes) >= 8.95, f"smallest {min(sizes)} pt")
ok("Strokes are 1 pt or more", not thin, thin or "none thinner")
ok("Pure black and white, no gray fills", all(set(c) <= {0.0, 1.0} for c in colors), colors)

# numbering and references
bad = []
for d in range(1, 31):
    a, b, c = flat[first_page(d) - 1:first_page(d) + 2]
    if f"DAY {d:02d}" not in a or f"DAY {d:02d}" not in b or f"DAY {d:02d} OF 30" not in c: bad.append(d)
ok("Day number matches on pages A, B and C", not bad, bad or "30 of 30")
bad = [i + 1 for i in range(1, N) if not re.search(rf"(^|\D){i + 1}(\D|$)", pages[i])]
ok(f"Page numbers present on pages 2 to {N}", not bad, bad or f"{N - 1} of {N - 1}")
bad = []; count = 0
for d in range(1, 31):
    for slot, pg in (("main", first_page(d)), ("quick", first_page(d) + 1)):
        art = P[slot][d]["type"] in ("symmetry", "doodle"); m = re.search(r"Answer on page (\d+)", flat[pg])
        if art != (m is None): bad.append((d, slot)); continue
        if m:
            count += 1; lab = f"Day {d}" + (" Quick" if slot == "quick" else "")
            if int(m[1]) != solpage(d) or not re.search(rf"{lab}(?! ?Quick)(?!\d)", flat[int(m[1]) - 1]): bad.append((d, slot, m[1]))
ok("Every answer reference points to the page that holds the answer", not bad, bad or f"{count} references")
toc = (flat[cfg.CONTENTS - 1] + " " + flat[cfg.CONTENTS]).replace("\ufb01", "fi"); bad = [d for d in DAYS if f"{DAYS[d]['short']} {DAYS[d]['move']} {first_page(d)}".replace("\u2019", "'") not in toc or DAYS[d]["move"] not in flat[first_page(d) - 1]]
ok("Contents lists all 30 days with the right page", not bad, bad or "30 of 30")
heads = [(SAFETY_TITLE, 2), (WELCOME_TITLE, cfg.WELCOME), (HOW_TITLE, cfg.HOW), (DAY_TITLE, cfg.ONE_DAY), (START_TITLE, cfg.START), (SWAP_TITLE, cfg.SWAPS), (SOL_TITLE, cfg.SOLUTIONS), (KEEP_TITLE, cfg.KEEPERS), (TRACK_TITLE, cfg.TRACKER), (CLOSE_TITLE, cfg.CLOSING)]
bad = [t for t, n in heads if not re.search(rf"{t}[ .]*{n}(\D|$)", toc) or t not in flat[n - 1]]
ok("Contents lists the other sections with the right page", not bad, bad or f"{len(heads)} of {len(heads)}")
ok("Author name on the title, copyright and closing pages", all(cfg.AUTHOR in flat[n - 1] for n in (1, 2, cfg.CLOSING)), cfg.AUTHOR)
bad = poses_check.problems(); ok("Figures: joints bend the right way, hands reach, shoes rest on the floor", not bad, bad or "90 drawings")
xs = [l for l in open(f"{ROOT}/puzzles/PUZZLE_VERIFICATION.csv")][1:]
ok("All 60 puzzle and drawing pages passed their independent check", len(xs) == 60 and all("PASS" in l for l in xs), f"{sum('PASS' in l for l in xs)} of {len(xs)}")

# curriculum
t = {d: eval(DAYS[d]["secs"]) for d in DAYS}
ok("Every movement fits in five minutes", max(t.values()) <= 300, f"{min(t.values())} to {max(t.values())} seconds")
w = lambda s: len(s.split())
ok("Word limits: rule 20, why 25, step 15, puzzle note 25 (45 for picture grids and dots)", all(w(x["rule"]) <= 20 and w(x["why"]) <= 25 and all(w(s) <= 15 for s in x["steps"]) and w(x["instr"]) <= (45 if P["main"][d]["type"] in ("nonogram", "dots") else 25) for d, x in DAYS.items()), "")

# language
prose = []
for d, x in DAYS.items(): prose += [x["rule"], x["why"], *x["how"], *x["steps"], x["dose"], x["easier"], x["harder"], x["safety"], x["instr"], x["quip"], x["cheer"], x["qinstr"].format(goal=GOALS.get(d, ""))]
front = SAFETY + WELCOME + [c for _, _, c in WELCOME_PARTS] + [b for _, b in WELCOME_RULES] + [WELCOME_CARE, HOW_INTRO, HOW_END, DAY_INTRO, DAY_NOTE] + [s for _, _, s in HOW_STEPS] + [b for _, b in HOW_LEVELS] + [b for _, b in DAY_BLOCKS] + [b for _, b in DAY_WEEKS] + CLOSE + [KEEP_INTRO, KEEP_END, TRACK_INTRO, START_INTRO, SWAP_INTRO]
D = cmudict.dict()
def syl(word):
    k = re.sub(r"[^a-z']", "", word.lower())
    if k in D: return sum(q[-1].isdigit() for q in D[k][0])
    return max(1, len(re.findall(r"[aeiouy]+", k)) - (k.endswith("e") and not k.endswith("le")))
def grade(ts):
    s = " ".join(ts).replace("**", ""); n = len(re.findall(r"[.!?]+(?=\s|$|\")", s)); ws = [q for q in re.findall(r"[A-Za-z][A-Za-z'-]*", s)]
    return .39 * len(ws) / n + 11.8 * sum(map(syl, ws)) / len(ws) - 15.59
gd, gf = grade(prose), grade(front); worst = max((round(grade([x for x in [DAYS[d]["rule"], DAYS[d]["why"], *DAYS[d]["how"], *DAYS[d]["steps"], DAYS[d]["safety"]]]), 1), d) for d in DAYS)
ok("Reading level is Grade 8 or below (Flesch-Kincaid)", max(gd, gf, worst[0]) <= 8, f"days {gd:.1f}, front and back matter {gf:.1f}, hardest day page {worst[0]} (Day {worst[1]})")

BAN = ["transform your life", "rewire", "dopamine", "toxic", "addict", "cure", "treats", "heal ", "anxiety", "adhd", "depress", "studies", "study", "research shows", "scientist", "proven", "percent", "%", "neuro", "cortisol", "detox", "burn calories", "weight loss", "bestsell", "award", "guarantee", "instagram", "tiktok", "facebook", "youtube", "iphone", "android", "twitter", "reddit", "netflix", "snapchat", "whatsapp", "google", "http", "www.", ".com", "qr code", "journal about", "write about", "reflect on", "large print", "hand-drawn", "hand drawn", "no ai", "!!"]
def scan(txt, skip=()): return [b for b in BAN if b in txt.lower() and b not in skip]
hits = {i + 1: scan(t) for i, t in enumerate(flat) if scan(t)}
ok("No banned words, brands, URLs or statistics in the interior", not hits, hits or "clean")
ok("No emoji and no exclamation marks in the interior", not any(re.search("[\U0001F300-\U0001FAFF]", t) for t in pages) and sum(t.count("!") for t in pages) == 0, f"{sum(t.count('!') for t in pages)} exclamation marks")

# cover
cv = pymupdf.open(f"{ROOT}/cover_fullwrap.pdf"); r = cv[0].rect; ct = re.sub(r"\s+", " ", cv[0].get_text())
spine_in = cfg.PAGES * 0.002252; cover_w = (12.25 + spine_in) * 72
ok(f"Cover matches KDP size for {cfg.PAGES} pages, one page", len(cv) == 1 and abs(r.width - cover_w) < .2 and abs(r.height - 666) < .1, f"{r.width / 72:.3f} x {r.height / 72:.3f}")
ok("Cover fonts embedded", all(cv.extract_font(f[0])[3] for f in cv[0].get_fonts()))
ok("Cover claims clean", not scan(ct), scan(ct) or "clean")
B, W, S = 9, 432, spine_in * 72; safe = [(B + 18, B + W - 18), (B + W, B + W + S), (B + W + S + 18, B + 2 * W + S - 18)]; bad = []
bar = pymupdf.Rect(279, 552.6, 423, 639)
for b in cv[0].get_text("dict")["blocks"]:
    for l in b.get("lines", []):
        x0, y0, x1, y1 = l["bbox"]
        if abs(l["dir"][0]) > .5: y0 = min(q["origin"][1] - .76 * q["size"] for q in l["spans"])  # top of the letters, not of the line box
        s = "".join(q["text"] for q in l["spans"])
        if not any(a - .6 <= x0 and x1 <= c + .6 for a, c in safe) or y0 < B + 9 or y1 > 657 - 9: bad.append(s)
        if pymupdf.Rect(l["bbox"]).intersects(bar): bad.append("barcode: " + s)
sp = [l["bbox"] for b in cv[0].get_text("dict")["blocks"] for l in b.get("lines", []) if abs(l["dir"][1]) > .5]
ok("Cover text at least 0.25 in inside trim, barcode box empty", not bad, bad or "all lines inside")
im = np.array(Image.open(f"{ROOT}/build/out/wrap.png").convert("L")); 
subprocess.run(["pdftoppm", "-r", "300", "-png", f"{ROOT}/cover_fullwrap.pdf", f"{ROOT}/build/out/w300"], check=True); im = np.array(Image.open(f"{ROOT}/build/out/w300-1.png").convert("RGB")).astype(int)
sx = im[60:1900, int(441 / 72 * 300):int((441 + spine_in * 72) / 72 * 300)]; dk = np.where(sx.sum(2) < 250)[1]; 
ok("Spine text stays inside the 0.1 in safe strip (within 0.01 in)", len(dk) and dk.min() / 300 >= .0525 and (sx.shape[1] - 1 - dk.max()) / 300 >= .0525, f"{dk.min() / 300:.3f} in from left fold, {(sx.shape[1] - 1 - dk.max()) / 300:.3f} in from right fold")
b = im[int(7.70 * 300):int(8.85 * 300), int(3.90 * 300):int(5.85 * 300)]; ok("Barcode area is blank white", b.min() >= 250, b.min())
edge = [im[2, :-1], im[-3, :-1], im[:, 2], im[:, -3]]; ok("Background reaches all four bleed edges", all((e.min(1) < 235).all() for e in edge))
ok("Cover title and subtitle match the KDP fields", cfg.SUBTITLE in ct and cfg.TITLE.upper() in ct, "")
ok("Author name on the front cover and the spine", cfg.AUTHOR in ct and cfg.AUTHOR.upper() in ct, "")
ok("Title page carries the same title and subtitle", cfg.TITLE.upper() in flat[0] and cfg.SUBTITLE in flat[0], "")
ok("The old title is gone from the interior and cover", not any("scroll less" in t.lower() for t in flat + [ct]), "")

if os.path.exists(f"{ROOT}/docs/listing.md"):
    L = open(f"{ROOT}/docs/listing.md").read(); desc = re.search(r"```html\n(.*?)```", L, re.S)[1].strip()
    ok("Description under 4,000 characters with tags", len(desc) < 4000, len(desc)); ok("Description claims clean", not scan(desc, ("detox",)), scan(desc, ("detox",)))
    ks = re.findall(r"^\| [1-7] \| `(.+?)` \|", L, re.M); ban = set(re.findall(r"[a-z0-9]+", (cfg.TITLE + " " + cfg.SUBTITLE).lower())) | {"book", "best", "new"}
    ok("Seven keyword slots, 50 characters or fewer, no title words", len(ks) == 7 and max(map(len, ks)) <= 50 and not any(set(re.findall(r"[a-z0-9]+", k)) & ban for k in ks), [len(k) for k in ks])
    wds = [w for k in ks for w in k.split()]; ok("No word repeated across keyword slots", len(wds) == len(set(wds)), sorted({w for w in wds if wds.count(w) > 1}))
json.dump(R, open(f"{ROOT}/docs/qa_results.json", "w"), indent=1); f = [r for r in R if r["result"] == "FAIL"]; print(len(R), "checks,", len(f), "failed"); sys.exit(bool(f))
