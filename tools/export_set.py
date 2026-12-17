"""Turns a Puppet Network studio into a web set with its Cycles light baked in. Screens become live displays, things that move come along as props, and the lamps and cameras go into stage.json.
   python -I tools/export_set.py <zara|desire|barry> Studio.blend work_dir [texture size] [samples]"""
import bpy, sys, os, time, math, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blend_common import select
from mathutils import Vector, Matrix
who, src, out = sys.argv[1:4]; SIZE = int(sys.argv[4]) if len(sys.argv) > 4 else 3072; SPP = int(sys.argv[5]) if len(sys.argv) > 5 else 48
os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src), use_scripts=False); S = bpy.context.scene; D = bpy.data; O = D.objects; n = lambda o: int(o.name.rsplit('.', 1)[1]) if '.' in o.name and o.name.rsplit('.', 1)[1].isdigit() else 0
base = lambda o: o.name.split('.')[0]; mat = lambda o: o.data.materials[0].name if o.data and getattr(o.data, 'materials', None) else ''
def fam(o):
    f = []
    while o: f.append(o.name); o = o.parent
    return f
def mid(o): b = [o.matrix_world @ Vector(c) for c in o.bound_box]; return sum(b, Vector()) / 8
inmap = lambda o: base(o) == 'Trim' and mat(o) in ('Khaki twill', 'Topstitch') and mid(o).z < 1.075 and abs(mid(o).x) < 1 and -1.66 < mid(o).y < -.52
SETS = {
 'zara': dict(col='Dr. Zara', glow={'Amber'}, drop=lambda o: base(o) == 'Show emblem' or inmap(o), prop=lambda o: 'GLOBE' if 'Terrestrial globe' in fam(o) else None,
   screens={'WALL': ((-2.06, 1.578, 2.77), 1.64, 1.08, 'y')}, live={'Map': 'MAP'}),
 'desire': dict(col='Lady Desire', glow={'Sunlit window'}, plate='Show emblem', drop=lambda o: False, prop=lambda o: 'RECEIVER' if 'Receiver' in fam(o) else 'STACK' if 'Short stack' in fam(o) else 'WHISK' if 'Balloon whisk' in fam(o) else 'BOWL' if 'Mixing bowl' in fam(o) else 'PAN' if 'Frying pan' in fam(o) else 'EGGS' if o.name in ('Felt.208', 'Felt.209') else None, screens={}, live={}),
 'barry': dict(col='Billion Barry', glow={'Dawn', 'Sun', 'Light'}, plate='Goldbergs Billions | sign', drop=lambda o: mat(o) in ('Grid', 'Up', 'Down'), prop=lambda o: 'BELL' if (Vector((mid(o).x, mid(o).y)) - Vector((-.85, -1.33))).length < .15 else None,
   screens={'A': ((-1.87, 1.372, 1.89), .745, .455, 'y'), 'B': ((-1.06, 1.372, 1.89), .745, .455, 'y')}, live={}),
}[who]
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.use_denoising = True; host = set(D.collections[SETS['col']].all_objects)
L = []
for o in S.objects:
    if o.type == 'LIGHT': q = o.matrix_world.to_quaternion() @ Vector((0, 0, -1)); L.append(dict(type=o.data.type, e=o.data.energy, c=list(o.data.color), p=[round(x, 3) for x in o.matrix_world.translation], d=[round(x, 3) for x in q], size=getattr(o.data, 'size', 0) or getattr(o.data, 'shadow_soft_size', 0)))
cams = {o.name: dict(p=[round(x, 3) for x in o.matrix_world.translation], d=[round(x, 3) for x in o.matrix_world.to_quaternion() @ Vector((0, 0, -1))], lens=o.data.lens) for o in S.objects if o.type == 'CAMERA'}
json.dump(dict(lamps=L, cams=cams), open(os.path.join(out, 'stage.json'), 'w')); print(json.dumps(cams))
cam = O.new('ENV', D.cameras.new('ENV')); S.collection.objects.link(cam); cam.location = (0, -2.6, 2.2); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.type = 'PANO'; cam.data.panorama_type = 'EQUIRECTANGULAR'
for o in host: o.hide_render = True
S.camera = cam; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 512, 256, 100; S.cycles.samples = 128; S.render.image_settings.file_format = 'HDR'; S.render.filepath = os.path.join(out, 'env.hdr'); bpy.ops.render.render(write_still=True)
for o in host: o.hide_render = '| nap' in o.name                            # the host stays for the bake, so a soft shadow is on the desk
def merge(obs, name):
    for o in obs:
        if o.data.users > 1: o.data = o.data.copy()
        if o.type == 'CURVE' and name in ('SET', 'CITY'): o.data.bevel_resolution = min(3, o.data.bevel_resolution)
    select(obs); bpy.ops.object.convert(target='MESH'); obs = list(bpy.context.selected_objects); select(obs); bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); select(obs); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); select(obs)
    if len(obs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = o.data.name = name; return o
parts = {}
for o in list(S.objects):
    if o.type not in ('MESH', 'CURVE', 'FONT') or o in host: continue
    if SETS['drop'](o): o.hide_render = True; continue
    k = SETS['live'].get(o.name) or SETS['prop'](o) or ('PLATE' if o.name == SETS.get('plate') else ('CITYGLOW' if mid(o).y > 4 else 'GLOW') if mat(o) in SETS['glow'] else 'SET'); parts.setdefault(k, []).append(o)
print({k: len(v) for k, v in parts.items()}, flush=True)
pivots = {k: [round(x, 4) for x in O[e].matrix_world.translation] for k, e in dict(GLOBE='Terrestrial globe', RECEIVER='Receiver', STACK='Short stack', WHISK='Balloon whisk', BOWL='Mixing bowl', PAN='Frying pan').items() if e in O}
P = {k: merge(v, k) for k, v in parts.items()}; props = [k for k in P if k in ('GLOBE', 'RECEIVER', 'STACK', 'WHISK', 'BOWL', 'PAN', 'EGGS', 'BELL')]
for k in props: P[k].hide_render = True
for k in P:
    if k not in ('PLATE', 'MAP'):
        for l in list(P[k].data.uv_layers): P[k].data.uv_layers.remove(l)
scr = []
for k, (c, w, h, ax) in SETS['screens'].items():
    me = D.meshes.new(k); me.from_pydata([(c[0] + x * w / 2, c[1], c[2] + z * h / 2) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UV')
    for l, t in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = t
    o = O.new('SCREEN_' + k, me); S.collection.objects.link(o); me.materials.append(D.materials.new('SCREEN_' + k)); scr.append(o); o.hide_render = True
if 'MAP' in P:                                                              # the parchment on the desk is redrawn live, so it needs a flat, square-on picture area
    o = P['MAP']; v = np.array([x.co for x in o.data.vertices]); lo, hi = v.min(0), v.max(0); print('map', lo, hi)
    for u in list(o.data.uv_layers): o.data.uv_layers.remove(u)
    u = o.data.uv_layers.new(name='UV')
    for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; u.data[l.index].uv = ((c.x - lo[0]) / (hi[0] - lo[0]), (c.y - lo[1]) / (hi[1] - lo[1]))
if 'PLATE' in P: im = next(i for i in D.images if i.packed_file); open(os.path.join(out, 'logo.png'), 'wb').write(im.packed_file.data); print('logo', im.size[:])
SET = P['SET']; uv = SET.data.uv_layers.new(name='LM'); SET.data.uv_layers.active = uv; uv.active_render = True
select([SET]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0008, area_weight=0., scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
a3 = np.empty(len(SET.data.vertices) * 3, np.float32); SET.data.vertices.foreach_get('co', a3); print('unwrapped', len(SET.data.polygons), flush=True)
# what the cameras see gets the sharp pixels: anything out of view is shrunk on the sheet
img = D.images.new('BAKE', SIZE, SIZE, float_buffer=True, alpha=False); img.colorspace_settings.name = 'Non-Color'; mine = []
for m in SET.data.materials:
    q = m.node_tree.nodes.new('ShaderNodeTexImage'); q.image = img; mine.append((m, q))
    for x in m.node_tree.nodes: x.select = False
    q.select = True; m.node_tree.nodes.active = q
S.cycles.samples = SPP; S.cycles.use_adaptive_sampling = False; S.cycles.max_bounces = 5; S.cycles.diffuse_bounces = 3; S.cycles.sample_clamp_indirect = 3; S.render.bake.margin = 8; S.render.bake.use_pass_direct = S.render.bake.use_pass_indirect = S.render.bake.use_pass_color = True
t = time.time(); select([SET]); bpy.ops.object.bake(type='DIFFUSE'); print('bake', round(time.time() - t), 's', flush=True)
a = np.empty(SIZE * SIZE * 4, np.float32); img.pixels.foreach_get(a); np.save(os.path.join(out, 'bake.npy'), a.reshape(SIZE, SIZE, 4)[::-1, :, :3].astype(np.float16))
for m, q in mine: m.node_tree.nodes.remove(q)
J = json.load(open(os.path.join(out, 'stage.json'))); J['pivots'] = pivots; json.dump(J, open(os.path.join(out, 'stage.json'), 'w'))
select([*P.values(), *scr]); bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'set_raw.glb'), export_format='GLB', use_selection=True, export_animations=False, export_yup=True, export_normals=True, export_texcoords=True, export_materials='EXPORT', export_image_format='NONE'); print('done', flush=True)
