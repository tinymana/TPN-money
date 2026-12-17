// Shrinks the raw Blender exports for the web: thins the fur a little, then quantizes and compresses.   node tools/pack_models.mjs <work dir>
import { NodeIO } from '@gltf-transform/core'
import { EXTMeshoptCompression, KHRMeshQuantization, KHRMaterialsEmissiveStrength } from '@gltf-transform/extensions'
import { weld, simplifyPrimitive, quantize, reorder, dedup, prune } from '@gltf-transform/functions'
import { MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer'
import fs from 'node:fs'
const W = process.argv[2] || 'work', A = 'studio/assets/'; await MeshoptEncoder.ready; await MeshoptSimplifier.ready
const io = new NodeIO().registerExtensions([EXTMeshoptCompression, KHRMeshQuantization, KHRMaterialsEmissiveStrength]).registerDependencies({ 'meshopt.encoder': MeshoptEncoder })
const KEEP = { hair: [.18, .06], lid: [1, 0], GLOBE: [.5, .002], STACK: [.6, .002], BOWL: [.6, .002], RECEIVER: [.6, .002] }
async function pack(src, dst, bits) {
  if (!fs.existsSync(src)) return console.log('skipped', src)
  const d = await io.read(src); await d.transform(dedup(), weld())
  for (const n of d.getRoot().listNodes()) { const m = n.getMesh(), k = KEEP[n.getName().split('~')[0]] || (n.getName().startsWith('body~') ? [.45, .008] : null); if (m && k) for (const p of m.listPrimitives()) if (!p.listTargets().length && p.getIndices().getCount() > 2400) simplifyPrimitive(p, { simplifier: MeshoptSimplifier, ratio: k[0], error: k[1] }) }
  let tri = 0; for (const m of d.getRoot().listMeshes()) for (const p of m.listPrimitives()) tri += p.getIndices().getCount() / 3
  await d.transform(prune({ keepAttributes: true, keepLeaves: true }), reorder({ encoder: MeshoptEncoder }), quantize({ quantizePosition: bits, quantizeNormal: 10, quantizeTexcoord: 16 }))
  d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE })
  await io.write(dst, d); console.log(dst, Math.round(tri), 'triangles', (fs.statSync(dst).size / 1e6).toFixed(2), 'MB', d.getRoot().listMeshes().flatMap(m => m.listPrimitives().map(p => p.listTargets().length)).filter(Boolean).join(), 'blink shapes')
}
const O = process.argv[3] || A; await pack(`${W}/host_raw.glb`, O + 'host.glb', 14); await pack(`${W}/set_raw.glb`, O + 'set.glb', 16)
