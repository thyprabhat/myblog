# Generates flat, layered travel illustrations (SVG, 1500x1000 = 3:2 like the camera).
import math, random, sys, pathlib
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
W, H = 1500, 1000
f = lambda v: f"{v:.1f}"

def pts(ps): return " ".join(f"{f(x)},{f(y)}" for x, y in ps)
def svg(body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">'
            f'<defs>{defs}</defs>{body}</svg>\n')
def lin(id, stops, x2=0, y2=1):
    op = lambda a: "" if a is None else ' stop-opacity="%s"' % a
    s = "".join(f'<stop offset="{o}" stop-color="{c}"{op(a)}/>' for o, c, a in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="{x2}" y2="{y2}">{s}</linearGradient>'
def rad(id, c, a=1):
    return f'<radialGradient id="{id}"><stop offset="0" stop-color="{c}" stop-opacity="{a}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
BLUR = lambda id, s: f'<filter id="{id}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{s}"/></filter>'

def spruce(x, by, h, c, snow=None):
    top, n = by - h, 6
    R = []
    for i in range(1, n + 1):
        y, w = top + h * i / n, h * 0.26 * i / n
        R.append((x + w, y))
        if i < n: R.append((x + w * 0.4, y))
    L = [(2 * x - px, py) for px, py in reversed(R)]
    s = f'<polygon points="{pts([(x, top)] + R + L)}" fill="{c}"/>'
    if snow:
        for i in range(1, n):
            y, w = top + h * i / n, h * 0.26 * i / n
            s += f'<path d="M{f(x - w * .75)},{f(y - h * .02)} Q{f(x)},{f(y - h * .07)} {f(x + w * .75)},{f(y - h * .02)}" stroke="{snow}" stroke-width="{f(h * .025)}" fill="none" stroke-linecap="round"/>'
    return s

def ridge(y0, amp, seed, color, step=60, rough=1.0, bottom=H + 20):
    r = random.Random(seed); p = [(-20, bottom), (-20, y0)]
    x = -20
    while x < W + 60:
        x += step * (0.6 + r.random() * 0.8)
        p.append((x, y0 - amp * (0.5 + 0.5 * math.sin(x / 210 + seed)) - r.random() * amp * 0.4 * rough))
    p.append((W + 20, bottom))
    return f'<polygon points="{pts(p)}" fill="{color}"/>'

def stars(n, seed, ymax, r0=0.6, r1=1.8):
    r = random.Random(seed)
    return "".join(f'<circle cx="{f(r.random() * W)}" cy="{f(r.random() * ymax)}" r="{f(r0 + r.random() * (r1 - r0))}" fill="#fff" opacity="{f(0.35 + r.random() * 0.6)}"/>' for _ in range(n))

def palm(x, by, h, lean, trunk="#4a4032", leaf="#2f4a2e", seed=1):
    r = random.Random(seed)
    tx, ty = x + lean, by - h
    s = f'<path d="M{f(x)},{f(by)} Q{f(x + lean * .2)},{f(by - h * .55)} {f(tx)},{f(ty)}" stroke="{trunk}" stroke-width="{f(h * .045)}" fill="none" stroke-linecap="round"/>'
    for k in range(8):
        a = -math.pi / 2 + (k - 3.5) * 0.5 + r.uniform(-.1, .1)
        ln = h * r.uniform(.3, .4)
        ex, ey = tx + math.cos(a) * ln, ty + math.sin(a) * ln * .45 + ln * .62
        cx, cy = tx + math.cos(a) * ln * .5, ty + math.sin(a) * ln * .5 - ln * .12
        s += f'<path d="M{f(tx)},{f(ty)} Q{f(cx)},{f(cy)} {f(ex)},{f(ey)}" stroke="{leaf}" stroke-width="{f(h * .012)}" fill="none" stroke-linecap="round"/>'
        for j in range(1, 9):
            t = j / 9
            px = (1 - t) ** 2 * tx + 2 * (1 - t) * t * cx + t * t * ex
            py = (1 - t) ** 2 * ty + 2 * (1 - t) * t * cy + t * t * ey
            dx = 2 * (1 - t) * (cx - tx) + 2 * t * (ex - cx); dy = 2 * (1 - t) * (cy - ty) + 2 * t * (ey - cy)
            d = math.hypot(dx, dy) or 1; nx, ny = -dy / d, dx / d
            lf = h * .11 * (1 - t * .6)
            for sgn in (1, -1):
                lx, ly = px + (nx * sgn * .9 + dx / d * .35) * lf, py + (ny * sgn * .9 + dy / d * .35) * lf + lf * .38
                s += f'<path d="M{f(px)},{f(py)} Q{f((px + lx) / 2 + nx * sgn * lf * .15)},{f((py + ly) / 2 - lf * .04)} {f(lx)},{f(ly)}" stroke="{leaf}" stroke-width="{f(h * .01)}" fill="none" stroke-linecap="round"/>'
    return s

def person(x, by, s, c):
    return (f'<circle cx="{f(x)}" cy="{f(by - s * .86)}" r="{f(s * .1)}" fill="{c}"/>'
            f'<path d="M{f(x - s * .12)},{f(by - s * .74)} h{f(s * .24)} l{f(s * .04)},{f(s * .42)} h{f(-s * .32)}z" fill="{c}"/>'
            f'<rect x="{f(x - s * .1)}" y="{f(by - s * .33)}" width="{f(s * .07)}" height="{f(s * .33)}" fill="{c}"/>'
            f'<rect x="{f(x + s * .03)}" y="{f(by - s * .33)}" width="{f(s * .07)}" height="{f(s * .33)}" fill="{c}"/>')

def reflect(group, line, opacity=.35):
    return f'<g opacity="{opacity}" transform="translate(0,{f(2 * line)}) scale(1,-1)">{group}</g>'

def ripples(y0, y1, n, seed, c, op=.35):
    r = random.Random(seed); s = ""
    for _ in range(n):
        y = r.uniform(y0, y1); x = r.uniform(0, W); w = r.uniform(30, 140) * (0.6 + (y - y0) / (y1 - y0 + 1))
        s += f'<line x1="{f(x)}" y1="{f(y)}" x2="{f(x + w)}" y2="{f(y)}" stroke="{c}" stroke-width="2.5" stroke-linecap="round" opacity="{f(op * r.uniform(.5, 1))}"/>'
    return s

# ───────── FINLAND · Lakeland, midnight sun ─────────
def finland_lake():
    HZ = 560
    d = lin("sky", [(0, "#8ea6c6", None), (.55, "#e9b9a6", None), (1, "#f7dcbc", None)]) + \
        lin("lake", [(0, "#e7c3ad", None), (.25, "#a9a9b8", None), (1, "#53627a", None)]) + rad("sun", "#fff3dc", .9) + BLUR("soft", 10) + lin("pillar", [(0, "#fff4df", .45), (1, "#fff4df", 0)])
    far = ridge(HZ - 6, 26, 3, "#7f8798", step=40, bottom=HZ + 2)
    trees = ""
    r = random.Random(7)
    x = -20
    while x < W + 40:
        h = r.uniform(70, 150) if not (560 < x < 980) else r.uniform(50, 90)
        trees += spruce(x, HZ + 4, h, "#3e4a55"); x += r.uniform(14, 34)
    near = ""
    for x, by, h in [(50, HZ + 112, 330), (135, HZ + 96, 260), (215, HZ + 78, 380), (1330, HZ + 84, 300), (1410, HZ + 104, 400), (1485, HZ + 116, 280)]:
        near += spruce(x, by, h, "#26313a")
    shore = f'<path d="M-20,{HZ + 125} C150,{HZ + 100} 360,{HZ + 34} 520,{HZ + 14} L520,{HZ + 2} L-20,{HZ + 2}Z" fill="#2c3a33"/>' \
            f'<path d="M1100,{HZ + 8} C1250,{HZ + 22} 1380,{HZ + 90} 1520,{HZ + 125} L1520,{HZ}Z" fill="#2c3a33"/>'
    cab = (f'<g><rect x="300" y="{HZ - 70}" width="130" height="78" fill="#a63a2c"/>'
           f'<polygon points="290,{HZ - 70} 365,{HZ - 118} 440,{HZ - 70}" fill="#3a2b28"/>'
           f'<rect x="322" y="{HZ - 52}" width="26" height="22" fill="#f3e7d6"/><rect x="326" y="{HZ - 48}" width="18" height="14" fill="#f6c46f"/>'
           f'<rect x="380" y="{HZ - 46}" width="22" height="54" fill="#f3e7d6"/><rect x="384" y="{HZ - 42}" width="14" height="50" fill="#6b2a20"/>'
           f'<rect x="460" y="{HZ - 34}" width="62" height="42" fill="#8f3326"/><polygon points="454,{HZ - 34} 491,{HZ - 58} 528,{HZ - 34}" fill="#3a2b28"/>'
           f'<rect x="505" y="{HZ - 72}" width="8" height="22" fill="#3a2b28"/></g>')
    pier = f'<rect x="520" y="{HZ + 2}" width="150" height="7" fill="#6e5544"/>' + "".join(f'<rect x="{x}" y="{HZ + 6}" width="5" height="16" fill="#4e3b30"/>' for x in (530, 590, 650))
    boat = f'<path d="M690,{HZ + 18} h70 l-12,12 h-48z" fill="#e8e2d6"/><path d="M690,{HZ + 18} h70" stroke="#a63a2c" stroke-width="3"/>'
    scene = far + trees + cab + shore + near
    body = (f'<rect width="{W}" height="{HZ}" fill="url(#sky)"/>'
            f'<circle cx="1040" cy="{HZ - 40}" r="170" fill="url(#sun)"/><circle cx="1040" cy="{HZ - 40}" r="44" fill="#fff4df"/>'
            f'<rect y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#lake)"/>'
            + reflect(scene, HZ + 4, .32) +
            f'<rect x="1016" y="{HZ + 6}" width="48" height="{H - HZ}" fill="url(#pillar)" filter="url(#soft)"/>'
            + ripples(HZ + 20, H, 70, 11, "#f6e4d2", .3) + scene + pier + boat +
            person(735, HZ + 18, 26, "#2a2a30"))
    return svg(body, d)

# ───────── FINLAND · Aurora over Lapland ─────────
def finland_aurora():
    HZ = 640
    d = (lin("sky", [(0, "#060b1f", None), (.6, "#10244a", None), (1, "#1f4166", None)]) +
         lin("au1", [(0, "#a27bff", 0), (.45, "#4fe3b8", .55), (1, "#6dffc8", .95)]) +
         lin("au2", [(0, "#4fd9ff", 0), (.5, "#47e8b3", .45), (1, "#b9ffd9", .8)]) +
         lin("snow", [(0, "#d9e6f2", None), (1, "#9fb4cc", None)]) + BLUR("b14", 14) + BLUR("b4", 4) + rad("win", "#ffcf7a", .8))
    def band(base, amp, th, ph, grad, clip):
        top, bot = [], []
        for i in range(0, 34):
            x = -60 + i * 50
            y = base + amp * math.sin(x / 260 + ph) + 30 * math.sin(x / 90 + ph * 2)
            top.append((x, y - th * (0.7 + .3 * math.sin(x / 150 + ph)))); bot.append((x, y))
        path = f'M{f(top[0][0])},{f(top[0][1])} ' + " ".join(f"L{f(x)},{f(y)}" for x, y in top[1:]) + " " + " ".join(f"L{f(x)},{f(y)}" for x, y in reversed(bot)) + "Z"
        rays = "".join(f'<rect x="{x}" y="0" width="{random.Random(x).choice([3, 5, 8])}" height="{HZ}" fill="#e6fff4" opacity="{f(random.Random(x * 3).uniform(.05, .22))}"/>' for x in range(-60, W + 60, 13))
        return (f'<clipPath id="{clip}"><path d="{path}"/></clipPath>'
                f'<path d="{path}" fill="url(#{grad})" filter="url(#b14)"/>'
                f'<g clip-path="url(#{clip})" filter="url(#b4)">{rays}</g>')
    aurora = band(330, 90, 230, 0.6, "au1", "c1") + band(250, 70, 170, 2.4, "au2", "c2")
    hills = (f'<path d="M-20,{HZ} C300,{HZ - 70} 520,{HZ - 40} 760,{HZ - 10} S1200,{HZ - 90} 1520,{HZ - 30} V{H}H-20Z" fill="#33506f"/>'
             f'<path d="M-20,{HZ + 60} C260,{HZ + 10} 640,{HZ + 30} 900,{HZ + 70} S1300,{HZ + 20} 1520,{HZ + 50} V{H}H-20Z" fill="url(#snow)"/>')
    trees = ""
    r = random.Random(4)
    for x in range(-10, W + 30, 26):
        if 820 < x < 1060: continue
        h = r.uniform(60, 130); by = HZ + 40 + 18 * math.sin(x / 170)
        trees += spruce(x + r.uniform(-8, 8), by, h, "#0e1b2c", snow="#cfe0ef")
    big = "".join(spruce(x, H + 30, h, "#0a1422", snow="#d9e8f5") for x, h in [(80, 420), (190, 330), (1350, 380), (1450, 460)])
    cabin = (f'<g><rect x="900" y="{HZ + 22}" width="120" height="62" fill="#3a2a24"/>'
             f'<polygon points="888,{HZ + 24} 960,{HZ - 20} 1032,{HZ + 24}" fill="#e6eef6"/>'
             f'<circle cx="935" cy="{HZ + 50}" r="60" fill="url(#win)"/><rect x="922" y="{HZ + 38}" width="26" height="22" fill="#ffd486"/>'
             f'<rect x="975" y="{HZ + 40}" width="20" height="44" fill="#22170f"/></g>')
    tracks = "".join(f'<ellipse cx="{f(960 + i * 34 + (i % 2) * 8)}" cy="{f(HZ + 100 + i * 22)}" rx="5" ry="3" fill="#8ba2bd"/>' for i in range(10))
    body = (f'<rect width="{W}" height="{H}" fill="url(#sky)"/>' + stars(260, 5, HZ - 60) + aurora + hills + trees + cabin + tracks + big
            + person(1150, HZ + 190, 64, "#0c1320"))
    return svg(body, d)

# ───────── GREECE · Santorini evening ─────────
def greece_santorini():
    HZ = 520
    d = (lin("sky", [(0, "#7a8cc2", None), (.6, "#e7a58f", None), (1, "#f8d3a6", None)]) +
         lin("sea", [(0, "#4b78a6", None), (1, "#1b3a62", None)]) +
         lin("cliff", [(0, "#9a6a54", None), (1, "#5b3a30", None)]) + rad("sun", "#ffe9c2", .85))
    island = f'<path d="M820,{HZ} C900,{HZ - 26} 1000,{HZ - 34} 1100,{HZ - 18} S1260,{HZ - 10} 1320,{HZ}Z" fill="#7b7395" opacity=".8"/>'
    cliff = f'<path d="M-20,{H} L-20,300 C120,290 260,310 360,340 C470,372 560,420 640,500 C700,560 730,660 760,{H}Z" fill="url(#cliff)"/>'
    houses = ""
    r = random.Random(21)
    rows = [(300, 0, 235), (360, 20, 370), (420, 40, 510), (480, 60, 590), (545, 80, 655), (610, 100, 700)]
    for y, x0, x1 in rows:
        x = x0 - 20
        while x < x1:
            w = r.uniform(44, 86); h = r.uniform(34, 58)
            houses += f'<rect x="{f(x)}" y="{f(y - h)}" width="{f(w)}" height="{f(h + 40)}" fill="#f6f2ec"/>'
            houses += f'<rect x="{f(x + w * .72)}" y="{f(y - h)}" width="{f(w * .28)}" height="{f(h + 40)}" fill="#d8d1ca"/>'
            if r.random() < .75:
                houses += f'<rect x="{f(x + w * .2)}" y="{f(y - h * .55)}" width="{f(w * .18)}" height="{f(h * .45)}" fill="{r.choice(["#2f5fa8", "#2f5fa8", "#3c3a44"])}" rx="2"/>'
            if r.random() < .25:
                houses += f'<path d="M{f(x + 6)},{f(y - h)} h{f(w - 12)} v-6 h-{f(w - 12)}z" fill="#c9c1b8"/>'
            x += w + r.uniform(-6, 10)
    def church(cx, by, s):
        return (f'<rect x="{f(cx - s * .55)}" y="{f(by - s)}" width="{f(s * 1.1)}" height="{f(s + 30)}" fill="#fbf8f3"/>'
                f'<rect x="{f(cx + s * .3)}" y="{f(by - s)}" width="{f(s * .25)}" height="{f(s + 30)}" fill="#dcd5cd"/>'
                f'<path d="M{f(cx - s * .5)},{f(by - s)} A{f(s * .5)},{f(s * .5)} 0 0 1 {f(cx + s * .5)},{f(by - s)}Z" fill="#2c5ca6"/>'
                f'<path d="M{f(cx - s * .5)},{f(by - s)} A{f(s * .5)},{f(s * .5)} 0 0 1 {f(cx - s * .05)},{f(by - s * 1.49)}" fill="none" stroke="#5a86c9" stroke-width="{f(s * .06)}" opacity=".6"/>'
                f'<rect x="{f(cx - s * .14)}" y="{f(by - s * .55)}" width="{f(s * .28)}" height="{f(s * .55)}" rx="{f(s * .14)}" fill="#2c5ca6"/>')
    def bell(cx, by, s):
        return (f'<rect x="{f(cx - s * .4)}" y="{f(by - s * 1.6)}" width="{f(s * .8)}" height="{f(s * 1.6 + 30)}" fill="#fbf8f3"/>'
                f'<rect x="{f(cx - s * .22)}" y="{f(by - s * 1.42)}" width="{f(s * .44)}" height="{f(s * .5)}" rx="{f(s * .22)}" fill="#7d8fb8"/>'
                f'<circle cx="{f(cx)}" cy="{f(by - s * 1.2)}" r="{f(s * .1)}" fill="#c9a44a"/>'
                f'<path d="M{f(cx - s * .45)},{f(by - s * 1.6)} Q{f(cx)},{f(by - s * 2.0)} {f(cx + s * .45)},{f(by - s * 1.6)}Z" fill="#fbf8f3"/>')
    mill = (f'<g><rect x="70" y="200" width="56" height="110" fill="#f7f3ee"/><rect x="108" y="200" width="18" height="110" fill="#d8d1ca"/>'
            f'<polygon points="62,202 98,160 134,202" fill="#8a6a4e"/>'
            + "".join(f'<line x1="98" y1="190" x2="{f(98 + 92 * math.cos(a))}" y2="{f(190 + 92 * math.sin(a))}" stroke="#5a4636" stroke-width="3"/>'
                      f'<polygon points="{pts([(98 + 30 * math.cos(a), 190 + 30 * math.sin(a)), (98 + 90 * math.cos(a), 190 + 90 * math.sin(a)), (98 + 90 * math.cos(a + .32), 190 + 90 * math.sin(a + .32)), (98 + 30 * math.cos(a + .5), 190 + 30 * math.sin(a + .5))])}" fill="#f3eee6" opacity=".9"/>'
                      for a in [i * math.pi / 4 + .3 for i in range(8)]) + '</g>')
    bougain = "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rr)}" fill="{c}"/>' for x, y, rr, c in
                      [(250, 470, 16, "#c43f86"), (268, 458, 12, "#d9549a"), (238, 456, 10, "#b8337a"), (560, 600, 14, "#c43f86"), (574, 590, 10, "#d9549a")])
    shimmer = "".join(f'<line x1="{f(1180 - w / 2 + random.Random(i).uniform(-30, 30))}" y1="{f(HZ + 8 + i * 13)}" x2="{f(1180 + w / 2 + random.Random(i).uniform(-30, 30))}" y2="{f(HZ + 8 + i * 13)}" stroke="#ffd9a3" stroke-width="3" opacity="{f(.55 - i * .015)}" stroke-linecap="round"/>'
                      for i, w in enumerate([60 + j * 9 for j in range(30)]))
    boat = f'<path d="M1010,760 h90 l-14,14 h-62z" fill="#f3efe8"/><polygon points="1052,760 1052,690 1090,758" fill="#f8f4ee"/><line x1="1052" y1="760" x2="1052" y2="684" stroke="#3a3a44" stroke-width="2"/>'
    body = (f'<rect width="{W}" height="{HZ}" fill="url(#sky)"/>'
            f'<circle cx="1180" cy="{HZ - 30}" r="200" fill="url(#sun)"/><circle cx="1180" cy="{HZ - 24}" r="46" fill="#fff0d0"/>'
            f'<rect y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#sea)"/>' + island + shimmer + ripples(HZ + 30, H, 50, 9, "#9fc0de", .25) + boat
            + cliff + houses + church(225, 340, 62) + church(470, 480, 54) + bell(360, 420, 34) + mill + bougain)
    return svg(body, d)

# ───────── GREECE · Temple on the headland ─────────
def greece_temple():
    HZ = 610
    d = (lin("sky", [(0, "#d9805f", None), (.55, "#f2b27d", None), (1, "#fbe1b6", None)]) +
         lin("sea", [(0, "#c98a73", None), (.4, "#8a6274", None), (1, "#3e3552", None)]) +
         lin("rock", [(0, "#8d6450", None), (1, "#4a332d", None)]) + rad("sun", "#fff1d4", .9))
    head = (f'<path d="M520,{H} C600,{HZ + 40} 700,{HZ - 40} 820,{HZ - 70} C900,{HZ - 90} 1060,{HZ - 100} 1200,{HZ - 80} C1320,{HZ - 60} 1420,{HZ - 10} 1520,{HZ + 40} V{H}Z" fill="url(#rock)"/>'
            f'<path d="M1200,{HZ - 80} C1320,{HZ - 60} 1420,{HZ - 10} 1520,{HZ + 40} V{HZ + 140} C1400,{HZ + 60} 1300,{HZ - 20} 1200,{HZ - 80}Z" fill="#3d2a25" opacity=".35"/>')
    tx, ty, tw = 880, HZ - 92, 300
    temple = (f'<rect x="{tx - 14}" y="{ty}" width="{tw + 28}" height="10" fill="#c9a07a"/>'
              f'<rect x="{tx - 6}" y="{ty - 10}" width="{tw + 12}" height="10" fill="#e8caa2"/>'
              f'<rect x="{tx}" y="{ty - 18}" width="{tw}" height="8" fill="#f2d9b3"/>')
    cols = [i for i in range(9) if i not in (5,)]
    for i in cols:
        cx = tx + 8 + i * (tw - 24) / 8
        hgt = 150 if i not in (7, 8) else (118 if i == 7 else 84)
        temple += f'<rect x="{f(cx)}" y="{f(ty - 18 - hgt)}" width="15" height="{hgt}" fill="#f3dbb7"/><rect x="{f(cx + 10)}" y="{f(ty - 18 - hgt)}" width="5" height="{hgt}" fill="#cfa985"/>'
        if hgt == 150: temple += f'<rect x="{f(cx - 3)}" y="{f(ty - 172)}" width="21" height="6" fill="#ecd1aa"/>'
    temple += (f'<rect x="{tx + 2}" y="{ty - 186}" width="{(tw - 24) * 6 / 8 + 20}" height="14" fill="#efd4ad"/>'
               f'<rect x="{tx + 2}" y="{ty - 174}" width="{(tw - 24) * 6 / 8 + 20}" height="4" fill="#c9a07a"/>')
    olive = ('<path d="M150,1000 C170,900 120,860 160,800 C190,760 150,720 190,690" stroke="#3f3127" stroke-width="22" fill="none" stroke-linecap="round"/>'
             '<path d="M170,820 C220,800 250,770 300,760" stroke="#3f3127" stroke-width="12" fill="none" stroke-linecap="round"/>'
             + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}"/>' for x, y, rx, ry, c in
                       [(190, 680, 120, 60, "#6f7a58"), (300, 740, 100, 48, "#7d8863"), (110, 720, 90, 46, "#66704f"), (230, 640, 90, 44, "#8f9a73"), (330, 700, 70, 34, "#a3ac86"), (150, 650, 70, 34, "#9aa47d")])
             + '<path d="M-20,1000 C200,930 420,950 600,1000Z" fill="#3a2c25"/>')
    shimmer = "".join(f'<line x1="{f(1030 - w / 2)}" y1="{f(HZ + 6 + i * 12)}" x2="{f(1030 + w / 2)}" y2="{f(HZ + 6 + i * 12)}" stroke="#ffe1b0" stroke-width="3" opacity="{f(.5 - i * .02)}" stroke-linecap="round"/>' for i, w in enumerate([40 + j * 7 for j in range(22)]))
    birds = "".join(f'<path d="M{x},{y} q8,-8 16,0 q8,-8 16,0" stroke="#5b3c37" stroke-width="2.5" fill="none"/>' for x, y in [(420, 260), (470, 230), (520, 275)])
    sail = '<path d="M380,700 h60 l-9,9 h-42z" fill="#f2e6d6"/><polygon points="408,700 408,654 432,698" fill="#f6ede0"/>'
    body = (f'<rect width="{W}" height="{HZ}" fill="url(#sky)"/>'
            f'<circle cx="1030" cy="{HZ - 160}" r="230" fill="url(#sun)"/><circle cx="1030" cy="{HZ - 160}" r="64" fill="#fff2d8"/>'
            f'<rect y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#sea)"/>' + shimmer + ripples(HZ + 30, H, 40, 3, "#f0c6a8", .2)
            + birds + sail + head + temple + olive)
    return svg(body, d)

# ───────── INDIA · Kerala backwaters ─────────
def india_kerala():
    HZ = 540
    d = (lin("sky", [(0, "#cfdccb", None), (1, "#f4ecd2", None)]) +
         lin("water", [(0, "#d9dcc4", None), (.3, "#a9bfae", None), (1, "#5f7f70", None)]) + rad("sun", "#fff6de", .9) + BLUR("haze", 3))
    farpalms = "".join(palm(x, HZ + 4, h, l, "#9bae9a", "#9bae9a", seed=x) for x, h, l in [(420, 120, 10), (470, 100, -8), (540, 130, 6), (860, 110, -6), (930, 140, 10), (990, 105, 4)])
    far = f'<g filter="url(#haze)">' + ridge(HZ - 4, 14, 8, "#a9b8a6", step=30, bottom=HZ + 2) + farpalms + '</g>'
    bank = f'<path d="M-20,{HZ + 30} C200,{HZ + 10} 330,{HZ + 4} 420,{HZ + 2} L420,{HZ - 10} L-20,{HZ - 10}Z" fill="#3d5236"/>' \
           f'<path d="M1050,{HZ + 2} C1200,{HZ + 8} 1350,{HZ + 24} 1520,{HZ + 40} L1520,{HZ - 10} L1050,{HZ - 10}Z" fill="#3d5236"/>'
    near = (palm(120, HZ + 26, 470, 120, seed=3) + palm(260, HZ + 14, 360, 70, seed=5) + palm(40, HZ + 30, 300, -40, seed=9)
            + palm(1360, HZ + 28, 460, -140, seed=4) + palm(1250, HZ + 14, 330, -60, seed=6) + palm(1470, HZ + 34, 360, -30, seed=8))
    hb_y = HZ + 120
    hb = (f'<path d="M520,{hb_y} C560,{hb_y + 40} 900,{hb_y + 40} 960,{hb_y - 4} L948,{hb_y + 2} C880,{hb_y + 22} 600,{hb_y + 22} 530,{hb_y - 6}Z" fill="#3e2619"/>'
          f'<path d="M520,{hb_y} C560,{hb_y + 26} 900,{hb_y + 26} 960,{hb_y - 4}" stroke="#6b4228" stroke-width="5" fill="none"/>'
          f'<path d="M590,{hb_y + 8} C600,{hb_y - 76} 860,{hb_y - 76} 880,{hb_y + 8}Z" fill="#c99d5f"/>'
          + "".join(f'<path d="M{f(600 + i * 34)},{f(hb_y + 6)} C{f(606 + i * 34)},{f(hb_y - 52)} {f(624 + i * 34)},{f(hb_y - 60)} {f(632 + i * 34)},{f(hb_y - 58)}" stroke="#a87c44" stroke-width="3" fill="none"/>' for i in range(8))
          + f'<path d="M640,{hb_y + 6} C648,{hb_y - 36} 820,{hb_y - 36} 830,{hb_y + 6}Z" fill="#3a2a1d" opacity=".55"/>'
          + f'<rect x="700" y="{hb_y - 26}" width="22" height="18" fill="#f3d39a"/><rect x="760" y="{hb_y - 26}" width="22" height="18" fill="#f3d39a"/>'
          + person(520, hb_y - 2, 58, "#2c2620") + f'<line x1="500" y1="{hb_y - 60}" x2="470" y2="{hb_y + 60}" stroke="#2c2620" stroke-width="4"/>')
    canoe = f'<path d="M1090,{HZ + 52} q60,12 120,0 l-10,8 q-50,8 -100,0z" fill="#3e2619"/>' + person(1150, HZ + 52, 30, "#3e2619")
    lilies = ""
    r = random.Random(12)
    for _ in range(26):
        x, y = r.uniform(0, W), r.uniform(HZ + 160, H - 20)
        sc = .5 + (y - HZ) / (H - HZ)
        lilies += f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(22 * sc)}" ry="{f(6 * sc)}" fill="#46684a"/>'
        if r.random() < .4: lilies += f'<circle cx="{f(x + 6 * sc)}" cy="{f(y - 5 * sc)}" r="{f(4 * sc)}" fill="#c9a2d8"/>'
    scene = far + bank + near + hb
    body = (f'<rect width="{W}" height="{HZ}" fill="url(#sky)"/>'
            f'<circle cx="760" cy="{HZ - 150}" r="210" fill="url(#sun)"/><circle cx="760" cy="{HZ - 150}" r="48" fill="#fffaf0" opacity=".85"/>'
            f'<rect y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#water)"/>' + reflect(far + bank + near, HZ + 4, .28)
            + reflect(hb, hb_y + 22, .25) + ripples(HZ + 30, H, 60, 2, "#eef0dc", .3) + scene + canoe + lilies)
    return svg(body, d)

# ───────── INDIA · Varanasi ghats at dusk ─────────
def india_varanasi():
    GH, RV = 470, 650
    d = (lin("sky", [(0, "#2b2b58", None), (.55, "#8b4f70", None), (1, "#f09a5c", None)]) +
         lin("river", [(0, "#6b4a6a", None), (1, "#1f1d36", None)]) + rad("diya", "#ffc86a", .9) + rad("win", "#ffbf66", .7) + BLUR("b3", 3))
    r = random.Random(31)
    bld = ""
    x = -20
    while x < W + 20:
        w = r.uniform(90, 170); h = r.uniform(120, 260); col = r.choice(["#d39a63", "#c98a5a", "#e0ad78", "#b9784e", "#d8a070"])
        y = GH - h
        bld += f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h + 10)}" fill="{col}"/><rect x="{f(x + w * .8)}" y="{f(y)}" width="{f(w * .2)}" height="{f(h + 10)}" fill="#000" opacity=".12"/>'
        for row in range(int(h // 46)):
            for c in range(int(w // 36)):
                wx, wy = x + 12 + c * 36, y + 18 + row * 46
                lit = r.random() < .22
                bld += f'<path d="M{f(wx)},{f(wy + 26)} v-16 a8,8 0 0 1 16,0 v16z" fill="{"#ffcf7e" if lit else "#4a2e2a"}"/>'
        k = r.random()
        if k < .35:
            for j in range(r.choice([1, 2])):
                cx = x + w * (.3 + .4 * j); s = 26
                bld += (f'<rect x="{f(cx - s)}" y="{f(y - s * .9)}" width="{f(s * .18)}" height="{f(s * .9)}" fill="{col}"/><rect x="{f(cx + s * .82)}" y="{f(y - s * .9)}" width="{f(s * .18)}" height="{f(s * .9)}" fill="{col}"/>'
                        f'<rect x="{f(cx - s * 1.1)}" y="{f(y - s)}" width="{f(s * 2.2)}" height="{f(s * .18)}" fill="{col}"/>'
                        f'<path d="M{f(cx - s)},{f(y - s)} Q{f(cx)},{f(y - s * 2.4)} {f(cx + s)},{f(y - s)}Z" fill="{col}"/><line x1="{f(cx)}" y1="{f(y - s * 1.7)}" x2="{f(cx)}" y2="{f(y - s * 2.1)}" stroke="{col}" stroke-width="3"/>')
        elif k < .55:
            cx, s = x + w / 2, w * .32
            bld += (f'<path d="M{f(cx - s)},{f(y)} C{f(cx - s)},{f(y - s * 2.2)} {f(cx - s * .2)},{f(y - s * 3.2)} {f(cx)},{f(y - s * 3.6)} C{f(cx + s * .2)},{f(y - s * 3.2)} {f(cx + s)},{f(y - s * 2.2)} {f(cx + s)},{f(y)}Z" fill="{col}"/>'
                    + "".join(f'<path d="M{f(cx + s * t)},{f(y)} C{f(cx + s * t)},{f(y - s * 2.0)} {f(cx + s * t * .3)},{f(y - s * 3.1)} {f(cx)},{f(y - s * 3.55)}" stroke="#000" stroke-opacity=".14" stroke-width="3" fill="none"/>' for t in (-.6, -.2, .2, .6))
                    + f'<circle cx="{f(cx)}" cy="{f(y - s * 3.7)}" r="{f(s * .14)}" fill="#e7b24a"/><line x1="{f(cx)}" y1="{f(y - s * 3.8)}" x2="{f(cx)}" y2="{f(y - s * 4.4)}" stroke="#3a2a2a" stroke-width="2"/>'
                    + f'<path d="M{f(cx)},{f(y - s * 4.4)} l18,6 l-18,6z" fill="#e8742c"/>')
        x += w - 2
    steps = "".join(f'<rect x="0" y="{GH + i * 12}" width="{W}" height="12" fill="{"#c58b5c" if i % 2 else "#b37a4f"}"/><rect x="0" y="{GH + i * 12}" width="{W}" height="2" fill="#e6b07e" opacity=".5"/>' for i in range((RV - GH) // 12 + 1))
    umb = ""
    for x in [180, 420, 660, 980, 1240]:
        y = GH + 70 + r.uniform(-20, 30)
        umb += f'<line x1="{x}" y1="{f(y)}" x2="{x}" y2="{f(y + 70)}" stroke="#4a3426" stroke-width="3"/><path d="M{x - 62},{f(y + 8)} Q{x},{f(y - 26)} {x + 62},{f(y + 8)}Z" fill="#e3c899"/><path d="M{x - 62},{f(y + 8)} Q{x},{f(y - 26)} {x + 62},{f(y + 8)}" stroke="#a88456" stroke-width="2" fill="none"/>'
        umb += person(x + r.uniform(-30, 30), y + 76, 40, "#3a2622")
    people = "".join(person(x, GH + r.uniform(110, 170), r.uniform(30, 38), "#3a2622") for x in [90, 300, 520, 800, 870, 1120, 1380])
    boats = ""
    for x, y, s in [(240, 760, 1), (760, 820, 1.25), (1180, 730, .85)]:
        boats += (f'<path d="M{f(x - 130 * s)},{f(y - 6 * s)} L{f(x + 130 * s)},{f(y - 6 * s)} Q{f(x + 105 * s)},{f(y + 22 * s)} {f(x + 60 * s)},{f(y + 26 * s)} L{f(x - 60 * s)},{f(y + 26 * s)} Q{f(x - 105 * s)},{f(y + 22 * s)} {f(x - 130 * s)},{f(y - 6 * s)}Z" fill="#2c1d1a"/>'
                  f'<path d="M{f(x - 130 * s)},{f(y - 6 * s)} L{f(x + 130 * s)},{f(y - 6 * s)}" stroke="#7a4a32" stroke-width="{f(3 * s)}"/>'
                  + person(x - 30 * s, y - 6 * s, 46 * s, "#1c1214") + person(x + 40 * s, y - 6 * s, 40 * s, "#1c1214")
                  + f'<line x1="{f(x + 70 * s)}" y1="{f(y - 40 * s)}" x2="{f(x + 120 * s)}" y2="{f(y + 34 * s)}" stroke="#1c1214" stroke-width="{f(3 * s)}"/>')
    diyas = ""
    for _ in range(40):
        x, y = r.uniform(0, W), r.uniform(RV + 30, H - 10)
        sc = .5 + (y - RV) / (H - RV)
        diyas += (f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(26 * sc)}" fill="url(#diya)"/><circle cx="{f(x)}" cy="{f(y)}" r="{f(3.2 * sc)}" fill="#fff1c4"/>'
                  f'<line x1="{f(x)}" y1="{f(y + 6 * sc)}" x2="{f(x)}" y2="{f(y + 34 * sc)}" stroke="#ffc86a" stroke-width="{f(2 * sc)}" opacity=".45" filter="url(#b3)"/>')
    body = (f'<rect width="{W}" height="{GH}" fill="url(#sky)"/>' + stars(70, 2, 160, .5, 1.3) +
            f'<rect y="{RV}" width="{W}" height="{H - RV}" fill="url(#river)"/>'
            + reflect(bld + steps, RV - 2, .14) + ripples(RV + 10, H, 60, 6, "#f0a870", .22)
            + bld + steps + umb + people + boats + diyas)
    return svg(body, d)


# ───────── Reading lamp: books, tea and a pool of light ─────────
def reading_lamp():
    d = (lin("wall", [(0, "#2b201c", None), (1, "#17110f", None)]) + lin("desk", [(0, "#5a3d2b", None), (1, "#2e1f17", None)]) +
         lin("night", [(0, "#0f1a33", None), (1, "#2a3558", None)]) + lin("cone", [(0, "#ffd88a", .55), (1, "#ffd88a", 0)]) +
         rad("pool", "#ffcf7a", .55) + BLUR("b8", 8) + BLUR("b3", 3))
    DY = 700
    win = (f'<rect x="1040" y="120" width="330" height="420" rx="6" fill="#3a2a22"/><rect x="1058" y="138" width="294" height="384" fill="url(#night)"/>'
           + "".join(f'<circle cx="{f(1060 + random.Random(i).random() * 290)}" cy="{f(140 + random.Random(i * 7).random() * 250)}" r="{f(.8 + random.Random(i * 3).random() * 1.4)}" fill="#fff" opacity=".8"/>' for i in range(40))
           + '<circle cx="1280" cy="220" r="34" fill="#f4ecd2"/><circle cx="1266" cy="212" r="34" fill="#16213f" opacity=".9"/>'
           + '<rect x="1203" y="138" width="6" height="384" fill="#3a2a22"/><rect x="1058" y="326" width="294" height="6" fill="#3a2a22"/>')
    shelf = ""
    r = random.Random(5)
    cols = ["#7a3b2e", "#3f5a6b", "#8a6a3a", "#4c6a4a", "#6b4a6a", "#a0583a", "#2f4058", "#9a8a5a"]
    for row, y in enumerate([170, 330, 490]):
        shelf += f'<rect x="60" y="{y + 130}" width="380" height="14" fill="#4a3428"/>'
        x = 74
        while x < 420:
            w = r.uniform(18, 34); h = r.uniform(95, 128); c = r.choice(cols)
            if r.random() < .12:
                shelf += f'<rect x="{f(x)}" y="{f(y + 130 - 30)}" width="{f(h * .9)}" height="30" fill="{c}"/>'; x += h * .9 + 6; continue
            shelf += f'<rect x="{f(x)}" y="{f(y + 130 - h)}" width="{f(w)}" height="{f(h)}" fill="{c}"/><rect x="{f(x + 3)}" y="{f(y + 130 - h + 12)}" width="{f(w - 6)}" height="3" fill="#e9d6a8" opacity=".45"/>'
            x += w + 2
    shelf += '<rect x="52" y="140" width="10" height="500" fill="#4a3428"/><rect x="438" y="140" width="10" height="500" fill="#4a3428"/>'
    lamp = ('<polygon points="760,330 590,700 1010,700 880,330" fill="url(#cone)" filter="url(#b8)"/>'
            f'<ellipse cx="800" cy="{DY + 20}" rx="300" ry="60" fill="url(#pool)"/>'
            '<ellipse cx="1060" cy="700" rx="70" ry="14" fill="#2a1e18"/><line x1="1060" y1="696" x2="1004" y2="468" stroke="#3b3b3b" stroke-width="12" stroke-linecap="round"/>'
            '<line x1="1005" y1="470" x2="880" y2="300" stroke="#3b3b3b" stroke-width="12" stroke-linecap="round"/>'
            '<path d="M740,330 L900,250 L940,320 L790,390Z" fill="#2f5a4a"/><path d="M790,390 L940,320" stroke="#ffe3a0" stroke-width="5"/>')
    books = ('<rect x="640" y="640" width="330" height="40" fill="#7a3b2e"/><rect x="660" y="602" width="290" height="38" fill="#3f5a6b"/><rect x="650" y="570" width="300" height="32" fill="#8a6a3a"/>'
             + "".join(f'<line x1="{x}" y1="{y}" x2="{x + w}" y2="{y}" stroke="#e9d6a8" stroke-width="2" opacity=".5"/>' for x, y, w in [(660, 660, 300), (680, 621, 250), (670, 586, 270)])
             + '<path d="M650,570 Q725,540 800,566 Q875,540 950,570 L950,580 Q875,552 800,578 Q725,552 650,580Z" fill="#f3e7cf"/>'
             + '<path d="M800,566 L800,578" stroke="#cbb990" stroke-width="2"/>'
             + "".join(f'<line x1="{f(668 + i * 0)}" y1="{f(562 + i * 0)}" x2="{f(668)}" y2="{f(562)}"/>' for i in range(0)))
    cup = ('<path d="M1110,700 h80 l-8,-64 h-64z" fill="#e9e1d2"/><path d="M1190,650 q26,4 18,30 q-6,14 -24,12" stroke="#e9e1d2" stroke-width="8" fill="none"/>'
           '<ellipse cx="1150" cy="636" rx="32" ry="7" fill="#7a4a2a"/>'
           + "".join(f'<path d="M{1138 + k * 14},620 q-14,-24 0,-48 q14,-24 0,-48" stroke="#fff" stroke-width="5" fill="none" opacity=".25" stroke-linecap="round" filter="url(#b3)"/>' for k in range(2)))
    body = (f'<rect width="{W}" height="{H}" fill="url(#wall)"/>' + win + shelf + f'<rect y="{DY}" width="{W}" height="{H - DY}" fill="url(#desk)"/>'
            f'<rect y="{DY}" width="{W}" height="6" fill="#7a553c"/>' + lamp + books + cup)
    return svg(body, d)

# ───────── Candle in the dark (for the poem) ─────────
def candle_dark():
    d = (rad("halo", "#ff9a3c", .55) + rad("halo2", "#ffd37a", .7) + lin("flame", [(0, "#fff3c4", None), (.6, "#ffb347", None), (1, "#ff7a2e", None)]) +
         lin("wax", [(0, "#f3e8d2", None), (1, "#d8c7a6", None)]) + lin("table", [(0, "#2a1d16", None), (1, "#0d0908", None)]) + BLUR("b20", 20) + BLUR("b2", 2))
    cx, top, base = 760, 470, 780
    paper = ('<g transform="rotate(-8 430 820)"><rect x="250" y="700" width="360" height="250" fill="#e8dcc2" opacity=".85"/>'
             + "".join(f'<line x1="{f(275)}" y1="{f(740 + i * 34)}" x2="{f(275 + w)}" y2="{f(740 + i * 34)}" stroke="#3a2a22" stroke-width="3"/>'
                       + "".join(f'<path d="M{f(285 + j * 26)},{f(740 + i * 34)} q4,12 -2,18" stroke="#3a2a22" stroke-width="2.5" fill="none"/>' for j in range(int(w // 26)))
                       for i, w in enumerate([300, 260, 310, 220, 280, 160]))
             + '</g><line x1="560" y1="930" x2="700" y2="860" stroke="#1a1310" stroke-width="10" stroke-linecap="round"/><line x1="690" y1="865" x2="702" y2="859" stroke="#c9a44a" stroke-width="10" stroke-linecap="round"/>')
    candle = (f'<ellipse cx="{cx}" cy="{base + 6}" rx="150" ry="26" fill="#8a6230"/><ellipse cx="{cx}" cy="{base}" rx="140" ry="22" fill="#b8893f"/>'
              f'<rect x="{cx - 58}" y="{top}" width="116" height="{base - top}" fill="url(#wax)"/><rect x="{cx + 28}" y="{top}" width="30" height="{base - top}" fill="#b9a585" opacity=".5"/>'
              f'<ellipse cx="{cx}" cy="{top}" rx="58" ry="12" fill="#fbf3e2"/>'
              f'<path d="M{cx - 58},{top + 4} q10,40 4,70 q-4,18 6,22 q8,-6 4,-40 q-2,-30 8,-48z" fill="#f6ecd8"/>'
              f'<path d="M{cx + 30},{top + 8} q6,26 0,46 q8,4 10,-10 q2,-20 -4,-36z" fill="#efe2c8"/>'
              f'<line x1="{cx}" y1="{top - 2}" x2="{cx + 2}" y2="{top - 26}" stroke="#2a1d16" stroke-width="4"/>')
    flame = (f'<circle cx="{cx}" cy="{top - 70}" r="420" fill="url(#halo)"/><circle cx="{cx}" cy="{top - 70}" r="160" fill="url(#halo2)"/>'
             f'<path d="M{cx},{top - 150} C{cx + 34},{top - 96} {cx + 30},{top - 36} {cx},{top - 26} C{cx - 30},{top - 36} {cx - 34},{top - 96} {cx},{top - 150}Z" fill="url(#flame)" filter="url(#b2)"/>'
             f'<path d="M{cx},{top - 108} C{cx + 14},{top - 78} {cx + 12},{top - 44} {cx},{top - 38} C{cx - 12},{top - 44} {cx - 14},{top - 78} {cx},{top - 108}Z" fill="#fff8e6"/>'
             f'<ellipse cx="{cx}" cy="{top - 34}" rx="9" ry="7" fill="#6ea0ff" opacity=".7"/>')
    body = (f'<rect width="{W}" height="{H}" fill="#0e0a09"/><rect y="700" width="{W}" height="300" fill="url(#table)"/>'
            f'<ellipse cx="{cx}" cy="760" rx="520" ry="90" fill="#ff9a3c" opacity=".12" filter="url(#b20)"/>' + flame + paper + candle)
    return svg(body, d)

# ───────── Chai for two ─────────
def chai_for_two():
    d = (lin("dusk", [(0, "#2b2a4a", None), (.55, "#7d4f63", None), (1, "#d9905e", None)]) + lin("ledge", [(0, "#6b4630", None), (1, "#3a2518", None)]) +
         lin("clay", [(0, "#c46a3e", None), (1, "#8e4426", None)], x2=1, y2=0) + rad("bokeh", "#ffd48a", .8) + rad("warm", "#ffbf6e", .35) + BLUR("b6", 6) + BLUR("b3", 3))
    LY = 720
    r = random.Random(17)
    bokeh = "".join(f'<circle cx="{f(r.uniform(0, W))}" cy="{f(r.uniform(60, 520))}" r="{f(r.uniform(14, 48))}" fill="url(#bokeh)" opacity="{f(r.uniform(.35, .85))}"/>' for _ in range(34))
    string = '<path d="M-20,140 Q380,250 760,160 T1520,200" stroke="#2a1f26" stroke-width="2" fill="none" opacity=".6"/>'
    bulbs = "".join(f'<circle cx="{f(x)}" cy="{f(140 + 110 * math.sin((x + 20) / 1540 * math.pi * 2) * .5 + (x / 1500) * 40)}" r="7" fill="#ffe2a0"/>' for x in range(40, 1500, 90))
    def kulhad(cx, by, s, tilt=0):
        h, tw, bw = 170 * s, 150 * s, 104 * s
        top = by - h
        return (f'<g transform="rotate({tilt} {cx} {by})">'
                f'<path d="M{f(cx - tw / 2)},{f(top)} C{f(cx - tw / 2 + 4)},{f(top + h * .6)} {f(cx - bw / 2 - 6)},{f(by - 10)} {f(cx - bw / 2)},{f(by)} L{f(cx + bw / 2)},{f(by)} C{f(cx + bw / 2 + 6)},{f(by - 10)} {f(cx + tw / 2 - 4)},{f(top + h * .6)} {f(cx + tw / 2)},{f(top)}Z" fill="url(#clay)"/>'
                f'<ellipse cx="{f(cx)}" cy="{f(top)}" rx="{f(tw / 2)}" ry="{f(14 * s)}" fill="#d98a5c"/>'
                f'<ellipse cx="{f(cx)}" cy="{f(top + 3 * s)}" rx="{f(tw / 2 - 9 * s)}" ry="{f(10 * s)}" fill="#c99566"/>'
                f'<path d="M{f(cx - tw / 2 + 14 * s)},{f(top + 30 * s)} C{f(cx - tw / 2 + 18 * s)},{f(top + h * .55)} {f(cx - bw / 2 + 6 * s)},{f(by - 30 * s)} {f(cx - bw / 2 + 8 * s)},{f(by - 12 * s)}" stroke="#e7a37a" stroke-width="{f(6 * s)}" fill="none" opacity=".5" stroke-linecap="round"/>'
                '</g>' + "".join(f'<path d="M{f(cx - 20 * s + k * 22 * s)},{f(top - 14 * s)} q-{f(22 * s)},-{f(40 * s)} 0,-{f(80 * s)} q{f(22 * s)},-{f(40 * s)} 0,-{f(80 * s)}" stroke="#fff" stroke-width="{f(6 * s)}" fill="none" opacity=".28" stroke-linecap="round" filter="url(#b3)"/>' for k in range(3)))
    plate = ('<ellipse cx="1130" cy="712" rx="130" ry="26" fill="#b9c0c6"/><ellipse cx="1130" cy="706" rx="112" ry="20" fill="#d7dde1"/>'
             + "".join(f'<ellipse cx="{x}" cy="{y}" rx="44" ry="13" fill="#d9a35a"/><ellipse cx="{x}" cy="{y - 4}" rx="44" ry="12" fill="#e7b871"/>'
                       + "".join(f'<circle cx="{x + dx}" cy="{y - 5}" r="2.4" fill="#b07a38"/>' for dx in (-20, -6, 8, 22)) for x, y in [(1100, 704), (1160, 694)]))
    body = (f'<rect width="{W}" height="{LY}" fill="url(#dusk)"/>' + f'<g filter="url(#b6)">{bokeh}</g>' + string + bulbs
            + f'<rect y="{LY}" width="{W}" height="{H - LY}" fill="url(#ledge)"/><rect y="{LY}" width="{W}" height="8" fill="#8a5c3e"/>'
            + "".join(f'<path d="M0,{LY + 40 + i * 52} C400,{LY + 30 + i * 52} 900,{LY + 56 + i * 52} {W},{LY + 40 + i * 52}" stroke="#2a1a10" stroke-width="2" fill="none" opacity=".35"/>' for i in range(5))
            + f'<ellipse cx="760" cy="{LY - 40}" rx="520" ry="200" fill="url(#warm)"/>'
            + kulhad(640, LY + 4, 1.05, -2) + kulhad(870, LY + 4, .95, 3) + plate)
    return svg(body, d)

# ───────── Laptop at night ─────────
def laptop_night():
    d = (lin("room", [(0, "#121726", None), (1, "#0b0e17", None)]) + lin("deskn", [(0, "#2b2633", None), (1, "#15121b", None)]) +
         lin("city", [(0, "#0c1430", None), (1, "#243058", None)]) + rad("screen", "#8fb6ff", .32) + BLUR("b3", 3))
    DY = 690
    r = random.Random(9)
    city = '<rect x="90" y="110" width="500" height="380" rx="6" fill="#1b2033"/><rect x="106" y="126" width="468" height="348" fill="url(#city)"/>'
    x = 106
    while x < 574:
        w = r.uniform(40, 80); h = r.uniform(80, 240); w = min(w, 574 - x)
        city += f'<rect x="{f(x)}" y="{f(474 - h)}" width="{f(w)}" height="{f(h)}" fill="#0a0f22"/>'
        for yy in range(int(474 - h + 10), 466, 18):
            for xx in range(int(x + 6), int(x + w - 8), 14):
                if r.random() < .35: city += f'<rect x="{xx}" y="{yy}" width="6" height="8" fill="#f5c76a" opacity="{f(r.uniform(.5, .95))}"/>'
        x += w + 4
    city += '<rect x="336" y="126" width="6" height="348" fill="#1b2033"/><circle cx="500" cy="180" r="22" fill="#eef0f6" opacity=".9"/>'
    lx, ly, sw, sh = 760, 300, 560, 350
    lines = ""
    for i in range(12):
        ind = r.choice([0, 0, 24, 48]); ln = r.uniform(80, 230)
        c = r.choice(["#8fb3ff", "#d6a35c", "#9ccf9a", "#c79cdb", "#6a7894"])
        lines += f'<rect x="{lx + 30 + ind}" y="{ly + 30 + i * 24}" width="{f(ln)}" height="8" rx="4" fill="{c}" opacity=".9"/>'
    dots = "".join(f'<circle cx="{f(lx + 330 + r.uniform(0, 200))}" cy="{f(ly + 60 + r.uniform(0, 220))}" r="5" fill="{r.choice(["#6fd3c2", "#f0b34a", "#8fb3ff"])}"/>' for _ in range(26))
    axes = f'<path d="M{lx + 320},{ly + 40} V{ly + 300} H{lx + 540}" stroke="#6a7894" stroke-width="3" fill="none"/>'
    laptop = (f'<ellipse cx="{lx + sw / 2}" cy="{DY - 40}" rx="560" ry="200" fill="url(#screen)"/>'
              f'<rect x="{lx - 14}" y="{ly - 14}" width="{sw + 28}" height="{sh + 28}" rx="14" fill="#2a2d36"/>'
              f'<rect x="{lx}" y="{ly}" width="{sw}" height="{sh}" fill="#1a2233"/>' + lines + axes + dots +
              f'<path d="M{lx - 60},{ly + sh + 14} H{lx + sw + 60} L{lx + sw + 110},{ly + sh + 64} H{lx - 110}Z" fill="#3a3e4a"/>'
              f'<path d="M{lx - 110},{ly + sh + 64} H{lx + sw + 110} v10 H{lx - 110}Z" fill="#23262e"/>'
              f'<rect x="{lx + sw / 2 - 60}" y="{ly + sh + 40}" width="120" height="14" rx="5" fill="#2e313b"/>')
    mug = ('<path d="M1380,676 h80 l-6,-90 h-68z" fill="#c94f3d"/><path d="M1454,600 q30,6 22,36 q-6,16 -26,14" stroke="#c94f3d" stroke-width="9" fill="none"/>'
           + "".join(f'<path d="M{1406 + k * 16},572 q-12,-22 0,-44 q12,-22 0,-44" stroke="#cfd8ff" stroke-width="4" fill="none" opacity=".25" filter="url(#b3)"/>' for k in range(2)))
    notes = '<g transform="rotate(-10 300 760)"><rect x="200" y="700" width="230" height="160" fill="#e6e0d0"/>' + "".join(f'<line x1="220" y1="{730 + i * 22}" x2="{400 - (i % 3) * 40}" y2="{730 + i * 22}" stroke="#7a8aa8" stroke-width="3"/>' for i in range(6)) + '</g>'
    body = (f'<rect width="{W}" height="{H}" fill="url(#room)"/>' + city + f'<rect y="{DY}" width="{W}" height="{H - DY}" fill="url(#deskn)"/>'
            f'<rect y="{DY}" width="{W}" height="5" fill="#3d3646"/>' + laptop + mug + notes)
    return svg(body, d)

# ───────── Independence Day kites over rooftops ─────────
def india_kites():
    d = (lin("skyk", [(0, "#79b2e3", None), (.7, "#cfe5f3", None), (1, "#f5e6c6", None)]) + BLUR("b10", 10))
    r = random.Random(15)
    clouds = "".join(f'<g opacity=".85" filter="url(#b10)"><ellipse cx="{x}" cy="{y}" rx="{w}" ry="{w * .32}" fill="#fff"/><ellipse cx="{x + w * .45}" cy="{y - w * .12}" rx="{w * .55}" ry="{w * .28}" fill="#fff"/></g>' for x, y, w in [(260, 170, 150), (900, 120, 190), (1300, 260, 130), (620, 330, 110)])
    def kite(x, y, s, rot, c1, c2, tail=True):
        k = (f'<g transform="translate({x},{y}) rotate({rot})"><polygon points="0,{-60 * s} {44 * s},0 0,{66 * s} {-44 * s},0" fill="{c1}"/>'
             f'<polygon points="0,{-60 * s} {44 * s},0 0,0" fill="{c2}" opacity=".85"/><line x1="0" y1="{-60 * s}" x2="0" y2="{66 * s}" stroke="#5a3a20" stroke-width="{2 * s}"/>'
             f'<path d="M{-44 * s},0 Q0,{-18 * s} {44 * s},0" stroke="#5a3a20" stroke-width="{2 * s}" fill="none"/>')
        if tail: k += f'<path d="M0,{66 * s} q{-14 * s},{22 * s} {4 * s},{40 * s} q{16 * s},{18 * s} {-6 * s},{36 * s}" stroke="{c1}" stroke-width="{4 * s}" fill="none"/>'
        return k + '</g>'
    kites = [(330, 300, 1.2, -12, "#f08a24", "#ffffff"), (560, 180, .9, 8, "#2e8b57", "#ffffff"), (820, 260, 1.4, -4, "#ffffff", "#f08a24"),
             (1080, 170, 1.0, 14, "#e0558c", "#ffd35a"), (1240, 360, .8, -18, "#7a5cc7", "#ffffff"), (700, 420, .7, 20, "#ffd35a", "#2e8b57"), (180, 140, .6, 4, "#2e8b57", "#f08a24")]
    hand = [0, 0]
    strings_tpl = lambda hand: "".join(f'<path d="M{x},{f(y + 66 * s)} Q{f((x + hand[0]) / 2 + 40)},{f((y + hand[1]) / 2 + 120)} {hand[0]},{hand[1]}" stroke="#3a3030" stroke-width="1.3" fill="none" opacity=".55"/>' for x, y, s, *_ in kites[2:4])
    kites_svg = "".join(kite(*k) for k in kites)
    roofs = ""
    cols = ["#e8c9a0", "#d9a6a0", "#a8c4c8", "#e3d3a6", "#c9b2d4", "#e0b48a", "#b9c9a6"]
    x = -20
    for i in range(14):
        w = r.uniform(110, 190); top = r.uniform(660, 800); c = cols[i % len(cols)]
        roofs += f'<rect x="{f(x)}" y="{f(top)}" width="{f(w)}" height="{f(H - top)}" fill="{c}"/><rect x="{f(x)}" y="{f(top - 14)}" width="{f(w)}" height="14" fill="{c}"/><rect x="{f(x)}" y="{f(top - 14)}" width="{f(w)}" height="4" fill="#000" opacity=".08"/>'
        for wx in range(int(x + 16), int(x + w - 30), 44):
            for wy in range(int(top + 30), H - 40, 70):
                roofs += f'<rect x="{wx}" y="{wy}" width="22" height="32" rx="11" fill="#5a4a48" opacity=".55"/>'
        if r.random() < .55:
            tx = x + r.uniform(10, w - 60)
            roofs += f'<rect x="{f(tx)}" y="{f(top - 64)}" width="46" height="50" rx="6" fill="#26262a"/><rect x="{f(tx - 2)}" y="{f(top - 68)}" width="50" height="8" rx="3" fill="#36363c"/>'
        if i == 6:
            fx = x + w - 40
            roofs += (f'<line x1="{f(fx)}" y1="{f(top - 14)}" x2="{f(fx)}" y2="{f(top - 170)}" stroke="#6b5a4a" stroke-width="4"/>'
                      f'<rect x="{f(fx)}" y="{f(top - 170)}" width="78" height="16" fill="#f08a24"/><rect x="{f(fx)}" y="{f(top - 154)}" width="78" height="16" fill="#ffffff"/><rect x="{f(fx)}" y="{f(top - 138)}" width="78" height="16" fill="#2e8b57"/>'
                      f'<circle cx="{f(fx + 39)}" cy="{f(top - 146)}" r="6" fill="none" stroke="#1f3a8a" stroke-width="1.6"/>')
        if i == 9:
            px, py = x + w * .45, top - 14
            hand[:] = [px + 22, py - 92]
            roofs += person(px, py, 70, "#2a2224") + f'<line x1="{f(px + 5)}" y1="{f(py - 56)}" x2="{f(hand[0])}" y2="{f(hand[1])}" stroke="#2a2224" stroke-width="6" stroke-linecap="round"/>'
        x += w - 4
    line = '<path d="M60,700 Q200,730 340,702" stroke="#5a4a48" stroke-width="2" fill="none"/>' + "".join(f'<rect x="{x}" y="{705 + (x - 60) * .02}" width="22" height="34" fill="{c}"/>' for x, c in [(110, "#e0558c"), (170, "#79b2e3"), (240, "#ffd35a")])
    birds = "".join(f'<path d="M{x},{y} q8,-8 16,0 q8,-8 16,0" stroke="#3a3030" stroke-width="2.5" fill="none"/>' for x, y in [(1380, 120), (1420, 100), (440, 90)])
    body = f'<rect width="{W}" height="{H}" fill="url(#skyk)"/>' + clouds + birds + strings_tpl(hand) + kites_svg + roofs + line
    return svg(body, d)

# ───────── Powai Lake, monsoon dusk (IIT Bombay) ─────────
def india_powai():
    HZ = 540
    d = (lin("skyp", [(0, "#4f5d70", None), (.6, "#8f9a9c", None), (1, "#d8c9a8", None)]) + lin("lakep", [(0, "#a9aea2", None), (.4, "#6f817c", None), (1, "#3d4f4c", None)]) +
         rad("lampg", "#ffcf7a", .6) + BLUR("b8", 8) + BLUR("b2", 2))
    r = random.Random(23)
    clouds = "".join(f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(w)}" ry="{f(w * .28)}" fill="#3e4a5a" opacity=".55" filter="url(#b8)"/>' for x, y, w in [(200, 120, 300), (700, 90, 380), (1200, 140, 330), (450, 230, 220), (1000, 250, 260)])
    rain = "".join(f'<line x1="{f(x)}" y1="{f(y)}" x2="{f(x - 14)}" y2="{f(y + 46)}" stroke="#e6ecef" stroke-width="1.4" opacity=".22"/>' for x, y in [(r.uniform(0, W), r.uniform(0, H - 60)) for _ in range(160)])
    hills = ridge(HZ - 90, 120, 4, "#5d7462", step=90, bottom=HZ + 2) + ridge(HZ - 30, 60, 11, "#46604c", step=60, bottom=HZ + 2)
    shore = ""
    x = 300
    while x < 1250:
        w = r.uniform(40, 90); h = r.uniform(30, 90)
        shore += f'<rect x="{f(x)}" y="{f(HZ - h)}" width="{f(w)}" height="{f(h + 2)}" fill="#cfd2cc"/><rect x="{f(x + w * .75)}" y="{f(HZ - h)}" width="{f(w * .25)}" height="{f(h + 2)}" fill="#a9aea8"/>'
        for yy in range(int(HZ - h + 8), HZ - 6, 14):
            for xx in range(int(x + 6), int(x + w - 8), 12):
                if r.random() < .4: shore += f'<rect x="{xx}" y="{yy}" width="5" height="6" fill="#ffd98a"/>'
        x += w + r.uniform(10, 60)
    trees = "".join(f'<ellipse cx="{f(x)}" cy="{f(HZ - 14)}" rx="{f(r.uniform(24, 44))}" ry="{f(r.uniform(16, 26))}" fill="#3f5a45"/>' for x in range(260, 1300, 46))
    scene = hills + shore + trees
    hyacinth = "".join(f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(rx * .22)}" fill="#4c6a44"/>' for x, y, rx in [(r.uniform(0, W), r.uniform(HZ + 40, 760), r.uniform(20, 70)) for _ in range(18)])
    prom = (f'<path d="M-20,{H} L-20,800 C400,780 900,790 1520,820 L1520,{H}Z" fill="#3c3a36"/><path d="M-20,800 C400,780 900,790 1520,820" stroke="#6e6a60" stroke-width="6" fill="none"/>'
            + "".join(f'<line x1="{x}" y1="{f(800 + (x / 1500) * 20 - 46)}" x2="{x}" y2="{f(800 + (x / 1500) * 20)}" stroke="#2a2826" stroke-width="5"/>' for x in range(20, 1500, 70))
            + '<path d="M-20,760 C400,740 900,750 1520,778" stroke="#2a2826" stroke-width="5" fill="none"/>')
    lamp = ('<circle cx="1180" cy="560" r="170" fill="url(#lampg)"/><line x1="1180" y1="820" x2="1180" y2="575" stroke="#1f1e1c" stroke-width="10"/>'
            '<path d="M1160,575 h40 l-8,-22 h-24z" fill="#1f1e1c"/><circle cx="1180" cy="582" r="10" fill="#fff1c8"/>')
    bench = ('<rect x="820" y="770" width="190" height="12" fill="#2a2420"/><rect x="830" y="782" width="10" height="34" fill="#2a2420"/><rect x="990" y="782" width="10" height="34" fill="#2a2420"/>'
             + person(905, 776, 92, "#1c1a1a")
             + '<circle cx="1062" cy="800" r="26" fill="none" stroke="#1c1a1a" stroke-width="5"/><circle cx="1140" cy="800" r="26" fill="none" stroke="#1c1a1a" stroke-width="5"/>'
             + '<path d="M1062,800 L1092,760 L1140,800 M1092,760 L1118,760 M1086,750 h18" stroke="#1c1a1a" stroke-width="5" fill="none" stroke-linecap="round"/>')
    streaks = "".join(f'<rect x="{f(x)}" y="{HZ + 4}" width="3" height="{f(r.uniform(30, 110))}" fill="#ffd98a" opacity=".22" filter="url(#b2)"/>' for x in range(320, 1240, 37))
    body = (f'<rect width="{W}" height="{HZ}" fill="url(#skyp)"/>' + clouds + f'<rect y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#lakep)"/>'
            + reflect(scene, HZ + 2, .25) + streaks + ripples(HZ + 20, 780, 50, 5, "#d9dfd8", .25) + scene + hyacinth + rain + prom + lamp + bench)
    return svg(body, d)

ART = {
  "finland-lakeland": finland_lake, "finland-aurora": finland_aurora,
  "greece-santorini": greece_santorini, "greece-temple": greece_temple,
  "india-kerala": india_kerala, "india-varanasi": india_varanasi,
  "reading-lamp": reading_lamp, "candle-dark": candle_dark, "chai-for-two": chai_for_two,
  "laptop-night": laptop_night, "india-kites": india_kites, "india-powai": india_powai,
}
for name, fn in ART.items():
    (OUT / f"{name}.svg").write_text(fn())
    print("wrote", name)
