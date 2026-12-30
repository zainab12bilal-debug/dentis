"""Snack bar renders.
usage: snack.py hero OUT_DIR FRAMES WIDTH SAMPLES [only_frame]
       snack.py kroket|frikandel|burger|shake|friet|kapsalon OUT.png SIZE SAMPLES [night]
       snack.py lagen OUT_DIR SIZE SAMPLES      # the burger, one file per layer"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
kind = sys.argv[1]
WARM = "#ffeedd"

def bumpy(m, scale=14, strength=.5, dist=.03):
    nt = m.node_tree
    if "bmp" in nt.nodes: return m
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 4
    b = nt.nodes.new("ShaderNodeBump"); b.name = "bmp"; b.inputs["Strength"].default_value = strength; b.inputs["Distance"].default_value = dist
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    nt.links.new(n.outputs["Fac"], b.inputs["Height"]); nt.links.new(b.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    return m

mayo = lambda: mat("mayo", "#fff3cf", .22, .2, .5)
curry = lambda: mat("curry", "#c8280f", .15, .1, .7)
meat = lambda: bumpy(mat("meat", "#8c4422", .35, .1, .35), 9, .35, .03)
onion = lambda: mat("onion", "#fffdf2", .25, .2, .3)

def fry(a, b, w, m):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(a + b) / 2)
    o = bpy.context.object; o.scale = (w, w, (b - a).length); bpy.ops.object.transform_apply(location=False, rotation=False)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    v = o.modifiers.new("b", "BEVEL"); v.width = w * .2; v.segments = 4
    o.data.materials.append(m); bpy.ops.object.shade_smooth()

def cup(c, h, r0, r1, m1, m2, n=22, seg=132):
    vs, fs = [], []; rows = [(r0, 0), (r1, h), (r1 - .05, h), (r0 - .05, .06)]
    for r, z in rows: vs += [(c[0] + r * math.cos(w), c[1] + r * math.sin(w), c[2] + z) for w in np.linspace(0, 2 * math.pi, seg, False)]
    for i in range(3): fs += [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for j in range(seg)]
    me = bpy.data.meshes.new("cup"); me.from_pydata(vs, [], fs); link(me, m1); me.materials.append(m2)
    for p in me.polygons: p.material_index = int((p.index % seg) * n / seg) % 2 if p.index < seg else 0
    tube([(c[0] + (r1 - .02) * math.cos(w), c[1] + (r1 - .02) * math.sin(w), c[2] + h) for w in np.linspace(0, 2 * math.pi, 24, False)], .045, m1, True)

def frikandel(c, ln, r, seed=2):
    """split sausage with mayo, curry sauce and chopped onion"""
    x, y, z = c; rng = np.random.default_rng(seed)
    blob([cone((x - ln, y - r * .42, z), (x + ln, y - r * .42, z), r * .8), cone((x - ln, y + r * .42, z), (x + ln, y + r * .42, z), r * .8)], meat(), .03, .022)
    zz = lambda ph, amp, q: [(q0, y + amp * math.sin(i * 1.9 + ph), z + q) for i, q0 in enumerate(np.linspace(x - ln * .9, x + ln * .9, 13))]
    tube(zz(0, r * .22, r * .74), r * .38, mayo()); tube(zz(1.6, r * .3, r * 1.02), r * .24, curry())
    for _ in range(46):
        p = V(x + rng.uniform(-.88, .88) * ln, y + rng.normal(0, r * .28), z + r * 1.2 + rng.uniform(-.02, .04))
        box(tuple(p), (r * .17,) * 3, onion(), r * .04, tuple(rng.uniform(0, 3, 3)), 2)

M = [ball((.45, -.5, 3.12), (1.12, .8, .5)), ball((-.1, -.45, 3.3), (.6, .5, .3)), ball((.95, -.45, 3.28), (.6, .5, .32)), ball((.42, -.2, 3.5), (.45, .4, .3)),
     cone((-.2, -1.25, 2.95), (-.25, -1.5, 2.3), .24, .15), cone((.25, -1.3, 2.95), (.28, -1.52, 2.55), .22, .16), cone((.95, -1.2, 2.95), (1.0, -1.42, 1.95), .24, .15), cone((1.35, -1.0, 2.9), (1.42, -1.15, 2.55), .2, .14)]

def fries(col="#ffc22e"):
    rng = np.random.default_rng(11)
    cup((.45, 0, 0), 2.75, 1.0, 1.5, mat("paper", "#fffaf0", .55), mat("stripe" + col, col, .5), 24)
    fr = [mat("fry%d" % i, c, .4, .15, .15) for i, c in enumerate(("#ffc53d", "#f9b52e", "#ffd062", "#f0a524"))]
    for i in range(92):
        a = i * 2.39996; q = math.sqrt((i + .5) / 92); front = max(0, -math.sin(a)) * q
        b0 = V(.45 + .8 * q * math.cos(a), .8 * q * math.sin(a), 1.7)
        t = V(.45 + 1.5 * q * math.cos(a) + rng.normal(0, .1), 1.35 * q * math.sin(a) + rng.normal(0, .08), 3.75 + rng.uniform(-.25, .6) - 1.0 * front)
        if (t[0] - .45) ** 2 / 1.2 + (t[1] + .5) ** 2 / .7 < 1: t[2] = min(t[2], 3.1)
        fry(b0, t, rng.uniform(.17, .21), fr[i % 4])
    blob(M, mayo(), .12, .03)

def lights(k=1):
    area((-8, -5, 9.5), (0, 0, 2.5), 4, 820 * k, "#fff6ea"); area((7, -5, 6), (0, 0, 2.5), 2.5, 190 * k, "#ffe3c8"); area((1, 7, 8), (0, 0, 3), 5, 420 * k)

if kind == "hero":
    out, N, W, S = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    os.makedirs(out, exist_ok=True)
    def on(x, y):
        z = np.linspace(4.5, 2.5, 900); d = union(M, np.stack([np.full_like(z, x), np.full_like(z, y), z], -1), .12)
        return (x, y, float(z[np.argmax(d < 0)]) - .03)

    def static():
        red = mat("red", "#d8291c", .5); white = mat("paper", "#fffaf0", .55); fries()
        # frikandel speciaal on a paper tray
        box((-2.1, -1.35, .06), (3.0, 1.15, .1), white, .05); box((-2.1, -1.9, .13), (3.0, .07, .2), white, .03); box((-2.1, -.8, .13), (3.0, .07, .2), white, .03)
        frikandel((-2.1, -1.35, .4), 1.12, .34)
        # soft drink
        cup((-1.85, .95, 0), 2.1, .52, .72, red, white, 2)
        rod((-1.85, .95, 2.1), (-1.85, .95, 2.2), .76, white, .74, 72); rod((-1.85, .95, 2.2), (-1.85, .95, 2.27), .66, white, .62, 72)
        tube([(-1.8, .95, 2.0), (-1.72, .95, 2.75), (-1.7, .95, 2.95), (-1.45, .9, 3.2)], .065, mat("straw", "#ffc22e", .35, coat=.3))
        # ladder against the cup
        wood = mat("wood", "#d9a05b", .5); a, b = V(2.75, -1.15, .02), V(1.8, -.62, 3.0); s = unit(np.cross(b - a, V(0, 0, 1))) * .2
        for k in (-1, 1): rod(a + k * s, b + k * s, .04, wood)
        for i in range(10): p = a + (b - a) * (i + .6) / 10.2; rod(p - s, p + s, .028, wood)

    def crew(t):
        s = math.sin(2 * math.pi * t); c = math.cos(2 * math.pi * t); s2 = math.sin(4 * math.pi * t)
        gold = mat("fry2", "#fcc653", .4, .15, .15); w = dict(capc="#ffffff", bottom=("bib", "#2a56a3"), upper=("tee", "#fffaf0"), shoe="#3a1a12")
        # 1 stirs the mayo with a fry
        tip = V(*on(.28 + .1 * s, -.95 + .05 * c)) - V(0, 0, .1); d = unit(V(-.32 + .06 * s, -.12, .95))
        fry(tip, tip + d * 1.5, .15, gold)
        worker(on(-.42, -.62), on(-.2, -.3), (1, -.75), tip + d * .72 + V(0, .06, 0), tip + d * 1.05 + V(0, .06, 0), .16, skin="#c98a63", hair="#1e1410", **w)
        # 2 pours curry sauce
        tip = V(.78, -1.0, 3.98 + .02 * s2); d = unit(V(.72, .1, .62)); red = mat("bottle", "#e0301a", .22, coat=.6); wh = mat("cap w", "#ffffff", .3)
        rod(tip, tip + d * .26, .025, wh, .1, 32); rod(tip + d * .26, tip + d * .32, .2, wh, .2, 48); rod(tip + d * .32, tip + d * .98, .2, red, .2, 48); rod(tip + d * .98, tip + d * 1.03, .2, red, .15, 48)
        g = lambda x, y: V(*on(x, y)) + V(0, 0, .05)
        tube([tip, tip - V(.01, 0, .2), g(.78, -1.02), g(.62, -.88), g(.75, -.74), g(.98, -.82), g(1.05, -1.02)], .05, curry())
        worker(on(1.42, -.42), on(1.2, -.08), (-1, -.7), tip + d * .5 - V(0, .2, 0), tip + d * .82 - V(0, .19, -.02), .2, crouch=.03, skin="#8a5a3c", hair="#120c0a", **w)
        # 3 climbs the ladder with a fry
        u = .03 * s; f = V(2.38, -1.0, 1.12)
        sh = V(2.2, -1.2, 2.42 + u); fry(sh + V(.62, -.12, -.12), sh + V(-.62, .1, .16), .16, gold)
        worker(f + V(-.02, -.08, 0), f + V(-.12, .1, .28), (-1, .42), sh + V(-.05, .02, .0), V(1.98, -.62, 2.3), .06, hip=(2.42, -1.06, 1.88 + u), skin="#efb793", hair="#7a3d1c", **w)
        # 4 brushes the frikandel
        x = -1.75 + .14 * s; tip = V(x, -1.42, .86); d = unit(V(-.62, -.15, .75))
        blob([cone(tip, tip + d * .22, .1, .085)], curry(), .02); rod(tip + d * .2, tip + d * .32, .085, mat("ferr", "#dfe7e8", .1, metal=.95)); rod(tip + d * .3, tip + d * 1.05, .035, mat("wood", "#d9a05b", .5), .05)
        worker((-2.78, -1.42, .72), (-2.5, -1.28, .74), (1, -.5), tip + d * .5, tip + d * .84, .2 + .02 * s, crouch=.05, skin="#e0a27c", hair="#5a3218", **w)

    for i in ([int(sys.argv[6])] if len(sys.argv) > 6 else range(N)):
        reset(); stage((-3.4, -15.2, 6.2), (-.42, 0, 2.5), 68, W, round(W * .92), S, world=WARM, strength=.55)
        lights(); static(); crew(i / N); render(f"{out}/f{i:02d}.png")
    sys.exit()

out, W, S = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
NIGHT = len(sys.argv) > 5
if NIGHT:
    WARM = "#2440c8"
    def lights(k=1):
        area((-6, -5, 8), (0, 0, 1), 2.2, 1080, "#ffe0b0"); area((6, 3, 4), (0, 0, 1.4), 2.5, 620, "#3f6bff"); area((-5, 5, 4), (0, 0, 1.4), 2.5, 420, "#ff4a2e"); area((3, -8, 5), (0, 0, 1), 3, 230, "#ffd9a8")
reset(); rng = np.random.default_rng(5)
if kind == "kroket":
    crust = bumpy(mat("crust", "#c9762a", .6), 26, 1, .05)
    def nz(P): return .007 * (np.sin(P[..., 0] * 31.7 + 5 * np.sin(P[..., 2] * 13.3 + P[..., 0] * 4.1)) + np.sin(P[..., 1] * 37.1 + 4 * np.sin(P[..., 0] * 11.9 + P[..., 1] * 6)))
    bite = [ball((1.62, -.5, 1.0), .55), ball((1.75, .15, 1.15), .55), ball((1.6, -.1, 1.5), .5)]
    B = lambda P: np.minimum.reduce([dist(b, P) for b in bite])
    full = lambda P: dist(cone((-1.45, 0, .62), (1.35, 0, .62), .6), P)
    field_mesh(lambda P: np.maximum(np.maximum(full(P) + nz(P), -B(P)), -(full(P) + .09)), (-2.2, -.8, -.1), (2.2, .8, 1.4), .02, crust)
    field_mesh(lambda P: np.maximum(full(P) + .08, -(B(P) + .025 * np.sin(P[..., 1] * 19) * np.sin(P[..., 2] * 17))), (-2.2, -.8, -.1), (2.2, .8, 1.4), .02, bumpy(mat("ragout", "#e3b56b", .3, .3, .3), 7, .5, .05))
    e = mat("mus", "#e0a81c", .25, .1, .5); blob([ball((-.9, -1.55, .1), (.62, .42, .2)), ball((-.6, -1.55, .22), (.3, .24, .16)), ball((-1.25, -1.5, .1), (.4, .3, .15))], e, .1, .02)
    stage((3.2, -11, 5.6), (0, -.25, .62), 88, W, W, S, world=WARM, strength=.6)
elif kind == "frikandel":
    box((0, 0, .07), (4.0, 1.6, .12), mat("paper", "#fffaf0", .55), .06)
    for y in (-.78, .78): box((0, y, .17), (4.0, .08, .3), mat("paper", "#fffaf0", .55), .035)
    frikandel((0, 0, .55), 1.5, .45); stage((-3, -10, 7), (0, 0, .45), 88, W, W, S, world=WARM, strength=.6)
elif kind in ("burger", "lagen"):
  LAG = range(1, 9) if kind == "lagen" else [0]
  for lag in LAG:
    if lag: reset()
    want = lambda *n: not lag or lag in n
    bun = mat("bun", "#d98a35", .32, .15, .35)
    if want(1): blob([ball((0, 0, .32), (1.35, 1.35, .34)), cone((0, 0, .3), (0, 0, .35), 1.0)], bun, .1, .03)
    pat = bumpy(mat("patty", "#5a2a17", .55), 11, .9, .06)
    for z in [z for z, n in ((.78, 2), (1.3, 4)) if want(n)]: blob([ball((0, 0, z), (1.42, 1.42, .22))], pat, .05, .03)
    ch = mat("cheese", "#ffb51f", .3, .2, .3)
    for z, a in [(z, a) for z, a, n in ((1.02, .3, 3), (1.53, 1.0, 5)) if want(n)]:
        me_n = 36; vs = []
        for i in range(me_n):
            for j in range(me_n):
                x, y = (i / (me_n - 1) - .5) * 2.55, (j / (me_n - 1) - .5) * 2.55; r = math.hypot(x, y)
                vs.append((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z - max(0, r - 1.22) ** 1.3 * 1.1))
        me = bpy.data.meshes.new("c"); me.from_pydata(vs, [], [(i * me_n + j, i * me_n + me_n + j, i * me_n + me_n + j + 1, i * me_n + j + 1) for i in range(me_n - 1) for j in range(me_n - 1)])
        o = link(me, ch); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .07
    for a in (.4, 1.9, 3.3, 4.7, 5.6) if want(6) else (): rod((.55 * math.cos(a), .55 * math.sin(a), 1.62), (.55 * math.cos(a), .55 * math.sin(a), 1.76), .78, mat("tom", "#dd2e1c", .2, .15, .5), .78, 48)
    if want(7):
        n = 220; vs = []
        for i, r in enumerate((.3, .8, 1.2, 1.5, 1.68)): vs += [(r * math.cos(w), r * math.sin(w), 1.86 + (.02 + .1 * (i / 4) ** 2) * math.sin(w * 17 + i * .3) - .16 * (i / 4) ** 2) for w in np.linspace(0, 2 * math.pi, n, False)]
        me = bpy.data.meshes.new("l"); me.from_pydata(vs, [], [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for i in range(4) for j in range(n)])
        o = link(me, mat("sla", "#7cbf2f", .4, .2, .2)); o.modifiers.new("s", "SOLIDIFY").thickness = .035
    if want(8):
        top_ = [ball((0, 0, 2.12), (1.42, 1.42, .95))]
        field_mesh(lambda P: -smin(-union(top_, P, .1), P[..., 2] - 2.0, .12), (-1.6, -1.6, 1.8), (1.6, 1.6, 3.3), .03, bun)
        for i in range(70):
            a, r = i * 2.39996, 1.15 * math.sqrt((i + .5) / 70); z = 2.12 + .95 * math.sqrt(max(0, 1 - (r / 1.42) ** 2))
            blob([ball((r * math.cos(a), r * math.sin(a), z), (.065, .04, .03) if i % 2 else (.04, .065, .03))], mat("seed", "#fff0cc", .4), .01, .012)
    stage((-3, -12, 4.6), (0, 0, 1.45), 92, W, W, S, world=WARM, strength=.3 if NIGHT else .55, ground=lag in (0, 1))
    if lag: os.makedirs(out, exist_ok=True); lights(.85); render(f"{out}/laag{lag}.png")
  if kind == "lagen": sys.exit()
elif kind == "shake":
    pink = mat("pink", "#ff9fb0", .4, .1, .2); wh = mat("cream", "#fffaf2", .3, .25, .4)
    cup((0, 0, 0), 2.7, .72, 1.02, mat("paper", "#fffaf0", .5), pink, 26)
    sp = [ball((0, 0, 2.7), (.95, .95, .3))]
    for i in range(60):
        u = i / 59; a = u * 2 * math.pi * 3.2; r = .72 * (1 - u) ** .8; sp.append(ball((r * math.cos(a), r * math.sin(a), 2.85 + 1.05 * u), .3 * (1 - u) + .07))
    blob(sp, wh, .05, .025)
    blob([ball((.05, -.05, 4.0), .22)], mat("kers", "#c4121c", .1, .1, .9), .02, .015); tube([(.05, -.05, 4.15), (.12, -.05, 4.45), (.32, -.05, 4.62)], .022, mat("st", "#4d7a24", .5))
    tube([(.45, .3, 2.4), (.62, .35, 3.6), (.75, .38, 4.5)], .085, mat("rs", "#d8291c", .3, coat=.4))
    for i in range(34):
        a, u = i * 2.39996, rng.uniform(.05, .75); r = .72 * (1 - u) ** .8 + .3 * (1 - u) + .05
        p = V(r * math.cos(a), r * math.sin(a), 2.88 + 1.05 * u); d = unit(rng.normal(size=3)) * .06; c = ("#ffc22e", "#d8291c", "#ff9fb0")[i % 3]; rod(p - d, p + d, .022, mat("sp" + c, c, .3))
    stage((-3, -13, 6), (0, 0, 2.25), 82, W, W, S, world=WARM, strength=.55)
elif kind == "friet":
    fries(); stage((-3, -13.5, 6), (.45, -.1, 2.15), 86, W, W, S, world=WARM, strength=.3 if NIGHT else .55)
elif kind == "kapsalon":
    n = 180; alu = mat("alu", "#dfe3e6", .24, metal=1); vs = []
    se = lambda w, a, b, p=4: (a * abs(math.cos(w)) ** (2 / p) * math.copysign(1, math.cos(w)), b * abs(math.sin(w)) ** (2 / p) * math.copysign(1, math.sin(w)))
    rows = [(1.45, .95, .02, 0), (1.62, 1.1, .35, .012), (1.8, 1.26, .8, .02), (1.98, 1.42, .84, .012), (2.0, 1.44, .79, .012)]
    for a, b, z, pl in rows:
        for j, w in enumerate(np.linspace(0, 2 * math.pi, n, False)):
            x, y = se(w, a, b); f = 1 + pl * (1 if j % 4 < 2 else -1); vs.append((x * f, y * f, z))
    me = bpy.data.meshes.new("tray"); me.from_pydata(vs, [], [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for i in range(4) for j in range(n)] + [tuple(range(n))[::-1]])
    o = link(me, alu, False); o.modifiers.new("s", "SOLIDIFY").thickness = .02
    h = lambda x, y: .78 + .42 * max(0, 1 - (x / 1.75) ** 2 - (y / 1.2) ** 2)
    def spot(k=.93):
        while True:
            x, y = rng.uniform(-1.62, 1.62), rng.uniform(-1.1, 1.1)
            if (x / 1.66) ** 4 + (y / 1.12) ** 4 < k: return x, y
    fr = [mat("fry%d" % i, c, .4, .15, .15) for i, c in enumerate(("#ffc53d", "#f9b52e", "#ffd062", "#f0a524"))]
    for i in range(120):
        x, y = spot(); a = rng.uniform(0, math.pi); d = V(math.cos(a), math.sin(a), rng.uniform(-.25, .25)) * rng.uniform(.28, .42); lo = i % 3; c = V(x * (.84 - .1 * lo), y * (.78 - .16 * lo), h(x, y) - .05 - .17 * lo); d = d * (1 - .15 * lo) * V(1, .8, 1); fry(c - d, c + d, .14, fr[i % 4])
    dm = [bumpy(mat("doner%d" % i, c, .45, .08, .25), 12, .6, .04) for i, c in enumerate(("#8a4a24", "#6f3619", "#a35c2e"))]
    for i in range(80):
        x, y = spot(.72); a = rng.uniform(0, 6.28); d = V(math.cos(a), math.sin(a), 0) * rng.uniform(.14, .26); c = V(x * .85, y * .82, h(x, y) + .1 + rng.uniform(0, .08))
        blob([cone(c - d - V(0, 0, .03), c + V(0, 0, .05), .05, .075), cone(c + V(0, 0, .05), c + d - V(0, 0, .02), .075, .045), cone(c + V(d[1], -d[0], 0) * .3, c - V(d[1], -d[0], 0) * .3 + d * .5, .055)], dm[i % 3], .04, .018)
    kaas = mat("kaas", "#ffc94a", .25, .25, .5)
    P = [cone((x, y, h(x, y) + .16), (x + .25 * math.cos(q), y + .2 * math.sin(q), h(x + .25 * math.cos(q), y + .2 * math.sin(q)) + .14), .085, .06) for x, y, q in [(*np.multiply(spot(.6), .8), rng.uniform(0, 6.28)) for _ in range(26)]]
    blob(P, kaas, .14, .022)
    gr = [mat("sla%d" % i, c, .45, .25, .15) for i, c in enumerate(("#8ccf3c", "#6db52d", "#b5e06a"))]
    for i in range(75):
        x, y = spot(.4); x = x * .8 - .1; y *= .8; a = rng.uniform(0, 6.28); d = V(math.cos(a), math.sin(a), 0) * rng.uniform(.16, .3); c = V(x, y, h(x, y) + .27 + rng.uniform(0, .12))
        tube([c - d, c - d * .3 + V(0, 0, .07), c + d * .4 + V(d[1], -d[0], .03) * .4, c + d], .026, gr[i % 3])
    tom = mat("tomaat", "#e0301c", .18, .2, .5)
    for i in range(24):
        x, y = spot(.45); x *= .85; y *= .85; box((x, y, h(x, y) + .4), (.15, .15, .12), tom, .03, tuple(rng.uniform(0, 3, 3)), 3)
    zz = lambda q, amp: [(x, amp * math.sin(i * 2.05 + q), h(x, amp * math.sin(i * 2.05 + q)) + .43) for i, x in enumerate(np.linspace(-1.2, 1.2, 15))]
    tube(zz(0, .62), .055, mayo()); tube(zz(1.5, .5), .035, mat("sambal", "#c41c0c", .12, .1, .8))
    stage((-2.6, -11, 8.2), (0, 0, .62), 88, W, W, S, world=WARM, strength=.3 if NIGHT else .55)
lights(.85); render(out)
