"""Thirty rule icons plus small marks. 64-unit grid, one line weight, no logos."""
import math

PH = "M{x} {y}h{w}q4 0 4 4v{h}q0 4 -4 4h-{w}q-4 0 -4 -4v-{h}q0 -4 4 -4z"


def ph(x, y, w=16, h=30): return PH.format(x=x + 4, y=y, w=w - 8, h=h - 8) + f"M{x + w / 2 - 2} {y + h - 4}h4"


def circ(x, y, r): return f"M{x - r} {y}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0z"


def rays(x, y, a, b, t0=0, t1=360, n=8):
    return "".join(f"M{x + a * math.cos(math.radians(t)):.1f} {y + a * math.sin(math.radians(t)):.1f}L{x + b * math.cos(math.radians(t)):.1f} {y + b * math.sin(math.radians(t)):.1f}" for t in [t0 + (t1 - t0) * i / (n if t1 - t0 == 360 else n - 1) for i in range(n)])


BELL = "M16 44h32M20 44c0 -6 1 -10 1 -16c0 -8 5 -13 11 -13s11 5 11 13c0 6 1 10 1 16M28 48a4 4 0 0 0 8 0M32 15v-4"
CUP = "M14 28h28v16q0 10 -10 10h-8q-10 0 -10 -10zM42 32h4q6 0 6 6t-6 6h-4"

I = {
    1: circ(32, 32, 14.2) + circ(32, 32, 9) + "M10.2 13.5v9.2q0 3.6 3.1 3.6v24.2M16.4 13.5v9.2q0 3.6 -3.1 3.6M13.3 13.5v8.2M53.6 50.5V13.5q-4.4 3.4 -4.4 12.4v5.2h4.4",
    2: BELL + "M12 12L52 52",
    3: "M8 46h48M18 46a14 14 0 0 1 28 0" + rays(32, 46, 19, 25, 180, 360, 7) + "M16 53h32",
    4: "M8 30L32 10L56 30M14 26v28h36v-28" + ph(25, 30, 14, 22),
    5: "M8 12h28q4 0 4 4v14q0 4 -4 4H20l-8 7v-7H8q-4 0 -4 -4V16q0 -4 4 -4zM44 24h12q4 0 4 4v14q0 4 -4 4h-2v7l-8 -7H30q-4 0 -4 -4v-2",
    6: "M6 32q26 -30 52 0q-26 30 -52 0z" + circ(32, 32, 9) + circ(32, 32, 3),
    7: circ(32, 32, 24) + "M32 32V13M32 32L48 40M32 5v3M32 56v3M5 32h3M56 32h3",
    8: "M16 4h32q5 0 5 5v46q0 5 -5 5H16q-5 0 -5 -5V9q0 -5 5 -5zM19 14h9v9h-9zM36 14h9v9h-9zM19 31h9v9h-9zM22 52h20|M36 31h9v9h-9z",
    9: "M5 18V7M5 18H32M8 18v-2q0-1.5 2-1.5h7q2 0 2 1.5v2M5 20h27v3.5H5zM9 23.5v15M29 23.5v15"
       + "M43 7h13q4 0 4 4v29q0 4-4 4H43q-4 0-4-4V11q0-4 4-4z"
       + "M45 11h9v27h-9zM48 17l-2 6h4l-3 7"
       + "M46 44v3q0 3 3 3h4"
       + "M52 48h7v7h-7zM59 50h3v3h-3zM62 49v5",
    10: "M14 7h36M14 57h36M18 7v6q0 9 9 15q3 2 3 4t-3 4q-9 6 -9 15v6M46 7v6q0 9 -9 15q-3 2 -3 4t3 4q9 6 9 15v6#M22.5 19h19q-2 4 -6.5 7q-2 1.5 -3 3.5q-1 -2 -3 -3.5q-4.500 -3 -6.500 -7zM21.500 54q1 -6 10.500 -11q9.500 5 10.500 11z|M32 30v2M32 34.500v2M32 39v2",
    11: circ(32, 32, 22) + "#M32 10a22 22 0 0 1 0 44z",
    12: "M40 10a22 22 0 1 0 14 34a18 18 0 0 1 -14 -34zM48 14l2 4l4 2l-4 2l-2 4l-2 -4l-4 -2l4 -2z",
    13: "M6 34h52q-1 21 -19 21H25q-18 0 -19 -21zM24 59h16M13 34q1 -9 9 -8q3 -8 11 -5q7 -3 9 5q8 0 9 8M22 26q2 4 0 8M33 21q-3 6 0 13M42 26q-3 4 -1 8M46 27L57 6M41 24L50 4",
    14: "M12 8l3 26M17 8l3 26M12 8h5M13 34h26v5H13zM16 39l-2 18M36 39l2 18M15.500 48h21M52 50V16M45 24l7 -9l7 9",
    15: "M18 40h28v6H18zM21 46l3 14h16l3 -14M32 40V20M32 31q-16 2 -18 -14q15 -1 18 14M32 24q0 -17 17 -18q2 17 -17 18M32 40q1 -9 12 -11q0 10 -12 11",
    16: "M26 24a8 14 0 1 1 -16 0a8 14 0 1 1 16 0zM21 24a3 5.200 0 1 1 -6 0a3 5.200 0 1 1 6 0zM18 10h28q8 2 8 14v32H26V24M26 40h3M32 40h3M38 40h3M44 40h3M50 40h4",
    17: "M8 12h40v36q0 6 6 6H14q-6 0 -6 -6zM48 22h10v26q0 6 -5 6M15 20h26M15 28h11v11H15zM31 28h10M31 34h10M31 40h10M15 46h26",
    18: circ(25, 20, 10) + "M6 54q0 -18 19 -18q7 0 12 3M6 54h29" + circ(47, 47, 11) + "M41 47h12",
    19: circ(32, 32, 14.2) + circ(32, 32, 9) + "M10.2 13.5v9.2q0 3.6 3.1 3.6v24.2M16.4 13.5v9.2q0 3.6 -3.1 3.6M13.3 13.5v8.2M53.6 50.5V13.5q-4.4 3.4 -4.4 12.4v5.2h4.4",
    20: "M12 10q6 -4 10 2l4 8q1 4 -4 7q4 10 13 15q4 -5 8 -4l8 5q5 5 0 10q-8 8 -22 -2q-16 -10 -21 -26q-2 -9 4 -15zM38 10q14 2 16 16M37 18q8 1 9 9",
    21: circ(32, 32, 13) + rays(32, 32, 19, 27),
    22: circ(32, 32, 26) + ph(23, 16, 18, 32) + "M13.600 13.600L50.400 50.400",
    23: circ(32, 36, 21) + "M26 6h12M32 6v9M48 18l4 -4M32 36V23M32 36l8 6",
    24: "M6 3h27q6 0 6 6v46q0 6-6 6H6q-6 0-6-6V9q0-6 6-6zM8 8h23v48H8z"
        + "M14 13h11q5 0 5 5v4q0 4-5 4h-4l-4 4v-4h-3q-5 0-5-4v-4q0-5 5-5z"
        + "M13 18h3M17 18h3M21 18h3M13 22h3M17 22h3M21 22h3"
        + "M20 31h12q5 0 5 5v3q0 5-5 5h-3l-4 4v-4h-5q-5 0-5-5v-3q0-5 5-5z"
        + "M24 42l1-5q0-2 2-3l2-4q2-1 2 2l-1 5h4q3 0 2 3l-2 7q-1 2-3 2h-7zM20 40h4v10h-4z"
        + "M13 43h10q5 0 5 5v2q0 5-5 5h-3l-4 3v-3h-3q-5 0-5-5v-2q0-5 5-5z"
        + "M18 46c-3-3-6 0-4 3l5 5 5-5c2-3-1-6-6-3z"
        + circ(52, 18, 8) + "M52 18V10M52 18h8M44 18h-2M52 26v2"
        + "M42 42l3-3v11M42 50h4"
        + "M50 39h7l-1 4h-5l-1 3q6-2 7 2q1 4-5 4q-3 0-4-2"
        + "M60 39l1-4",
    25: "M12 18h40M24 18v-7h16v7M16 18l4 40h24l4 -40M26 27l1 22M38 27l-1 22M32 27v22",
    26: circ(32, 32, 24) + circ(32, 32, 2) + "#M32 13l6 19h-12z" + "|M26 32l6 19l6 -19",
    27: CUP + "M22 20q-4 -5 0 -9M30 20q-4 -5 0 -9M38 20q-4 -5 0 -9M10 58h38",
    28: "M8 10h12v12H8zM8 27h12v12H8zM8 44h12v12H8zM28 16h28M28 33h28M28 50h28M10 15l4 4l9 -11M10 32l4 4l9 -11M10 49l4 4l9 -11",
    29: "M26.7 24.6A12 12 0 1 0 26.7 43.4A9.2 9.2 0 0 1 26.7 24.6Z" + circ(46.5, 34, 6.5) + rays(46.5, 34, 9.1, 12.5) + "M43.6 31.4a3.3 3.3 0 0 1 2.5 -1.7M52.4 17.2C44.2 6.4 25.25 5.20 20.10 11.58M12.8 50.6C21.2 60.4 39.54 61.83 44.81 55.55#M16.20 16.40L18.07 9.94L22.12 13.21ZM48.80 50.80L46.80 57.22L42.82 53.88Z",
    30: "M6 56L26 24L36 40L42 32L58 56zM26 24V6l14 5l-14 6",
}


def icon(d, size=56):
    # Day 9: reproduce the supplied wide bed / distance / charging-phone layout.
    if d == 9:
        return '''<svg xmlns="http://www.w3.org/2000/svg" width="154pt" height="69.4pt" viewBox="0 0 582 262" fill="none" stroke="#000" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">
        <!-- wall and low bed, matching the reference proportions -->
        <path d="M22 55V200 M46 135H230V158H46Z M47 135V116Q47 111 57 111H98Q114 111 114 125V135 M46 158V200 M218 158V200"/>
        <!-- centered double-headed distance arrow -->
        <path d="M268 145H353 M285 126L268 145L285 164 M336 126L353 145L336 164"/>
        <!-- phone placed well to the right of the bed -->
        <rect x="378" y="46" width="102" height="146" rx="23"/>
        <rect x="402" y="66" width="56" height="103" rx="3"/>
        <path d="M432 83L415 118H438L420 147"/>
        <!-- curved charging cable and right-facing wall plug -->
        <path d="M429 193V213Q429 228 447 228H490"/>
        <path d="M490 198H521V238H490Z M521 207H540 M521 230H540"/>
        </svg>'''
    # Day 24: match the supplied phone-and-clock composition. The three
    # bubbles overlap as a cluster, but each pictogram stays inside its bubble.
    if d == 24:
        return '''<svg xmlns="http://www.w3.org/2000/svg" width="154pt" height="69.4pt" viewBox="0 0 582 262" fill="none" stroke="#000" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">
        <!-- phone body, widened slightly to give each bubble its own space -->
        <rect x="35" y="31" width="195" height="203" rx="25"/>
        <path d="M105 49H160"/>
        <!-- hashtag bubble: upper-left -->
        <path d="M76 64H112Q130 64 130 82V105Q130 123 112 123H96L79 138V123H76Q58 123 58 105V82Q58 64 76 64Z"/>
        <path d="M83 80L78 105 M103 80L98 105 M74 91H119 M72 103H117"/>
        <!-- thumbs-up bubble: upper-right; clear gap from hashtag -->
        <path d="M158 105H188Q207 105 207 124V145Q207 163 188 163H176L160 178V163H158Q140 163 140 145V124Q140 105 158 105Z"/>
        <path d="M162 139L171 121Q175 116 180 121L176 135H192Q198 135 195 143L188 156H166Z M154 137H162V156H154Z"/>
        <!-- heart bubble: lower-left; clear gap below thumbs-up -->
        <path d="M78 169H112Q130 169 130 187V204Q130 222 112 222H96L80 235V222H78Q60 222 60 204V187Q60 169 78 169Z"/>
        <path d="M96 204L82 190Q75 180 86 179Q95 178 97 189Q104 178 114 180Q125 184 114 195Z"/>
        <!-- clock with four short ticks fully inside the circumference -->
        <circle cx="332" cy="132" r="67"/>
        <path d="M332 82V132H387 M332 69V79 M332 185V195 M267 132H278 M386 132H397"/>
        <!-- 15-minute limit -->
        <text x="435" y="155" fill="#000" stroke="none" font-family="Arial, sans-serif" font-size="54" font-weight="700">15′</text>
        </svg>'''
    raw = I[d]; out = ""
    for n, part in enumerate(raw.split("|")):
        a, _, b = part.partition("#")
        dash = ' stroke-dasharray="2.5 3"' if d == 8 and n else ""
        if a: out += f'<path d="{a}" fill="none"{dash}/>'
        if b: out += f'<path d="{b}" fill="#000"/>'
    w = 1.25 * 64 / size
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="{size}pt" height="{size}pt" stroke="#000" stroke-width="{w:.2f}" stroke-linecap="round" stroke-linejoin="round">{out}</svg>'

if __name__ == "__main__":
    import sys, os
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for d in I: open(f"{o}/rule{d:02d}.svg", "w").write(icon(d, 72))
