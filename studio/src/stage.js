// The studio, the light in it, and the cameras. The room's light was baked in Blender with the host at the desk. The host and anything that moves are lit live with the same lamps, and the screens are live displays.
// Every Puppet Network studio page shares this file. What makes a show its own is in show.js
import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), b = (x, y, z) => V(x, z, -y)                                       // Blender's axes to the web's
export const phone = /iPhone|iPad|Android/i.test(navigator.userAgent) || (navigator.maxTouchPoints > 1 && /Mac/.test(navigator.userAgent))
{ const m = 'color = agxDefaultContrastApprox( color );', cc = THREE.ShaderChunk    // the Blender file uses AgX with medium high contrast
  cc.tonemapping_pars_fragment = cc.tonemapping_pars_fragment.replace(m, m + '\n color = pow(max(color, vec3(0.)), vec3(1.27)); float lk = dot(color, vec3(.2126, .7152, .0722)); color = max(vec3(0.), lk + 1.22 * (color - lk));') }
const NOISE = `
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p){return (vn(p)+.5*vn(p*2.03+7.1))/1.5;}`
const _m = new THREE.Matrix4()
/** Felt, corduroy and fur: fine grain in colour and surface that fades out before it can shimmer. sway: loose fur that trails behind the head. */
export function cloth(m, mesh, { scale = 46, bump = 1, mottle = .34, fuzz = .1, sway = null, root = .55 } = {}) {
  mesh.updateMatrix(); const loc = mesh.matrix.clone()
  m.onBeforeCompile = s => { s.uniforms.uLoc = { value: loc }; s.uniforms.uNm = { value: mesh.userData.nm = new THREE.Matrix3() }; if (sway) { s.uniforms.uSway = sway; s.uniforms.uLocInv = { value: loc.clone().invert() } }
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform mat4 uLoc;varying vec3 vObj;' + (sway ? 'uniform vec4 uSway;uniform mat4 uLocInv;' : '')).replace('#include <begin_vertex>', '#include <begin_vertex>\nvObj=(uLoc*vec4(position,1.)).xyz;' + (sway ? `float sw=smoothstep(${root.toFixed(2)},${(root + .5).toFixed(2)},length(vObj-vec3(0.,.35,0.)));vec3 sv=vObj+sw*(uSway.xyz+.012*vec3(sin(uSway.w*1.7+vObj.y*9.),sin(uSway.w*1.3+vObj.x*11.),cos(uSway.w*1.9+vObj.y*7.)));transformed=(uLocInv*vec4(sv,1.)).xyz;` : ''))
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vObj;uniform mat3 uNm;' + NOISE + 'float gn,fd;')
      .replace('#include <color_fragment>', `#include <color_fragment>\nvec3 q=vObj*${scale.toFixed(1)};fd=1.-smoothstep(.35,1.5,length(fwidth(q)));gn=fb(q);float big=fb(vObj*9.);diffuseColor.rgb*=1.+${mottle.toFixed(2)}*((gn-.5)*1.7*max(fd,.12)+(big-.5)*.5);`)
      .replace('#include <normal_fragment_maps>', bump ? `#include <normal_fragment_maps>\nif(fd>.01){vec3 o=vec3(.4,0,0);vec3 g=vec3(fb(q+o.xyy)-gn,fb(q+o.yxy)-gn,fb(q+o.yyx)-gn)*${(bump * 1.25).toFixed(2)};vec3 gv=uNm*g;normal=normalize(normal-fd*(gv-dot(gv,normal)*normal));}` : '#include <normal_fragment_maps>')
      .replace('#include <opaque_fragment>', `float rim=pow(1.-saturate(dot(normal,normalize(vViewPosition))),3.);outgoingLight+=diffuseColor.rgb*rim*${fuzz.toFixed(2)}*(reflectedLight.directDiffuse+reflectedLight.indirectDiffuse)*8.;\n#include <opaque_fragment>`) }
  mesh.onBeforeRender = (r, sc, cam) => { if (mesh.userData.nm) mesh.userData.nm.setFromMatrix4(_m.multiplyMatrices(cam.matrixWorldInverse, mesh.parent.matrixWorld)) }
  m.customProgramCacheKey = () => ['cloth', scale, bump, mottle, fuzz, !!sway, root].join(); return m
}
export const loader = () => { const l = new GLTFLoader(); l.setMeshoptDecoder(MeshoptDecoder); return l }
const fov = lens => 2 * Math.atan(18 / lens * 9 / 16) * 180 / Math.PI
/** A camera: where it is, what it looks at, the lens, and where it drifts to. Blender's axes. ease: 1 settles in, 2 a slow push */
export const C = (p, t, lens, p2 = p, t2 = t, o = {}) => ({ p: b(...p), t: b(...t), fov: fov(lens), p2: b(...p2), t2: b(...t2), ...o })
/** Blender's XYZ turn, in the web's axes. */
export const turn = ([x, y, z]) => { const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, 'ZYX')); return new THREE.Quaternion(q.x, q.z, -q.y, q.w) }
export async function buildStage(canvas, base, film, CFG) {
  const R = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: !!film }); R.toneMapping = THREE.AgXToneMapping; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap
  const scene = new THREE.Scene(); scene.background = new THREE.Color(...(CFG.background || [.002, .003, .006])); const tl = new THREE.TextureLoader()
  const [g, bake, plate, env, info] = await Promise.all([loader().loadAsync(base + 'assets/set.glb'), tl.loadAsync(base + `assets/light${phone ? '_small' : ''}.webp`), CFG.plate ? tl.loadAsync(base + 'assets/plate.webp') : null, new HDRLoader().loadAsync(base + 'assets/env.hdr'), fetch(base + 'assets/stage.json').then(r => r.json())])
  bake.flipY = false; bake.colorSpace = THREE.NoColorSpace; bake.anisotropy = 8; if (plate) { plate.colorSpace = THREE.SRGBColorSpace; plate.flipY = false; plate.anisotropy = 8 }
  env.mapping = THREE.EquirectangularReflectionMapping; const pm = new THREE.PMREMGenerator(R); scene.environment = pm.fromEquirectangular(env).texture; env.dispose(); pm.dispose()
  const U = { low: { value: 1 }, city: { value: new THREE.Vector3(1, 1, 1) } }, screens = {}, props = {}, parts = [], glow = [], live = {}; g.scene.traverse(o => o.isMesh && parts.push(o)); scene.add(g.scene); g.scene.updateMatrixWorld(true)
  const is = n => n && /^(SET|GLOW|CITYGLOW|PLATE|SCREEN|MAP|GLOBE|RECEIVER|STACK|WHISK|BOWL|PAN|EGGS|BELL)/.test(n.name)
  parts.forEach(o => { const src = o.material, root = is(o.parent) ? o.parent : o, top = root.name.match(/^(SCREEN_[A-Z]+|[A-Z]+)/)?.[0] || ''
    if (top === 'SET') { const m = o.material = new THREE.MeshStandardMaterial({ color: src.color, roughness: src.roughness, metalness: src.metalness, map: bake, emissive: src.emissive, emissiveIntensity: src.emissiveIntensity ?? 1 })
      m.onBeforeCompile = s => { s.uniforms.uLow = U.low; s.uniforms.uCity = U.city; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vFar;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvFar=step((modelMatrix*vec4(position,1.)).z,-4.);')
        s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uLow;uniform vec3 uCity;varying float vFar;').replace('#include <map_fragment>', 'vec3 baked=pow(texture2D(map,vMapUv).rgb,vec3(2.4))*4.0*mix(vec3(uLow),uCity,vFar);').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance*=mix(vec3(1.),uCity,vFar);').replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directDiffuse=baked;reflectedLight.indirectDiffuse=vec3(0.);reflectedLight.indirectSpecular*=uLow*(1.-.8*vFar);') } }
    else if (top === 'GLOW' || top === 'CITYGLOW') { const c = src.emissive.clone().multiplyScalar(src.emissiveIntensity || 1); o.material = new THREE.MeshBasicMaterial({ color: c }); glow.push({ m: o.material, c, name: src.name, far: top === 'CITYGLOW' }) }
    else if (top === 'PLATE') { o.material = new THREE.MeshBasicMaterial({ map: plate, transparent: true, toneMapped: false, color: CFG.plateTint || 0xdadada }); o.renderOrder = 2 }
    else if (top.startsWith('SCREEN')) { o.material = new THREE.MeshBasicMaterial({ color: 0x0b0d14, toneMapped: false }); screens[top.slice(7)] = o }
    else if (top === 'MAP') { o.material = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .82, envMapIntensity: .6 }); o.receiveShadow = true; live.MAP = o }
    else { const m = o.material = new THREE.MeshStandardMaterial({ color: src.color, roughness: src.roughness, metalness: src.metalness, emissive: src.emissive, emissiveIntensity: src.emissiveIntensity ?? 1 }); if (src.metalness > .6) m.envMapIntensity = 1.25; o.castShadow = o.receiveShadow = true; props[top] = root } })
  for (const k in props) { const o = props[k], p = info.pivots?.[k], c = p ? b(...p) : new THREE.Box3().setFromObject(o).getCenter(V()), G = new THREE.Group(); G.position.copy(c); scene.add(G); G.attach(o); G.userData.home = c.clone(); props[k] = G }
  if (props.WHISK && props.BOWL) props.BOWL.attach(props.WHISK)
  const lamps = []; let n = 0; for (const L of info.lamps) {
    if (L.type === 'POINT') { const l = new THREE.PointLight(new THREE.Color(...L.c), L.e / 42, 0, 2); l.position.copy(b(...L.p)); l.userData.E = l.intensity; scene.add(l); lamps.push(l); continue }
    const l = new THREE.SpotLight(new THREE.Color(...L.c), L.e / Math.PI, 0, 1.0, 1, 2), sh = n++ < 2 ? 2 - n + 1 : 0; l.position.copy(b(...L.p)); l.target.position.copy(b(L.p[0] + L.d[0] * 5, L.p[1] + L.d[1] * 5, L.p[2] + L.d[2] * 5)); scene.add(l, l.target)
    if (sh && (!phone || sh > 1)) { l.castShadow = true; l.shadow.mapSize.setScalar(phone ? 1024 : 2048); l.shadow.camera.near = 1; l.shadow.camera.far = 12; l.shadow.bias = -.0006; l.shadow.normalBias = .02; l.shadow.radius = 7 } l.userData.E = L.e / Math.PI; lamps.push(l) }
  const ct = CFG.table || { w: 4.4, d: .95, y: -.98, z: 1.0555 }, catcher = new THREE.Mesh(new THREE.PlaneGeometry(ct.w, ct.d), new THREE.ShadowMaterial({ opacity: ct.k ?? .3 })); catcher.rotation.x = -Math.PI / 2; catcher.position.copy(b(0, ct.y, ct.z)); catcher.receiveShadow = true; scene.add(catcher)
  const tex = {}, setScreen = (k, cv) => { const o = screens[k] || live[k]; if (!o) return; let t = tex[k]; if (!t) { t = tex[k] = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; o.material.map = t; o.material.color.set(CFG.screenTint || 0xe6e6e6); o.material.needsUpdate = true } t.needsUpdate = true }
  const cam = new THREE.PerspectiveCamera(30, 16 / 9, .2, 60), _p = V(), _t = V()
  /** s: {low 0..1, city [r,g,b], glow: (name, far) => multiplier} */
  function mood(s) { const k = 1 - .42 * (s.low || 0); U.low.value = k; if (s.city) U.city.value.set(...s.city); for (const l of lamps) l.intensity = l.userData.E * (.5 + .5 * k); scene.environmentIntensity = .9 * k; if (s.glow) for (const q of glow) { const f = s.glow(q.name, q.far); Array.isArray(f) ? q.m.color.setRGB(...f) : q.m.color.copy(q.c).multiplyScalar(f ?? 1) } }
  function aim(shot, t, w, h) { const c = CFG.cams[shot.cam] || CFG.cams.main, u = Math.min(1, Math.max(0, (t - shot.s) / Math.max(1.5, shot.e - shot.s))), e = c.ease === 1 ? 1 - (1 - u) ** 3 : c.ease === 2 ? u * u * (3 - 2 * u) : u; _p.copy(c.p).lerp(c.p2, e); _t.copy(c.t).lerp(c.t2, e); const j = c.still ? .25 : 1; _p.x += j * (.010 * Math.sin(t * .51) + .003 * Math.sin(t * 1.7)); _p.y += j * .007 * Math.sin(t * .73 + 1); cam.position.copy(_p); cam.up.set(0, 1, 0); if (c.down) cam.up.set(0, 0, -1); cam.lookAt(_t); cam.fov = c.fov; cam.aspect = w / h; cam.updateProjectionMatrix() }
  return { R, scene, cam, mood, setScreen, props, render(shot, t, w, h) { aim(shot, t, w, h); R.render(scene, cam) } }
}
