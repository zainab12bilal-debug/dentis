"""House painter renders. Every picture comes with a mask picture that marks the paintable parts.
usage: paint.py house|roller|can OUT_PREFIX WIDTH SAMPLES   ->  OUT_PREFIX.png and OUT_PREFIX-mask.png
mask: red = wall / nap / paint, green = door and shutters, blue = window frames and trim"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
kind, out, W, S = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
reset()
PART = {"muur": (1, 0, 0), "deur": (0, 1, 0), "kozijn": (0, 0, 1)}
part = lambda n, r=.5, c=0: mat(n, "#f3f3f3", r, coat=c)


def bump(m, scale, strength, dist, kind="ShaderNodeTexNoise"):
    nt = m.node_tree
    if "bmp" in nt.nodes: return m
    n = nt.nodes.new(kind); n.inputs["Scale"].default_value = scale
    b = nt.nodes.new("ShaderNodeBump"); b.name = "bmp"; b.inputs["Strength"].default_value = strength; b.inputs["Distance"].default_value = dist
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    nt.links.new(n.outputs[0], b.inputs["Height"]); nt.links.new(b.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    return m


def prism(pts, y0, y1, m, bevel=.03):
    n = len(pts); me = bpy.data.meshes.new("prism")
    me.from_pydata([(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts], [],
                   [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)])
    o = link(me, m, False); b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3
    return o


def finish(**k):
    for o in bpy.data.objects:
        if o.type == "LIGHT": o.data.energy *= .74  # keep the whites below clipping, they get multiplied with paint later
    k["strength"] *= .78
    stage(**k); render(out + ".png")
    # second pass: flat colours, no light, for the masks
    for m in list(MATS.values()):
        c = next((v for q, v in PART.items() if m.name.split(".")[0] == q), (0, 0, 0)); nt = m.node_tree
        e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*c, 1)
        nt.links.new(e.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
    for o in list(bpy.data.objects):
        if o.type == "LIGHT" or getattr(o, "is_shadow_catcher", False): bpy.data.objects.remove(o)
    sc = bpy.context.scene; sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0
    sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False
    render(out + "-mask.png")


steel = lambda: mat("steel", "#c9ced2", .22, metal=1)

if kind == "house":
    wall, door, trim = bump(part("muur", .75), 9, .12, .02), part("deur", .25, .6), part("kozijn", .35, .3)
    glass = mat("glass", "#8fb4c9", .06, coat=1); stone = mat("stone", "#b9b6ae", .8); tile = mat("tile", "#4a4f58", .55); dark = mat("dark", "#20262c", .5)
    # stepped gable
    r = [(-2.2, 0), (-2.2, 4.75)]; x, z = -2.2, 4.75
    for _ in range(4): x += .4; r += [(x, z), (x, z + .48)]; z += .48
    prof = r[:-1] + [(r[-1][0], z)]; prof = prof + [(-a, b) for a, b in reversed(prof)]
    prism(prof, -1.0, -.72, wall, .025)
    for i in range(5):  # caps on the steps
        a = -2.2 + .4 * i; zz = 4.75 + .48 * i; w = .47 if i < 4 else 1.34
        for s in (-1, 1) if i < 4 else (0,):
            box(((s * (-a - .2) if s else 0), -.86, zz + .035), (w, .42, .09), trim, .02)
    box((0, .7, 2.37), (4.36, 2.9, 4.74), wall, .03)
    prism([(-2.32, 4.7), (0, 6.7), (2.32, 4.7)], -.72, 2.25, tile)
    box((1.15, 1.2, 6.1), (.5, .5, 1.5), mat("brick", "#9b4a34", .8), .03); box((1.15, 1.2, 6.88), (.62, .62, .1), stone, .02)
    box((0, -1.03, .16), (4.42, .16, .34), stone, .03); box((0, -1.05, 2.62), (4.44, .16, .1), trim, .03)

    def window(x, z, w, h, nx=2, nz=2, shut=False):
        y = -1.0; f = .085
        box((x, y - .01, z), (w, .1, h), glass, .01)
        for s in (-1, 1):
            box((x + s * (w / 2), y - .05, z), (f * 1.3, .2, h + f), trim, .015); box((x, y - .05, z + s * (h / 2)), (w + f * 1.3 + .02, .22, f * 1.3), trim, .015)
            if shut:
                sx = x + s * (w / 2 + .075 + w * .24); box((sx, y - .06, z), (w * .46, .08, h + .1), door, .015)
                for q in (-1, 1): box((sx, y - .105, z + q * h * .235), (w * .3, .03, h * .36), door, .012)
        for i in range(1, nx): box((x - w / 2 + w * i / nx, y - .06, z), (.05, .1, h), trim, .01)
        for i in range(1, nz): box((x, y - .06, z - h / 2 + h * i / nz), (w, .1, .05), trim, .01)
        box((x, y - .13, z - h / 2 - .1), (w + .3, .34, .08), stone, .02)
    window(.72, 1.42, 1.02, 1.3, 2, 2, True)
    for x in (-1.3, 0, 1.3): window(x, 3.72, .78, 1.24)
    window(0, 5.42, .72, .84)
    # front door with fanlight and steps
    dx = -1.35
    box((dx, -1.02, 1.2), (1.06, .16, 2.12), trim, .02); box((dx, -1.09, 1.03), (.84, .1, 1.62), door, .015)
    box((dx, -1.09, 2.02), (.84, .08, .26), glass, .01)
    for z, h in ((.62, .5), (1.32, .66)):
        for s in (-1, 1): box((dx + s * .19, -1.15, z), (.28, .035, h), door, .012)
    blob([ball((dx + .33, -1.2, 1.0), .045)], mat("brass", "#d9a441", .2, metal=1), .01, .008)
    for i in range(2): box((dx, -1.3 - .24 * i, .17 - .1 * i), (1.3 + .1 * i, .5, .22 - .02 * i), stone, .03)
    for x in (-2.35, -.5):
        rod((x, -1.62, 0), (x, -1.62, .4), .17, mat("pot", "#c4603c", .7), .23)
        blob([ball((x, -1.62, .72), .33), ball((x - .1, -1.7, .6), .24), ball((x + .12, -1.6, .85), .24)], bump(mat("bush", "#3f7d3a", .7), 16, .9, .06), .05, .03)
    # ladder with a painter, and one with a roller on a pole
    lx, wood = 1.0, mat("wood", "#e2b36a", .5)
    A, B = V(lx, -2.35, 0), V(lx, -1.18, 4.0)
    for s in (-.23, .23): rod(A + V(s, 0, 0), B + V(s, 0, 0), .04, wood)
    for i in range(1, 13): p = A + (B - A) * i / 13; rod(p - V(.23, 0, 0), p + V(.23, 0, 0), .026, wood)
    P = lambda i: A + (B - A) * i / 13 + V(0, -.04, .02)
    k = dict(bottom=("wit", "#ffffff"), upper=("tee", "#f2f0ea"), capc="#ffffff", gloves=False, shoe="#5b4330")
    worker(P(5) - V(.1, 0, 0), P(6) + V(.1, 0, 0), (.0, 1), P(9) - V(.2, .02, 0), (1.62, -1.3, 3.2), .05, skin="#c98a63", hair="#1e1410", hip=P(8.1) - V(0, .3, -.0), **k)
    rod((1.62, -1.32, 3.12), (1.62, -1.16, 3.42), .025, wood); blob([cone((1.62, -1.17, 3.4), (1.62, -1.12, 3.5), .055, .03)], wall, .02, .01)
    q = P(8) + V(.33, -.1, -.2); rod(q, q + V(0, 0, .22), .1, steel(), .12); rod(q + V(0, 0, .2), q + V(0, 0, .215), .112, wall)
    g = V(2.05, -2.5, 0); top_ = V(1.93, -1.2, 2.25); h0 = V(2.12, -2.2, .75); u = unit(top_ - h0)
    rod(h0, top_, .022, wood); rod(top_ + V(-.2, .02, .06), top_ + V(.2, .02, .06), .085, wall)
    worker(g + V(-.12, 0, 0), g + V(.14, .16, 0), (-.06, 1), h0 + u * .62, h0 + u * .22, .1, skin="#efb793", hair="#7a3d1c", **k)
    box((2.75, -2.1, .02), (.5, .4, .03), dark, .01); rod((2.75, -2.1, .03), (2.75, -2.1, .33), .15, steel(), .16); rod((2.75, -2.1, .3), (2.75, -2.1, .32), .148, wall)
    area((-7, -8, 10), (0, 0, 3), 4, 1250, "#fff4e2"); area((8, -7, 5), (0, 0, 2.5), 4, 260, "#dfeaff"); area((2, 7, 9), (0, 0, 4), 5, 400)
    finish(cam=(3.6, -19, 5.0), target=(.12, -.6, 3.32), lens=78, w=W, h=int(W * 1.12), samples=S, world="#eaf2f7", strength=.7)

elif kind == "roller":
    nap = bump(part("muur", .8), 34, 1, .1); R = .78
    fuzz = lambda P: np.maximum(np.hypot(P[..., 1], P[..., 2] - 3) - R - .035 * np.sin(P[..., 0] * 23 + 3 * np.sin(P[..., 2] * 9)) * np.sin(P[..., 2] * 21 + 4 * np.sin(P[..., 0] * 7)) * .6, np.abs(P[..., 0]) - 2.6)
    field_mesh(fuzz, (-2.8, -1, 2), (2.8, 1, 4), .032, nap)
    cap = mat("cap", "#20262c", .4); orange = mat("grip", "#f3f3f0", .3, coat=.6)
    for s in (-1, 1): rod((s * 2.55, 0, 3), (s * 2.7, 0, 3), .6, cap, .52, 48); rod((s * 2.7, 0, 3), (s * 2.78, 0, 3), .16, steel())
    tube([(2.7, 0, 3), (3.05, 0, 3), (3.2, 0, 2.95), (3.2, 0, 2.7), (3.2, 0, 1.9), (3.15, 0, 1.68), (2.8, 0, 1.62), (.35, 0, 1.55), (.04, 0, 1.5), (0, 0, 1.2), (0, 0, .4)], .085, steel())
    blob([cone((0, 0, .55), (0, 0, .3), .17, .24), cone((0, 0, .3), (0, 0, -.7), .24, .29), cone((0, 0, -.7), (0, 0, -1.9), .29, .23), cone((0, 0, -1.9), (0, 0, -2.6), .23, .31)], orange, .12, .03)
    for i in range(5): z = -.25 - .22 * i; tube([(.3 * math.cos(a), .3 * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 20, False)], .03, cap, True)
    area((-6, -7, 9), (0, 0, 2), 3.5, 1150, "#fff6ea"); area((6, -6, -1), (0, 0, 1), 3, 260, "#dfeaff"); area((0, 5, 7), (0, 0, 3), 4, 500)
    finish(cam=(0, -20, .8), target=(0, 0, .52), lens=88, w=W, h=int(W * 1.0), samples=S, world="#eef2f5", strength=.7, ground=False)

elif kind == "can":
    paint = part("muur", .12, .8); tin = mat("tin", "#d5d9dc", .25, metal=1); label = mat("label", "#ffffff", .45)
    rod((0, 0, 0), (0, 0, 2.3), 1.12, tin, verts=96); rod((0, 0, .28), (0, 0, 1.95), 1.135, label, verts=96)
    for z in (.04, 2.3): tube([(1.13 * math.cos(a), 1.13 * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 48, False)], .05, tin, True)
    dr = [ball((0, 0, 2.28), (1.08, 1.08, .1))]
    for a, l in ((-2.35, .75), (-1.95, 1.35), (-1.6, .6), (-1.25, .95), (-.8, .5)):
        c, s = math.cos(a), math.sin(a); dr += [cone((.95 * c, .95 * s, 2.34), (1.17 * c, 1.17 * s, 2.3), .12, .12), cone((1.17 * c, 1.17 * s, 2.3), (1.17 * c, 1.17 * s, 2.3 - l), .11, .08), ball((1.17 * c, 1.17 * s, 2.3 - l), .11)]
    blob(dr, paint, .09, .022)
    tube([(-1.17, 0, 1.9), (-1.5, -.5, 1.3), (-1.0, -1.45, .55), (0, -1.75, .38), (1.0, -1.45, .55), (1.5, -.5, 1.3), (1.17, 0, 1.9)], .035, tin)
    # brush lying across the rim
    a, b = V(-.75, -.35, 2.5), V(1.9, .35, 2.95); d = unit(b - a)
    blob([cone(a + d * 1.25, a + d * 1.7, .13, .1), cone(a + d * 1.7, a + d * 2.5, .1, .15), cone(a + d * 2.5, b + d * .1, .15, .1)], mat("wood", "#e2b36a", .35, coat=.5), .08, .02)
    rot = Vector(d).to_track_quat("X", "Z").to_euler(); box(tuple(a + d * 1.05), (.5, .56, .22), steel(), .04, rot)
    n = unit(np.cross(d, V(0, 0, 1)))
    blob([cone(a + d * .85 + n * s, a + d * .1 + n * s * 1.1, .1, .07) for s in np.linspace(-.2, .2, 6)], bump(part("muur"), 30, .5, .03), .05, .018)
    area((-6, -5, 8), (0, 0, 1), 3, 700, "#fff6ea"); area((6, -4, 4), (0, 0, 1), 3, 200, "#dfeaff"); area((0, 6, 6), (0, 0, 2), 4, 320)
    finish(cam=(-2.4, -11, 6), target=(.15, 0, 1.42), lens=82, w=W, h=W, samples=S, world="#eef2f5", strength=.65)
