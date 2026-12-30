"""Extra renders. usage: items.py NAME OUT SIZE SAMPLES"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
name, out, W, S = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
reset()
def lights(k=1):
    area((-6, -6, 8), (0, 0, 1.5), 4, 700 * k); area((6, -4, 4), (0, 0, 1.5), 3, 170 * k, "#e6fff8"); area((1, 6, 7), (0, 0, 2), 4, 380 * k)

if name in ("patient", "dentist", "dentist2", "vet", "young"):
    pat = name == "patient"; curls = name in ("patient", "dentist2", "young")
    look = {"vet": ("#efc0a4", "#c9ccd0", "#ffffff"), "young": ("#7d4e35", "#1b1210", "#3f7fd6")}.get(name)
    skin = look[0] if look else "#e8ab88" if pat else "#f0bd9f" if curls else "#a9714d"
    sk = mat("sk", skin, .42, .15); knit = mat("knit", look[2] if look else "#0e4152" if pat else "#ffffff", .8); hair = mat("h", look[1] if look else "#24140f" if pat else "#a5481f" if curls else "#17100e", .6)
    dark = mat("d", "#1a0f0c", .15, coat=.6); white = mat("w", "#ffffff", .2, coat=.5); lip = mat("lip", "#7c1f27", .4); blush = mat("bl", "#e58b76", .5); tongue = mat("tg", "#e0656b", .4)
    f, u, r = V(0, -1, 0), V(0, 0, 1), V(1, 0, 0); hd = V(0, 0, 2.72)
    # head and neck
    blob([ball(hd + u * .1, (.72, .7, .74)), ball(hd - u * .3 + f * .08, (.56, .54, .46)), cone(hd - u * .3, V(0, .05, 1.75), .28, .32),
          ball(hd + r * .71 - u * .05, (.12, .13, .19)), ball(hd - r * .71 - u * .05, (.12, .13, .19))], sk, .12, .025)
    blob([ball(hd + f * .74 - u * .06, (.1, .13, .1))], sk, .02, .015)
    for s in (-1, 1):
        blob([ball(hd + f * .655 + r * s * .26 + u * .13, (.075, .05, .1))], dark, .01, .01)
        blob([ball(hd + f * .7 + r * (s * .26 - .025) + u * .165, .02)], white, .01, .005)
        tube([hd + f * .69 + r * s * .15 + u * .31, hd + f * .68 + r * s * .26 + u * .37, hd + f * .60 + r * s * .37 + u * .32], .025, hair)
        blob([ball(hd + f * .56 + r * s * .4 - u * .13, (.13, .06, .085))], blush, .01, .012)
    # open smile: dark half moon, teeth on top, tongue below
    def moon(P, d):
        x, z = P[..., 0] - hd[0], P[..., 2] - (hd[2] - .23)
        return np.maximum(np.maximum(np.sqrt(x**2 + (z * 1.15)**2) - .25 + d, z - .02 + d), np.abs(P[..., 1] - (-.57 + .5 * x**2)) - .075)
    field_mesh(lambda P: moon(P, 0), (-.3, -.75, 2.15), (.3, -.35, 2.6), .008, lip, "mouth")
    field_mesh(lambda P: np.maximum(moon(P + V(0, .02, 0), .025), (hd[2] - .33) - P[..., 2]), (-.3, -.75, 2.15), (.3, -.35, 2.6), .008, white, "teeth")
    field_mesh(lambda P: np.maximum(moon(P + V(0, .012, 0), .03), P[..., 2] - (hd[2] - .40)), (-.3, -.75, 2.15), (.3, -.35, 2.6), .008, tongue, "tongue")
    rng = np.random.default_rng(7)
    if curls:
        cur = []
        for i in range(340):
            v = unit(rng.normal(size=3))
            if v[1] < .1 and -.9 < v[2] < .52 + .1 * abs(v[0]) and abs(v[0]) < .84: continue
            if v[2] < -.75: continue
            c = hd + v * V(.84, .78, .86) + u * .1
            if v[2] < .1: c = c + V(v[0], v[1], 0) * .16 - u * .15
            cur.append(ball(c, rng.uniform(.12, .2)))
        blob(cur, hair, .035, .022)
    else:
        blob([ball(hd + u * .2 + V(0, .12, 0), (.77, .7, .72)), ball(hd + u * .72 + f * .28 + r * .1, (.5, .32, .2)), ball(hd + u * .66 + f * .3 - r * .3, (.32, .3, .2))], hair, .08, .025)
        # glasses
        for s in (-1, 1):
            c = hd + f * .74 + r * s * .27 + u * .13
            tube([c + r * .19 * math.cos(w) + u * .17 * math.sin(w) for w in np.linspace(0, 2 * math.pi, 12, False)], .022, dark, True)
        tube([hd + f * .75 - r * .09 + u * .15, hd + f * .78 + u * .18, hd + f * .75 + r * .09 + u * .15], .02, dark)
    # sweater / tunic
    b = [cone((-.42, .08, 1.3), (.42, .08, 1.3), .36), cone((-.32, .05, 1.0), (-.36, .05, -1.2), .5), cone((.32, .05, 1.0), (.36, .05, -1.2), .5), cone((0, .05, 1.0), (0, .05, -1.2), .5)]
    if pat:
        for s, el, wr in ((-1, V(-1.42, -.1, .95), V(-1.38, -.35, 1.95)), (1, V(1.42, -.1, 1.0), V(1.28, -.3, 2.1))):
            b += [cone((s * .55, .08, 1.3), el, .3, .27), cone(el, wr, .27, .2)]
            h = wr + u * .27
            blob([cone(wr - u * .05, h, .13, .14), ball(h + u * .1, (.2, .19, .2))] +
                 [cone(h + r * x + u * .12 + f * .1, h + r * x + u * .02 + f * .2, .058) for x in (-.13, -.045, .045, .13)] +
                 [cone(h - r * s * .17 + f * .08, h - r * s * .05 + u * .06 + f * .24, .055)], sk, .03, .016)
            blob([cone(wr - u * .06, wr + u * .06, .225)], knit, .02, .02)
        blob([cone(V(.27 * math.cos(w), .05 + .27 * math.sin(w), 1.66), V(.27 * math.cos(w + .4), .05 + .27 * math.sin(w + .4), 1.66), .09) for w in np.arange(0, 6.2, .4)], knit, .03, .02)
    else:
        b += [cone((-.5, .08, 1.3), (-.85, 0, .2), .3), cone((.5, .08, 1.3), (.85, 0, .2), .3)]
    o = blob(b, knit, .16, .03, "body")
    if pat:  # knitted ribs
        nt = knit.node_tree; w = nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 5.5
        bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = .55; bm.inputs["Distance"].default_value = .05
        tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
        nt.links.new(w.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
        stage((0, -13, 3.0), (0, 0, 1.85), 96, W, round(W * 1.02), S, strength=.55, ground=False)
    else:
        stage((0, -13, 3.2), (0, 0, 2.5), 135, W, W, S, strength=.6, ground=False)
    lights()

elif name == "tooth":
    tooth(mat("enamel", "#f7f8f6", .16, .15, .6), .035)
    stage((-3, -14, 6), (0, 0, 2.4), 82, W, W, S, strength=.55, ground=False); lights()

elif name == "implant":
    ti = mat("ti", "#cfd8dc", .22, metal=1)
    def f(P):  # crown: a short molar without roots
        q = P - V(0, 0, 3.0); n = 2.6
        d = (((np.abs(q[..., 0]) / 1.05) ** n + (np.abs(q[..., 1]) / .9) ** n + (np.abs(q[..., 2]) / .75) ** n) ** (1 / n) - 1) * .75
        for x in (-.5, .5):
            for y in (-.4, .4): d = smin(d, dist(ball((x, y, 3.42), .46), P), .2)
        g = np.minimum(dist(cone((-.6, 0, 4.0), (.6, 0, 4.0), .13), P), dist(cone((0, -.5, 4.0), (0, .5, 4.0), .12), P))
        return -smin(-d, g, .25)
    field_mesh(f, (-1.3, -1.2, 2), (1.3, 1.2, 4.3), .03, mat("enamel", "#f7f8f6", .16, .15, .6))
    rod((0, 0, 1.75), (0, 0, 2.4), .34, ti, .5, 48)
    def scr(P):
        th = np.arctan2(P[..., 1], P[..., 0]); rr = np.hypot(P[..., 0], P[..., 1]); z = P[..., 2]
        ph = ((z / .24 + th / (2 * math.pi)) % 1); tr = np.abs(ph - .5) * 2
        rad = (.26 + .16 * np.clip(z / 1.7, 0, 1)) + .1 * (1 - tr) ** 1.5
        return np.maximum(np.maximum(rr - rad, z - 1.76), .04 - z) * .7
    field_mesh(scr, (-.7, -.7, 0), (.7, .7, 1.8), .014, ti)
    stage((-3, -12, 5), (0, 0, 2.05), 82, W, W, S, strength=.5); lights()

elif name == "aligner":
    cl = mat("clear", "#dff6fb", .06, trans=.55, coat=1)
    en = mat("enamel", "#f7f8f6", .18, .15, .6)
    arch = lambda a, k=1: V(1.55 * k * math.sin(a), .9 - 2.1 * k * math.cos(a) + .5, 0)
    def teeth(z0, sg, grow):
        ps = []
        for i, a in enumerate(np.linspace(-1.25, 1.25, 12)):
            c = arch(a); t = unit(V(1.55 * math.cos(a), 2.1 * math.sin(a), 0)); w = .2 if 3 <= i <= 8 else .25
            ps += [cone(c - t * w * .42 + V(0, 0, z0), c - t * w * .42 + V(0, 0, z0 + sg * .42), w * .72 + grow), cone(c + t * w * .42 + V(0, 0, z0), c + t * w * .42 + V(0, 0, z0 + sg * .42), w * .72 + grow)]
        return ps
    e = blob(teeth(.35, 1, .045), cl, .05, .022)
    e2 = blob(teeth(.35, 1, .045), cl, .05, .022); e2.location = (.25, .55, 1.35); e2.rotation_euler = (.75, .12, .25)
    stage((-2.5, -11, 7.5), (.1, .2, .95), 78, W, W, S, strength=.55); lights(.9)

elif name == "brush":
    body = mat("b", "#ffffff", .22, coat=.6); mint = mat("m", "#2fb5a2", .3, coat=.4); y = mat("y", "#ffe23a", .5); wh = mat("wb", "#ffffff", .6); paste = mat("p", "#7fe3da", .18, coat=.7)
    a, d = V(-1.5, 0, .42), unit(V(.86, 0, .52)); nrm = V(-d[2], 0, d[0])
    P0 = lambda t, h=0: a + d * t + nrm * h
    blob([cone(P0(0), P0(1.0), .2, .2), cone(P0(1.0), P0(1.7), .16, .1), cone(P0(1.7), P0(2.6), .13, .2), cone(P0(2.6), P0(4.4), .21, .15)], body, .15, .02)
    blob([cone(P0(2.6, .1), P0(3.8, .07), .16, .13)], mint, .1, .02)
    for i in range(9):
        for j in range(4):
            q = P0(-.02 + i * .125) + V(0, -.135 + j * .09, 0)
            rod(q, q + nrm * (.56 + .05 * (i % 2)), .042, y if i in (3, 4, 5) else wh, .05, 10)
    tube([P0(-.05, .66), P0(.15, .72), P0(.3, .66), P0(.5, .74), P0(.7, .66), P0(.95, .74), P0(1.02, .95)], .14, paste)
    stage((-2, -12, 4.2), (.35, 0, 1.55), 80, W, W, S, strength=.5); lights()
render(out)
