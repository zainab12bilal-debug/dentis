"""Small SDF modelling kit on top of Blender: shapes are smooth unions meshed with marching cubes."""
import bpy, numpy as np, math
from mathutils import Vector
from skimage.measure import marching_cubes

V = lambda *a: np.array(a, float)
unit = lambda v: v / (np.linalg.norm(v) + 1e-9)


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]


MATS = {}


def mat(name, color, rough=.45, sss=0, coat=0, metal=0, trans=0, emit=0, alpha=1):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = srgb(color)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Subsurface Weight"].default_value = sss
    p.inputs["Subsurface Radius"].default_value = (.3, .25, .2)
    p.inputs["Subsurface Scale"].default_value = .3
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = .06
    p.inputs["Transmission Weight"].default_value = trans
    if emit:
        p.inputs["Emission Color"].default_value = srgb(color)
        p.inputs["Emission Strength"].default_value = emit
    MATS[name] = m
    return m


def cone(a, b, r1, r2=None):
    return ("cone", np.asarray(a, float), np.asarray(b, float), r1, r1 if r2 is None else r2)


def ball(c, r):
    c = np.asarray(c, float)
    return ("ell", c, V(*r) if np.ndim(r) else V(r, r, r), 0, 0)


def dist(p, P):
    k, a, b, r1, r2 = p
    if k == "cone":
        ab = b - a
        t = np.clip(((P - a) @ ab) / (ab @ ab + 1e-9), 0, 1)
        return np.linalg.norm(P - a - t[..., None] * ab, axis=-1) - (r1 + (r2 - r1) * t)
    q = np.linalg.norm((P - a) / b, axis=-1)
    return (q - 1) * b.min()


def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def union(parts, P, k):
    d = dist(parts[0], P)
    for p in parts[1:]:
        d = smin(d, dist(p, P), k)
    return d


def link(me, m, smooth=True):
    ob = bpy.data.objects.new(me.name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return ob


def field_mesh(f, lo, hi, res, m, name="sdf"):
    ax = [np.arange(l, h + res, res) for l, h in zip(lo, hi)]
    P = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
    v, t, _, _ = marching_cubes(f(P), 0, spacing=(res,) * 3)
    me = bpy.data.meshes.new(name)
    me.from_pydata((v + np.array(lo)).tolist(), [], t[:, ::-1].tolist())
    me.update()
    return link(me, m)


def blob(parts, m, k=.03, res=.014, name="blob"):
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for kd, a, b, r1, r2 in parts:
        if kd == "cone":
            r = max(r1, r2); c = np.stack([a - r, a + r, b - r, b + r])
        else:
            c = np.stack([a - b, a + b])
        lo, hi = np.minimum(lo, c.min(0)), np.maximum(hi, c.max(0))
    return field_mesh(lambda P: union(parts, P, k), lo - .04, hi + .04, res, m, name)


def rod(a, b, r, m, r2=None, verts=20):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r if r2 is None else r2,
                                    depth=(b - a).length, location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth_by_angle(angle=.6)
    return o


def box(c, size, m, bevel=.03, rot=(0, 0, 0), seg=5):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False)
    b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = seg
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def tube(pts, r, m, cyclic=False, caps=True):
    cu = bpy.data.curves.new("tube", "CURVE")
    cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = caps
    s = cu.splines.new("NURBS"); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts):
        p.co = (*q, 1)
    s.use_endpoint_u = not cyclic; s.use_cyclic_u = cyclic; s.order_u = 4; s.resolution_u = 12
    o = bpy.data.objects.new("tube", cu); bpy.context.collection.objects.link(o)
    cu.materials.append(m)
    return o


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()


def area(loc, target, size, power, color="#ffffff"):
    l = bpy.data.lights.new("a", "AREA"); l.size = size; l.energy = power; l.color = srgb(color)[:3]
    o = bpy.data.objects.new("a", l); bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def stage(cam, target, lens, w, h, samples, world="#cdf1e8", strength=.75, ground=True, shift=(0, 0)):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.seed = 3
    sc.cycles.max_bounces = 8; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03
    sc.render.film_transparent = True; sc.render.use_persistent_data = False
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
    bg = wd.node_tree.nodes["Background"]
    bg.inputs[0].default_value = srgb(world); bg.inputs[1].default_value = strength
    c = bpy.data.cameras.new("c"); c.lens = lens; c.shift_x, c.shift_y = shift
    o = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(o)
    o.location = cam
    o.rotation_euler = (Vector(target) - Vector(cam)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = o
    if ground:
        bpy.ops.mesh.primitive_plane_add(size=60)
        bpy.context.object.is_shadow_catcher = True


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


# ---------- the tooth ----------
def tooth_field(P):
    q = P - V(0, 0, 3.25)
    taper = 1 - .10 * np.clip(-q[..., 2], 0, 2)
    n = 2.7
    s = ((np.abs(q[..., 0]) / (1.72 * taper)) ** n + (np.abs(q[..., 1]) / (1.42 * taper)) ** n
         + (np.abs(q[..., 2]) / 1.28) ** n) ** (1 / n)
    d = (s - 1) * 1.28
    for x, y, z, r in ((-.86, -.62, 4.0, .74), (.86, -.62, 4.02, .74), (-.86, .66, 4.12, .74), (.86, .66, 4.12, .74)):
        d = smin(d, dist(ball((x, y, z), r), P), .3)
    for x, y, tx, ty, tz in ((-.86, -.55, -1.02, -.62, .36), (.80, -.55, .72, -.72, .34),
                             (-.8, .6, -.9, .8, .4), (.86, .6, 1.05, .8, .4)):
        d = smin(d, dist(cone((x, y, 2.5), (tx, ty, tz), .86, .33), P), .34)
    # fissure between the cusps
    g = np.minimum(dist(cone((-1.0, 0, 4.92), (1.0, 0, 4.92), .2), P), dist(cone((0, -.8, 4.95), (0, .8, 4.95), .18), P))
    return -smin(-d, g, .35)


def tooth(m, res=.045):
    return field_mesh(tooth_field, (-2.2, -2, -.2), (2.2, 2, 5.2), res, m, "tooth")


def top(x, y):
    z = np.linspace(5.3, 2, 1400)
    d = tooth_field(np.stack([np.full_like(z, x), np.full_like(z, y), z], -1))
    return float(z[np.argmax(d < 0)])


# ---------- the crew ----------
def ik(a, b, l, bend):
    ab = b - a; n = np.linalg.norm(ab); n2 = min(n, 2 * l * .995)
    h = math.sqrt(l * l - (n2 / 2) ** 2)
    u = unit(ab); s = unit(bend - (bend @ u) * u)
    return a + u * n2 / 2 + s * h, a + u * n2


def worker(feetL, feetR, face, handL, handR, lean=.1, skin="#e0a27c", hair="#3a2418", crouch=0, look=0, hat=True,
           bottom=("overall", "#0f5468"), upper=("shirt", "#0c3040"), bib=True, hip=None, scale=1, style="short", shoe="#4a2c1c", gloves=True, capc="#ffd21a"):
    """Pose a figurine: feet and hands are world targets, knees and elbows are solved."""
    f = unit(V(face[0], face[1], 0)); r = V(f[1], -f[0], 0); up = V(0, 0, 1)
    fl, fr = V(*feetL), V(*feetR); hl, hr = V(*handL), V(*handR)
    before = set(bpy.data.objects); pivot = (fl + fr) / 2
    if scale != 1:  # solve at full size, shrink around the feet afterwards
        fl, fr, hl, hr = [pivot + (p - pivot) / scale for p in (fl, fr, hl, hr)]
    hip = V(*hip) if hip is not None else (fl + fr) / 2 + up * (.76 - crouch) - f * lean * .5
    ch = hip + unit(up + f * lean * 2.2) * .42
    hd = ch + unit(up + f * lean * 1.6) * .28
    body = mat(*bottom, .6); shirt = mat(*upper, .7)
    sk = mat("skin" + skin, skin, .45, .12); boot = mat("boot" + shoe, shoe, .5); glove = mat("glove", "#ffffff", .5) if gloves else sk
    cap = mat("cap" + capc, capc, .35, coat=.3); hm = mat("hair" + hair, hair, .7); eye = mat("eye", "#141414", .2)
    pants, boots, sh, skn, gl = [], [], [], [], []
    for s, ft in ((-1, fl), (1, fr)):
        h = hip + r * s * .085; an = ft + up * .1
        k, an2 = ik(h, an, .335, f + r * s * .15)
        pants += [cone(h, k, .108, .082), cone(k, an2, .082, .076)]
        boots += [cone(ft + up * .055 - f * .02, ft + up * .045 + f * .1, .062, .052), cone(ft + up * .06, ft + up * .13, .058, .056)]
    pants += [cone(hip - up * .01, hip + (ch - hip) * .45, .135, .14)]
    if bib: pants += [cone(hip + (ch - hip) * .45 + f * .05, hip + (ch - hip) * .82 + f * .075, .1, .09)]
    n = unit(ch - hip)
    sh += [cone(hip + n * .2 - r * .05, ch - r * .05, .125, .115), cone(hip + n * .2 + r * .05, ch + r * .05, .125, .115)]
    straps = []
    for s, hand in ((-1, hl), (1, hr)):
        sd = ch + r * s * .165 + n * .02
        el, wr = ik(sd, hand, .27, -up * .8 - f * .4 + r * s * .7)
        sh += [cone(ch + r * s * .08, sd, .1, .082), cone(sd, sd + (el - sd) * .75, .08, .068)]
        skn += [cone(sd + (el - sd) * .6, el, .05, .047), cone(el, el + (wr - el) * .85, .047, .038)]
        gl += [ball(wr, .062), cone(wr, el + (wr - el) * .72, .05, .055), cone(wr, wr + up * .05 + f * .03, .03, .024)]
        straps.append([ch + r * s * .09 + f * .13 - n * .02, ch + r * s * .1 + f * .06 + n * .125,
                       ch + r * s * .09 - f * .08 + n * .12, ch + r * s * .06 - f * .14 - n * .05])
    fd = unit(f + r * look + up * -.25 * min(1, lean * 3)); rr = V(fd[1], -fd[0], 0); uu = np.cross(rr, fd)
    skn += [cone(ch + n * .05, hd, .058)]
    blob(pants, body, .035); blob(boots, boot, .02); blob(sh, shirt, .03); blob(skn, sk, .015); blob(gl, glove, .02)
    if not bib:
        blob([cone(hip + n * .0, hip + n * .3, .165, .14)], shirt, .02)
    for s in straps if bib else []:
        tube(s, .02, body)
    head = [ball(hd, .125), ball(hd - uu * .055 + fd * .018, .1), ball(hd + fd * .13 - uu * .015, .024),
            ball(hd + rr * .122 - uu * .01, .028), ball(hd - rr * .122 - uu * .01, .028)]
    blob(head, sk, .025, .01)
    blob([ball(hd - fd * .035 + uu * .02, .127), ball(hd - fd * .05 - uu * .03, .113)], hm, .02, .01)
    for s in (-1, 1):
        blob([ball(hd + fd * .117 + rr * s * .045 + uu * .018, .013)], eye, .01, .004)
    if hat:
        blob([ball(hd + uu * .055 - fd * .01, (.135, .135, .115))], cap, .02, .01)
        blob([cone(hd + uu * .07 + fd * .1 - rr * .06, hd + uu * .07 + fd * .1 + rr * .06, .022),
              cone(hd + uu * .062 + fd * .165 - rr * .045, hd + uu * .062 + fd * .165 + rr * .045, .018)], cap, .05, .01)
    else:
        hv = [ball(hd + uu * .04 - fd * .03, .14), ball(hd + uu * .1 + fd * .045 + rr * .03, (.1, .1, .055)), ball(hd - fd * .06 - uu * .04, .12)]
        if style == "bun": hv += [ball(hd + uu * .17 - fd * .06, .075)]
        if style == "long": hv += [cone(hd + rr * s * .11 - fd * .04 + uu * .02, hd + rr * s * .12 - fd * .05 - uu * .17, .055, .05) for s in (-1, 1)] + [cone(hd - fd * .09, hd - fd * .1 - uu * .18, .1, .08)]
        if style == "tails": hv += [ball(hd + rr * s * .17 - fd * .03 + uu * .06, .07) for s in (-1, 1)] + [ball(hd + rr * s * .2 - fd * .03 - uu * .01, .055) for s in (-1, 1)]
        blob(hv, hm, .03, .01)
        # a small smile
        tube([hd + fd * .108 - uu * .052 + rr * .045, hd + fd * .121 - uu * .072 + rr * .02, hd + fd * .121 - uu * .072 - rr * .02, hd + fd * .108 - uu * .052 - rr * .045], .0085, mat("smile", "#7c1f27", .4))
    if scale != 1:
        bpy.ops.object.empty_add(location=tuple(pivot)); e = bpy.context.object
        bpy.context.view_layer.update()
        for o in set(bpy.data.objects) - before - {e}:
            o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted()
        e.scale = (scale,) * 3
