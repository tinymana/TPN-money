"""Packs the baked light into small web images.   python tools/light_map.py work_dir [assets_dir] [z x0 y0 x1 y1 ...]
The numbers are patches of tabletop (height, then corners) where the host's own arms rested during the bake. Those are filled in from around them, because the arms move and cast their own shadows now."""
import sys, os, shutil, numpy as np, cv2
w = sys.argv[1]; A = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'studio', 'assets'); a = np.load(w + '/bake.npy').astype(np.float32); MAX = 4.0

def patches(a, z, boxes):
    import json, struct
    b = open(w + '/set_raw.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; N = len(a)
    def acc(i):
        A = J['accessors'][i]; v = J['bufferViews'][A['bufferView']]; t = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}[A['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[A['type']]; o = v.get('byteOffset', 0) + A.get('byteOffset', 0); return np.frombuffer(B, t, A['count'] * k, o).reshape(-1, k)
    M = np.zeros((N, N), np.uint8)
    for nd in J['nodes']:
        if 'mesh' not in nd or not nd.get('name', '').startswith('SET'): continue
        T = np.array(nd.get('translation', [0, 0, 0])); S = np.array(nd.get('scale', [1, 1, 1]))
        for p in J['meshes'][nd['mesh']]['primitives']:
            if 'TEXCOORD_0' not in p['attributes']: continue
            P = acc(p['attributes']['POSITION']) * S + T; U = acc(p['attributes']['TEXCOORD_0']); I = acc(p['indices']).reshape(-1, 3)
            for t in I[(np.abs(P[I][:, :, 1] - z) < .012).all(1)]:
                A = np.c_[P[t][:, 0], -P[t][:, 2], np.ones(3)]
                if abs(np.linalg.det(A)) < 1e-7: continue
                X = np.linalg.solve(A, U[t]); tri = np.zeros_like(M); cv2.fillPoly(tri, [np.round(U[t] * N * 8).astype(np.int32)], 1, shift=3)
                for x0, y0, x1, y1 in boxes: q = np.array([[x0, y0, 1], [x1, y0, 1], [x1, y1, 1], [x0, y1, 1]]) @ X; m = np.zeros_like(M); cv2.fillPoly(m, [np.round(q * N * 8).astype(np.int32)], 1, shift=3); M |= m & tri
    print('patched', int(M.sum()), 'texels'); n, L, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(M, np.ones((3, 3), np.uint8)))
    for i in range(1, n):
        x, y, W, H = st[i][:4]; p = 40; x0, y0, x1, y1 = max(0, x - p), max(0, y - p), min(N, x + W + p), min(N, y + H + p); c = a[y0:y1, x0:x1, :3].copy(); m = (L[y0:y1, x0:x1] == i); k = (~m).astype(np.float32) * (c.max(2) > .02); f = c * k[..., None]; d = k.copy(); out = np.zeros_like(c); done = np.zeros_like(k)
        for r in (9, 21, 45, 91, 181, 361, 721):                                           # nearest light first, then wider and wider
            g = cv2.GaussianBlur(f, (0, 0), r / 3); q = cv2.GaussianBlur(d, (0, 0), r / 3); ok = (q > .02) & (done == 0); out[ok] = (g / np.maximum(q, 1e-6)[..., None])[ok]; done[ok] = 1
        out = cv2.GaussianBlur(np.where(m[..., None], out, c), (0, 0), 9); c[m] = out[m]; a[y0:y1, x0:x1, :3] = c
    return a
Z = [float(x) for x in sys.argv[3:]]
if Z: a = patches(a, Z[0], [Z[i:i + 4] for i in range(1, len(Z), 4)])
v = (np.clip(a / MAX, 0, 1) ** (1 / 2.4) * 255); v = cv2.bilateralFilter(v, 7, 12, 3.); v = np.clip(v + np.random.default_rng(1).uniform(-.5, .5, v.shape[:2])[..., None], 0, 255).round().astype(np.uint8)[..., ::-1]
for n, s in (('light', len(v)), ('light_small', 1536)): cv2.imwrite(f'{A}/{n}.webp', v if s == len(v) else cv2.resize(v, (s, s), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 90]); print(n, s, os.path.getsize(f'{A}/{n}.webp') // 1000, 'KB')
shutil.copy(w + '/env.hdr', f'{A}/env.hdr')
