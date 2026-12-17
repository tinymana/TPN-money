// The host: joints, eyelids, and arms that reach for real places. One rig for every Puppet Network host made from the same Blender kit. host.json has the measurements.
import * as THREE from 'three'
import { loader, cloth, V, b, turn } from './stage.js'
const Q = () => new THREE.Quaternion(), clamp = (x, a = 0, z = 1) => Math.min(z, Math.max(a, x))
const FELT = { scale: 115, bump: .85, mottle: .4, fuzz: .05 }, WEAVE = { scale: 130, bump: .6, mottle: .3, fuzz: .06 }, YARN = { scale: 110, bump: .9, mottle: .5, fuzz: .10 }
/** CFG.cloth: material name -> felt | weave | yarn. Anything else is drawn as it is in Blender. */
export async function loadHost(base, CFG) {
  const [g, I] = await Promise.all([loader().loadAsync(base + 'assets/host.glb'), fetch(base + 'assets/host.json').then(r => r.json())]), J = {}, lids = { L: [], R: [] }, root = g.scene; root.traverse(o => { const m = /^J_(\w+)$/.exec(o.name.trim()); if (m) J[m[1]] = o }); const [RX, RZ, RY] = I.eye
  root.traverse(o => { if (!o.isMesh) return; const nm = o.name.includes('~') ? o.name : o.parent.name, [kind, mat] = nm.split('~'), src = o.material, m = new THREE.MeshStandardMaterial({ color: src.color, roughness: src.roughness ?? .7, metalness: src.metalness ?? 0, side: kind === 'nap' || mat === 'Inside' || kind === 'hair' ? 2 : 0 }); if (kind === 'lid') lids[nm.slice(-1)].push(o)
    if (mat === 'Catchlight') { o.material = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.6, 1.6) }); return }
    if (mat === 'Porcelain') m.roughness = .34; if (mat === 'Inside') { o.material = new THREE.MeshBasicMaterial({ color: new THREE.Color(.010, .0016, .004), side: 2 }); o.frustumCulled = false; return } if (mat === 'Pupil') { m.roughness = .14; m.metalness = 0 }
    const c = CFG.cloth[mat] || (kind === 'nap' ? 'felt' : ''); if (c) { m.roughness = 1; m.envMapIntensity = .45; cloth(m, o, c === 'felt' ? FELT : c === 'yarn' ? YARN : WEAVE) } o.material = m; o.castShadow = kind === 'body'; o.receiveShadow = true; o.frustumCulled = false })
  // the angle of the eyelids, so a friendly face rests friendly
  if (CFG.lidRoll) for (const s of ['L', 'R']) for (const l of new Set(lids[s].map(o => o.name.includes('~') ? o : o.parent))) { const r = Q().setFromAxisAngle(V(0, 0, 1), (s === 'L' ? 1 : -1) * CFG.lidRoll); l.position.applyQuaternion(r); l.quaternion.premultiply(r) }
  root.updateMatrixWorld(true)
  const pos = o => o.getWorldPosition(V()), keep = n => J[n] && ({ o: J[n], p: J[n].position.clone(), q: J[n].quaternion.clone() }), B = keep('Body'), H = keep('Head'), Jw = keep('Jaw'), arm = {}, S = {}, sp0 = pos(J.Body)
  for (const s of ['L', 'R']) { S[s] = { lid: keep('Lid_' + s), pup: keep('Pupil_' + s), brow: keep('Brow_' + s) }; const A = J['Shoulder_' + s], E = J['Elbow_' + s], W = J['Wrist_' + s], a = arm[s] = { S: A, E, W, s0: pos(A), e0: pos(E), b0: pos(W), rq: Q() }; a.w0 = a.b0.clone(); a.l1 = a.s0.distanceTo(a.e0); a.l2 = a.e0.distanceTo(a.b0); const r = I.rest?.[s]; if (r) { a.rq.copy(turn(r)); a.w0.sub(a.e0).applyQuaternion(a.rq).add(a.e0) } const z = CFG.rest?.[s]; if (z) a.w0.copy(b(...z.p)), z.q && a.rq.premultiply(turn(z.q)) }
  const kids = {}; for (const s of ['L', 'R']) kids[s] = J['Wrist_' + s].children.filter(c => !/^J_/.test(c.name.trim())); const held = {}; for (const n of ['Coin', 'Phone', 'Spatula', 'Pan', 'Mishap']) if (J[n]) { held[n.toLowerCase()] = J[n]; J[n].visible = false } const poses = I.pose || {}
  const braid = J.Braid && (() => { const o = J.Braid, box = new THREE.Box3().setFromObject(o), top = pos(o); return { o, p: o.position.clone(), top, d: V(top.x * .86, box.min.y, box.max.z * .8).sub(top), inHead: J.Head.worldToLocal(top.clone()) } })()
  const bq = Q(), T = V(), Sh = V(), d = V(), n = V(), E0 = V(), u = V(), v = V(), q1 = Q(), q2 = Q(), q3 = Q(), t1 = Q(), eu = new THREE.Euler(), N = V(0, 0, 1), pc = V(0, 0, RZ), ID = Q(), rot = (k, x, y, z) => k.o.quaternion.copy(k.q).multiply(t1.setFromEuler(eu.set(x, y, z, 'YXZ')))
  function reach(s, h) { // hands stay on the table while the body leans; with weight they go to a real point
    const a = arm[s], sg = s === 'L' ? -1 : 1, w = h.w || 0; T.copy(a.w0); if (h.t) T.lerp(h.t, w); Sh.copy(a.s0).sub(sp0).applyQuaternion(bq).add(sp0); Sh.y += J.Body.position.y - B.p.y
    d.subVectors(T, Sh); let L = d.length(); const mx = (a.l1 + a.l2) * .985; if (L > mx) { T.copy(Sh).addScaledVector(d, mx / L); L = mx } d.normalize(); const c = clamp((a.l1 * a.l1 + L * L - a.l2 * a.l2) / (2 * a.l1 * L), -1, 1), sn = Math.sqrt(1 - c * c)
    n.subVectors(a.e0, a.s0).applyQuaternion(bq); n.x += sg * (h.out || 0) * w; n.addScaledVector(d, -n.dot(d)).normalize(); E0.copy(Sh).addScaledVector(d, a.l1 * c).addScaledVector(n, a.l1 * sn)
    q1.setFromUnitVectors(u.subVectors(a.e0, a.s0).normalize(), v.subVectors(E0, Sh).normalize()); q2.setFromUnitVectors(u.subVectors(a.b0, a.e0).normalize(), v.subVectors(T, E0).normalize()); q3.copy(a.rq); if (h.q) { const q = h.abs ? h.q : Q().copy(h.q).multiply(a.rq); q3.slerp(q, w) }
    a.S.quaternion.copy(t1.copy(bq).invert().multiply(q1)); a.E.quaternion.copy(t1.copy(q1).invert().multiply(q2)); a.W.quaternion.copy(t1.copy(q2).invert().multiply(q3)) }
  /** p.hold: names of the things in hand right now: coin, phone, spatula, pan, mishap */
  function pose(p, t = 0) {
    bq.setFromEuler(eu.set(p.lean, p.twist, p.sway, 'YXZ')); B.o.quaternion.copy(bq); B.o.position.copy(B.p); B.o.position.y += p.breathe || 0
    rot(H, p.nod, p.yaw, p.roll); H.o.position.copy(H.p); H.o.position.y += p.bob || 0; H.o.position.z += p.crane || 0; rot(Jw, I.jaw[1] * p.jaw, 0, 0); Jw.o.position.copy(Jw.p); Jw.o.position.z += I.jaw[2] * p.jaw        // the same travel as the Talk control in Blender
    for (const s of ['L', 'R']) { const k = S[s], gx = clamp(p.gx, -1, 1) * RX * .40, gy = clamp(p.gy, -1, 1) * RY * .36, dz = RZ * Math.sqrt(Math.max(.1, 1 - (gx / RX) ** 2 - (gy / RY) ** 2)), sg = s === 'L' ? 1 : -1; u.set(gx / RX ** 2, gy / RY ** 2, dz / RZ ** 2).normalize(); q1.setFromUnitVectors(N, u); q1.slerp(ID, .35); k.pup.o.quaternion.copy(k.pup.q).multiply(q1); v.copy(pc).applyQuaternion(q1); u.set(gx, gy, dz).sub(v).applyQuaternion(k.pup.q); k.pup.o.position.copy(k.pup.p).add(u)
      // ten blink shapes, each one up as the next goes down, exactly as the Blender file's drivers do it. Or a hinged lid. Below zero opens them a little wider than rest
      const bk = clamp(Math.max(p.lid, 0) + (1 - clamp(p.lid)) * (p.squint * .30 - p.wide * .12 + (s === 'L' ? p.lidL || 0 : p.lidR || 0)), -.14, 1); if (I.hinge) k.lid.o.quaternion.copy(k.lid.q).multiply(t1.setFromEuler(eu.set(I.hinge[0] + I.hinge[1] * Math.max(0, bk) + bk * (bk < 0 ? .6 : 0), 0, 0))); else for (const l of lids[s]) { const M = l.morphTargetInfluences; for (let i = 1; i <= M.length; i++) M[i - 1] = Math.max(0, 1 - Math.abs(10 * bk - i)); if (bk < 0) M[0] = bk * 4 } k.pup.o.visible = bk < .93
      const bw = s === 'L' ? p.browL : p.browR; k.brow.o.position.copy(k.brow.p); k.brow.o.position.y += bw * .045 - Math.max(0, bk) * .025; k.brow.o.position.z += Math.max(0, bw) * .010; rot(k.brow, 0, 0, sg * p.tilt * .28) }
    const on = p.hold || {}; for (const n in held) held[n].visible = !!on[n]; for (const s of ['L', 'R']) { const swap = Object.keys(poses).some(n => poses[n].side === s && on[n]); for (const c of kids[s]) c.visible = !swap }
    root.updateMatrixWorld(true); for (const s of ['L', 'R']) reach(s, p.hands[s])
    if (braid) { const z = braid; u.copy(z.inHead); J.Head.localToWorld(u); v.copy(z.top).add(z.d).sub(u); const L0 = z.d.length(), L = v.length(); z.o.parent.updateWorldMatrix(true, false); z.o.position.copy(z.o.parent.worldToLocal(d.copy(u))); q1.setFromUnitVectors(n.copy(z.d).normalize(), v.normalize()); z.o.quaternion.copy(t1.copy(bq).invert().multiply(q1)); z.o.scale.setScalar(1); z.o.scale.y = clamp(L / L0, .8, 1.2) }
    root.updateMatrixWorld(true) }
  return { root, J, arm, pose, held, poses, info: I }
}
