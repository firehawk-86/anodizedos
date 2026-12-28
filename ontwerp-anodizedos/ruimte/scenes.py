"""scenes.py: AnodizedOS wallpapers as real objects under real light (own work, CC0). Needs a portable Blender 5, nothing installed.
blender -b --factory-startup -P scenes.py -- SCENE light|dark OUT.png [WIDTH SAMPLES THREADS]     SCENE: fold, macro, glow, ember, chips, case, red, blue
Subject: the metal of the Power Mac G5 and how it is anodised. Rule: quiet behind the dock (bottom middle), the menu bar (top) and the icons (right)."""
import bpy, sys, math, numpy as np
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]; SCENE, MODE, OUT = A[:3]; W = int(A[3]) if len(A) > 3 else 960; SPP = int(A[4]) if len(A) > 4 else 48; THR = int(A[5]) if len(A) > 5 else 10; DARK = MODE == "dark"
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = SPP; S.cycles.use_adaptive_sampling = True; S.cycles.use_denoising = True; S.cycles.max_bounces = 10; S.cycles.sample_clamp_indirect = 6
S.render.threads_mode = "FIXED"; S.render.threads = THR; S.render.resolution_x = W; S.render.resolution_y = W * 10 // 16; S.render.resolution_percentage = 100; S.render.filepath = OUT; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_depth = "16"
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast" if DARK else "AgX - Base Contrast"
COL = dict(red="#CF3440", copper="#E57A2E", gold="#E3AB34", green="#3F9F63", teal="#1C9A92", blue="#2F74C8", violet="#7350C6", graphite="#2A2C31", alu="#C9CCD1", steel="#8C9097")
def lin(h): h = h.lstrip("#"); return tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (1,)
def metal(name, col, rough=.34, metallic=1.0, grain=.0016, scale=900, aniso=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; p = n["Principled BSDF"]
    p.inputs["Base Color"].default_value = lin(col) if isinstance(col, str) else col; p.inputs["Metallic"].default_value = metallic; p.inputs["Roughness"].default_value = rough; p.inputs["Anisotropic"].default_value = aniso
    # bead-blasted surface: a very fine grain, as on the case of the G5
    t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 2; g = n.new("ShaderNodeTexCoord"); b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .25; b.inputs["Distance"].default_value = grain
    l.new(g.outputs["Object"], t.inputs["Vector"]); l.new(t.outputs["Fac"], b.inputs["Height"]); l.new(b.outputs["Normal"], p.inputs["Normal"]); return m
def matt(name, col, rough=.9): m = metal(name, col, rough, 0.0, 0.0); m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .2; return m
def mesh(name, v, f, mat, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f]); me.update(); o = bpy.data.objects.new(name, me); C.objects.link(o); me.materials.append(mat)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o
def bevel(o, w, seg=4): b = o.modifiers.new("bevel", "BEVEL"); b.width = w; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = math.radians(25); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); n = o.modifiers.new("wn", "WEIGHTED_NORMAL"); n.keep_sharp = True; return o
def slab(name, pts, t, mat, bev=.012):
    """a flat outline (x, y) with thickness t"""
    n = len(pts); v = [(x, y, 0) for x, y in pts] + [(x, y, t) for x, y in pts]; f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]; return bevel(mesh(name, v, f, mat), bev)
def area(loc, to, size, power, col=(1, 1, 1), sy=None, spread=180):
    d = bpy.data.lights.new("a", "AREA"); d.energy = power; d.color = col; d.size = size; d.spread = math.radians(spread)
    if sy: d.shape = "RECTANGLE"; d.size_y = sy
    o = bpy.data.objects.new("a", d); C.objects.link(o); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
def world(col, s): w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = lin(col); b.inputs[1].default_value = s
def camera(loc, to, lens=50, focus=None, f=4, roll=0, shift=(0, 0)):
    d = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", d); C.objects.link(o); S.camera = o; d.lens = lens; d.shift_x, d.shift_y = shift; d.clip_end = 500; o.location = loc; o.rotation_euler = ((Vector(to) - Vector(loc)).to_track_quat("-Z", "Y") @ Matrix.Rotation(math.radians(roll), 4, "Z").to_quaternion()).to_euler()
    if focus: d.dof.use_dof = True; d.dof.focus_distance = (Vector(focus) - Vector(loc)).length; d.dof.aperture_fstop = f; d.dof.aperture_blades = 0
def perforated(nx, ny, a=1.0, r=.255, t=.16, ch=.018, seg=28, mat=None, solid=None):
    """plate with real drilled holes: rows A apart, next row A/2 lower and shifted A/2, as measured on a G5 case. One mesh; the holes have a small chamfer"""
    s = a / math.sqrt(2) / 2; th = np.linspace(0, 2 * math.pi, seg, endpoint=False) + math.pi / 4; c, z = np.cos(th), np.sin(th); k = s / np.maximum(abs(c), abs(z)); sq = np.stack([c * k, z * k], 1); ring = np.stack([c, z], 1)
    lay = [(sq, 0.0), (ring * (r + ch), 0.0), (ring * r, -ch), (ring * r, -ch - .012), (ring * r, -t), (sq, -t)]; V = np.concatenate([np.column_stack([p, np.full(seg, h)]) for p, h in lay]); i = np.arange(seg); j = (i + 1) % seg
    F = np.concatenate([np.stack([i + q * seg, j + q * seg, j + (q + 1) * seg, i + (q + 1) * seg], 1) for q in range(5)]); rot = np.array([[1, -1], [1, 1]]) / math.sqrt(2); V[:, :2] = V[:, :2] @ rot.T
    gx, gy = np.meshgrid(np.arange(nx) - nx // 2, np.arange(ny) - ny // 2); off = np.concatenate([np.column_stack([gx.ravel() * a, gy.ravel() * a]), np.column_stack([gx.ravel() * a + a / 2, gy.ravel() * a + a / 2])])
    N = len(off); VV = np.repeat(V[None], N, 0); 
    if solid is not None: k0 = off[:, 0] > solid; VV[np.ix_(k0, np.arange(seg, 5 * seg), [0, 1])] = 0; VV[np.ix_(k0, np.arange(seg, 5 * seg), [2])] *= 0   # these cells without a hole
    VV[:, :, :2] += off[:, None]; FF = F[None] + (np.arange(N) * len(V))[:, None, None]; VV = VV.reshape(-1, 3); FF = FF.reshape(-1, 4)
    me = bpy.data.meshes.new("perf"); me.vertices.add(len(VV)); me.vertices.foreach_set("co", VV.astype(np.float32).ravel()); me.loops.add(FF.size); me.loops.foreach_set("vertex_index", FF.astype(np.int32).ravel()); me.polygons.add(len(FF)); me.polygons.foreach_set("loop_start", np.arange(0, FF.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.tile(np.repeat([False, True, True, True, False], seg), N)); me.update(calc_edges=True)   # the plate itself stays flat, only the edge of a hole is round
    o = bpy.data.objects.new("perf", me); C.objects.link(o); me.materials.append(mat); return o

def fold():
    """the mark itself: one plate, folded over the middle line, light side and dark side, with the small triangle folded out of the dark leg (outline = uit/logo/anodizedos-licht.svg)"""
    m = metal("plate", "#D9DBDF" if not DARK else "#A9ADB5", .30, grain=.0010); k = 40; P = lambda q: [((x - 128) / k, (210 - y) / k) for x, y in q]; up = Matrix.Rotation(math.pi / 2, 4, "X")
    for q, a in (([(109, 46), (128, 46), (128, 108), (87, 210), (41, 210)], -30), ([(128, 46), (147, 46), (215, 210), (169, 210), (155.4, 176), (140.9, 140), (128, 108)], 34)): slab("leg", P(q), .075, m, .012).matrix_world = Matrix.Rotation(math.radians(a), 4, "Z") @ up @ Matrix.Translation((0, 0, -.075))   # the front faces meet in the fold
    # the triangle hangs on the inner edge of the dark leg and is turned back towards the light
    hinge = Matrix.Rotation(math.radians(34), 4, "Z") @ up @ Matrix.Translation((0, 0, -.075)); e0, e1 = [Vector((x, y, 0)) for x, y in P([(155.4, 176), (140.9, 140)])];
    slab("tab", P([(140.9, 140), (120, 176), (155.4, 176)]), .075, m, .012).matrix_world = Matrix.Translation(hinge @ ((e0 + e1) / 2)) @ Matrix.Rotation(math.radians(-13), 4, "Z") @ up @ Matrix.Translation(-(e0 + e1) / 2)
    g = matt("floor", "#F1F2F4" if not DARK else "#1B1C20", .85 if not DARK else .5); R = 9; v = []; prof = [(-60, 0), (6, 0)] + [(6 + R * math.sin(a), R - R * math.cos(a)) for a in np.linspace(0, math.pi / 2, 24)[1:]] + [(6 + R, 60)]
    for y, z in prof: v += [(-80, y, z), (80, y, z)]
    mesh("floor", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)], g, True)
    if DARK: world("#0C0D10", .3); area((-9, -8, 6), (-.6, 0, 2), 5, 1500, (.95, .97, 1), 7); area((10, -7, 5), (.9, 0, 1.8), 2.2, 330, (.36, .56, 1), 7); area((0, 4, 14), (0, 3, 0), 9, 420)
    else: S.view_settings.exposure = .75; world("#FFFFFF", .45); area((-9, -8, 8), (-.4, 0, 1.6), 5, 1900, sy=7); area((0, 7, 16), (0, 6, 0), 12, 900); mesh("card", [(8, -15, -1), (8, 4, -1), (8, 4, 12), (8, -15, 12)], [(0, 1, 2, 3)], matt("card", "#15171B")).visible_camera = False   # a black card at the right gives the dark side
    # a small light exactly where the triangle mirrors it towards the camera
    M = bpy.data.objects["tab"].matrix_world; c = M @ Vector((-.27, 1.15, .075)); n = (M.to_3x3() @ Vector((0, 0, 1))).normalized(); d = (c - Vector((.3, -17.5, 3.3))).normalized(); q = d - 2 * d.dot(n) * n; area(c + q * 8, c, 1.3, 3.4 if DARK else 9, spread=24)
    camera((.3, -17.5, 3.3), (.3, 0, 2.15), 58)
def macro(glow=None):
    m = metal("plate", "#CDD0D5" if not DARK else ("#3C4047" if not glow else "#2C2F35"), .36 if not DARK else .34, grain=.0010, scale=500); perforated(96, 84, t=.20, mat=m)
    g = matt("inside", "#3A3E45" if not DARK else "#050506"); mesh("inside", [(-90, -90, -3.2), (90, -90, -3.2), (90, 90, -3.2), (-90, 90, -3.2)], [(0, 1, 2, 3)], g)
    if glow: area((6, 4, -3.0), (6, 4, 5), 34, 42000, lin(COL[glow])[:3], 30); world("#0A0B0D", .25); area((-8, 44, 15), (0, 6, 0), 40, 3600, (.90, .95, 1), 8)
    elif DARK: world("#0A0B0D", .35); area((-10, 44, 17), (0, 6, 0), 44, 17000, (.92, .95, 1), 9); area((30, 16, 10), (4, 4, 0), 8, 2600, (.45, .65, 1), 14)
    else: S.view_settings.exposure = .45; world("#F2F5FA", .7); area((-14, 24, 14), (0, 4, 0), 12, 6500, (1, 1, 1), 18); area((20, 10, 12), (0, 4, 0), 10, 1200, (.86, .92, 1))
    camera((-3.0, -10.2, 4.6), (1.2, 4.0, -.35), 62, focus=(0, -3.4, 0), f=.36, roll=-9)
def glow(): macro("blue")
def ember(): macro("copper")
def chips():
    """anodising samples: small plates with a drilled hole, one in every colour of the icons, lying on bare metal"""
    g = metal("table", "#C4C7CC" if not DARK else "#2B2E33", .45, grain=.002, scale=260); mesh("table", [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], g)
    names = ["red", "copper", "gold", "green", "teal", "blue", "violet"]; w, h, r, t = 2.5, 7.4, .34, .11; p = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)): p += [(cx + r * math.cos(math.radians(a0 + q)), cy + r * math.sin(math.radians(a0 + q))) for q in range(0, 91, 10)]
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=.27, depth=4, location=(0, h / 2 - .72, 0)); drill = bpy.context.object; drill.hide_render = True; drill.hide_viewport = True
    for i, n in enumerate(names):
        o = slab(n, p, t, metal(n, COL[n], .33, grain=.0011, scale=700), .014); b = o.modifiers.new("hole", "BOOLEAN"); b.solver = "EXACT"; o.modifiers.move(len(o.modifiers) - 1, 0); d2 = drill.copy(); C.objects.link(d2); d2.parent = o; b.object = d2
        a = math.radians(-58 + i * 17); piv = Vector((0, -h / 2 + .6, 0)); o.matrix_world = Matrix.Translation((.35, -4.4, .02 + i * (t + .012))) @ Matrix.Rotation(-a, 4, "Z") @ Matrix.Translation(-piv)
    if DARK: world("#0B0C0F", .45); area((-3, 13, 9), (0, 0, 0), 12, 1500, (.95, .97, 1), 3); area((12, 2, 7), (0, -1, 0), 4, 700, (.80, .88, 1))
    else: S.view_settings.exposure = .25; world("#FFFFFF", .75); area((-2, 13, 13), (0, 0, 0), 12, 1300, sy=5); area((10, 0, 10), (0, 0, 0), 7, 420)
    camera((.4, -9.8, 13.4), (.4, -.55, 0), 47, roll=-7)
def case(tint=None):
    """a plate as on the case: a drilled field that ends in a round corner, then smooth metal that bends away"""
    m = metal("plate", COL[tint] if tint else ("#CDD0D5" if not DARK else "#41454D"), .33, grain=.0010, scale=420); nx, ny, a = 30, 60, 1.0; R = 6.5; X = 9.0
    o = perforated(nx, ny, t=.20, mat=m, solid=6.6 + nx / 2 - 7.5); o.location.x = -nx / 2 + 7.5   # the last holes are at x = 6.5; the cells after that are closed
    x = np.concatenate([[6.90], np.linspace(X, X + math.pi * .72 * R, 90)]); prof = []
    for q in x: f = max(0, (q - X) / R); prof.append((X + R * math.sin(f) if q > X else q, -R * (1 - math.cos(f)) if q > X else 0))
    v = [(px, yy, pz + .0006) for px, pz in prof for yy in (-60, 60)]; o2 = mesh("smooth", v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(prof) - 1)], m, True); sd = o2.modifiers.new("s", "SOLIDIFY"); sd.thickness = .2; sd.offset = -1
    mesh("inside", [(-90, -90, -3.2), (9.5, -90, -3.2), (9.5, 90, -3.2), (-90, 90, -3.2)], [(0, 1, 2, 3)], matt("inside", "#3A3E45" if not DARK else "#050506"))
    if DARK: world("#0A0B0D", .4); area((-9, 40, 25), (2, 2, 0), 38, 7500 if tint else 15000, (.94, .97, 1), 9); area((34, 8, 12), (9, 2, 0), 8, 4200, (.55, .72, 1), 20)
    else: S.view_settings.exposure = .45; world("#F4F6FA", .8); area((-16, 26, 20), (0, 4, 0), 14, 6000, sy=20); area((34, 6, 10), (9, 2, 0), 8, 900)
    camera((1.0, -15, 9.5), (6.2, 1.0, -.6), 52, focus=(4.0, -1.5, 0), f=.9, roll=-16)
def red(): case("red")
def blue(): case("blue")
def plaat(tint=None):
    """the plate in the installer, seen straight on: 22 x 40 holes with the same number in between, 14 points apart (308 x 560); with a tint the light behind it is on"""
    S.render.resolution_x, S.render.resolution_y = 616, 1120; S.view_settings.view_transform = "Standard"; S.view_settings.look = "None"
    m = metal("plate", "#C6C9CF" if not DARK else "#34373D", .42, grain=.0007, scale=420); perforated(30, 48, t=.22, r=.262, ch=.03, seg=40, mat=m)
    # behind the holes: a lamp in the colour, or the dark (on the light plate a pale grey, or the whole plate looks dark and a picture drowns in it)
    if DARK and not tint: mesh("inside", [(-60, -60, -1.2), (60, -60, -1.2), (60, 60, -1.2), (-60, 60, -1.2)], [(0, 1, 2, 3)], matt("inside", "#0B0C0E"))
    else:
        e = bpy.data.materials.new("lamp"); e.use_nodes = True; n = e.node_tree.nodes; n.clear(); o = n.new("ShaderNodeOutputMaterial"); q = n.new("ShaderNodeEmission"); q.inputs[0].default_value = lin(COL[tint] if tint else "#A4A8B0"); q.inputs[1].default_value = 1.35 if DARK else .92 if tint else 1; e.node_tree.links.new(q.outputs[0], o.inputs[0])
        mesh("lamp", [(-60, -60, -.24), (60, -60, -.24), (60, 60, -.24), (-60, 60, -.24)], [(0, 1, 2, 3)], e)
    if DARK: world("#FFFFFF", .52); area((-20, 34, 30), (-2, 8, 0), 40, 9000, (.94, .97, 1)); area((26, -34, 26), (4, -14, 0), 24, 2600, (.55, .72, 1))
    else: world("#FFFFFF", .82); area((-20, 34, 30), (-2, 8, 0), 40, 5200); area((26, -34, 26), (4, -14, 0), 24, 900, (.86, .92, 1))
    camera((0, 0, 60), (0, 0, 0)); S.camera.rotation_euler = (0, 0, 0); S.camera.data.type = "ORTHO"; S.camera.data.ortho_scale = 40
for _t in ("red", "copper", "gold", "green", "teal", "blue", "violet"): globals()["plaat" + _t] = lambda t=_t: plaat(t)
globals()[SCENE](); bpy.ops.render.render(write_still=True)
