"""Family dentist scene. usage: room.py OUT_DIR FRAMES WIDTH SAMPLES [only_frame]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
out, N, W, S = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
frames = [int(sys.argv[5])] if len(sys.argv) > 5 else range(N)
os.makedirs(out, exist_ok=True)
F = unit(V(-1, -.38, 0)); R = V(F[1], -F[0], 0)
O = V(.15, -.1, 0)
L = lambda u, v, z: O + F * u + R * v + V(0, 0, z)

def pad(a, b, w, r, m):
    blob([cone(L(a[0], v, a[1]), L(b[0], v, b[1]), r) for v in np.linspace(-w, w, 5)], m, .07, .018)

def static(t):
    s = math.sin(2 * math.pi * t)
    coral = mat("coral", "#ff7a59", .4, coat=.3); white = mat("white", "#f8fafb", .25, coat=.5); steel = mat("steel", "#cfd9df", .22, metal=.9)
    navy = mat("navy", "#173766", .45); pale = mat("rug", "#d3eafb", .8); wood = mat("wood", "#d9a566", .5)
    rod((0, .1, 0), (0, .1, .06), 2.35, pale, 2.32, 128)
    z0 = .06
    # chair
    pad((-.12, .62), (.36, .64), .17, .085, coral); pad((.4, .62), (.82, .44), .15, .07, coral)
    pad((-.16, .66), (-.86, 1.2), .17, .08, coral); pad((-.98, 1.3), (-1.08, 1.38), .09, .075, coral)
    blob([cone(L(-.1, 0, .47), L(.3, 0, .5), .13), cone(L(.05, 0, .1), L(.08, 0, .5), .13, .11)], white, .08, .02)
    blob([cone(L(-.35, 0, .11), L(.45, 0, .11), .1), cone(L(0, -.2, .1), L(0, .2, .1), .09)], white, .12, .02)
    blob([cone(L(-.3, -.3, .84), L(.2, -.3, .86), .045), cone(L(0, -.3, .6), L(0, -.3, .84), .035)], white, .04, .014)
    # lamp on a pole behind the chair
    p = L(-.2, 1.05, 0)
    rod(p + V(0, 0, z0), p + V(0, 0, .12), .26, white, .24, 48); rod(p, p + V(0, 0, 2.1), .035, steel)
    e = L(-.62 + .03 * s, .25, 2.12 + .02 * s); tube([p + V(0, 0, 2.05), p + V(0, 0, 2.3), (p + e) / 2 + V(0, 0, 1.28), e + V(0, 0, .3), e + V(0, 0, .08)], .03, steel)
    d = unit(L(-.75, 0, 1.3) - e)
    rod(e - d * .06, e + d * .1, .16, white, .27, 64); rod(e + d * .095, e + d * .115, .235, mat("glow", "#fff6d8", .3, emit=2.2), verts=64)
    # tray with instruments, on an arm in front
    c = V(-1.4, -.55, .9)
    rod((c[0], c[1], z0), (c[0], c[1], .87), .035, steel); rod((c[0], c[1], z0), (c[0], c[1], .12), .22, white, .2, 48)
    box(tuple(c), (.82, .5, .045), white, .02); box(tuple(c + V(0, 0, .024)), (.74, .42, .012), mat("cloth", "#a9d6f5", .7), .005)
    for i, x in enumerate((-.26, -.14, -.02)):
        a = c + V(x, -.15, .055); b = c + V(x + .02, .15, .055); rod(a, b, .013, steel)
        if i == 0: rod(b + V(0, .03, .0), b + V(0, .03, .012), .05, steel, verts=32)
        else: rod(b, b + V(.03, .04, .02), .008, steel, .003)
    rod(c + V(.22, 0, .03), c + V(.22, 0, .2), .065, mat("cup", "#ff7a59", .35), .08, 40)
    # tooth sculpture
    before = set(bpy.data.objects); tooth(mat("enamel", "#f8f9f8", .16, .15, .6), .05)
    for o in set(bpy.data.objects) - before: o.scale = (.46,) * 3; o.location = (1.5, .8, .03)
    # plant
    q = V(-1.75, .7, 0); rod(q + V(0, 0, z0), q + V(0, 0, .5), .2, navy, .27, 48)
    lf = mat("leaf", "#2f9e6b", .45)
    for i in range(11):
        a = i * 2.4; h = .75 + .5 * ((i * 7) % 5) / 5; o = V(math.cos(a), math.sin(a), 0); tip = q + V(0, 0, .5) + o * (.42 - .1 * h) + V(0, 0, h)
        blob([cone(q + V(0, 0, .45), (q + V(0, 0, .5) + tip) / 2 + V(0, 0, .08), .02, .06), cone((q + V(0, 0, .5) + tip) / 2 + V(0, 0, .08), tip, .075, .012)], lf, .03, .02)
    # stool
    st = V(1.0, -.95, 0); rod(st + V(0, 0, z0), st + V(0, 0, .1), .2, white, .18, 40); rod(st, st + V(0, 0, .5), .03, steel); rod(st + V(0, 0, .48), st + V(0, 0, .58), .22, navy, .21, 56)

def people(t):
    s = math.sin(2 * math.pi * t); c = math.cos(2 * math.pi * t); s2 = math.sin(4 * math.pi * t)
    z = .06
    # patient, lying back with a thumbs up
    hip = L(-.02, 0, .84)
    th = L(.2, -.36, 1.36 + .025 * s2)
    worker(L(.6, -.1, .58), L(.6, .1, .58), F, th, L(.02, .1, 1.05), -.5, hip=hip, hat=False, bib=False, bottom=("jeans", "#2d5fae"), upper=("tee", "#ffd34d"), skin="#e8b08c", hair="#5b2f1a", style="short", shoe="#ffffff", gloves=False, look=-.35)
    rod(th + V(0, 0, .03), th + V(0, 0, .13), .022, mat("skin#e8b08c", "#e8b08c"), .02)
    # dentist
    x = L(-.28, .62, z); m = L(-.62, .05, 1.38 + .02 * s)
    hand = m + V(-.12, .16, .1)
    fc = (-.12, -1)
    worker(x + V(-.1, 0, 0), x + V(.1, 0, 0), fc, hand, x + V(-.34, -.2, 1.0), .1, hat=False, bib=False, bottom=("scrub", "#3f7fd6"), upper=("coat", "#ffffff"), skin="#8a5a3c", hair="#17100e", style="bun", shoe="#ffffff", look=.12 * s)
    steel = mat("steel", "#cfd9df", .22, metal=.9)
    rod(hand + (hand - m) * .3, m, .013, steel); rod(m - V(0, .0, .008), m + V(0, 0, .008), .05, steel, verts=32)
    # child waving
    k = V(-.68, -1.36, z); a = .16 * s2
    worker(k + V(-.09, 0, 0), k + V(.09, 0, 0), (-.12, -1), k + V(-.33 + a * .5, -.03, 1.1 + .02 * c), k + V(.3, -.12, .52), .02, hat=False, bib=True, bottom=("dung", "#173766"), upper=("stripe", "#ff7a59"), skin="#f0bd9f", hair="#a5481f", style="tails", shoe="#ffd34d", gloves=False, scale=.78, look=.1 * s)

for i in frames:
    reset()
    stage((-2.6, -15, 5.6), (-.1, 0, 1.12), 116, W, round(W * .84), S, world="#dcecf8", strength=.6)
    area((-7, -6, 8), (0, 0, 1), 4, 600); area((6, -5, 4), (0, 0, 1), 3, 130, "#fff1e6"); area((1, 6, 7), (0, 0, 1.5), 4, 380)
    static(i / N); people(i / N); render(f"{out}/f{i:02d}.png")
