"""Hand-built SVG illustrations, generated in Python and served by /art/<name>.svg.

Every scene is composed from a few primitives (sky, ridges, trees, towers, halls)
so the whole set shares one warm, golden-hour palette.
"""

from __future__ import annotations

import math
import random
from functools import lru_cache

# --------------------------------------------------------------------------
# Primitives
# --------------------------------------------------------------------------


def _svg(w: int, h: int, defs: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'preserveAspectRatio="xMidYMid slice"><defs>{defs}</defs>{body}</svg>'
    )


def _stops(stops) -> str:
    out = []
    for offset, color, *opacity in stops:
        op = f' stop-opacity="{opacity[0]}"' if opacity else ""
        out.append(f'<stop offset="{offset}" stop-color="{color}"{op}/>')
    return "".join(out)


def lin(gid, stops, x1=0, y1=0, x2=0, y2=1) -> str:
    return f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{_stops(stops)}</linearGradient>'


def rad(gid, stops, cx=0.5, cy=0.5, r=0.5, fx=None, fy=None) -> str:
    focus = f' fx="{fx}" fy="{fy}"' if fx is not None else ""
    return f'<radialGradient id="{gid}" cx="{cx}" cy="{cy}" r="{r}"{focus}>{_stops(stops)}</radialGradient>'


def blur(fid, sd) -> str:
    return (
        f'<filter id="{fid}" x="-50%" y="-50%" width="200%" height="200%">'
        f'<feGaussianBlur stdDeviation="{sd}"/></filter>'
    )


def drop(fid, dy=6, sd=6, color="#6b4210", op=0.35) -> str:
    return (
        f'<filter id="{fid}" x="-40%" y="-40%" width="180%" height="180%">'
        f'<feDropShadow dx="0" dy="{dy}" stdDeviation="{sd}" flood-color="{color}" flood-opacity="{op}"/></filter>'
    )


MIST = lin("mist", [(0, "#fffaf0", 0), (0.5, "#fffaf0", 0.85), (1, "#fffaf0", 0)])


def mist(y, h, w, op=1.0) -> str:
    return f'<rect x="0" y="{y}" width="{w}" height="{h}" fill="url(#mist)" opacity="{op}"/>'


def ridge(w, h, base, amp, seed, rough=0.55, depth=6, smooth=False, bumps=()):
    """Midpoint-displacement skyline. Returns (path, points) so trees can sit on it."""
    rnd = random.Random(seed)
    ys = [base - rnd.uniform(0.2, 0.7) * amp, base - rnd.uniform(0.2, 0.7) * amp]
    disp = amp * 0.9
    for _ in range(depth):
        nxt = []
        for a, b in zip(ys, ys[1:]):
            nxt += [a, (a + b) / 2 + rnd.uniform(-disp, disp)]
        nxt.append(ys[-1])
        ys, disp = nxt, disp * rough
    pts = []
    for i, y in enumerate(ys):
        x = w * i / (len(ys) - 1)
        for bx, bh, bw in bumps:
            y -= bh * math.exp(-(((x / w) - bx) / bw) ** 2)
        pts.append((x, min(max(y, base - amp * 1.6 - sum(b[1] for b in bumps)), base + amp * 0.4)))
    if smooth:
        d = f"M0,{h} L{pts[0][0]:.1f},{pts[0][1]:.1f}"
        for (x0, y0), (x1, y1) in zip(pts[1:], pts[2:]):
            d += f" Q{x0:.1f},{y0:.1f} {(x0 + x1) / 2:.1f},{(y0 + y1) / 2:.1f}"
        d += f" L{pts[-1][0]:.1f},{pts[-1][1]:.1f}"
    else:
        d = f"M0,{h} " + " ".join(f"L{x:.1f},{y:.1f}" for x, y in pts)
    return d + f" L{w},{h} Z", pts


def interp(points):
    def f(x):
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            if x0 <= x <= x1:
                return y0 + (y1 - y0) * (x - x0) / ((x1 - x0) or 1)
        return points[-1][1] if x > points[-1][0] else points[0][1]

    return f


def conifer(x, y, s, fill="#4e6b34", shade="#36502a", trunk="#5a3d24") -> str:
    out = [
        f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.2f})">',
        f'<rect x="-0.045" y="-0.12" width="0.09" height="0.12" fill="{trunk}"/>',
    ]
    for apex, base, half in ((-1.0, -0.52, 0.2), (-0.8, -0.27, 0.3), (-0.58, -0.06, 0.4)):
        out.append(f'<path d="M0,{apex} L{half},{base} L-{half},{base} Z" fill="{fill}"/>')
        out.append(f'<path d="M0,{apex} L{half},{base} L0,{base} Z" fill="{shade}"/>')
    out.append("</g>")
    return "".join(out)


def round_tree(x, y, s, fill="#7f8f3c", shade="#4f5d24", light="#e9e3a0") -> str:
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.2f})">'
        f'<rect x="-0.04" y="-0.35" width="0.08" height="0.35" fill="#6a4a2c"/>'
        f'<circle cx="0" cy="-0.72" r="0.3" fill="{fill}"/>'
        f'<circle cx="-0.22" cy="-0.52" r="0.24" fill="{fill}"/>'
        f'<circle cx="0.22" cy="-0.5" r="0.25" fill="{fill}"/>'
        f'<circle cx="0" cy="-0.45" r="0.26" fill="{fill}"/>'
        f'<circle cx="0.15" cy="-0.47" r="0.22" fill="{shade}" opacity="0.55"/>'
        f'<circle cx="0.12" cy="-0.7" r="0.18" fill="{shade}" opacity="0.35"/>'
        f'<circle cx="-0.12" cy="-0.8" r="0.13" fill="{light}" opacity="0.45"/>'
        f"</g>"
    )


def cypress(x, y, s, fill="#3f5a2c", shade="#2c4220") -> str:
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.2f})">'
        f'<path d="M0,-1 C0.16,-0.75 0.16,-0.2 0,0 C-0.16,-0.2 -0.16,-0.75 0,-1 Z" fill="{fill}"/>'
        f'<path d="M0,-1 C0.16,-0.75 0.16,-0.2 0,0 Z" fill="{shade}"/>'
        f"</g>"
    )


AUTUMN = [
    ("conifer", "#56703a", "#3a5129", None),
    ("conifer", "#4a6532", "#33482a", None),
    ("round", "#d79a3e", "#a8641f", "#ffe3a0"),
    ("round", "#c9772f", "#94491b", "#ffd28a"),
    ("round", "#9aa34c", "#5f6a26", "#f2e7a6"),
    ("round", "#e3b552", "#b07a25", "#fff0b8"),
]
SUMMER = [
    ("conifer", "#4f6f37", "#355029", None),
    ("conifer", "#456533", "#2f4724", None),
    ("round", "#7c9a45", "#4c6626", "#e8eba2"),
    ("round", "#8eaa4f", "#58702c", "#eef0b0"),
]


def trees(rnd, n, x0, x1, ground, dy=(0, 30), size=(30, 60), palette=AUTUMN, avoid=None) -> str:
    items = []
    for _ in range(n):
        x = rnd.uniform(x0, x1)
        y = ground(x) + rnd.uniform(*dy)
        s = rnd.uniform(*size)
        kind = rnd.choice(palette)
        if avoid and avoid(x, y, s):
            continue
        items.append((y, x, s, kind))
    items.sort()
    out = []
    for y, x, s, (kind, fill, shade, light) in items:
        if kind == "conifer":
            out.append(conifer(x, y, s, fill, shade))
        else:
            out.append(round_tree(x, y, s * 0.85, fill, shade, light))
    return "".join(out)


def birds(points, color="#6b5a45") -> str:
    return "".join(
        f'<path d="M{x},{y} q{s},-{s} {2 * s},0 q{s},-{s} {2 * s},0" stroke="{color}" '
        f'stroke-width="1.3" fill="none" stroke-linecap="round" opacity="0.7"/>'
        for x, y, s in points
    )


def clouds(items) -> str:
    out = []
    for x, y, s in items:
        out.append(
            f'<g transform="translate({x},{y}) scale({s})" filter="url(#soft)" opacity="0.9">'
            '<ellipse cx="0" cy="0" rx="40" ry="12" fill="#fff"/>'
            '<ellipse cx="-14" cy="-8" rx="18" ry="13" fill="#fff"/>'
            '<ellipse cx="10" cy="-11" rx="22" ry="16" fill="#fff"/>'
            "</g>"
        )
    return "".join(out)


# ----- architecture --------------------------------------------------------

STONE_WARM = ("#fdf4e2", "#ead8b4", "#c2a77c")
STONE_GREY = ("#f2e9d8", "#d6c6a6", "#a48e69")
STONE_WHITE = ("#ffffff", "#f1e7d5", "#c9b799")
ROOF_TERRACOTTA = ("#e48a55", "#b5502d", "#6f2a17")
ROOF_SLATE = ("#8a95a6", "#556070", "#2c3240")


def arch_defs(wall=STONE_WARM, roof=ROOF_TERRACOTTA) -> str:
    return lin("wall", [(0, wall[0]), (0.55, wall[1]), (1, wall[2])], 0, 0, 1, 0) + lin(
        "roof", [(0, roof[0]), (0.5, roof[1]), (1, roof[2])], 0, 0, 1, 0
    )


def window(x, y, w, h, fill="#5b3b22", op=0.85) -> str:
    r = w / 2
    return (
        f'<path d="M{x - r:.1f},{y + h:.1f} V{y + r:.1f} A{r:.1f},{r:.1f} 0 0 1 {x + r:.1f},{y + r:.1f} '
        f'V{y + h:.1f} Z" fill="{fill}" opacity="{op}"/>'
    )


def tower(x, base, w, h, roof_h, windows=2, lit=0, roof="cone", ov=0.16, finial="#6e4a2a") -> str:
    x0, top = x - w / 2, base - h
    out = [f'<rect x="{x0:.1f}" y="{top:.1f}" width="{w:.1f}" height="{h:.1f}" fill="url(#wall)"/>']
    out.append(f'<rect x="{x0:.1f}" y="{top:.1f}" width="{w:.1f}" height="{max(3, h * 0.05):.1f}" fill="#3a2410" opacity="0.14"/>')
    for i in range(windows):
        wy = top + h * 0.16 + i * h * 0.24
        wh = w * 0.42
        if wy + wh > base - 4:
            break
        out.append(window(x - w * 0.06, wy, w * 0.22, wh, "#f4c76c" if i < lit else "#5b3b22"))
    o = w * ov
    if roof == "cone":
        out.append(
            f'<path d="M{x0 - o:.1f},{top:.1f} L{x0 + w + o:.1f},{top:.1f} L{x:.1f},{top - roof_h:.1f} Z" fill="url(#roof)"/>'
        )
        tip = top - roof_h
        out.append(f'<line x1="{x:.1f}" y1="{tip:.1f}" x2="{x:.1f}" y2="{tip - roof_h * 0.16:.1f}" stroke="{finial}" stroke-width="{max(1, w * 0.04):.1f}"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{tip - roof_h * 0.16:.1f}" r="{max(1.2, w * 0.05):.1f}" fill="#d9a441"/>')
    elif roof == "crenel":
        n = max(3, int(w / 9))
        mw = w / (2 * n - 1)
        for i in range(n):
            out.append(f'<rect x="{x0 + i * 2 * mw:.1f}" y="{top - mw * 1.1:.1f}" width="{mw:.1f}" height="{mw * 1.1:.1f}" fill="url(#wall)"/>')
    out.append(f'<rect x="{x0 - o:.1f}" y="{top - 1:.1f}" width="{w + 2 * o:.1f}" height="2.4" fill="#5a3218" opacity="0.45"/>')
    return "".join(out)


def hall(x0, x1, base, top, roof_h, cols=4, rows=1, timber=False) -> str:
    w, h = x1 - x0, base - top
    out = [f'<rect x="{x0:.1f}" y="{top:.1f}" width="{w:.1f}" height="{h:.1f}" fill="url(#wall)"/>']
    if timber:
        for i in range(1, cols * 2):
            tx = x0 + w * i / (cols * 2)
            out.append(f'<line x1="{tx:.1f}" y1="{top:.1f}" x2="{tx:.1f}" y2="{top + h * 0.5:.1f}" stroke="#7a5232" stroke-width="1.2" opacity="0.5"/>')
        out.append(f'<line x1="{x0:.1f}" y1="{top + h * 0.5:.1f}" x2="{x1:.1f}" y2="{top + h * 0.5:.1f}" stroke="#7a5232" stroke-width="1.6" opacity="0.5"/>')
    for r in range(rows):
        for c in range(cols):
            wx = x0 + w * (c + 0.5) / cols
            wy = top + h * (0.18 + r * 0.4)
            ww = min(w / cols * 0.32, 10)
            out.append(window(wx, wy, ww, ww * 1.8, "#f4c76c" if (c + r) % 3 == 1 else "#5b3b22"))
    o = 4
    out.append(
        f'<path d="M{x0 - o:.1f},{top:.1f} L{x1 + o:.1f},{top:.1f} L{x1 - roof_h * 0.7:.1f},{top - roof_h:.1f} '
        f'L{x0 + roof_h * 0.7:.1f},{top - roof_h:.1f} Z" fill="url(#roof)"/>'
    )
    out.append(f'<rect x="{x0 - o:.1f}" y="{top - 1:.1f}" width="{w + 2 * o:.1f}" height="2.4" fill="#5a3218" opacity="0.45"/>')
    return "".join(out)


def curtain_wall(x0, x1, base, h, gate=None) -> str:
    top = base - h
    out = [f'<rect x="{x0:.1f}" y="{top:.1f}" width="{x1 - x0:.1f}" height="{h:.1f}" fill="url(#wall)"/>']
    n = int((x1 - x0) / 11)
    for i in range(n):
        if i % 2 == 0:
            out.append(f'<rect x="{x0 + i * 11:.1f}" y="{top - 6:.1f}" width="9" height="6" fill="url(#wall)"/>')
    out.append(f'<rect x="{x0:.1f}" y="{base - 6:.1f}" width="{x1 - x0:.1f}" height="6" fill="#3a2410" opacity="0.12"/>')
    if gate:
        out.append(window(gate, top + h * 0.25, h * 0.55, h * 0.75, "#4a2e18", 0.9))
    return "".join(out)


def castle_peles(cx=480, base=528) -> str:
    """The hero castle: a Peleș-inspired cluster of spires, timbered halls and walls."""
    b, c = base, cx
    return "".join(
        [
            hall(c - 120, c + 130, b - 60, b - 150, 45, cols=6, timber=True),
            tower(c, b - 40, 60, 215, 104, windows=4, lit=1),
            tower(c - 110, b - 20, 48, 165, 85, windows=3),
            tower(c + 120, b - 20, 52, 185, 92, windows=3, lit=1),
            tower(c - 160, b, 32, 115, 58, windows=2),
            tower(c + 175, b, 34, 125, 62, windows=2),
            hall(c - 90, c + 95, b, b - 95, 38, cols=5, rows=2, timber=True),
            tower(c - 85, b - 70, 20, 50, 34, windows=1),
            tower(c + 90, b - 70, 20, 50, 34, windows=1),
            curtain_wall(c - 180, c + 200, b + 6, 36, gate=c),
        ]
    )


# --------------------------------------------------------------------------
# Scenes
# --------------------------------------------------------------------------


def hero_castle() -> str:
    W, H = 900, 700
    defs = "".join(
        [
            lin("sky", [(0, "#efcd98"), (0.35, "#f8e1b9"), (0.62, "#fdf1da"), (1, "#fff8ec")]),
            rad("sun", [(0, "#fffbea", 1), (0.25, "#fff0c4", 0.9), (1, "#ffe0a0", 0)]),
            lin("far", [(0, "#dcbb8e"), (1, "#f4e2c4")]),
            lin("mid", [(0, "#c4b07a"), (1, "#ecdfbd")]),
            lin("hill", [(0, "#b1b066"), (0.45, "#87913f"), (1, "#5b6a2c")]),
            lin("near", [(0, "#7d873a"), (1, "#3f4c1d")]),
            lin("ray", [(0, "#fff7dc", 0.55), (1, "#fff7dc", 0)], 0, 0, 1, 1),
            MIST,
            arch_defs(),
            blur("soft", 2),
            blur("b4", 4),
            blur("b18", 18),
        ]
    )
    rnd = random.Random(7)
    far, _ = ridge(W, H, 405, 150, seed=3, rough=0.52)
    far2, _ = ridge(W, H, 448, 105, seed=11, rough=0.5)
    mid, mid_pts = ridge(W, H, 520, 60, seed=5, depth=4, smooth=True)
    hill_pts = [(0, 618), (150, 590), (270, 535), (360, 520), (600, 520), (740, 558), (900, 612)]
    hill_y = interp(hill_pts)
    hill = (
        "M0,700 L0,618 C120,600 200,560 270,535 C300,524 330,520 360,520 L600,520 "
        "C640,520 690,532 740,558 C800,588 860,606 900,612 L900,700 Z"
    )
    near = "M0,700 L0,640 C140,620 260,650 420,668 C560,684 760,650 900,636 L900,700 Z"

    rays = "".join(
        f'<path d="M640,300 L{x1},{H} L{x2},{H} Z" fill="url(#ray)" opacity="0.35"/>'
        for x1, x2 in ((40, 160), (300, 400), (700, 820))
    )
    in_front_of_castle = lambda x, y, s: 300 < x < 680 and y - s < 520  # noqa: E731

    body = "".join(
        [
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
            f'<circle cx="640" cy="300" r="340" fill="url(#sun)"/>',
            clouds([(160, 150, 1.4), (300, 95, 0.9), (820, 170, 1.2)]),
            birds([(220, 210, 5), (246, 222, 4), (268, 205, 3.5), (720, 160, 4)]),
            f'<path d="{far}" fill="url(#far)" filter="url(#soft)"/>',
            f'<path d="{far2}" fill="#cfae80" opacity="0.75" filter="url(#soft)"/>',
            mist(380, 130, W, 0.55),
            f'<path d="{mid}" fill="url(#mid)" opacity="0.9"/>',
            trees(rnd, 40, 0, W, interp(mid_pts), dy=(2, 14), size=(10, 18),
                  palette=[("conifer", "#9a956a", "#87825a", None), ("round", "#b9a46e", "#9d8a58", "#efe1b4")]),
            mist(470, 90, W, 0.8),
            f'<path d="{hill}" fill="url(#hill)"/>',
            castle_peles(),
            trees(rnd, 120, 0, W, hill_y, dy=(14, 120), size=(34, 74), avoid=in_front_of_castle),
            f'<path d="{near}" fill="url(#near)"/>',
            trees(rnd, 22, -20, 180, lambda x: 650, dy=(0, 60), size=(80, 130)),
            trees(rnd, 22, 720, 920, lambda x: 640, dy=(0, 60), size=(80, 130)),
            f'<g filter="url(#b18)">{rays}</g>',
            mist(620, 120, W, 0.9),
        ]
    )
    return _svg(W, H, defs, body)


def era_dacii() -> str:
    W, H = 400, 300
    defs = "".join(
        [
            rad("bg", [(0, "#f9e7bd"), (0.55, "#dcb879"), (1, "#8d6837")], 0.5, 0.42, 0.75),
            rad("gold", [(0, "#fff6cc"), (0.22, "#f6d77a"), (0.55, "#cf9b39"), (0.85, "#8d601d"), (1, "#5a3a0f")], 0.38, 0.3, 0.75),
            lin("goldl", [(0, "#fde7a2"), (0.45, "#dcaa48"), (1, "#7a5217")], 0, 0, 1, 0),
            lin("goldv", [(0, "#ffeaa8"), (1, "#a06f22")]),
            rad("glow", [(0, "#fff4c8", 0.95), (1, "#fff4c8", 0)]),
            blur("soft", 3),
            blur("b6", 6),
        ]
    )
    m1, _ = ridge(W, H, 235, 55, seed=21, rough=0.5)
    m2, _ = ridge(W, H, 270, 35, seed=22, depth=4, smooth=True)
    rivets = "".join(
        f'<circle cx="{x:.1f}" cy="{178 + 10 * math.sin(math.pi * (x - 134) / 132) + 6:.1f}" r="2.3" fill="#fff0b8" stroke="#8a5c1c" stroke-width="0.8"/>'
        for x in range(142, 262, 12)
    )
    zig = lambda x0, s: " ".join(f"L{x0 + s * (4 if i % 2 else -4):.1f},{196 + i * 8}" for i in range(8))  # noqa: E731
    body = "".join(
        [
            f'<rect width="{W}" height="{H}" fill="url(#bg)"/>',
            f'<path d="{m1}" fill="#b58c55" opacity="0.45" filter="url(#soft)"/>',
            f'<path d="{m2}" fill="#9a7442" opacity="0.5"/>',
            '<circle cx="200" cy="160" r="130" fill="url(#glow)"/>',
            '<ellipse cx="200" cy="276" rx="88" ry="10" fill="#4a2f0d" opacity="0.4" filter="url(#b6)"/>',
            # inner cavity, then cheek guards, then dome and brim
            '<path d="M158,186 Q200,202 242,186 L238,262 Q200,274 162,262 Z" fill="#2f1d0a" opacity="0.9"/>',
            '<path d="M146,172 C142,206 144,240 156,264 L186,260 C178,238 176,206 180,178 Z" fill="url(#goldl)"/>',
            '<path d="M254,172 C258,206 256,240 244,264 L214,260 C222,238 224,206 220,178 Z" fill="url(#goldl)"/>',
            f'<path d="M152,196 {zig(162, 1)}" fill="none" stroke="#7d5216" stroke-width="1.4" opacity="0.7"/>',
            f'<path d="M248,196 {zig(238, -1)}" fill="none" stroke="#7d5216" stroke-width="1.4" opacity="0.7"/>',
            '<path d="M138,180 C134,112 168,68 200,68 C232,68 266,112 262,180 Z" fill="url(#gold)"/>',
            # apotropaic eyes of the Coțofenești helmet
            '<g stroke="#7a5018" fill="none" stroke-linecap="round">'
            '<path d="M158,124 Q178,108 196,122" stroke-width="3"/><path d="M204,122 Q222,108 242,124" stroke-width="3"/>'
            '<path d="M156,142 Q178,120 198,142 Q178,160 156,142 Z" stroke-width="1.6"/>'
            '<path d="M202,142 Q222,120 244,142 Q222,160 202,142 Z" stroke-width="1.6"/></g>'
            '<path d="M160,142 Q178,126 194,142 Q178,155 160,142 Z" fill="#7a4e14" opacity="0.55"/>'
            '<path d="M206,142 Q222,126 240,142 Q222,155 206,142 Z" fill="#7a4e14" opacity="0.55"/>'
            '<circle cx="177" cy="141" r="6.5" fill="#3d260a"/><circle cx="223" cy="141" r="6.5" fill="#3d260a"/>'
            '<circle cx="175" cy="139" r="2" fill="#fff3c8"/><circle cx="221" cy="139" r="2" fill="#fff3c8"/>',
            '<path d="M170,96 Q200,84 230,96" stroke="#8a5c1c" stroke-width="1.6" fill="none" opacity="0.7"/>',
            '<path d="M164,108 Q200,94 236,108" stroke="#8a5c1c" stroke-width="1.2" fill="none" opacity="0.5" stroke-dasharray="3 3"/>',
            '<path d="M134,172 Q200,192 266,172 L266,188 Q200,208 134,188 Z" fill="url(#goldv)"/>',
            rivets,
            '<ellipse cx="200" cy="68" rx="9" ry="5" fill="url(#goldl)"/>',
            '<ellipse cx="172" cy="100" rx="13" ry="30" fill="#fff" opacity="0.45" transform="rotate(-24 172 100)" filter="url(#soft)"/>',
        ]
    )
    return _svg(W, H, defs, body)


def _column(x, base, h, w, broken=False) -> str:
    top = base - h
    out = [
        f'<rect x="{x - w * 0.8:.1f}" y="{base - 6:.1f}" width="{w * 1.6:.1f}" height="6" fill="url(#wall)"/>',
        f'<rect x="{x - w * 0.65:.1f}" y="{base - 11:.1f}" width="{w * 1.3:.1f}" height="5" fill="url(#wall)"/>',
    ]
    if broken:
        out.append(
            f'<path d="M{x - w / 2:.1f},{base - 11:.1f} L{x - w / 2:.1f},{top + 8:.1f} L{x - w * 0.1:.1f},{top:.1f} '
            f'L{x + w * 0.15:.1f},{top + 10:.1f} L{x + w / 2:.1f},{top + 4:.1f} L{x + w / 2:.1f},{base - 11:.1f} Z" fill="url(#wall)"/>'
        )
    else:
        out.append(f'<rect x="{x - w / 2:.1f}" y="{top:.1f}" width="{w:.1f}" height="{h - 11:.1f}" fill="url(#wall)"/>')
        out.append(f'<rect x="{x - w * 0.75:.1f}" y="{top - 6:.1f}" width="{w * 1.5:.1f}" height="7" fill="url(#wall)"/>')
        out.append(f'<circle cx="{x - w * 0.62:.1f}" cy="{top + 3:.1f}" r="3.2" fill="url(#wall)" stroke="#a88f68" stroke-width="0.8"/>')
        out.append(f'<circle cx="{x + w * 0.62:.1f}" cy="{top + 3:.1f}" r="3.2" fill="url(#wall)" stroke="#a88f68" stroke-width="0.8"/>')
    for f in (-0.25, 0, 0.25):
        out.append(f'<line x1="{x + f * w:.1f}" y1="{top + 10:.1f}" x2="{x + f * w:.1f}" y2="{base - 12:.1f}" stroke="#a38a63" stroke-width="0.9" opacity="0.6"/>')
    return "".join(out)


def era_romani() -> str:
    W, H = 400, 300
    defs = "".join(
        [
            lin("sky", [(0, "#a3c4dc"), (0.55, "#e9e4d2"), (1, "#f8eacd")]),
            lin("ground", [(0, "#d1bb84"), (1, "#8e7d48")]),
            arch_defs(wall=STONE_WARM),
            blur("soft", 3),
            rad("sun", [(0, "#fff7dc", 0.9), (1, "#fff7dc", 0)]),
        ]
    )
    hills, _ = ridge(W, H, 228, 40, seed=31, depth=4, smooth=True)
    rubble = "".join(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="url(#wall)" transform="rotate({r} {x} {y})"/>'
        for x, y, w, h, r in ((300, 262, 40, 14, -6), (170, 270, 22, 10, 8), (360, 270, 18, 9, 0))
    )
    body = "".join(
        [
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
            '<circle cx="90" cy="70" r="110" fill="url(#sun)"/>',
            clouds([(90, 60, 0.9), (320, 45, 1.1)]),
            f'<path d="{hills}" fill="#b6b787" opacity="0.75"/>',
            # Trajan's column, far away
            '<rect x="146" y="120" width="10" height="110" fill="#d7c6a4" opacity="0.7"/>'
            '<rect x="142" y="114" width="18" height="6" fill="#d7c6a4" opacity="0.7"/>'
            + "".join(f'<line x1="146" y1="{y}" x2="156" y2="{y + 6}" stroke="#b3a07c" stroke-width="0.8" opacity="0.7"/>' for y in range(126, 226, 9)),
            f'<rect x="0" y="236" width="{W}" height="64" fill="url(#ground)"/>',
            # ruined arch
            '<path d="M30,250 L30,150 L52,140 L70,148 L96,132 L118,146 L140,140 L150,150 L150,250 L118,250 L118,200 '
            'A28,28 0 0 0 62,200 L62,250 Z" fill="url(#wall)"/>',
            "".join(f'<line x1="30" y1="{y}" x2="150" y2="{y}" stroke="#b39b74" stroke-width="0.8" opacity="0.5"/>' for y in range(160, 250, 14)),
            cypress(178, 250, 110),
            '<rect x="208" y="70" width="104" height="10" fill="url(#wall)"/>'
            '<rect x="214" y="80" width="92" height="16" fill="url(#wall)"/>'
            '<line x1="214" y1="88" x2="306" y2="88" stroke="#a88f68" stroke-width="0.8"/>',
            _column(230, 250, 154, 22),
            _column(286, 250, 154, 22),
            _column(342, 250, 112, 22, broken=True),
            cypress(385, 252, 120),
            rubble,
            "".join(f'<path d="M{x},{y} l3,-8 l3,8" stroke="#6f7a37" stroke-width="1.2" fill="none"/>' for x, y in ((20, 280), (110, 286), (250, 284), (330, 292), (380, 282))),
        ]
    )
    return _svg(W, H, defs, body)


def era_evul_mediu() -> str:
    W, H = 400, 300
    defs = "".join(
        [
            lin("sky", [(0, "#a7c6df"), (0.6, "#efe6d2"), (1, "#f7ead2")]),
            lin("hill", [(0, "#a3b066"), (1, "#5f7232")]),
            arch_defs(wall=STONE_GREY, roof=ROOF_SLATE),
            MIST,
            blur("soft", 3),
        ]
    )
    rnd = random.Random(41)
    far, _ = ridge(W, H, 175, 70, seed=42, rough=0.5)
    hill, pts = ridge(W, H, 270, 20, seed=43, depth=4, smooth=True, bumps=[(0.5, 50, 0.28)])
    ground = interp(pts)
    avoid = lambda x, y, s: 95 < x < 305 and y - s < 214  # noqa: E731
    body = "".join(
        [
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
            clouds([(80, 50, 1.0), (300, 70, 0.8), (360, 36, 0.6)]),
            f'<path d="{far}" fill="#98adbf" opacity="0.55" filter="url(#soft)"/>',
            mist(130, 80, W, 0.8),
            f'<path d="{hill}" fill="url(#hill)"/>',
            hall(150, 258, 210, 156, 34, cols=4),
            tower(202, 202, 36, 124, 74, windows=3, lit=1, finial="#3b3f4a"),
            tower(138, 214, 30, 86, 50, windows=2, finial="#3b3f4a"),
            tower(266, 214, 32, 92, 52, windows=2, finial="#3b3f4a"),
            curtain_wall(98, 304, 228, 30, gate=202),
            tower(104, 230, 18, 52, 30, windows=1, finial="#3b3f4a"),
            tower(298, 230, 18, 52, 30, windows=1, finial="#3b3f4a"),
            trees(rnd, 46, -10, W + 10, ground, dy=(4, 60), size=(22, 46), palette=SUMMER, avoid=avoid),
        ]
    )
    return _svg(W, H, defs, body)


def era_tari_romane() -> str:
    W, H = 400, 300
    defs = "".join(
        [
            lin("sky", [(0, "#b0cde2"), (0.5, "#f3e8d4"), (1, "#f9eacf")]),
            lin("rock", [(0, "#d3c9b8"), (0.55, "#a1957f"), (1, "#665b4b")], 0, 0, 1, 0),
            lin("hill", [(0, "#94a55a"), (1, "#4c6127")]),
            arch_defs(wall=STONE_WHITE, roof=ROOF_TERRACOTTA),
            MIST,
            blur("soft", 3),
        ]
    )
    rnd = random.Random(51)
    m1, _ = ridge(W, H, 165, 90, seed=52, rough=0.52)
    m2, _ = ridge(W, H, 205, 60, seed=53, rough=0.5)
    hill, pts = ridge(W, H, 262, 22, seed=54, depth=4, smooth=True)
    rock = "M112,300 L128,248 L146,222 L170,206 L196,200 L240,202 L262,214 L282,240 L298,300 Z"
    avoid = lambda x, y, s: 120 < x < 290 and y - s < 240  # noqa: E731
    body = "".join(
        [
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
            clouds([(70, 40, 0.9), (330, 60, 1.0)]),
            f'<path d="{m1}" fill="#a9b7b4" opacity="0.6" filter="url(#soft)"/>',
            f'<path d="{m2}" fill="#8c9f84" opacity="0.7"/>',
            mist(160, 70, W, 0.7),
            f'<path d="{hill}" fill="url(#hill)"/>',
            f'<path d="{rock}" fill="url(#rock)"/>',
            '<path d="M150,240 L170,236 M200,226 L230,230 M250,250 L270,246" stroke="#5e5444" stroke-width="1.2" opacity="0.5"/>',
            hall(160, 248, 206, 140, 30, cols=4, rows=2),
            tower(158, 208, 34, 112, 56, windows=3, lit=1),
            tower(244, 208, 30, 128, 48, windows=3),
            tower(206, 142, 18, 40, 28, windows=1),
            trees(rnd, 70, -10, W + 10, interp(pts), dy=(4, 70), size=(26, 52), palette=AUTUMN[:2] + SUMMER, avoid=avoid),
        ]
    )
    return _svg(W, H, defs, body)


def era_epoca_moderna() -> str:
    W, H = 400, 300
    defs = "".join(
        [
            rad("bg", [(0, "#fff4d4"), (0.5, "#efc477"), (1, "#a26c2a")], 0.5, 0.45, 0.8),
            lin("steel", [(0, "#fbfcfd"), (0.35, "#d3d9e0"), (0.7, "#8a929c"), (1, "#4f5660")], 0, 0, 1, 0),
            rad("orb", [(0, "#ffffff"), (0.5, "#c7ced6"), (1, "#5b626c")], 0.5, 0.5, 0.6, 0.35, 0.3),
            rad("velvet", [(0, "#d8434f"), (0.6, "#a3202c"), (1, "#5e0f17")], 0.45, 0.35, 0.75),
            lin("gold", [(0, "#ffe9a6"), (0.5, "#d9a240"), (1, "#8a5a16")], 0, 0, 1, 0),
            rad("glow", [(0, "#fffbe6", 0.95), (1, "#fffbe6", 0)]),
            blur("soft", 3),
            blur("b6", 6),
        ]
    )
    rays = "".join(
        f'<path d="M200,150 L{200 + 420 * math.cos(a - 0.05):.1f},{150 + 420 * math.sin(a - 0.05):.1f} '
        f'L{200 + 420 * math.cos(a + 0.05):.1f},{150 + 420 * math.sin(a + 0.05):.1f} Z" fill="#fff8e0" opacity="0.22"/>'
        for a in (i * math.pi / 9 for i in range(18))
    )

    jewels = "".join(
        f'<ellipse cx="{x}" cy="{200 + 5 * math.sin(math.pi * (x - 138) / 124):.1f}" rx="5" ry="6.5" fill="{c}" stroke="#e9c46a" stroke-width="1.4"/>'
        for x, c in ((156, "#b3192a"), (178, "#1f4fbf"), (200, "#b3192a"), (222, "#1f4fbf"), (244, "#b3192a"))
    )
    pearls = "".join(
        f'<circle cx="{200 + sx * (62 * math.cos(t)):.1f}" cy="{186 - 76 * math.sin(t):.1f}" r="2.2" fill="#fff"/>'
        for sx in (-1, 1) for t in (0.3, 0.6, 0.9, 1.2, 1.45)
    )
    fleurons = "".join(
        f'<path d="M{x},{y} l-7,-6 l7,-12 l7,12 Z" fill="url(#steel)"/><circle cx="{x}" cy="{y - 20}" r="3.6" fill="url(#orb)"/>'
        for x, y in ((146, 182), (173, 188), (227, 188), (254, 182))
    )
    body = "".join(
        [
            f'<rect width="{W}" height="{H}" fill="url(#bg)"/>',
            f'<g filter="url(#b6)">{rays}</g>',
            '<circle cx="200" cy="150" r="120" fill="url(#glow)"/>',
            '<ellipse cx="200" cy="282" rx="130" ry="9" fill="#5a2c08" opacity="0.35" filter="url(#b6)"/>',
            '<path d="M78,244 C78,216 120,206 200,206 C280,206 322,216 322,244 C322,266 280,276 200,276 C120,276 78,266 78,244 Z" fill="url(#velvet)"/>',
            '<path d="M84,244 C84,262 124,270 200,270 C276,270 316,262 316,244" fill="none" stroke="#e8bf5e" stroke-width="2.2"/>',
            '<path d="M82,246 l-6,22 l8,0 Z" fill="url(#gold)"/><path d="M318,246 l6,22 l-8,0 Z" fill="url(#gold)"/>',
            '<path d="M140,190 C140,118 260,118 260,190 Z" fill="url(#velvet)" opacity="0.95"/>',
            '<path d="M138,188 C138,140 168,112 200,108" fill="none" stroke="url(#steel)" stroke-width="9" stroke-linecap="round"/>',
            '<path d="M262,188 C262,140 232,112 200,108" fill="none" stroke="url(#steel)" stroke-width="9" stroke-linecap="round"/>',
            '<path d="M200,196 L200,110" stroke="url(#steel)" stroke-width="10"/>',
            pearls,
            fleurons,
            '<path d="M136,186 Q200,200 264,186 L264,214 Q200,228 136,214 Z" fill="url(#steel)"/>',
            '<path d="M136,188 Q200,202 264,188" fill="none" stroke="#fff" stroke-width="1.4" opacity="0.8"/>',
            jewels,
            '<circle cx="200" cy="98" r="11" fill="url(#orb)"/>',
            '<rect x="196.5" y="66" width="7" height="24" rx="1.5" fill="url(#steel)"/><rect x="188" y="73" width="24" height="7" rx="1.5" fill="url(#steel)"/>',
            '<ellipse cx="160" cy="150" rx="5" ry="26" fill="#fff" opacity="0.35" transform="rotate(-20 160 150)" filter="url(#soft)"/>',
        ]
    )
    return _svg(W, H, defs, body)


def era_contemporana() -> str:
    W, H = 400, 300
    defs = "".join(
        [
            lin("sky", [(0, "#a7c7e0"), (0.6, "#f1e9d8"), (1, "#f7ead2")]),
            lin("dome", [(0, "#d8c9a6"), (0.45, "#a39072"), (1, "#5f5040")], 0, 0, 1, 0),
            lin("plaza", [(0, "#e9dcc0"), (1, "#c9b58e")]),
            arch_defs(wall=("#fffaf0", "#efe2c8", "#c4ad86")),
            blur("soft", 3),
        ]
    )
    rnd = random.Random(61)
    cols = "".join(
        f'<rect x="{x - 5.5}" y="160" width="11" height="64" fill="url(#wall)"/>'
        f'<rect x="{x - 8}" y="156" width="16" height="5" fill="url(#wall)"/>'
        f'<circle cx="{x - 7}" cy="160" r="2.4" fill="url(#wall)" stroke="#a88f68" stroke-width="0.6"/>'
        f'<circle cx="{x + 7}" cy="160" r="2.4" fill="url(#wall)" stroke="#a88f68" stroke-width="0.6"/>'
        f'<rect x="{x - 8}" y="222" width="16" height="4" fill="url(#wall)"/>'
        for x in (132, 159, 186, 214, 241, 268)
    )
    ribs = "".join(
        f'<path d="M200,52 Q{200 + dx * 0.55:.1f},60 {200 + dx:.1f},106" fill="none" stroke="#4c3f31" stroke-width="1" opacity="0.5"/>'
        for dx in (-56, -34, -12, 12, 34, 56)
    )
    drum_windows = "".join(window(x, 114, 7, 14, "#6b5638") for x in (150, 172, 194, 216, 238))
    wing_windows = "".join(window(x, 172, 8, 16, "#6b5638") for x in (84, 102, 298, 316))
    body = "".join(
        [
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
            clouds([(70, 50, 0.9), (330, 40, 1.1)]),
            trees(rnd, 14, -10, 90, lambda x: 236, dy=(0, 10), size=(60, 90), palette=SUMMER),
            trees(rnd, 14, 310, 410, lambda x: 236, dy=(0, 10), size=(60, 90), palette=SUMMER),
            f'<rect x="0" y="238" width="{W}" height="62" fill="url(#plaza)"/>',
            '<rect x="72" y="150" width="256" height="86" fill="url(#wall)"/>',
            '<rect x="68" y="144" width="264" height="8" fill="url(#wall)"/>',
            wing_windows,
            '<path d="M134,106 L266,106 L266,150 L134,150 Z" fill="url(#wall)"/>',
            drum_windows,
            '<path d="M128,108 C128,40 272,40 272,108 Z" fill="url(#dome)"/>',
            ribs,
            '<rect x="124" y="104" width="152" height="6" fill="url(#wall)"/>',
            '<rect x="194" y="38" width="12" height="14" fill="url(#wall)"/><path d="M190,40 L210,40 L200,30 Z" fill="url(#dome)"/>',
            '<line x1="200" y1="30" x2="200" y2="12" stroke="#4c3f31" stroke-width="1.2"/>'
            '<rect x="200" y="12" width="5" height="8" fill="#1f4fbf"/><rect x="205" y="12" width="5" height="8" fill="#fcd116"/><rect x="210" y="12" width="5" height="8" fill="#ce1126"/>',
            '<rect x="120" y="158" width="160" height="66" fill="#8c7a5e" opacity="0.55"/>',
            '<rect x="116" y="136" width="168" height="22" fill="url(#wall)"/>'
            '<line x1="116" y1="146" x2="284" y2="146" stroke="#a88f68" stroke-width="0.8"/>',
            cols,
            '<rect x="112" y="226" width="176" height="5" fill="url(#wall)"/>'
            '<rect x="104" y="231" width="192" height="5" fill="url(#wall)"/>'
            '<rect x="96" y="236" width="208" height="5" fill="url(#wall)"/>',
            '<ellipse cx="170" cy="76" rx="10" ry="22" fill="#fff" opacity="0.35" transform="rotate(-25 170 76)" filter="url(#soft)"/>',
        ]
    )
    return _svg(W, H, defs, body)


# ----- game thumbnails ------------------------------------------------------

GAME_BG = [(0, "#f4dcb0"), (0.55, "#fbecd2"), (1, "#fff7ea")]


def _game_defs(extra="") -> str:
    return "".join(
        [
            lin("sky", GAME_BG),
            lin("gold", [(0, "#ffeaa6"), (0.45, "#e2ae4c"), (1, "#9c6a1d")], 0, 0, 1, 1),
            rad("goldr", [(0, "#fff6cf"), (0.3, "#f3cd6f"), (0.75, "#c48a2c"), (1, "#7d5212")], 0.5, 0.5, 0.6, 0.35, 0.3),
            lin("hill", [(0, "#b6b46c"), (1, "#7d8a3d")]),
            arch_defs(),
            MIST,
            blur("soft", 3),
            blur("b8", 8),
            drop("shadow", 8, 7),
            extra,
        ]
    )


def _landscape(W, H, seed, castle_at=None, scale=0.5, blur_far=True) -> str:
    rnd = random.Random(seed)
    far, _ = ridge(W, H, H * 0.55, H * 0.25, seed=seed, rough=0.5)
    hill, pts = ridge(W, H, H * 0.8, H * 0.08, seed=seed + 1, depth=4, smooth=True)
    parts = [
        f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
        f'<path d="{far}" fill="#dcc29a" opacity="0.7"{" filter=" + chr(34) + "url(#soft)" + chr(34) if blur_far else ""}/>',
        mist(H * 0.35, H * 0.35, W, 0.8),
    ]
    if castle_at:
        cx, cy = castle_at
        parts.append(f'<g transform="translate({cx},{cy}) scale({scale}) translate(-480,-540)">{castle_peles()}</g>')
    parts.append(f'<path d="{hill}" fill="url(#hill)"/>')
    parts.append(trees(rnd, 40, -10, W + 10, interp(pts), dy=(4, H * 0.2), size=(H * 0.12, H * 0.24)))
    return "".join(parts)


def puzzle_piece(x, y, s, rot) -> str:
    k, r = 0.35 * s, 0.17 * s
    d = (
        f"M0,0 L{k:.1f},0 A{r:.1f},{r:.1f} 0 1 1 {s - k:.1f},0 L{s},0 L{s},{k:.1f} "
        f"A{r:.1f},{r:.1f} 0 1 1 {s},{s - k:.1f} L{s},{s} L{s - k:.1f},{s} "
        f"A{r:.1f},{r:.1f} 0 1 0 {k:.1f},{s} L0,{s} L0,{s - k:.1f} A{r:.1f},{r:.1f} 0 1 0 0,{k:.1f} Z"
    )
    return (
        f'<g transform="translate({x},{y}) rotate({rot})" filter="url(#shadow)">'
        f'<path d="{d}" fill="url(#gold)" stroke="#fff3c4" stroke-width="1.5"/>'
        f'<path d="{d}" fill="none" stroke="#8a5a16" stroke-width="0.8" opacity="0.4" transform="translate(1.5,2)"/>'
        f'<ellipse cx="{s * 0.3:.1f}" cy="{s * 0.25:.1f}" rx="{s * 0.2:.1f}" ry="{s * 0.08:.1f}" fill="#fff" opacity="0.5" transform="rotate(-25 {s * 0.3:.1f} {s * 0.25:.1f})"/>'
        f"</g>"
    )


def game_puzzle() -> str:
    W, H = 480, 260
    body = _landscape(W, H, 71, castle_at=(360, 170), scale=0.42) + "".join(
        [
            '<circle cx="190" cy="140" r="110" fill="#fff6dc" opacity="0.55" filter="url(#b8)"/>',
            puzzle_piece(120, 92, 70, -12),
            puzzle_piece(186, 118, 66, 14),
            puzzle_piece(150, 168, 52, -4),
        ]
    )
    return _svg(W, H, _game_defs(), body)


def game_quiz() -> str:
    W, H = 480, 260
    defs = _game_defs(lin("card", [(0, "#ffffff", 0.85), (1, "#fff6e6", 0.55)], 0, 0, 1, 1))
    lines = "".join(
        f'<rect x="{x}" y="{y}" width="{w}" height="8" rx="4" fill="#e7d4b0" opacity="0.8"/>'
        for x, y, w in ((262, 84, 120), (262, 104, 90), (262, 140, 130), (262, 162, 110), (262, 184, 124))
    )
    body = "".join(
        [
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
            '<circle cx="380" cy="60" r="120" fill="#fff" opacity="0.5" filter="url(#b8)"/>',
            '<g transform="rotate(-6 320 140)" filter="url(#shadow)">'
            '<rect x="240" y="60" width="170" height="150" rx="18" fill="url(#card)" stroke="#fff" stroke-width="2"/>'
            f"{lines}"
            '<circle cx="262" cy="144" r="0" fill="none"/></g>',
            '<circle cx="210" cy="140" r="64" fill="#fff4cf" opacity="0.6" filter="url(#b8)"/>',
            '<g filter="url(#shadow)"><circle cx="210" cy="136" r="54" fill="url(#goldr)"/></g>',
            '<text x="210" y="160" text-anchor="middle" font-family="Georgia, serif" font-size="70" font-weight="700" fill="#fffaf0" opacity="0.95">?</text>',
            '<ellipse cx="190" cy="104" rx="26" ry="12" fill="#fff" opacity="0.55" transform="rotate(-25 190 104)"/>',
        ]
    )
    return _svg(W, H, defs, body)


def _mini_scene(cid, x, y, w, h, seed, castle_scale=0.26, castle_x=0.6, omit_tower=False):
    """Small framed landscape (used by the memory and spot-the-difference cards)."""
    rnd = random.Random(seed)
    clip = f'<clipPath id="{cid}"><rect x="0" y="0" width="{w}" height="{h}" rx="8"/></clipPath>'
    hill, pts = ridge(w, h, h * 0.82, h * 0.1, seed=seed, depth=4, smooth=True)
    castle = castle_peles()
    if omit_tower:  # the "difference": the right-hand tower is missing
        castle = castle.replace(tower(600, 508, 52, 185, 92, windows=3, lit=1), "")
    g = (
        f'<g transform="translate({x},{y})"><g clip-path="url(#{cid})">'
        f'<rect width="{w}" height="{h}" fill="url(#sky)"/>'
        f'<g transform="translate({w * castle_x:.1f},{h * 0.78:.1f}) scale({castle_scale}) translate(-480,-540)">{castle}</g>'
        f'<path d="{hill}" fill="url(#hill)"/>'
        f"{trees(rnd, 14, -5, w + 5, interp(pts), dy=(2, h * 0.15), size=(h * 0.14, h * 0.26))}"
        f"</g>"
        f'<rect width="{w}" height="{h}" rx="8" fill="none" stroke="#fff" stroke-width="4"/></g>'
    )
    return clip, g


def game_diferente() -> str:
    W, H = 480, 260
    c1, g1 = _mini_scene("c1", 0, 0, 170, 130, 81)
    c2, g2 = _mini_scene("c2", 0, 0, 170, 130, 81, omit_tower=True)
    body = "".join(
        [
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
            '<circle cx="250" cy="120" r="140" fill="#fff" opacity="0.45" filter="url(#b8)"/>',
            f'<g transform="translate(70,70) rotate(-5)" filter="url(#shadow)">{g1}</g>',
            f'<g transform="translate(250,58) rotate(4)" filter="url(#shadow)">{g2}</g>',
            '<g filter="url(#shadow)">'
            '<line x1="236" y1="160" x2="282" y2="212" stroke="url(#gold)" stroke-width="14" stroke-linecap="round"/>'
            '<circle cx="210" cy="128" r="44" fill="#fff" fill-opacity="0.28" stroke="url(#gold)" stroke-width="10"/></g>',
            '<path d="M182,112 A30,30 0 0 1 206,92" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" opacity="0.8"/>',
        ]
    )
    return _svg(W, H, _game_defs(c1 + c2), body)


BRAIN_HALF = (
    "M-3,-34 C-12,-40 -26,-38 -30,-28 C-42,-28 -48,-14 -42,-6 C-50,2 -48,18 -36,22 "
    "C-36,34 -20,40 -10,34 C-6,38 -3,36 -3,32 Z"
)


def game_memorie() -> str:
    W, H = 480, 260
    cards = []
    clips = []
    for i, (x, y, rot, seed) in enumerate(((300, 30, -8, 91), (380, 70, 7, 92), (290, 140, 5, 93), (378, 160, -6, 94))):
        cid = f"m{i}"
        clip, g = _mini_scene(cid, 0, 0, 84, 68, seed, castle_scale=0.13)
        clips.append(clip)
        cards.append(f'<g transform="translate({x},{y}) rotate({rot})" filter="url(#shadow)">{g}</g>')
    curls = (
        '<path d="M-30,-16 C-22,-20 -16,-12 -20,-6 M-38,6 C-28,0 -20,8 -26,14 M-16,-28 C-14,-20 -8,-20 -6,-24 '
        'M-18,20 C-12,14 -6,18 -8,26" fill="none" stroke="#8a5a16" stroke-width="2.2" stroke-linecap="round" opacity="0.7"/>'
    )
    brain = (
        f'<path d="{BRAIN_HALF}" fill="url(#gold)" stroke="#9c6a1d" stroke-width="1.5"/>{curls}'
        f'<g transform="scale(-1,1)"><path d="{BRAIN_HALF}" fill="url(#gold)" stroke="#9c6a1d" stroke-width="1.5"/>{curls}</g>'
    )
    body = "".join(
        [
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
            '<circle cx="180" cy="130" r="120" fill="#fff" opacity="0.5" filter="url(#b8)"/>',
            "".join(cards),
            '<g filter="url(#shadow)"><circle cx="170" cy="130" r="64" fill="url(#orbglass)" stroke="#fff" stroke-width="2.5"/></g>',
            f'<g transform="translate(170,132) scale(1.05)">{brain}</g>',
            '<path d="M128,98 A52,52 0 0 1 170,76" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" opacity="0.85"/>',
        ]
    )
    extra = "".join(clips) + rad("orbglass", [(0, "#ffffff", 0.9), (0.7, "#f5ede0", 0.75), (1, "#d9c3a0", 0.8)], 0.5, 0.5, 0.55, 0.4, 0.35)
    return _svg(W, H, _game_defs(extra), body)


# ----- footer, logo, avatar ------------------------------------------------


def arc_de_triumf() -> str:
    W, H = 600, 300
    defs = "".join(
        [
            lin("sky", [(0, "#f2d4a2"), (0.6, "#fbe9c9"), (1, "#fff6e6")]),
            rad("sun", [(0, "#fffbe8", 1), (1, "#fff0c4", 0)]),
            lin("front", [(0, "#fcf2dc"), (1, "#dcc6a0")], 0, 0, 1, 0),
            lin("side", [(0, "#c8ae86"), (1, "#a08560")], 0, 0, 1, 0),
            lin("vault", [(0, "#6d4e2e"), (0.3, "#b39270"), (1, "#f5e2bd")], 0, 0, 1, 0),
            lin("road", [(0, "#e5d2ae"), (1, "#c9b087")]),
            MIST,
            blur("soft", 3),
            blur("b6", 6),
        ]
    )
    rnd = random.Random(101)
    city, _ = ridge(W, H, 230, 22, seed=102, depth=5, rough=0.45)
    pilasters = "".join(
        f'<rect x="{x}" y="112" width="9" height="150" fill="#fff8e8" opacity="0.7"/>'
        f'<rect x="{x - 2}" y="110" width="13" height="5" fill="#e9d6b0"/>'
        for x in (214, 238, 318, 342)
    )
    inscription = "".join(f'<rect x="{x}" y="82" width="{w}" height="3" fill="#a88b62" opacity="0.6"/>' for x, w in ((238, 30), (272, 18), (294, 30)))
    body = "".join(
        [
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
            '<circle cx="440" cy="120" r="170" fill="url(#sun)"/>',
            f'<path d="{city}" fill="#d9c19a" opacity="0.7" filter="url(#soft)"/>',
            mist(170, 90, W, 0.8),
            trees(rnd, 18, -20, 190, lambda x: 262, dy=(-6, 12), size=(60, 110), palette=AUTUMN),
            trees(rnd, 18, 410, 620, lambda x: 262, dy=(-6, 12), size=(60, 110), palette=AUTUMN),
            '<path d="M0,300 L0,266 L600,266 L600,300 Z" fill="#d8c39b"/>',
            '<path d="M240,300 L268,266 L332,266 L380,300 Z" fill="url(#road)"/>',
            '<ellipse cx="300" cy="272" rx="140" ry="8" fill="#5a3a12" opacity="0.25" filter="url(#b6)"/>',
            # side faces (3/4 view), then front
            '<path d="M356,100 L396,110 L396,266 L356,270 Z" fill="url(#side)"/>',
            '<path d="M362,68 L402,80 L402,110 L362,100 Z" fill="url(#side)"/>',
            '<rect x="204" y="100" width="152" height="170" fill="url(#front)"/>',
            '<rect x="198" y="68" width="164" height="32" fill="url(#front)"/>',
            '<rect x="194" y="96" width="172" height="6" fill="#c9b08a"/>',
            '<rect x="196" y="62" width="168" height="7" fill="#d9c29b"/>',
            '<rect x="230" y="76" width="100" height="16" fill="#eadbbd"/>',
            inscription,
            pilasters,
            '<path d="M256,270 L256,178 A24,24 0 0 1 304,178 L304,270 Z" fill="url(#vault)"/>',
            '<path d="M251,178 A29,29 0 0 1 309,178" stroke="#c4aa80" stroke-width="4" fill="none"/>',
            '<circle cx="227" cy="140" r="9" fill="#efe0c0" stroke="#bfa47b"/><circle cx="333" cy="140" r="9" fill="#efe0c0" stroke="#bfa47b"/>',
            '<path d="M262,150 q10,-12 22,-8 M298,142 q12,-4 22,8" stroke="#b79c72" stroke-width="3" fill="none" stroke-linecap="round"/>',
            '<rect x="200" y="262" width="160" height="8" fill="#d4bd96"/>',
            '<rect x="380" y="80" width="2" height="22" fill="#6b5034"/>'
            '<rect x="382" y="80" width="6" height="9" fill="#1f4fbf"/><rect x="388" y="80" width="6" height="9" fill="#fcd116"/><rect x="394" y="80" width="6" height="9" fill="#ce1126"/>',
            mist(250, 80, W, 0.6),
        ]
    )
    return _svg(W, H, defs, body)


def logo() -> str:
    W = H = 200
    flag = (
        "M46,58 C44,50 50,44 58,42 C88,34 104,60 136,48 C148,44 158,40 164,44 C170,48 170,54 170,60 "
        "L172,138 C172,146 168,150 160,152 C132,160 112,134 80,148 C70,152 60,158 52,154 "
        "C46,150 46,144 46,138 Z"
    )
    defs = "".join(
        [
            f'<clipPath id="flag"><path d="{flag}"/></clipPath>',
            lin("blue", [(0, "#3b7bf0"), (1, "#173f9e")]),
            lin("yellow", [(0, "#ffe86b"), (1, "#f2b705")]),
            lin("red", [(0, "#f24a58"), (1, "#a50d1e")]),
            lin("folds", [(0, "#000", 0.1), (0.18, "#fff", 0.35), (0.34, "#000", 0.14), (0.55, "#fff", 0.28),
                          (0.74, "#000", 0.16), (0.9, "#fff", 0.22), (1, "#000", 0.12)], 0, 0, 1, 0),
            lin("shade", [(0, "#fff", 0.35), (0.45, "#fff", 0), (1, "#000", 0.25)]),
            drop("shadow", 10, 9, "#6b4210", 0.28),
            blur("soft", 4),
        ]
    )
    body = (
        f'<g filter="url(#shadow)" transform="rotate(-6 108 100)">'
        f'<g clip-path="url(#flag)">'
        f'<rect x="40" y="30" width="46" height="140" fill="url(#blue)"/>'
        f'<rect x="86" y="30" width="44" height="140" fill="url(#yellow)"/>'
        f'<rect x="130" y="30" width="50" height="140" fill="url(#red)"/>'
        f'<rect x="40" y="30" width="140" height="140" fill="url(#folds)"/>'
        f'<rect x="40" y="30" width="140" height="140" fill="url(#shade)"/>'
        f'<path d="M50,58 C60,46 90,46 118,56 C140,62 150,52 164,50" stroke="#fff" stroke-width="9" fill="none" '
        f'stroke-linecap="round" opacity="0.55" filter="url(#soft)"/>'
        f"</g>"
        f'<path d="{flag}" fill="none" stroke="#fff" stroke-width="1.5" opacity="0.6"/>'
        f"</g>"
    )
    return _svg(W, H, defs, body)


def avatar() -> str:
    W = H = 120
    defs = "".join(
        [
            rad("bg", [(0, "#fde9c2"), (1, "#e2a55a")], 0.5, 0.4, 0.7),
            lin("shirt", [(0, "#3d5d92"), (1, "#22385e")]),
            lin("skin", [(0, "#f6cfa8"), (1, "#e3a983")], 0, 0, 1, 1),
            '<clipPath id="c"><circle cx="60" cy="60" r="60"/></clipPath>',
        ]
    )
    body = (
        '<g clip-path="url(#c)">'
        '<rect width="120" height="120" fill="url(#bg)"/>'
        '<path d="M14,124 C18,96 40,86 60,86 C80,86 102,96 106,124 Z" fill="url(#shirt)"/>'
        '<path d="M48,86 L60,100 L72,86 Z" fill="#f4ede0"/>'
        '<rect x="52" y="70" width="16" height="18" rx="6" fill="#e3a983"/>'
        '<ellipse cx="39" cy="56" rx="4" ry="6" fill="#e9b28c"/><ellipse cx="81" cy="56" rx="4" ry="6" fill="#e9b28c"/>'
        '<ellipse cx="60" cy="54" rx="21" ry="24" fill="url(#skin)"/>'
        '<path d="M38,52 C34,30 50,22 62,24 C78,24 88,34 82,54 C80,42 72,36 62,38 C52,40 44,38 40,56 Z" fill="#4a2f1c"/>'
        '<circle cx="52" cy="56" r="2.2" fill="#3a2414"/><circle cx="68" cy="56" r="2.2" fill="#3a2414"/>'
        '<path d="M47,49 q5,-3 10,0 M63,49 q5,-3 10,0" stroke="#4a2f1c" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
        '<path d="M53,66 q7,6 14,0" stroke="#a0573d" stroke-width="2" fill="none" stroke-linecap="round"/>'
        "</g>"
    )
    return _svg(W, H, defs, body)


SCENES = {
    "hero-castle": hero_castle,
    "era-dacii": era_dacii,
    "era-romani": era_romani,
    "era-evul-mediu-timpuriu": era_evul_mediu,
    "era-tarile-romane": era_tari_romane,
    "era-epoca-moderna": era_epoca_moderna,
    "era-romania-contemporana": era_contemporana,
    "game-puzzle": game_puzzle,
    "game-quiz": game_quiz,
    "game-diferente": game_diferente,
    "game-memorie": game_memorie,
    "arc-de-triumf": arc_de_triumf,
    "logo": logo,
    "avatar": avatar,
}


@lru_cache(maxsize=None)
def render(name: str) -> str | None:
    scene = SCENES.get(name)
    return scene() if scene else None
