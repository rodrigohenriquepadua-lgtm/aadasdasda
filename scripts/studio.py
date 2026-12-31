"""The photo studio: runs a car.py inside Blender, takes pictures, draws the blueprint, exports the model.

    scripts/studio.sh cars/one all        (or: blender -b -P scripts/studio.py with CAR=cars/one/car.py)

Pictures go to <folder>/pics, with one small sheet.jpg to look at.
Views: front rear nose back side top hero high low belly, close: lamp face wheel flank tail deck. Groups: all, fronts, close. blueprint: four drawings with measures. overlay: the outline laid over a photo.
Settings, as environment variables:
    LOOK=studio|day|night        studio: seamless light grey, for finished pictures (default). day: flat light that shows every dent. night: dark, lights on
    STYLE=paint|clay|wire|lines|zebra   clay: shape without colour. wire: the net. lines: a drawing. zebra: striped reflections, they must run through without kinks
    PAINTS=white/cobalt/orange/amber    tries other colours: names from COLOURS in parts.py or r,g,b
    RES=1600x900  N=24           size and samples of the pictures
    EXPORT=car.glb               also writes the model (.glb, .fbx, .obj, .stl or .blend) beside car.py
    PHOTO=refs/side.jpg HUBS=x,y,x,y FAR=12 EYE=1    for the view overlay: a side photo, the pixels of its front and rear hub, how far away and how high the camera stood, in metres
What car.py has to contain: brief.md"""
import bpy, sys, os, math, time, tempfile, importlib.util
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__)); env = os.environ.get
try: import fcntl; lock = open(os.path.join(tempfile.gettempdir(), 'blender-car.lock'), 'w'); fcntl.flock(lock, fcntl.LOCK_EX) # one Blender at a time: several together can run the graphics card out of memory
except ImportError: pass # Windows
t0 = time.time(); path = os.path.abspath(env('CAR')); out = env('PIC') or os.path.join(os.path.dirname(path), 'pics'); os.makedirs(out, exist_ok=True)
look, style = env('LOOK', 'studio'), env('STYLE', 'paint'); SETS = {'all': 'front,rear,nose,back,side,top', 'fronts': 'hero,nose,face,lamp', 'close': 'lamp,face,wheel,flank,tail,deck'}; views = [w for v in env('VIEWS', 'front,rear').split(',') for w in SETS.get(v, v).split(',')]
bpy.ops.wm.read_factory_settings(use_empty=True); sys.path[:0] = [HERE, os.path.dirname(path)]
spec = importlib.util.spec_from_file_location('car', path); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C); import kit
sc = bpy.context.scene; link = bpy.context.collection.objects.link; mesh_objects = lambda: [o for o in bpy.data.objects if o.type == 'MESH']

# ================================================================== the car
def part(fn):
    was = set(bpy.data.objects); fn(); made = [o for o in bpy.data.objects if o not in was and o.type == 'MESH']
    for o in made:
        if o.modifiers: m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = m
        if 'mat' not in o: raise SystemExit(f'Error: object {o.name} has no ["mat"]')
    return made
body, wheel = part(C.body), part(C.wheel) if hasattr(C, 'wheel') else []
for x, y, z, *wide in kit.wheels_at(getattr(C, 'WHEELS', [])): # the left wheel is turned, not mirrored. A fourth number makes a wheel wider
    for s in (1, -1):
        hub = bpy.data.objects.new(f"wheel_{'front' if y > 0 else 'rear'}_{'right' if s > 0 else 'left'}", None); link(hub); hub.location = (s * x, y, z); hub.empty_display_size = .1 # turn this one to roll the wheel
        for o in wheel: k = o.copy(); link(k); k.name = f'{hub.name}_{kit.NAMES[int(o["mat"])]}'; k.parent = hub; k.matrix_local = Matrix.Rotation(s * math.pi / 2, 4, 'Y') @ Matrix.Diagonal((1, 1, wide[0] if wide else 1, 1)) @ o.matrix_world
for o in wheel: bpy.data.objects.remove(o)
bpy.context.view_layer.update(); W = np.array([o.matrix_world @ Vector(c) for o in body if '_extra_' not in o.name and '_brake_' not in o.name for c in o.bound_box]); LO, HI = W.min(0), W.max(0)

# ================================================================== materials
night = look == 'night'; soft = look == 'studio' and style in ('paint', 'clay'); dark = night or style in ('wire', 'lines')
def material(name, col, rough=.3, metal=0, glow=0, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    for k, v in {'Base Color': (*col, 1), 'Roughness': rough, 'Metallic': metal, 'Coat Weight': coat, 'Coat Roughness': .04, 'Emission Color': (*col, 1), 'Emission Strength': glow}.items(): b.inputs[k].default_value = v
    return m
PAINT, PAINT2, SECOND, GLOW = getattr(C, 'PAINT', (.47, .485, .5)), getattr(C, 'PAINT_TWO', (.30, .008, .02)), getattr(C, 'SECOND', (.62, .43, .15)), getattr(C, 'GLOW', (.1, .6, 1))
if env('PAINTS'): import parts; pick = [parts.COLOURS[c] if c in parts.COLOURS else tuple(float(v) for v in c.split(',')) for c in env('PAINTS').split('/')]; PAINT, PAINT2, SECOND, GLOW = pick + [PAINT, PAINT2, SECOND, GLOW][len(pick):]
FINISH = {'pearl': (.24, .30), 'metallic': (.25, .60), 'gloss': (.20, 0), 'satin': (.42, .25), 'chrome': (.08, 1)}; fin = [FINISH[f] for f in (tuple(getattr(C, 'FINISH', ())) + ('pearl', 'metallic', 'gloss')[len(getattr(C, 'FINISH', ())):])]; coat = [0 if f[0] > .4 else 1 for f in fin] # roughness, metal
MATS = [material('paint', PAINT, *fin[0], 0, coat[0]), material('glass', (.006, .007, .009), .04, 0, 0, 1), material('dark', (.014, .014, .016), .38, 0, 0, .3), material('metal', (.45, .46, .48), .22, 1), material('tail_light', (1, .012, .006), .4, 0, 2.2 if night else 1.), material('headlight', (.85, .93, 1), .4, 0, 14 if night else 2.6), material('neon', GLOW, .4, 0, 6 if night else 3),
        material('exhaust_glow', (.35, .55, 1), .4, 0, 4), material('amber', (1, .42, .06), .4, 0, 4 if night else .8), material('accent', SECOND, *fin[2], 0, coat[2]), material('gunmetal', (.20, .21, .23), .25, 1), material('wheel_light', GLOW, .4, 0, 5), material('blued_steel', (.10, .16, .55), .18, 1), material('ink', (.03, .03, .035), .5), material('paint_two', PAINT2, *fin[1], 0, coat[1])]
for o in mesh_objects():
    o.data.materials.clear(); o.data.materials.append(MATS[int(o['mat'])])
    if not o.get('exact'): o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(o.get('smooth', 35)))
if env('EXPORT'):
    f = os.path.join(os.path.dirname(path), env('EXPORT')); kind = f.rsplit('.', 1)[-1]; op = {'glb': lambda: bpy.ops.export_scene.gltf(filepath=f, export_format='GLB'), 'fbx': lambda: bpy.ops.export_scene.fbx(filepath=f), 'obj': lambda: bpy.ops.wm.obj_export(filepath=f), 'stl': lambda: bpy.ops.wm.stl_export(filepath=f), 'blend': lambda: bpy.ops.wm.save_as_mainfile(filepath=f)}
    op.get(kind, op['blend'])(); print('EXPORTED', f, f'{os.path.getsize(f) / 1e6:.1f} MB')

def dress(style):
    """other clothes for the whole car"""
    put = lambda o, m: (setattr(o.material_slots[0], 'link', 'OBJECT'), setattr(o.material_slots[0], 'material', m))
    if style == 'clay':
        clay = [material('clay', (.56, .53, .49), .55), material('clay_glass', (.10, .10, .11), .25), material('clay_dark', (.17, .165, .16), .6)]
        for o in mesh_objects(): i = int(o['mat']); put(o, clay[1 if i == 1 else 2 if i in (2, 10, 13) else 0])
    if style == 'wire':
        hull, line = material('hull', (.012, .014, .022), .7), material('line', (.10, .75, 1), glow=2.2)
        for o in mesh_objects(): put(o, hull); k = o.copy(); link(k); put(k, line); m = k.modifiers.new('wire', 'WIREFRAME'); m.thickness = .0022; m.use_even_offset = False; m.offset = 1
    if style == 'lines': # every real edge as a thin line, hidden behind the body as in a drawing
        hull, line = material('paper', (.017, .045, .105), 1, glow=.75), material('line', (.62, .82, 1), glow=1.1)
        import bmesh
        for o in mesh_objects():
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=3e-5); put(o, hull); keep = [e for e in bm.edges if (len(e.link_faces) == 1 or (len(e.link_faces) == 2 and e.calc_face_angle(0) > (.15 if int(o['mat']) in (0, 14) else .42))) and not (abs(e.verts[0].co.x) < 1e-5 and abs(e.verts[1].co.x) < 1e-5 and o.parent is None)]; idx, E = {}, []
            for e in keep: E.append(tuple(idx.setdefault(v.index, len(idx)) for v in e.verts))
            pos = [None] * len(idx)
            for e in keep:
                for v in e.verts: pos[idx[v.index]] = v.co.copy()
            bm.free()
            if not E: continue
            me = bpy.data.meshes.new('edges'); me.from_pydata(pos, E, []); k = bpy.data.objects.new('edges', me); link(k); k.matrix_world = o.matrix_world; bpy.context.view_layer.objects.active = k; [x.select_set(False) for x in bpy.context.selected_objects]; k.select_set(True); bpy.ops.object.convert(target='CURVE'); k = bpy.context.object; k.data.bevel_depth = .0011 if int(o['mat']) in (0, 1, 14) else .0006; k.data.bevel_resolution = 0; k.data.materials.clear(); k.data.materials.append(line)
    if style == 'zebra':
        m = bpy.data.materials.new('zebra'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; tc, sp, mu, si, gt, em, ou = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMath'), N('ShaderNodeMath'), N('ShaderNodeMapRange'), N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial'); mu.operation, mu.inputs[1].default_value = 'MULTIPLY', 15; si.operation = 'SINE'; gt.inputs[1].default_value, gt.inputs[2].default_value = -.15, .15; gt.inputs[3].default_value, gt.inputs[4].default_value = .015, .8
        for a, b in ((tc.outputs['Reflection'], sp.inputs[0]), (sp.outputs[2], mu.inputs[0]), (mu.outputs[0], si.inputs[0]), (si.outputs[0], gt.inputs[0]), (gt.outputs[0], em.inputs[0]), (em.outputs[0], ou.inputs[0])): nt.links.new(a, b)
        for o in mesh_objects(): put(o, m) if int(o['mat']) in (0, 1, 14) else None
if style != 'paint': dress(style)

# ================================================================== light, floor, camera
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(env('N', 24)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; pr = bpy.context.preferences.addons['cycles'].preferences
for kind in ('METAL', 'OPTIX', 'CUDA', 'HIP', 'ONEAPI'): # the first graphics card that answers, otherwise the processor
    try: pr.compute_device_type = kind; pr.get_devices()
    except TypeError: continue
    if any(d.type == kind for d in pr.devices):
        for d in pr.devices: d.use = d.type == kind
        sc.cycles.device = 'GPU'; break
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(x for x in nt.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.035, .045, .085, 1) if dark else (.55, .57, .60, 1); bg.inputs[1].default_value = .55; sc.view_settings.view_transform = 'AgX'
def ramp(nt, stops, fac):
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = stops[0][0], stops[-1][0]; e[0].color, e[1].color = (*stops[0][1], 1), (*stops[-1][1], 1)
    for p, c in stops[1:-1]: e.new(p).color = (*c, 1)
    nt.links.new(fac, r.inputs[0]); return r.outputs[0]
if soft: # the camera sees a seamless backdrop, the paint sees a darker room, so that the softboxes draw its shape
    N = nt.nodes.new; tc, sep, mul, bg2, mix, lp = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'), N('ShaderNodeBackground'), N('ShaderNodeMixShader'), N('ShaderNodeLightPath'); mul.inputs[1].default_value, mul.inputs[2].default_value = -1, 1
    back = [(0, (.40, .42, .45)), (.5, (.42, .44, .475)), (.56, (.35, .375, .41)), (.75, (.25, .275, .305)), (1, (.18, .20, .23))]; room = [(0, (.30, .32, .34)), (.49, (.40, .42, .45)), (.525, (.07, .075, .085)), (.66, (.16, .17, .19)), (.80, (.42, .44, .48)), (1, (.60, .63, .68))] # from below to above
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs[2], mul.inputs[0]); nt.links.new(ramp(nt, back, mul.outputs[0]), bg2.inputs[0]); nt.links.new(ramp(nt, room, mul.outputs[0]), bg.inputs[0])
    bg.inputs[1].default_value = .62; nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0]); nt.links.new(bg.outputs[0], mix.inputs[1]); nt.links.new(bg2.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], next(x for x in nt.nodes if x.type == 'OUTPUT_WORLD').inputs[0]); sc.view_settings.look = 'AgX - Medium High Contrast'
if dark: # the camera sees a nearly black room, the paint a dark blue one: the lights stand out and the colours stay deep
    sc.view_settings.look = 'AgX - Medium High Contrast'; N = nt.nodes.new; b2, lp, mix = N('ShaderNodeBackground'), N('ShaderNodeLightPath'), N('ShaderNodeMixShader'); b2.inputs[0].default_value = (.0035, .0045, .010, 1)
    for x, y in ((lp.outputs['Is Camera Ray'], mix.inputs[0]), (bg.outputs[0], mix.inputs[1]), (b2.outputs[0], mix.inputs[2]), (mix.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD').inputs[0])): nt.links.new(x, y)
def area(loc, size, power, col=(1, 1, 1), to=(0, 0, .5)):
    L = bpy.data.lights.new('l', 'AREA'); L.shape = 'RECTANGLE'; L.size, L.size_y = size; L.energy = power; L.color = col; o = bpy.data.objects.new('l', L); link(o); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False
if dark:
    k = .25 if style in ('wire', 'lines') else 1
    for a in (((0, 0, 5.5), (2, 7), 420 * k), ((-6.5, 1, 2.2), (7, 1), 260 * k, (1, .60, .32)), ((6.5, -1, 2.6), (7, 1), 240 * k, (.35, .72, 1)), ((-3.5, -8, 3.2), (4, 1.2), 230 * k, (.85, .92, 1)), ((-3.5, 8, 3.2), (4, 1.2), 230 * k, (.85, .92, 1))): area(*a)
elif soft: area((0, 0, 5.2), (2.4, 7.5), 470); area((-7, 1.5, 2.6), (8, 1.1), 290); area((7, -1.5, 2.6), (8, 1.1), 210); area((-2.5, 8.5, 2.8), (5, 1.), 220); area((-2.5, -8.5, 2.8), (5, 1.), 220)
else: area((0, 0, 5.5), (2.2, 7), 420); area((-6, 2, 2.6), (6, 1.2), 160); area((6, -2, 2.6), (6, 1.2), 120)
area((0, .5, -4.5), (5, 7), 260); under = min((o for o in bpy.data.objects if o.type == 'LIGHT'), key=lambda o: o.location.z); under.hide_render = True # only for the views from below
bpy.ops.mesh.primitive_plane_add(size=200); floor = bpy.context.object; fm = material('floor', (.02, .024, .04) if dark else (.36, .38, .41) if soft else (.42, .42, .44), .32 if dark else .45); floor.data.materials.append(fm); floor['mat'] = 2
if soft: # it fades into the backdrop: no horizon
    nt = fm.node_tree; N = nt.nodes.new; geo, ln, mr, tr, mix = N('ShaderNodeNewGeometry'), N('ShaderNodeVectorMath'), N('ShaderNodeMapRange'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'); ln.operation = 'LENGTH'; mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value, mr.inputs[2].default_value = 4.5, 15
    for a, b in ((geo.outputs['Position'], ln.inputs[0]), (ln.outputs['Value'], mr.inputs[0]), (mr.outputs[0], mix.inputs[0]), (next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED').outputs[0], mix.inputs[1]), (tr.outputs[0], mix.inputs[2]), (mix.outputs[0], next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0])): nt.links.new(a, b)
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); link(cam); sc.camera = cam
VIEWS = {'front': ((-4.4, 6.0, 1.45), (0, .05, .45), 50), 'rear': ((-4.2, -6.0, 1.75), (.17, -.42, .56), 47), 'nose': ((0, 8, 1.0), (0, 0, .5), 82), 'back': ((0, -8, 1.1), (0, 0, .55), 82), 'side': ((-11, 0, .8), (0, 0, .5), 66), 'top': ((0, 0, 11), (0, 0, 0), 66),
         'hero': ((-3.15, 5.0, .92), (.10, .22, .43), 42), 'high': ((-3.4, 5.6, 3.3), (0, .2, .4), 47), 'low': ((-3.8, 4.8, -.9), (0, .2, .42), 48), 'belly': ((0, 0, -11), (0, 0, 0), 66), 'chase': ((0, -8.2, 2.95), (0, 6, 1.2), 32),
         'lamp': ((-2.5, 4.3, 1.25), (-.62, 1.92, .50), 70), 'face': ((-.9, 5.4, .62), (-.12, 2.2, .32), 62), 'wheel': ((-3.6, 2.3, .62), (-.86, 1.34, .42), 85), 'flank': ((-4.4, -1.6, .95), (-.6, .15, .45), 60), 'tail': ((1.9, -4.4, 1.35), (.15, -1.6, .62), 58), 'deck': ((-1.6, -4.2, 2.6), (0, -1.0, .8), 52), **getattr(C, 'VIEWS', {})}
RES = [int(v) for v in env('RES', '1200x675').split('x')]; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92; done = []
def shoot(name): sc.render.filepath = os.path.join(out, name); bpy.ops.render.render(write_still=True); return sc.render.filepath
def pixels(f): im = bpy.data.images.load(f, check_existing=False); a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)
def save(a, f, quality=90): im = bpy.data.images.new('p', a.shape[1], a.shape[0]); im.pixels.foreach_set(a.astype(np.float32).ravel()); im.filepath_raw = f; im.file_format = 'JPEG'; im.save(quality=quality); return f
def small(a, width): s = max(1, round(a.shape[1] / width)); h, w = a.shape[0] // s * s, a.shape[1] // s * s; return a[:h, :w].reshape(h // s, s, w // s, s, 4).mean((1, 3))
def tiles(P, cols, gap=0): h, wd = P[0].shape[:2]; rows = -(-len(P) // cols); S = np.zeros((rows * h, cols * wd, 4), np.float32); S[..., 3] = 1; [S.__setitem__((slice((rows - 1 - i // cols) * h, (rows - i // cols) * h), slice(i % cols * wd, (i % cols + 1) * wd)), a) for i, a in enumerate(P)]; return S

for v in [v for v in views if v not in ('blueprint', 'overlay')]:
    if v not in VIEWS: raise SystemExit(f"Error: no view called {v}. There are: {', '.join(VIEWS)}, blueprint, overlay")
    pos, to, lens = VIEWS[v]; sc.render.resolution_x, sc.render.resolution_y = RES; cd.type = 'PERSP'; cd.lens = lens; cam.location = pos; cam.rotation_euler = (0, 0, math.pi / 2) if v == 'top' else Matrix(((0, -1, 0), (-1, 0, 0), (0, 0, -1))).to_euler() if v == 'belly' else (Vector(to) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); floor.hide_render = v in ('low', 'belly'); under.hide_render = not floor.hide_render; done.append(shoot(f'{v}.jpg'))

# ================================================================== flat drawings
SEEN = {'side': ((-20, 0, 0), (0, -1, 0), (0, 0, 1)), 'side_right': ((20, 0, 0), (0, 1, 0), (0, 0, 1)), 'front': ((0, 20, 0), (-1, 0, 0), (0, 0, 1)), 'back': ((0, -20, 0), (1, 0, 0), (0, 0, 1)), 'top': ((0, 0, 20), (0, -1, 0), (1, 0, 0))} # where the camera stands, what lies to its right, what lies above
def flat(view, width, middle=(0, 0, .5)):
    pos, r, u = [Vector(q) for q in SEEN[view]]; m = Vector(middle); cam.matrix_world = Matrix((r, u, r.cross(u))).transposed().to_4x4(); cam.location = m + pos; cd.type = 'ORTHO'; cd.ortho_scale = width; cd.clip_end = 100; return r, u, pos.normalized()
def blueprint():
    """four drawings to one scale, with the measures taken from the model itself"""
    dress('lines') if style != 'lines' else None; floor.hide_render = True
    for o in bpy.data.objects: o.hide_render = o.hide_render or o.type == 'LIGHT'
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; nt = sc.world.node_tree; nt.nodes.clear(); b, o = nt.nodes.new('ShaderNodeBackground'), nt.nodes.new('ShaderNodeOutputWorld'); b.inputs[0].default_value = (.0085, .026, .066, 1); nt.links.new(b.outputs[0], o.inputs[0])
    ink, pale = material('dimension', (1, .52, .12), glow=1), material('text', (.80, .90, 1), glow=1); font = [None]; mm = lambda v: f'{v * 1000:.0f}'; hubs = sorted({(round(o.matrix_world.translation.y, 5), round(abs(o.matrix_world.translation.x), 5), o.matrix_world.translation.z) for o in bpy.data.objects if o.name.startswith('wheel_') and o.type == 'EMPTY'}, reverse=True); (yf, xf, zf), (yr, xr, zr) = (hubs[0], hubs[-1]) if hubs else ((1.3, .8, .34), (-1.3, .8, .34)); L, W_, H = HI[1] - LO[1], HI[0] - LO[0], HI[2]; tmp = []
    def rod(a, b, r=.0032, m=ink): c = bpy.data.curves.new('d', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 0; s = c.splines.new('POLY'); s.points.add(1); s.points[0].co, s.points[1].co = (*a, 1), (*b, 1); o = bpy.data.objects.new('d', c); c.materials.append(m); link(o); tmp.append(o)
    def word(t, p, r, u, size=.095, m=ink, align='CENTER'): c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = size; c.align_x = align; c.align_y = 'CENTER'; o = bpy.data.objects.new('t', c); c.materials.append(m); link(o); o.matrix_world = Matrix((r, u, r.cross(u))).transposed().to_4x4(); o.location = p; tmp.append(o)
    pics = []; RX, RY = 1500, 820; width = max(5.6, 2 * max(HI[1], -LO[1]) + 1.15)
    for view, mid in (('side', (0, 0, .47)), ('front', (0, 0, .47)), ('top', (0, 0, .5)), ('back', (0, 0, .47))):
        r, u, d = flat(view, width, mid); at = lambda a, b: r * a + u * b + d * 8 + (Vector(mid) - r * Vector(mid).dot(r) - u * Vector(mid).dot(u)) * 0
        def dim(a, b, h, t, up=True, from_=0): # a measure lying flat, between a and b at height h
            rod(at(a, h), at(b, h)); [rod(at(q, from_), at(q, h + .035 * (1 if h > from_ else -1)), .0015) for q in (a, b)]; [rod(at(q - .022, h - .022), at(q + .022, h + .022), .004) for q in (a, b)]; word(t, at((a + b) / 2, h + (.075 if up else -.075)), r, u)
        def dimv(a, b, x, t, from_=0): rod(at(x, a), at(x, b)); [rod(at(from_, q), at(x + .035 * (1 if x > from_ else -1), q), .0015) for q in (a, b)]; [rod(at(x - .022, q - .022), at(x + .022, q + .022), .004) for q in (a, b)]; word(t, at(x + (.17 if x > from_ else -.17), (a + b) / 2), r, u)
        if view == 'side': dim(-yf, -yr, -.20, mm(yf - yr), False, 0); dim(-HI[1], -yf, -.20, mm(HI[1] - yf), False, 0); dim(-yr, -LO[1], -.20, mm(yr - LO[1]), False, 0); dim(-HI[1], -LO[1], -.44, mm(L), False, 0); dimv(0, H, -HI[1] - .16, mm(H), -.2); rod(at(-width / 2 + .3, 0), at(width / 2 - .3, 0), .002, pale); word('SIDE', at(-width / 2 + .25, 1.78), r, u, .12, pale, 'LEFT')
        if view in ('front', 'back'): x = xf if view == 'front' else xr; dim(-x, x, -.20, mm(2 * x), False, 0); dim(LO[0], HI[0], -.44, mm(W_), False, 0); dimv(0, H, HI[0] + .22, mm(H), .3); rod(at(-1.5, 0), at(1.5, 0), .002, pale); word(view.upper(), at(-width / 2 + .25, 1.78), r, u, .12, pale, 'LEFT')
        if view == 'front' and LO[2] > 0: dimv(0, LO[2], LO[0] - .16, mm(LO[2]), -.3)
        if view == 'top': dimv(LO[0], HI[0], -LO[1] + .30, mm(W_), -LO[1] - .1); word('TOP', at(-width / 2 + .25, 1.31), r, u, .12, pale, 'LEFT')
        if view == 'back': word('all measures in millimetres', at(width / 2 - .2, -.70), r, u, .085, pale, 'RIGHT')
        sc.render.resolution_x, sc.render.resolution_y = RX, RY; pics.append(pixels(shoot(f'.{view}.jpg'))); os.remove(sc.render.filepath); [bpy.data.objects.remove(o) for o in tmp]; tmp.clear()
    return save(tiles(pics, 2), os.path.join(out, 'blueprint.jpg'), 92)
def overlay():
    """the outline of the car over a side photo, hub on hub, seen from the same distance: what stands out is wrong in the model (or on purpose)"""
    f = env('PHOTO') or ''; f = f if os.path.exists(f) else os.path.join(os.path.dirname(path), f)
    if not os.path.isfile(f) or not env('HUBS'): raise SystemExit('Error: overlay needs PHOTO=side.jpg and HUBS=x,y,x,y (pixels of the front and the rear hub)')
    ph = pixels(os.path.abspath(f)); h, wd = ph.shape[:2]; a, b, c, e = [float(v) for v in env('HUBS').split(',')]; W2 = kit.wheels_at(C.WHEELS); base = W2[0][1] - W2[-1][1]; far, eye = float(env('FAR', 12)), float(env('EYE', 1)); px = math.hypot(c - a, e - b) / base; left = a < c; s = -1 if left else 1; tilt = math.atan2(e - b, c - a) if left else math.atan2(b - e, a - c)
    right = Vector((0, s, 0)); up = Vector((0, 0, 1)); back = Vector((s, 0, 0)); right, up = right * math.cos(tilt) + up * math.sin(tilt), up * math.cos(tilt) - right * math.sin(tilt); cam.matrix_world = Matrix((right, up, back)).transposed().to_4x4(); mx = ((a + c) / 2 - wd / 2) / px
    cam.location = Vector((s * W2[0][0], (W2[0][1] + W2[-1][1]) / 2, eye)) - right * mx + back * (far + .12); cd.type = 'PERSP'; cd.sensor_fit = 'HORIZONTAL'; cd.lens = px * far / wd * cd.sensor_width; cd.shift_y = ((b + e) / 2 - h / 2 - (eye - W2[0][2]) * px) / max(wd, 1); cd.clip_end = 200; floor.hide_render = True; sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.resolution_x, sc.render.resolution_y = wd, h; g = shoot('.overlay.png'); m = pixels(g)[..., 3] > .5; os.remove(g); sc.render.film_transparent = False; sc.render.image_settings.file_format = 'JPEG'
    n = max(1, round(wd / 900)); edge = np.zeros_like(m)
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1): edge |= m != np.roll(np.roll(m, dy, 0), dx, 1)
    pic = ph.copy(); pic[..., :3] = pic[..., :3] * .75 + .12; pic[m, :3] = pic[m, :3] * .82 + np.array([.0, .10, .16]); pic[edge, :3] = (1, .18, .42); pic[..., 3] = 1; return save(pic, os.path.join(out, 'overlay.jpg'), 92)
if 'overlay' in views: done.append(overlay())
if 'blueprint' in views: done.append(blueprint())

# ================================================================== all pictures on one small sheet
P = [small(pixels(f), 700 if len(done) > 1 else 1400) for f in done]; same = [p for p in P if p.shape == P[0].shape]; S = tiles(same, min(2, len(same))); save(S, os.path.join(out, 'sheet.jpg'), 78)
print('PICTURES', ' '.join(os.path.basename(f) for f in done), 'in', out, '| sheet', S.shape[1], 'x', S.shape[0], '| %.0f s' % (time.time() - t0))
