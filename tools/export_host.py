"""Turns a Puppet Network host into a light, jointed web model: one mesh per joint and material. The Blender arms have no joints, so this gives them shoulders, elbows and wrists.
Eyelids keep every blink shape (or their hinge), and everything the page needs to know about the face goes into host.json.
   python -I tools/export_host.py <zara|desire|barry> Host.blend work_dir [extra poses: name=File.blend ...]"""
import bpy, bmesh, sys, os, random, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blend_common import select, flatten
from mathutils import Matrix, Vector, Euler
who, src, out = sys.argv[1:4]; extra = dict(a.split('=', 1) for a in sys.argv[4:]); os.makedirs(out, exist_ok=True)
r = lambda a, b: {f'Felt.{i:03d}' for i in range(a, b + 1)}
HOST = {
 'zara': dict(col='Dr. Zara', pre='Dr. Zara', eyes=('Eye socket', 'Eye socket.001'), brows=('Eyebrow', 'Eyebrow.001'), jaw=(.036, .72, .153),
   L=dict(sh={'Felt.018'}, el={'Felt.019', 'Felt.020'}, wr=r(21, 26) | {'Palm'}, up='Felt.018', fore='Felt.019', hand='Palm', rest=(1.22, 0, .50)),
   R=dict(sh={'Felt.012'}, el={'Felt.013', 'Felt.014'}, wr=r(15, 17) | {'Resting hand'}, up='Felt.012', fore='Felt.013', hand='Resting hand'),
   held={'Removable coin': 'Coin~Wrist_L'}, braid=True),
 'desire': dict(col='Lady Desire', pre='Lady Desire', eyes=('Eye socket', 'Eye socket.001'), brows=('Arched brow', 'Arched brow.001'), jaw=(.036, .72, .153),
   L=dict(sh={'Felt.053'}, el={'Felt.055'}, wr=r(56, 59) | {'Palm'}, up='Felt.053', fore='Felt.055', hand='Palm'),
   R=dict(sh={'Felt.066'}, el={'Felt.068'}, wr=r(69, 72) | {'Palm.001'}, up='Felt.066', fore='Felt.068', hand='Palm.001'), held={}),
 'barry': dict(col='Billion Barry', pre='Barry', eyes=('Eyes', 'Eyes.001'), brows=('Brow', 'Brow.001'), jaw=(.025, .72, .145), hinge=('Blink', 'Blink.001', -1.38, 2.96),
   L=dict(sh={'Felt.011', 'Felt.012'}, el={'<French cuff'}, wr={'Palm', 'Felt.022', 'Finger', 'Finger.001', 'Finger.002', 'Finger.003'}, up='Felt.011', fore='Trim.032', hand='Palm'),
   R=dict(sh={'Felt.013', 'Felt.014'}, el={'<French cuff.001', '<Watch arm'}, wr={'Palm.001', 'Adjusting glasses'} | r(23, 27), up='Felt.013', fore='Trim.056', hand='Palm.001', rest=(1.245, .25, 0)), held={}),
}[who]
S = D = None
base = lambda n: n.split(' | nap')[0].split('.')[0].strip()
def load(path, zero=True):
    global S, D, ctl, head, jaw
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path), use_scripts=False); flatten(); S = bpy.context.scene; D = bpy.data.objects
    ctl, head, jaw = (D[f"{HOST['pre']} | {x}"] for x in ('CONTROLS', 'Head', 'Jaw')); blink = {}
    for o in list(D):
        if o.animation_data: m = o.matrix_basis.copy(); o.animation_data_clear()
        if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data_clear()
    if zero: head.rotation_euler = (0, 0, 0); jaw.rotation_euler = (HOST['jaw'][0], 0, 0); jaw.location.y = 0.
    for g in ('Gaze', 'Gaze.001'):
        if g in D and who == 'desire': D[g].location.x = 0.
    bpy.context.view_layer.update()
def ends(o):
    """The two ends of a limb, along its long axis."""
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); p = np.array([o.matrix_world @ v.co for v in m.vertices]); c = p.mean(0); u = np.linalg.svd(p - c, full_matrices=False)[2][0]; t = (p - c) @ u
    q = [p[t >= np.quantile(t, .93)].mean(0), p[t <= np.quantile(t, .07)].mean(0)]; e.to_mesh_clear(); return [Vector(x) for x in q]
near = lambda q, to: min(q, key=lambda v: (v - to).length)
def joints(side):
    c = HOST[side]; k = -1 if side == 'L' else 1; sh = Vector((k * .50, .0, 1.46)); a = ends(D[c['up']]); f = ends(D[c['fore']]); h = D[c['hand']]; hc = h.matrix_world.translation
    el = (max(a, key=lambda v: (v - sh).length) + max(f, key=lambda v: (v - hc).length)) / 2; wr = near(f, hc); return sh, el, wr.lerp(hc, .25)
EXTRA = {}
def grab(n, path):
    """The hand and what's in it, as plain shapes measured from the wrist."""
    load(path, False); s, held = {'phone': ('L', 'Receiver'), 'spatula': ('L', 'Slotted spatula'), 'pan': ('R', 'Frying pan'), 'mishap': ('H', 'Oops')}[n]; e = dict(side=s, mesh={}); HANDS = HOST['L']['wr'] | HOST['R']['wr']
    def fam(o):
        f = []
        while o: f.append(o.name); o = o.parent
        return f
    palm = set()
    def hand_at(c, s):
        if c['hand'] in D: return D[c['hand']].matrix_world.translation
        h = sum((D[f'Felt.{i:03d}'].matrix_world.translation for i in ((56, 57, 58) if s == 'L' else (69, 70, 71))), Vector()) / 3; palm.update(o.name for o in D if o.type == 'MESH' and '| nap' not in o.name and o.parent == ctl and (o.matrix_world.translation - h).length < .3 and o.data.materials[0].name == 'Peach fleece' and not o.name.startswith('Felt')); return h
    if s == 'H': inv = head.matrix_world.inverted(); pick = [o for o in D if o.type in ('MESH', 'CURVE') and held in fam(o)]
    else:
        c = HOST[s]; f = ends(D[c['fore']]); hc = hand_at(c, s); w = near(f, hc).lerp(hc, .25); el = max(f, key=lambda v: (v - hc).length); e.update(wrist=[round(x, 4) for x in w], elbow=[round(x, 4) for x in el]); inv = Matrix.Translation(-w); pick = [o for o in D if o.type in ('MESH', 'CURVE') and (held in fam(o) or any(x in c['wr'] for x in fam(o)) or any(x in palm for x in fam(o)))]; print('palm', palm)
    dg = bpy.context.evaluated_depsgraph_get()
    for o in pick:
        x = o.evaluated_get(dg); m = x.to_mesh(); mt = o.data.materials[0]; bs = next(q for q in mt.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); k = (mt.name, 'nap' if '| nap' in o.name else 'body'); M = inv @ o.matrix_world; V, F, _ = e['mesh'].setdefault(k, ([], [], (tuple(bs.inputs['Base Color'].default_value), bs.inputs['Metallic'].default_value, bs.inputs['Roughness'].default_value))); z = len(V); flip = M.determinant() < 0
        V.extend(tuple(M @ v.co) for v in m.vertices); F.extend(tuple(z + i for i in (reversed(p.vertices) if flip else p.vertices)) for p in m.polygons); x.to_mesh_clear()
    EXTRA[n] = e; print(n, len(pick), {k: len(v[1]) for k, v in e['mesh'].items()}, e.get('wrist'), e.get('elbow'))
for n in extra: grab(n, extra[n])
load(src); J = {}; INFO = dict(host=who, jaw=HOST['jaw'])
P = {s: joints(s) for s in 'LR'}; print({s: [[round(x, 2) for x in v] for v in P[s]] for s in P})
lids = []
if 'hinge' not in HOST:                                                     # every blink shape, with the rounded edge already on it
    for n, s in (('Eyelid', 'L'), ('Eyelid.001', 'R'), ('Lashes', 'L'), ('Lashes.001', 'R')):
        o = D[n]; K = o.data.shape_keys; shapes = []
        for k in [None, *K.key_blocks[1:]]:
            for x in K.key_blocks[1:]: x.value = 1. if x == k else 0.
            K.update_tag(); o.data.update_tag(); bpy.context.view_layer.update(); shapes.append(bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())))
        if len({len(m.vertices) for m in shapes}) > 1: raise SystemExit('the blink shapes no longer match each other')
        new = D.new(n + ' web', shapes[0]); S.collection.objects.link(new); new.parent = o.parent; new.matrix_parent_inverse = o.matrix_parent_inverse.copy(); new.matrix_basis = o.matrix_basis.copy(); new.shape_key_add(name='Open', from_mix=False)
        for i, m in enumerate(shapes[1:], 1): kb = new.shape_key_add(name=f'Blink {i:02d}', from_mix=False); co = [0.] * (3 * len(m.vertices)); m.vertices.foreach_get('co', co); kb.data.foreach_set('co', co)
        new['mat'] = o.data.materials[0].name; D.remove(o); lids.append((new, s))
def joint(n, parent, m):
    e = D.new('J_' + n, None); S.collection.objects.link(e); e.parent = parent; e.matrix_world = m; J[n] = e; bpy.context.view_layer.update(); return e
T = Matrix.Translation; body = joint('Body', ctl, T((0, .05, .55)))
for s in 'LR': a, b, c = P[s]; joint('Wrist_' + s, joint('Elbow_' + s, joint('Shoulder_' + s, body, T(a)), T(b)), T(c))
def rigid(o): l, q, _ = o.matrix_world.decompose(); return T(l) @ q.to_matrix().to_4x4()
eyes = {}
for s, n in zip('LR', HOST['eyes']):
    joint('Eye_' + s, head, rigid(D[n])); joint('Pupil_' + s, head, rigid(D[n])); e = next(c for c in D[n].children if c.name.startswith('Eye') and not 'lid' in c.name); v = np.array([J['Eye_' + s].matrix_world.inverted() @ e.matrix_world @ x.co for x in e.data.vertices]); eyes[s] = [round(float(x), 4) for x in (v.max(0) - v.min(0)) / 2]
INFO['eye'] = eyes['L']; INFO['rest'] = {s: HOST[s]['rest'] for s in 'LR' if 'rest' in HOST[s]}
if 'hinge' in HOST:
    INFO['hinge'] = HOST['hinge'][2:]
    for s, n in zip('LR', HOST['hinge'][:2]): o = D[n]; o.rotation_euler.x = 0; bpy.context.view_layer.update(); joint('Lid_' + s, J['Eye_' + s], rigid(o))
C = [o for o in bpy.data.collections[HOST['col']].all_objects if not o.hide_render]; geo = [o for o in C if o.type in ('MESH', 'CURVE')]
HAIR = ('Yarn', 'Mohair', 'Silver sweep', 'Combed undercoat'); up = lambda o: o.parent
def line(o):
    p = [];
    while o: p.append(o.name); o = o.parent
    return p
fam = {o.name: line(o) for o in geo}; kinds = {o.name: 'nap' if '| nap' in o.name else 'hair' if base(o.name) in HAIR else 'body' for o in geo}; mats = {o.name: o.data.materials[0].name for o in geo}
for o in geo:
    if o.data.users > 1: o.data = o.data.copy()
    if o.type == 'CURVE' and kinds[o.name] == 'hair': o.data.bevel_resolution = 0; o.data.resolution_u = min(4, o.data.resolution_u)
    elif o.type == 'CURVE': o.data.bevel_resolution = min(3, o.data.bevel_resolution); o.data.resolution_u = min(8, o.data.resolution_u)
select(geo); bpy.ops.object.convert(target='MESH'); geo = list(bpy.context.selected_objects)
def mid(o): v = [o.matrix_world @ x.co for x in o.data.vertices]; return sum(v, Vector()) / max(1, len(v))
M = {o.name: mid(o) for o in geo}
for s, n in zip('LR', HOST['brows']): joint('Brow_' + s, head, T(M[n] if n in M else sum((M[o.name] for o in geo if n in fam[o.name]), Vector()) / sum(n in fam[o.name] for o in geo)))
if HOST.get('braid'):
    b = [o for o in geo if base(o.name) in ('Hair lock', 'Yarn') and head.name not in fam[o.name]]; v = [o.matrix_world @ x.co for o in b for x in o.data.vertices]; top = max(z.z for z in v); t = [x for x in v if x.z > top - .08]; t = sum(t, Vector()) / len(t); joint('Braid', body, T(t)); INFO['braid'] = True; print('braid top', t)
for n, j in HOST['held'].items(): k, p = j.split('~'); joint(k, J[p], rigid(D[n]))
def home(o):
    f = fam[o.name]; n = [x.split(' | nap')[0] if '| nap' in x else x for x in f]
    for h, j in HOST['held'].items():
        if h in f: return J[j.split('~')[0]]
    for s in 'LR':
        c = HOST[s]
        if any(x in c['wr'] for x in f): return J['Wrist_' + s]
        if any(x in c['sh'] for x in f): return J['Shoulder_' + s]
        if any(x in c['el'] or '<' + x in c['el'] for x in f): return J['Elbow_' + s]
    if jaw.name in f: return jaw
    if head.name in f:
        for s, e in zip('LR', HOST['eyes']):
            if e in f:
                if 'hinge' in HOST and base(o.name) == 'Blink': return J['Lid_' + s]
                return J['Eye_' + s] if mats[o.name] == 'Porcelain' else J['Pupil_' + s]
        for s, e in zip('LR', HOST['brows']):
            if e in f: return J['Brow_' + s]
        return head
    if HOST.get('braid') and (base(o.name) in ('Hair lock', 'Yarn') or o.name == 'Felt.077'): return J['Braid']
    return body
to = {o.name: home(o) for o in geo}
KEEP = {'Fleece': .26, 'Chin': .36, 'Coiffure': .5, 'Puff sleeve': .5}        # the share of the loose fuzz the web model keeps
for o in geo:
    if kinds[o.name] != 'nap': continue
    k = KEEP.get(base(o.name), .6); me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); per = 4 if len(bm.verts) % 4 == 0 else 3; bmesh.ops.delete(bm, geom=[v for i, v in enumerate(bm.verts) if random.Random(i // per).random() > k], context='VERTS'); bm.to_mesh(me); bm.free()
final, NM = [], {ctl.name: 'Root', head.name: 'Head', jaw.name: 'Jaw'}
def gather(geo, to, kinds, mats, tag=''):
    g = {}
    for o in geo:
        p = to[o.name]; mw = o.matrix_world.copy(); o.data.transform(p.matrix_world.inverted() @ mw)
        if mw.determinant() < 0: o.data.flip_normals()
        o.parent = p; o.matrix_parent_inverse = Matrix(); o.matrix_basis = Matrix()
        if kinds[o.name] in ('nap', 'hair'): o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
        g.setdefault((p.name, mats[o.name], kinds[o.name]), []).append(o)
    for (p, m, kind), obs in g.items():
        for o in obs:
            for u in list(o.data.uv_layers): o.data.uv_layers.remove(u)
        select(obs)
        if len(obs) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = o.data.name = f"{kind}~{m.replace(' ', '_').replace('.', '_')}~{NM.get(p, p[2:])}{tag}"; final.append(o)
gather(geo, to, kinds, mats)
for o, s in lids: o.name = o.data.name = f"lid~{o['mat'].replace(' ', '_')}~Lid_{s}"; final.append(o); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); m = o.matrix_world.copy(); o.parent = J['Eye_' + s]; o.matrix_parent_inverse = Matrix(); o.matrix_world = m
# ---- other hands and things the host holds, read from the other scenes before this one was opened
for n, e in EXTRA.items():
    if e['side'] == 'H': p = joint('Mishap', head, head.matrix_world.copy())
    else: w = J['Wrist_' + e['side']]; p = joint(n.capitalize(), w, w.matrix_world.copy()); INFO.setdefault('pose', {})[n] = dict(side=e['side'], wrist=e['wrist'], elbow=e['elbow'])
    for (m, kind), (v, f, col) in e['mesh'].items():
        me = bpy.data.meshes.new(m); me.from_pydata(v, [], f); mt = bpy.data.materials.get(m)
        if not mt:
            mt = bpy.data.materials.new(m); mt.use_nodes = True; bs = mt.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = col[0]; bs.inputs['Metallic'].default_value = col[1]; bs.inputs['Roughness'].default_value = col[2]
        me.materials.append(mt); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.update(); o = D.new(f"{kind}~{m.replace(' ', '_').replace('.', '_')}~{n.capitalize()}", me); S.collection.objects.link(o); o.parent = p; final.append(o)
for o, n in NM.items(): D[o].name = 'J_' + n
hm = head.matrix_world.copy(); head.parent = body; head.matrix_parent_inverse = Matrix(); head.matrix_world = hm; bpy.context.view_layer.update()
select([ctl, head, jaw, *J.values(), *final])
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'host_raw.glb'), export_format='GLB', use_selection=True, export_animations=False, export_yup=True, export_texcoords=False, export_materials='EXPORT', export_image_format='NONE', export_morph=True, export_morph_normal=True, export_apply=False)
json.dump(INFO, open(os.path.join(out, 'host.json'), 'w')); print(INFO); print('parts', len(final), 'faces', sum(len(o.data.polygons) for o in final), flush=True)
for o in sorted(final, key=lambda o: -len(o.data.polygons))[:22]: print('  ', o.name, len(o.data.polygons))
