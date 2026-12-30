"""Hero scene. usage: hero.py OUT_DIR FRAMES WIDTH SAMPLES [only_frame]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

out, N, W, S = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
frames = [int(sys.argv[5])] if len(sys.argv) > 5 else range(N)
os.makedirs(out, exist_ok=True)


def static():
    enamel = mat("enamel", "#f7f8f6", .16, .15, .6)
    tooth(enamel)
    box((1.55, 1.25, .98), (3.1, 2.3, 1.96), mat("gum", "#7fe6c8", .32, .2, .3), .42, seg=14)
    # shade guide leaning on the scaffold side
    bpy.ops.object.empty_add(location=(-3.62, -.55, 0)); e = bpy.context.object
    board = [box((0, 0, 1.62), (.52, .09, 3.2), mat("board", "#eef3f2", .35, coat=.3), .045)]
    a, b = (0xfb, 0xf6, 0xe8), (0xb8, 0x93, 0x5c)
    for i in range(10):
        c = "#" + "".join("%02x" % round(x + (y - x) * (i / 9)) for x, y in zip(a, b))
        board.append(box((0, -.055, 2.98 - i * .298), (.38, .05, .225), mat("sh%d" % i, c, .22, coat=.5), .024))
    for o in board:
        o.parent = e
    e.rotation_euler = (math.radians(-6), math.radians(-6), math.radians(10))
    # scaffold
    steel = mat("steel", "#b9c4c6", .28, metal=.85); dark = mat("rubber", "#23292b", .6)
    X, Y, Z = (-2.85, -1.55), (-1.85, -1.0), 1.55
    for x in X:
        for y in Y:
            rod((x, y, .16), (x, y, Z + .72), .028, steel)
            rod((x - .035, y, .085), (x + .035, y, .085), .085, dark, verts=28)
    for z in (.38, Z - .06, Z + .36, Z + .7):
        for y in Y:
            rod((X[0], y, z), (X[1], y, z), .02, steel)
        for x in X:
            rod((x, Y[0], z), (x, Y[1], z), .02, steel)
    for y in Y:
        rod((X[0], y, .42), (X[1], y, Z - .1), .015, steel); rod((X[1], y, .42), (X[0], y, Z - .1), .015, steel)
    box((-2.2, -1.42, Z), (1.36, .9, .06), mat("deck", "#7d8b8e", .5), .015)
    for dy in (-.17, .17):
        rod((-3.4, -1.5 + dy, .02), (-2.8, -1.5 + dy, Z + .3), .024, steel)
    for i in range(7):
        t = (i + .8) / 7.9
        x, z = -3.4 + .6 * t, .02 + (Z + .28) * t
        rod((x, -1.67, z), (x, -1.33, z), .018, steel)
    # foam where the brush works
    foam = mat("foam", "#ffffff", .3, .3, .3)
    rng = np.random.default_rng(4)
    blob([ball((-1.62 + rng.normal(0, .07), -.92 + rng.normal(0, .1), 2.75 + rng.normal(0, .2)), rng.uniform(.05, .12)) for _ in range(26)], foam, .02, .018)


def crew(t):
    s = math.sin(2 * math.pi * t); c = math.cos(2 * math.pi * t); s2 = math.sin(4 * math.pi * t)
    wood = mat("wood", "#c8925a", .45); white = mat("white", "#ffffff", .3, coat=.4); grey = mat("chrome", "#dfe7e8", .1, metal=.95)
    bris = mat("bristle", "#ecdcb8", .8); mint = mat("tubemint", "#3fc3b0", .28, coat=.5); paste = mat("paste", "#7fe3da", .2, coat=.6)
    navy = mat("nv", "#0f5468", .4)
    # 1. paints with a flat brush
    x = -.62 + .12 * s; tip = V(x, -.78, top(x, -.78) + .02)
    d = unit(V(-.62, -.3, .62)); base = tip + d * .3
    q = d.copy(); side = unit(np.cross(q, V(0, 1, 0)))
    for j in np.linspace(-.14, .14, 9):
        rod(tip + V(0, j * .9, 0) + side * .0, base + V(0, j, 0), .028, bris, .034, 10)
    for j in np.linspace(-.14, .14, 7):
        rod(base + V(0, j, 0) - d * .02, base + V(0, j, 0) + d * .12, .042, grey, verts=12)
    blob([cone(base + d * .13 - V(0, .1, 0), base + d * .13 + V(0, .1, 0), .045), cone(base + d * .15, base + d * .34, .085, .045),
          cone(base + d * .34, base + d * .85, .042, .06)], wood, .04)
    fz = lambda a, b: (a, b, top(a, b) - .012)
    worker(fz(-1.42, -.25), fz(-1.1, .12), (1, -.75), base + d * .33 + V(0, .02, 0), base + d * .68, .3, crouch=.1, skin="#c98a63", hair="#1e1410")
    # 2. big dental mirror
    a = V(.34, -.32, top(.34, -.32) + .55); tilt = .06 * s
    d = unit(V(-.72 + tilt, -.12, .62 + tilt)); h1 = a + d * .12; head = a + d * 1.52
    rod(a - d * .35, a + d * .25, .058, navy, .05); rod(a + d * .25, a + d * 1.2, .036, grey, .026)
    nrm = unit(V(-.25, -1, .35))
    rod(head - nrm * .035, head + nrm * .035, .31, grey, verts=64); rod(head + nrm * .03, head + nrm * .045, .275, mat("glass", "#f4fffd", .03, metal=1, emit=.25), verts=64)
    rod(a + d * 1.15, head - d * .28, .028, grey)
    worker(fz(-.16, .3), fz(.16, .3), (.05, -1), a + d * .42, a + d * .02, .04, look=-.35, skin="#efb793", hair="#7a3d1c")
    # 3. squeezes the toothpaste
    tip = V(.42, -.62, top(.42, -.62) + .2 + .015 * s2); d = unit(V(.72, .12, .62))
    rod(tip, tip + d * .16, .055, white, .075); rod(tip + d * .16, tip + d * .24, .11, white, .16, 40)
    me_a, me_b = tip + d * .24, tip + d * 1.12
    sd = unit(np.cross(d, V(0, 1, 0)))
    squeeze = 1 - .05 * (1 + s2) / 2
    ring, rows = 40, 26; vs = []
    for i in range(rows):
        u = i / (rows - 1); c0 = me_a + (me_b - me_a) * u
        ry = .17 + .06 * u; rz = (.17 * (1 - u ** 1.6) + .012) * (squeeze if .2 < u < .8 else 1)
        vs += [tuple(c0 + V(0, 1, 0) * ry * math.cos(w) + sd * rz * math.sin(w)) for w in np.linspace(0, 2 * math.pi, ring, False)]
    fs = [(i * ring + j, i * ring + (j + 1) % ring, (i + 1) * ring + (j + 1) % ring, (i + 1) * ring + j) for i in range(rows - 1) for j in range(ring)]
    me = bpy.data.meshes.new("t"); me.from_pydata(vs, [], fs + [tuple(range(ring))]); o = link(me, mint)
    me.materials.append(white)
    for p in me.polygons:
        if p.index // ring > 17: p.material_index = 1
    tube([tip, tip - V(.02, .02, .12), (.36, -.7, top(.36, -.7) + .04), (.2, -.74, top(.2, -.74) + .04), (.12, -.62, top(.12, -.62) + .04), (.0, -.7, top(0, -.7) + .04)], .055, paste)
    worker(fz(1.32, .0), fz(1.12, .38), (-1, -.62), me_a + d * .26 - V(0, .17, 0), me_a + d * .6 - V(0, .16, -.03), .26, crouch=.06, skin="#8a5a3c", hair="#120c0a")
    # 4. scrubs from the scaffold with a round brush
    z = 2.78 + .2 * s; y = -.92 + .06 * c
    face = V(-1.72, y, z); d = unit(V(-.62, -.42, -.5)); n = unit(V(-1, -.45, .05))
    rod(face + n * .12, face + n * .24, .27, wood, .24, 48)
    for i in range(70):
        w, r = i * 2.39996, .235 * math.sqrt((i + .5) / 70)
        u1 = unit(np.cross(n, V(0, 0, 1))); u2 = np.cross(n, u1); p = face + u1 * r * math.cos(w) + u2 * r * math.sin(w)
        rod(p + n * .13, p + (p - face) * .15 - n * .02, .016, bris, .02, 8)
    g = face + n * .2; rod(g, g + d * .72, .034, wood, .042)
    worker((-2.42, -1.55, 1.58), (-2.12, -1.3, 1.58), (1, .5), g + d * .62, g + d * .36, .07 + .02 * s, skin="#e0a27c", hair="#5a3218")


for i in frames:
    reset()
    H = round(W * .92)
    stage((-3.6, -15.2, 6.4), (-.72, 0, 2.95), 66, W, H, S, strength=.55)
    area((-8, -5, 9.5), (0, 0, 3), 4, 860); area((7, -5, 6), (0, 0, 3), 2.5, 170, "#e6fff8"); area((1, 7, 8), (0, 0, 4), 5, 380)
    static(); crew(i / N)
    render(f"{out}/f{i:02d}.png")
