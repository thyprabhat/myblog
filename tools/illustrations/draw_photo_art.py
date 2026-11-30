# Illustrated "fronts" for the photo gallery: one flat illustration per photo, same subject.
# Portrait 3:4 (1200x1600), the shape of the Instagram crops.  Usage: python3 draw_photo_art.py OUTDIR
import math, random, sys, pathlib
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
W, H = 1200, 1600
f = lambda v: f"{v:.1f}"
def pts(ps): return " ".join(f"{f(x)},{f(y)}" for x, y in ps)
def svg(body, defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice"><defs>{defs}</defs>{body}</svg>\n'
def lin(id, stops, x2=0, y2=1):
    op = lambda a: "" if a is None else ' stop-opacity="%s"' % a
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="{x2}" y2="{y2}">' + "".join(f'<stop offset="{o}" stop-color="{c}"{op(a)}/>' for o, c, a in stops) + "</linearGradient>"
def rad(id, c, a=1):
    return f'<radialGradient id="{id}"><stop offset="0" stop-color="{c}" stop-opacity="{a}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
BLUR = lambda id, s: f'<filter id="{id}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{s}"/></filter>'
def person(x, by, s, c):
    return (f'<circle cx="{f(x)}" cy="{f(by - s * .86)}" r="{f(s * .1)}" fill="{c}"/>'
            f'<path d="M{f(x - s * .13)},{f(by - s * .74)} h{f(s * .26)} l{f(s * .04)},{f(s * .42)} h{f(-s * .34)}z" fill="{c}"/>'
            f'<rect x="{f(x - s * .1)}" y="{f(by - s * .33)}" width="{f(s * .08)}" height="{f(s * .33)}" fill="{c}"/>'
            f'<rect x="{f(x + s * .02)}" y="{f(by - s * .33)}" width="{f(s * .08)}" height="{f(s * .33)}" fill="{c}"/>')

# 1 ── Helsinki Cathedral with the Finnish flag
def helsinki_cathedral():
    d = lin("sky", [(0, "#1f86d6", None), (1, "#a9d6f3", None)]) + BLUR("b12", 12) + lin("dome", [(0, "#3d7f66", None), (1, "#22523f", None)], x2=1, y2=0)
    clouds = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#fff" opacity=".9" filter="url(#b12)"/>' for x, y, rx, ry in
                     [(120, 820, 220, 70), (260, 760, 160, 60), (60, 900, 200, 60), (900, 640, 180, 50), (1000, 700, 150, 45)])
    def small_dome(cx, by, s):
        return (f'<rect x="{f(cx - 46 * s)}" y="{f(by - 90 * s)}" width="{f(92 * s)}" height="{f(90 * s)}" fill="#f4f2ed"/>'
                f'<path d="M{f(cx - 50 * s)},{f(by - 90 * s)} a{f(50 * s)},{f(52 * s)} 0 0 1 {f(100 * s)},0z" fill="url(#dome)"/>'
                f'<rect x="{f(cx - 4 * s)}" y="{f(by - 175 * s)}" width="{f(8 * s)}" height="{f(36 * s)}" fill="#c9a44a"/>')
    cols = "".join(f'<rect x="{x}" y="1130" width="30" height="470" fill="#fbfaf6"/><rect x="{x + 22}" y="1130" width="8" height="470" fill="#d9d5cc"/>' for x in range(372, 700, 58))
    drum_cols = "".join(f'<rect x="{x}" y="720" width="12" height="270" fill="#e4e0d8"/>' for x in range(410, 640, 30))
    drum_win = "".join(f'<rect x="{x}" y="780" width="16" height="60" rx="8" fill="#9fb0bf"/>' for x in range(425, 630, 60))
    body = (f'<rect width="{W}" height="{H}" fill="url(#sky)"/>' + clouds +
            '<rect x="0" y="1020" width="1000" height="580" fill="#f4f2ed"/><rect x="0" y="1000" width="1000" height="24" fill="#3f7f5a"/>'
            '<polygon points="320,1110 520,990 720,1110" fill="#fbfaf6"/><polygon points="350,1100 520,1010 690,1100" fill="#e9e5dc"/>'
            '<rect x="320" y="1110" width="400" height="22" fill="#e4e0d8"/>' + cols +
            "".join(f'<rect x="{x}" y="1160" width="44" height="80" rx="4" fill="#b9c3cc"/><rect x="{x}" y="1300" width="44" height="80" rx="4" fill="#b9c3cc"/>' for x in (60, 160, 800, 900)) +
            small_dome(150, 1000, 1.1) + small_dome(880, 1000, 1.1) + small_dome(60, 1010, .8) +
            '<rect x="390" y="700" width="260" height="300" fill="#f4f2ed"/><rect x="600" y="700" width="50" height="300" fill="#dcd7ce"/>' + drum_cols + drum_win +
            '<rect x="380" y="690" width="280" height="18" fill="#e4e0d8"/>'
            '<path d="M372,692 C372,520 668,520 668,692Z" fill="url(#dome)"/><path d="M420,640 C440,560 500,535 520,532" stroke="#6aa58b" stroke-width="10" fill="none" opacity=".7"/>'
            '<rect x="500" y="470" width="40" height="66" fill="#f4f2ed"/><path d="M494,474 C494,440 546,440 546,474Z" fill="url(#dome)"/>'
            '<rect x="516" y="350" width="8" height="100" fill="#c9a44a"/><rect x="503" y="378" width="34" height="7" fill="#c9a44a"/>'
            '<rect x="1018" y="240" width="14" height="1360" fill="#d9d4cb"/><rect x="1026" y="240" width="6" height="1360" fill="#b8b2a8"/>'
            '<path d="M1032,380 C1100,360 1150,400 1220,380 L1220,820 C1150,840 1100,800 1032,820Z" fill="#f8f8f6"/>'
            '<path d="M1032,560 C1100,540 1150,580 1220,560 L1220,640 C1150,660 1100,620 1032,640Z" fill="#1f4fa0"/>'
            '<path d="M1090,368 L1140,384 L1140,830 L1090,812Z" fill="#1f4fa0"/>')
    return svg(body, d)

# 2 ── Painterly blue portrait
def blue_portrait():
    r = random.Random(3)
    HAIR = "M560,130 C420,150 360,300 360,520 C360,800 330,1100 300,1600 L640,1600 C600,1350 560,1150 560,960 C540,820 520,640 540,470 C560,330 640,250 760,250 C840,250 900,300 920,380 C900,240 760,110 560,130Z"
    FACE = "M560,430 C600,320 760,300 830,400 C880,480 880,640 840,740 C800,830 700,860 640,820 C580,770 540,560 560,430Z"
    BODY = "M560,800 C600,900 600,980 560,1060 C470,1150 400,1350 380,1600 L1000,1600 C990,1380 940,1180 840,1080 C790,1030 780,900 800,780Z"
    d = "".join(f'<clipPath id="{k}"><path d="{v}"/></clipPath>' for k, v in (("hair", HAIR), ("face", FACE), ("body", BODY)))
    def strokes(n, box, colors, wmin, wmax, vertical=False):
        x0, x1, y0, y1 = box; s = ""
        for _ in range(n):
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            a = (math.pi / 2 + r.uniform(-.35, .35)) if vertical else r.uniform(0, math.pi)
            ln = r.uniform(70, 240)
            s += f'<line x1="{f(x)}" y1="{f(y)}" x2="{f(x + math.cos(a) * ln)}" y2="{f(y + math.sin(a) * ln)}" stroke="{r.choice(colors)}" stroke-width="{f(r.uniform(wmin, wmax))}" stroke-linecap="round" opacity="{f(r.uniform(.6, .95))}"/>'
        return s
    blues = ["#1d2aa6", "#2a3fcf", "#16208a", "#3a56e0", "#0f1660", "#4a66f0"]
    pales = ["#f7f1ea", "#f3ebe3", "#ffffff", "#ecdcd4"]
    pinks = ["#e9b8c8", "#d9789c", "#f0c8d4", "#c2607e"]
    body = (f'<rect width="{W}" height="{H}" fill="#07070c"/>'
            f'<path d="{BODY}" fill="#efe0e2"/><g clip-path="url(#body)">' + strokes(70, (380, 1000, 780, 1600), pales + pinks + ["#2a3fcf", "#3a56e0"], 16, 40) + '</g>'
            f'<path d="{FACE}" fill="#f4ebe4"/><g clip-path="url(#face)">' + strokes(45, (540, 880, 300, 860), pales, 14, 32) + strokes(14, (560, 860, 420, 840), pinks, 8, 18) +
            '<path d="M650,560 q34,-12 66,2" stroke="#3a2a3a" stroke-width="9" fill="none" opacity=".55"/><path d="M760,556 q24,-8 48,4" stroke="#3a2a3a" stroke-width="9" fill="none" opacity=".55"/>'
            '<path d="M760,600 q14,50 -6,78" stroke="#c98aa0" stroke-width="7" fill="none" opacity=".6"/><path d="M700,740 q50,14 96,-4" stroke="#c2607e" stroke-width="12" fill="none" opacity=".75"/>'
            '<path d="M600,500 C620,620 640,700 660,760" stroke="#2a3fcf" stroke-width="16" fill="none" opacity=".55" stroke-linecap="round"/></g>'
            f'<path d="{HAIR}" fill="#1f2db0"/><g clip-path="url(#hair)">' + strokes(130, (300, 940, 120, 1600), blues, 14, 38, vertical=True) + strokes(16, (330, 600, 300, 1500), pinks + pales, 6, 14, vertical=True) + '</g>')
    return svg(body, d)

# 3 ── Window in a red brick wall
def brick_window():
    r = random.Random(8)
    d = lin("glass", [(0, "#5fa847", None), (1, "#2f5a2a", None)]) + BLUR("b6", 6)
    bricks = ""
    for row in range(0, 42):
        y = row * 40; off = 0 if row % 2 else -50
        for x in range(off, W, 100):
            c = r.choice(["#b5532f", "#a8472a", "#c0643b", "#9a3f27", "#b04a2e", "#c46d45", "#8e3a24"])
            bricks += f'<rect x="{x + 3}" y="{y + 3}" width="94" height="34" fill="{c}"/>'
    win = ('<rect x="40" y="330" width="440" height="1270" fill="#7d6a5a"/>'
           + "".join(f'<rect x="{x}" y="296" width="24" height="44" fill="{r.choice(["#a8472a", "#9a3f27", "#b5532f"])}"/>' for x in range(40, 480, 28))
           + '<rect x="70" y="360" width="380" height="1240" fill="#5a2418"/>'
           + "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#glass)"/>' for x, y, w, h in [(90, 380, 160, 300), (270, 380, 160, 300), (90, 720, 160, 420), (270, 720, 160, 420), (90, 1180, 160, 420), (270, 1180, 160, 420)])
           + "".join(f'<ellipse cx="{f(r.uniform(90, 430))}" cy="{f(r.uniform(380, 1600))}" rx="{f(r.uniform(30, 70))}" ry="{f(r.uniform(20, 50))}" fill="{r.choice(["#9fd07a", "#c8e8a0", "#3f7a3a"])}" opacity=".6" filter="url(#b6)"/>' for _ in range(26))
           + "".join(f'<rect x="{x}" y="360" width="20" height="1240" fill="#5a2418"/>' for x in (250,))
           + "".join(f'<rect x="70" y="{y}" width="380" height="20" fill="#5a2418"/>' for y in (690, 1150)))
    lamp = ('<rect x="980" y="150" width="50" height="16" fill="#2a2a2a"/><rect x="1020" y="120" width="12" height="70" fill="#2a2a2a"/>'
            '<path d="M960,180 C930,240 940,320 990,340 C1040,320 1050,240 1020,180Z" fill="#1c1c1e"/><ellipse cx="990" cy="250" rx="10" ry="30" fill="#3a3a3e"/>')
    body = f'<rect width="{W}" height="{H}" fill="#cdbca8"/>' + bricks + win + lamp
    return svg(body, d)

# 4 ── School-crossing sign among leaves
def school_crossing():
    r = random.Random(4)
    d = BLUR("b5", 5)
    leaves = "".join(f'<ellipse cx="{f(r.uniform(-50, 1250))}" cy="{f(r.uniform(-50, 1650))}" rx="{f(r.uniform(40, 120))}" ry="{f(r.uniform(30, 80))}" fill="{r.choice(["#1f3a1f", "#2f5a2a", "#3f6a30", "#5a8a3a", "#7fa84f", "#a8c86a"])}" transform="rotate({r.randint(0, 180)})" opacity="{f(r.uniform(.7, 1))}"/>' for _ in range(160))
    sun = "".join(f'<circle cx="{f(r.uniform(0, 1200))}" cy="{f(r.uniform(0, 1100))}" r="{f(r.uniform(8, 24))}" fill="#e8f0a0" opacity=".55" filter="url(#b5)"/>' for _ in range(40))
    def kids(cx, cy, s):
        k = "#151515"
        return (f'<circle cx="{f(cx - 60 * s)}" cy="{f(cy - 120 * s)}" r="{f(26 * s)}" fill="{k}"/><path d="M{f(cx - 60 * s)},{f(cy - 96 * s)} l{f(-50 * s)},{f(120 * s)} h{f(100 * s)}z" fill="{k}"/>'
                f'<rect x="{f(cx - 82 * s)}" y="{f(cy + 20 * s)}" width="{f(12 * s)}" height="{f(60 * s)}" fill="{k}"/><rect x="{f(cx - 52 * s)}" y="{f(cy + 20 * s)}" width="{f(12 * s)}" height="{f(60 * s)}" fill="{k}"/>'
                f'<circle cx="{f(cx + 55 * s)}" cy="{f(cy - 110 * s)}" r="{f(26 * s)}" fill="{k}"/><rect x="{f(cx + 33 * s)}" y="{f(cy - 84 * s)}" width="{f(46 * s)}" height="{f(90 * s)}" rx="{f(10 * s)}" fill="{k}"/>'
                f'<path d="M{f(cx + 38 * s)},{f(cy)} l{f(-20 * s)},{f(80 * s)} M{f(cx + 72 * s)},{f(cy)} l{f(24 * s)},{f(80 * s)}" stroke="{k}" stroke-width="{f(14 * s)}" stroke-linecap="round"/>'
                f'<path d="M{f(cx - 40 * s)},{f(cy - 60 * s)} L{f(cx + 36 * s)},{f(cy - 60 * s)}" stroke="{k}" stroke-width="{f(10 * s)}" stroke-linecap="round"/>')
    sign = ('<rect x="440" y="1000" width="34" height="600" fill="#8a8a78"/>'
            '<polygon points="457,250 900,1010 14,1010" fill="#d9452b" stroke="#f3e2c2" stroke-width="10" stroke-linejoin="round"/>'
            '<polygon points="457,360 800,955 114,955" fill="#f2c230"/>' + kids(457, 790, 1.5))
    small = ('<rect x="150" y="1380" width="12" height="220" fill="#8a8a78"/><polygon points="156,1160 290,1390 22,1390" fill="#d9452b"/><polygon points="156,1205 252,1370 60,1370" fill="#f2c230"/>'
             '<circle cx="140" cy="1270" r="12" fill="#151515"/><path d="M140,1282 l20,50 M140,1290 l-24,40 M150,1300 l40,-30 l10,60" stroke="#151515" stroke-width="10" stroke-linecap="round" fill="none"/>'
             '<path d="M170,1350 q30,-10 50,8z" fill="#151515"/>')
    flowers = "".join(f'<circle cx="{f(x + r.uniform(-30, 30))}" cy="{f(y + r.uniform(-20, 20))}" r="{f(r.uniform(10, 18))}" fill="{r.choice(["#e0306a", "#f0508a", "#c8203f", "#f4d03a"])}"/>' for x, y in [(1000, 1230)] * 14 + [(1080, 1300)] * 8)
    rail = '<path d="M1200,1260 L700,1600" stroke="#5a4a3a" stroke-width="22"/><path d="M1200,1360 L820,1600" stroke="#6a5a48" stroke-width="16"/>'
    body = f'<rect width="{W}" height="{H}" fill="#24401f"/>' + leaves + sun + rail + flowers + small + sign
    return svg(body, d)

# 5 ── Mallard hen in the reeds
def mallard():
    r = random.Random(11)
    d = lin("water", [(0, "#2e4a30", None), (.25, "#1b2a22", None), (1, "#0c1410", None)]) + BLUR("b3", 3) + BLUR("b8", 8)
    reeds = "".join(f'<path d="M{f(x)},760 C{f(x + r.uniform(-20, 20))},{f(500)} {f(x + r.uniform(-30, 30))},{f(300)} {f(x + r.uniform(-60, 60))},{f(r.uniform(-20, 200))}" stroke="{r.choice(["#4f7a3a", "#6f9a4a", "#8fb85a", "#a9c97a", "#3a5a2a"])}" stroke-width="{f(r.uniform(5, 11))}" fill="none" stroke-linecap="round"/>' for x in [r.uniform(-20, 1220) for _ in range(150)])
    refl = "".join(f'<rect x="{f(r.uniform(0, 1200))}" y="760" width="{f(r.uniform(6, 20))}" height="{f(r.uniform(100, 340))}" fill="{r.choice(["#4f7a3a", "#6f9a4a", "#8fb85a"])}" opacity=".35" filter="url(#b8)"/>' for _ in range(70))
    def duck(dx, dy, flip=1):
        sp = "".join(f'<path d="M{f(dx + r.uniform(-130, 150))},{f(dy + r.uniform(-30, 50))} q8,-6 16,0" stroke="#3a2a1c" stroke-width="4" fill="none"/>' for _ in range(70))
        return (f'<path d="M{dx - 170},{dy + 10} C{dx - 170},{dy - 70} {dx + 40},{dy - 80} {dx + 170},{dy - 20} C{dx + 230},{dy + 10} {dx + 220},{dy + 50} {dx + 170},{dy + 70} C{dx + 60},{dy + 100} {dx - 120},{dy + 90} {dx - 170},{dy + 10}Z" fill="#9a7650"/>'
                + sp +
                f'<path d="M{dx + 20},{dy - 40} C{dx + 90},{dy - 70} {dx + 180},{dy - 40} {dx + 230},{dy + 10} C{dx + 160},{dy + 10} {dx + 80},{dy - 6} {dx + 20},{dy - 40}Z" fill="#6e5236"/>'
                f'<path d="M{dx + 70},{dy - 26} C{dx + 110},{dy - 38} {dx + 150},{dy - 26} {dx + 170},{dy - 6} L{dx + 160},{dy + 6} C{dx + 130},{dy - 10} {dx + 100},{dy - 16} {dx + 70},{dy - 14}Z" fill="#2f4fb0"/>'
                f'<path d="M{dx + 66},{dy - 30} L{dx + 176},{dy - 8}" stroke="#f4f0e6" stroke-width="5"/><path d="M{dx + 70},{dy - 10} L{dx + 168},{dy + 8}" stroke="#f4f0e6" stroke-width="5"/>'
                f'<path d="M{dx - 150},{dy - 30} C{dx - 160},{dy - 110} {dx - 150},{dy - 170} {dx - 100},{dy - 190} C{dx - 60},{dy - 205} {dx - 30},{dy - 170} {dx - 50},{dy - 120} C{dx - 70},{dy - 80} {dx - 60},{dy - 40} {dx - 40},{dy - 20}Z" fill="#a8845c"/>'
                f'<path d="M{dx - 160},{dy - 175} C{dx - 190},{dy - 175} {dx - 220},{dy - 160} {dx - 238},{dy - 150} C{dx - 215},{dy - 140} {dx - 185},{dy - 145} {dx - 150},{dy - 150}Z" fill="#c9782c"/>'
                f'<path d="M{dx - 150},{dy - 180} L{dx - 60},{dy - 165}" stroke="#4a3622" stroke-width="7"/><circle cx="{dx - 110}" cy="{dy - 178}" r="7" fill="#111"/>')
    D = f'<g transform="translate(600,860) scale(1.75) translate(-600,-860)">' + duck(580, 860) + '</g>'
    rings = "".join(f'<ellipse cx="600" cy="1000" rx="{rr}" ry="{rr * .12}" fill="none" stroke="#c9d6c0" stroke-width="2" opacity="{f(.4 - i * .07)}"/>' for i, rr in enumerate([260, 340, 430, 520]))
    body = (f'<rect width="{W}" height="760" fill="#24381f"/>' + reeds + f'<rect y="760" width="{W}" height="840" fill="url(#water)"/>' + refl
            + f'<g opacity=".4" transform="translate(0,2010) scale(1,-1)" filter="url(#b3)">{D}</g>' + rings + D)
    return svg(body, d)

# 6 ── The old powerhouse by the water
def old_powerhouse():
    r = random.Random(6)
    d = lin("waterp", [(0, "#2a3a3a", None), (1, "#101a1a", None)]) + BLUR("b4", 4)
    trees = "".join(f'<ellipse cx="{f(x)}" cy="{f(r.uniform(150, 330))}" rx="{f(r.uniform(80, 150))}" ry="{f(r.uniform(70, 120))}" fill="{r.choice(["#1f4a24", "#2f5a2a", "#3a6a30"])}"/>' for x in range(-40, 1260, 90))
    bld = ('<polygon points="560,230 1200,230 1200,480 460,480" fill="#4a3a34"/><path d="M460,480 L560,230" stroke="#f0ece2" stroke-width="10"/>'
           + "".join(f'<line x1="{x}" y1="236" x2="{x - 40}" y2="478" stroke="#3a2c28" stroke-width="4"/>' for x in range(620, 1200, 40))
           + '<rect x="520" y="480" width="680" height="300" fill="#9a5a3f"/>'
           + "".join(f'<rect x="{x}" y="{y}" width="30" height="12" fill="#a8664a"/>' for y in range(490, 780, 22) for x in range(530 + (y // 22 % 2) * 15, 1190, 40))
           + "".join(f'<rect x="{x}" y="540" width="40" height="80" fill="#3a3a44"/><rect x="{x}" y="660" width="40" height="80" fill="#3a3a44"/>' for x in (900, 980, 1060, 1140))
           + '<rect x="520" y="476" width="680" height="12" fill="#d9cdb8"/>')
    roof2 = '<polygon points="0,700 260,640 640,640 640,800 0,800" fill="#c2553a"/><polygon points="0,700 260,640 300,660 0,730" fill="#a8432c"/>'
    gates = ('<rect x="0" y="790" width="1200" height="230" fill="#1f3b45"/>'
             + "".join(f'<rect x="{x}" y="800" width="54" height="210" fill="#234552"/><rect x="{x + 6}" y="806" width="42" height="200" fill="#1a3540"/>' for x in range(10, 1200, 64))
             + "".join(f'<line x1="{x + 27}" y1="560" x2="{x + 27}" y2="800" stroke="#6a7a80" stroke-width="5"/><circle cx="{x + 27}" cy="780" r="12" fill="#c9cfd0"/>' for x in range(10, 1200, 64)))
    walk = ('<polygon points="0,1150 1200,1060 1200,1090 0,1190" fill="#8a9aa0"/>'
            + "".join(f'<line x1="{x}" y1="{1150 - x * .075}" x2="{x}" y2="{1150 - x * .075 - 90}" stroke="#c9d2d6" stroke-width="5"/>' for x in range(0, 1200, 60))
            + '<path d="M0,1060 L1200,970" stroke="#c9d2d6" stroke-width="6"/>')
    refl = "".join(f'<rect x="{f(x)}" y="1200" width="{f(r.uniform(10, 40))}" height="{f(r.uniform(60, 260))}" fill="{r.choice(["#3a6a7a", "#9a5a3f", "#2f5a2a"])}" opacity=".35" filter="url(#b4)"/>' for x in range(0, 1200, 34))
    weeds = "".join(f'<path d="M{x},1240 q{r.uniform(-20, 20)},-80 {r.uniform(-10, 10)},-150" stroke="#7aa84a" stroke-width="6" fill="none"/>' for x in [r.uniform(700, 820) for _ in range(10)])
    body = (f'<rect width="{W}" height="700" fill="#2f86d6"/>' + trees + roof2 + bld + gates + f'<rect y="1020" width="{W}" height="580" fill="url(#waterp)"/>'
            + refl + walk + weeds + '<rect x="0" y="1420" width="1200" height="30" fill="#5a5048" opacity=".7"/>')
    return svg(body, d)

# 7 ── Weathered wooden window
def weathered_window():
    r = random.Random(14)
    d = lin("pane", [(0, "#3a5fa8", None), (1, "#152a5a", None)], x2=1, y2=1) + BLUR("b6", 6)
    planks = "".join(f'<rect x="{x}" y="0" width="70" height="{H}" fill="{r.choice(["#ece0c4", "#e4d6b8", "#f1e6cf", "#ddcfae"])}"/><line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="#b8a888" stroke-width="3"/>' for x in range(0, W, 70))
    grain = "".join(f'<path d="M{f(x)},{f(y)} q{f(r.uniform(-6, 6))},{f(r.uniform(60, 160))} {f(r.uniform(-4, 4))},{f(r.uniform(120, 300))}" stroke="#bda98a" stroke-width="2" fill="none" opacity=".7"/>' for x, y in [(r.uniform(0, 1200), r.uniform(0, 1500)) for _ in range(140)])
    peel = "".join(f'<ellipse cx="{f(r.uniform(0, 1200))}" cy="{f(r.uniform(0, 1600))}" rx="{f(r.uniform(8, 26))}" ry="{f(r.uniform(3, 8))}" fill="#a8946e" opacity=".55"/>' for _ in range(90))
    frame = ('<path d="M60,190 L1080,190 L1120,250 L20,250Z" fill="#cfd8c4"/><rect x="100" y="250" width="940" height="1210" fill="#c9d4c0"/>'
             '<rect x="60" y="1460" width="1020" height="50" fill="#cfd8c4"/><polygon points="20,1510 1120,1510 1080,1560 60,1560" fill="#b9c4b0"/>'
             '<rect x="180" y="320" width="780" height="1080" fill="#a9b6a2"/>')
    panes = ""
    for i in range(3):
        for j in range(5):
            x, y = 210 + i * 248, 350 + j * 206
            panes += f'<rect x="{x}" y="{y}" width="228" height="188" fill="url(#pane)"/>'
            panes += f'<path d="M{x + 30},{y + 170} L{x + 150},{y + 20}" stroke="#7fa0e0" stroke-width="14" opacity=".25"/>'
    glow = '<circle cx="470" cy="1190" r="40" fill="#ffd98a" opacity=".55" filter="url(#b6)"/><circle cx="700" cy="760" r="26" fill="#ffd98a" opacity=".4" filter="url(#b6)"/>'
    body = planks + grain + peel + frame + panes + glow
    return svg(body, d)

# 8 ── Dandelion clock on black
def dandelion():
    r = random.Random(2)
    d = rad("halo", "#f2f2e8", .18) + BLUR("b2", 1.2)
    cx, cy, R = 600, 640, 300
    seeds = ""
    for _ in range(260):
        a = r.uniform(0, 2 * math.pi); rr = R * r.uniform(.82, 1.0) * (0.85 + 0.15 * abs(math.cos(a)))
        ex, ey = cx + math.cos(a) * rr, cy + math.sin(a) * rr * .95
        seeds += f'<line x1="{cx + math.cos(a) * 40}" y1="{cy + math.sin(a) * 40}" x2="{f(ex)}" y2="{f(ey)}" stroke="#e9ece0" stroke-width="2" opacity=".75"/>'
        for k in range(7):
            b = a + (k - 3) * .22
            seeds += f'<line x1="{f(ex)}" y1="{f(ey)}" x2="{f(ex + math.cos(b) * 26)}" y2="{f(ey + math.sin(b) * 26)}" stroke="#f6f7f0" stroke-width="1.6" opacity=".8"/>'
    core = "".join(f'<circle cx="{f(cx + r.uniform(-40, 40))}" cy="{f(cy + r.uniform(-36, 36))}" r="{f(r.uniform(4, 9))}" fill="{r.choice(["#8a6a3a", "#b89a5a", "#6a5030"])}"/>' for _ in range(70))
    stem = f'<path d="M{cx + 10},{cy + 40} C{cx + 30},{cy + 400} {cx + 70},{cy + 700} {cx + 110},{H + 20}" stroke="#5fa83a" stroke-width="22" fill="none" stroke-linecap="round"/><path d="M{cx + 4},{cy + 40} C{cx + 22},{cy + 400} {cx + 60},{cy + 700} {cx + 98},{H + 20}" stroke="#8fd060" stroke-width="6" fill="none"/>'
    body = f'<rect width="{W}" height="{H}" fill="#030503"/><circle cx="{cx}" cy="{cy}" r="420" fill="url(#halo)"/>' + stem + f'<g filter="url(#b2)">{seeds}</g>' + core
    return svg(body, d)

# 9 ── Clock tower against a deep blue sky
def clock_tower():
    d = lin("skyc", [(0, "#0f2a8a", None), (1, "#2550c0", None)]) + lin("ochre", [(0, "#e2bd62", None), (1, "#c9a048", None)], x2=1, y2=0)
    def clock(cx, cy, R, squash=1):
        ticks = "".join(f'<line x1="{f(cx + math.cos(a) * R * .8 * squash)}" y1="{f(cy + math.sin(a) * R * .8)}" x2="{f(cx + math.cos(a) * R * .92 * squash)}" y2="{f(cy + math.sin(a) * R * .92)}" stroke="#151515" stroke-width="{5 if i % 3 else 9}"/>' for i, a in enumerate([k * math.pi / 6 for k in range(12)]))
        return (f'<ellipse cx="{cx}" cy="{cy}" rx="{R * squash + 10}" ry="{R + 10}" fill="#2a2a2a"/><ellipse cx="{cx}" cy="{cy}" rx="{R * squash}" ry="{R}" fill="#fbfbf6"/>' + ticks +
                f'<line x1="{cx}" y1="{cy}" x2="{f(cx - R * .5 * squash)}" y2="{f(cy - R * .2)}" stroke="#151515" stroke-width="9" stroke-linecap="round"/>'
                f'<line x1="{cx}" y1="{cy}" x2="{f(cx + R * .15 * squash)}" y2="{f(cy - R * .75)}" stroke="#151515" stroke-width="6" stroke-linecap="round"/>')
    body = (f'<rect width="{W}" height="{H}" fill="url(#skyc)"/>'
            '<line x1="600" y1="80" x2="600" y2="560" stroke="#3a3a44" stroke-width="10"/><path d="M600,130 l70,22 l-70,22z" fill="#3a3a44"/><circle cx="600" cy="240" r="12" fill="#3a3a44"/>'
            '<path d="M480,700 C480,600 540,560 600,550 C660,560 720,600 720,700Z" fill="#b8322a"/>'
            '<rect x="470" y="690" width="260" height="24" fill="#f2efe6"/>' + "".join(f'<rect x="{x}" y="640" width="10" height="56" fill="#f2efe6"/>' for x in range(480, 730, 30)) +
            '<path d="M430,720 L770,720 L800,780 L400,780Z" fill="#b8322a"/>'
            '<rect x="420" y="780" width="360" height="460" fill="url(#ochre)"/><rect x="700" y="780" width="80" height="460" fill="#b88a3a"/>'
            + clock(560, 940, 120) + clock(745, 940, 110, .32) +
            '<rect x="510" y="1100" width="100" height="70" fill="#f2efe6"/><rect x="526" y="1112" width="68" height="46" fill="#3a3a44"/>'
            '<path d="M380,1240 L820,1240 L860,1300 L340,1300Z" fill="#b8322a"/><rect x="400" y="1300" width="400" height="140" fill="#e2bd62"/>'
            '<path d="M0,1500 L360,1300 L840,1300 L1200,1460 L1200,1600 L0,1600Z" fill="#a8302a"/>'
            '<path d="M0,1520 L360,1320 L840,1320 L1200,1480" stroke="#e0b070" stroke-width="10" fill="none"/>'
            '<rect x="620" y="1380" width="160" height="120" fill="#e9e6de"/>')
    return svg(body, d)

# 10 ── Crowd at night under a lit mural
def night_mural():
    r = random.Random(10)
    d = lin("skyn", [(0, "#0f1a5a", None), (1, "#2a40a8", None)]) + lin("wall", [(0, "#f2c766", None), (1, "#7a4a18", None)]) + rad("lamp", "#ffe2a0", .9) + BLUR("b10", 10)
    wires = '<path d="M0,180 Q600,240 1200,150" stroke="#0a0f2a" stroke-width="3" fill="none"/><path d="M0,260 Q600,310 1200,240" stroke="#0a0f2a" stroke-width="3" fill="none"/>'
    blds = ('<rect x="0" y="560" width="1200" height="1040" fill="#1a2040"/><rect x="700" y="640" width="500" height="960" fill="#e9dcc8"/>'
            + "".join(f'<rect x="{x}" y="{y}" width="40" height="60" fill="#8a7a6a"/>' for x in range(740, 1180, 90) for y in range(700, 1200, 110)))
    mural = ('<rect x="140" y="780" width="700" height="560" fill="url(#wall)"/><circle cx="400" cy="800" r="200" fill="url(#lamp)"/>'
             + "".join(f'<path d="M{x},1300 C{x - 20},1150 {x + 10},1000 {x + 30},950 C{x + 20},920 {x + 30},880 {x + 50},880 C{x + 70},880 {x + 76},920 {x + 66},950 C{x + 90},1010 {x + 100},1150 {x + 80},1300Z" fill="#3a2410" opacity=".85"/>' for x in (200, 420, 640)))
    pole = '<rect x="90" y="300" width="18" height="1300" fill="#2a2a3a"/><circle cx="99" cy="300" r="14" fill="#2a2a3a"/>'
    crowd = ""
    for row in range(8):
        y = 1300 + row * 42
        for _ in range(26):
            x = r.uniform(-20, 1220); s = 20 + row * 4
            c = r.choice(["#0e0e16", "#1a1420", "#24202a", "#3a2c24"])
            crowd += f'<ellipse cx="{f(x)}" cy="{f(y + s * 1.3)}" rx="{f(s * 1.4)}" ry="{f(s)}" fill="{c}"/><circle cx="{f(x)}" cy="{f(y)}" r="{f(s * .7)}" fill="{c}"/>'
            if r.random() < .18: crowd += f'<circle cx="{f(x - s * .2)}" cy="{f(y - s * .2)}" r="{f(s * .35)}" fill="#e0b070" opacity=".5"/>'
    standing = person(60, 1460, 300, "#0c0c14")
    body = f'<rect width="{W}" height="{H}" fill="url(#skyn)"/>' + wires + blds + mural + pole + crowd + standing
    return svg(body, d)

# 11 ── Celebration on top of the Eteläsatama sign
def sign_climber():
    d = lin("skys", [(0, "#0b1460", None), (1, "#1a2aa8", None)]) + rad("red", "#ff2a2a", .9) + BLUR("b14", 14)
    r = random.Random(12)
    trees = "".join(f'<ellipse cx="{f(x)}" cy="{f(r.uniform(1300, 1420))}" rx="{f(r.uniform(90, 160))}" ry="{f(r.uniform(90, 150))}" fill="#06082a"/>' for x in range(-60, 1300, 110))
    gantry = ('<rect x="0" y="930" width="1200" height="18" fill="#6a7088"/><rect x="0" y="1010" width="1200" height="12" fill="#6a7088"/>'
              + "".join(f'<line x1="{x}" y1="948" x2="{x + 40}" y2="1010" stroke="#6a7088" stroke-width="6"/>' for x in range(0, 1200, 80))
              + '<rect x="980" y="900" width="26" height="700" fill="#5a6078"/>')
    sign = ('<rect x="380" y="820" width="440" height="230" rx="10" fill="#1f5fb0" stroke="#e8eef8" stroke-width="8"/>'
            '<text x="600" y="890" font-family="Arial, Helvetica, sans-serif" font-size="44" font-weight="700" fill="#f4f6fb" text-anchor="middle">ETELÄSATAMA</text>'
            '<text x="600" y="944" font-family="Arial, Helvetica, sans-serif" font-size="44" font-weight="700" fill="#f4f6fb" text-anchor="middle">SÖDRA HAMNEN</text>'
            '<rect x="430" y="975" width="46" height="46" fill="#f4f6fb"/><text x="453" y="1012" font-family="Arial" font-size="38" font-weight="700" fill="#1f5fb0" text-anchor="middle">P</text>'
            '<rect x="680" y="980" width="90" height="40" fill="#2e8b57"/><text x="725" y="1011" font-family="Arial" font-size="30" font-weight="700" fill="#f4f6fb" text-anchor="middle">E75</text>'
            '<path d="M410,940 v-50 h30" stroke="#f4f6fb" stroke-width="7" fill="none"/>')
    man = ('<circle cx="600" cy="640" r="26" fill="#e3b28a"/><path d="M570,672 h60 l10,100 h-80z" fill="#e3b28a"/><rect x="568" y="770" width="64" height="52" fill="#1a1a2a"/>'
           '<line x1="574" y1="690" x2="520" y2="600" stroke="#e3b28a" stroke-width="18" stroke-linecap="round"/><line x1="626" y1="690" x2="690" y2="600" stroke="#e3b28a" stroke-width="18" stroke-linecap="round"/>'
           '<path d="M510,560 C560,540 640,580 700,560 L700,660 C640,680 560,640 510,660Z" fill="#f6f6f2"/>'
           '<path d="M510,598 C560,578 640,618 700,598 L700,620 C640,640 560,600 510,620Z" fill="#1f4fa0"/><path d="M570,548 L596,552 L596,668 L570,664Z" fill="#1f4fa0"/>')
    climber = person(1010, 1120, 120, "#0a0c20")
    lights = '<circle cx="1000" cy="1520" r="140" fill="url(#red)"/><circle cx="960" cy="1530" r="18" fill="#ffd0d0"/><circle cx="1040" cy="1520" r="22" fill="#fff"/>'
    body = f'<rect width="{W}" height="{H}" fill="url(#skys)"/>' + trees + gantry + sign + man + climber + lights
    return svg(body, d)

# 12 ── Phone up at sunset, from the pier
def sunset_pier():
    r = random.Random(16)
    d = lin("skyo", [(0, "#f2a51c", None), (1, "#e9891a", None)]) + lin("watero", [(0, "#f0a020", None), (1, "#c86a10", None)]) + BLUR("b3", 3)
    trees = ('<path d="M0,300 ' + " ".join(f"L{x},{f(300 - r.uniform(10, 60))}" for x in range(0, 1240, 40)) + ' L1200,470 L0,470Z" fill="#1a0f06"/>')
    shimmer = "".join(f'<path d="M{f(x)},{f(y)} q{f(w / 2)},-8 {f(w)},0" stroke="#7a3a08" stroke-width="5" fill="none" opacity=".55"/>' for x, y, w in [(r.uniform(0, 1100), r.uniform(500, 1600), r.uniform(40, 160)) for _ in range(90)])
    sparkle = "".join(f'<line x1="{f(x)}" y1="{f(y)}" x2="{f(x + r.uniform(30, 90))}" y2="{f(y)}" stroke="#ffd870" stroke-width="4" opacity=".6"/>' for x, y in [(r.uniform(0, 1200), r.uniform(480, 1100)) for _ in range(40)])
    dock = '<rect x="520" y="740" width="600" height="14" fill="#2a1406"/>' + "".join(f'<rect x="{x}" y="740" width="8" height="40" fill="#2a1406"/>' for x in range(540, 1120, 70))
    rail = ('<path d="M0,1180 L700,1600" stroke="#120a04" stroke-width="24"/><path d="M0,1300 L520,1600" stroke="#120a04" stroke-width="18"/>'
            + "".join(f'<line x1="{x}" y1="{1180 + x * .6}" x2="{x}" y2="{1300 + x * .58}" stroke="#120a04" stroke-width="10"/>' for x in range(20, 560, 46))
            + '<rect x="0" y="900" width="26" height="700" fill="#120a04"/>')
    photog = ('<circle cx="650" cy="1050" r="46" fill="#120a04"/><path d="M590,1100 C600,1090 700,1090 712,1100 L740,1400 L570,1400Z" fill="#120a04"/>'
              '<rect x="600" y="1400" width="44" height="200" fill="#120a04"/><rect x="660" y="1400" width="44" height="200" fill="#120a04"/>'
              '<path d="M700,1120 L760,1030 L770,980" stroke="#120a04" stroke-width="26" stroke-linecap="round" fill="none"/><rect x="752" y="930" width="34" height="62" rx="5" fill="#120a04"/>')
    body = (f'<rect width="{W}" height="480" fill="url(#skyo)"/><rect y="470" width="{W}" height="1130" fill="url(#watero)"/>' + trees + sparkle + shimmer + dock + rail + photog)
    return svg(body, d)

ART = {"helsinki-cathedral": helsinki_cathedral, "blue-portrait": blue_portrait, "brick-window": brick_window, "school-crossing": school_crossing,
       "mallard": mallard, "old-powerhouse": old_powerhouse, "weathered-window": weathered_window, "dandelion": dandelion,
       "clock-tower": clock_tower, "night-mural": night_mural, "sign-climber": sign_climber, "sunset-pier": sunset_pier}
for name, fn in ART.items():
    (OUT / f"{name}.svg").write_text(fn())
print("wrote", len(ART), "photo illustrations to", OUT)
