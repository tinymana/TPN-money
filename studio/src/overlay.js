// Everything drawn over the picture: the opening, title cards, full-screen graphics, straps and captions. The look comes from show.js.
import { drawPanel, logo, clamp, ss, out3, hash, text, block, theme } from './panels.js'; import { panelAt } from './director.js'; import { SHOW } from './show.js'
const $ = id => document.getElementById(id), esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), last = {}, set = (id, html) => { if (last[id] !== html) { last[id] = html; $(id).innerHTML = html } }
function pages(t) { if (t.length < 84) return [t]; const n = Math.ceil(t.length / 78), want = t.length / n, out = []; let r = t; while (out.length < n - 1 && r.length > want * 1.15) { let b = -1, sc = 1e9; for (let i = 18; i < r.length - 12; i++) if (r[i] === ' ') { const v = Math.abs(i - want) - (/[.?!]/.test(r[i - 1]) ? 34 : /[,;:]/.test(r[i - 1]) ? 18 : 0); if (v < sc) { sc = v; b = i } } out.push(r.slice(0, b)); r = r.slice(b + 1) } return [...out, r] }
const show = (id, k) => { const e = $(id); e.style.opacity = k > .01 ? Math.min(1, k * 1.6) : 0; e.style.transform = `translateX(${(1 - k) * -6}cqw)` }, inout = (t, a, b, i = .45, o = .35) => out3((t - a) / i) * (1 - ss(b - o, b, t))
export function drawLogo(x, w, h, k, sc = .62, y = .46) { const L = logo(), H0 = w * sc * L.height / L.width, q = Math.min(1, h * .78 / H0), W = w * sc * q * (1.12 - .12 * out3(k)), H = W * L.height / L.width; x.globalAlpha = clamp(k * 2.4); x.drawImage(L, (w - W) / 2, h * y - H / 2, W, H); x.globalAlpha = 1 }
/** A card beside the host, for sets with no screen on the wall. SHOW.inset: {x, y, w, h, frame(g, x, y, w, h, u)} in parts of the picture */
const IN = { cv: null, k: '', at: 0 }
function inset(seg, t, c, x, w, h) {
  const I = SHOW.inset; let P = null; for (const e of seg.cues) { if (e.s > t) break; if (e.do === 'show') { const [n, m] = e.arg.split(' '); P = m === 'full' && !I.always?.(seg.panels[n]) ? null : { name: n, p: seg.panels[n], at: e.s, off: 1e9 } } if (e.do === 'hide' && P) P.off = Math.min(P.off, e.s) }
  if (!P || !P.p || t > P.off + .4) return false; const u = out3((t - P.at) / .55) * (1 - ss(P.off, P.off + .35, t)), B = I.size?.(P.p) || I, W = Math.round(w * B.w), H = Math.round(h * B.h), X = w * B.x, Y = h * B.y; IN.cv ??= document.createElement('canvas'); const key = seg.id + P.name + P.at + W, age = t - P.at
  if (IN.k !== key || Math.abs(c.now - IN.at) > (age < 3 ? 30 : 100)) { if (IN.cv.width !== W || IN.cv.height !== H) { IN.cv.width = W; IN.cv.height = H } drawPanel(IN.cv.getContext('2d'), W, H, P.p, age - .25, { now: c.now, seg, at: t, inset: true }); IN.k = key; IN.at = c.now }
  x.save(); x.translate(X + W / 2 - (1 - u) * (X + W * 1.15), Y + H / 2); x.rotate((I.rot ?? -.012) * 1 - (1 - u) * .10); I.frame?.(x, -W / 2, -H / 2, W, H, P.p); x.drawImage(IN.cv, -W / 2, -H / 2); I.over?.(x, -W / 2, -H / 2, W, H, P.p); x.restore(); return true
}
/** c: {shot, captions, sample, graphics, now} */
export function overlay(seg, t, c) {
  const { shot } = c, T = theme(), L = seg.lines, l = L.find(l => l.who !== 'do' && t >= l.s - .04 && t < l.e + .18), q = t - shot.s, fx = $('fx'), x = fx.getContext('2d'), w = fx.width, h = fx.height, full = shot.full, op = /opening|logo|ending/.test(full || ''), bump = seg.kind === 'bumper', title = seg.lead > 2 && t < seg.lead + .5 && !op && !bump, P = panelAt(seg, t), gfx = c.graphics !== false && full === 'panel' && P, H = h * (SHOW.area || 1)
  const side = SHOW.inset && c.graphics !== false && !(bump || title || op || gfx) && (P || fx.side); const need = bump || title || op || gfx || side; if (need || fx.dirty) { x.clearRect(0, 0, w, h); fx.dirty = need; fx.style.visibility = need ? 'visible' : 'hidden' }
  if (bump) SHOW.bumper(x, w, h, t, seg, { drawLogo, sample: c.sample })
  else if (op) { if (full === 'opening') SHOW.opening(x, w, h, t, seg, { drawLogo }); else if (full === 'logo') { T.backdrop(x, w, h, t + 2); drawLogo(x, w, h, q / .5, .60, .5); x.globalAlpha = Math.max(0, .9 - q * 1.8); x.fillStyle = T.flash || '#fff'; x.fillRect(0, 0, w, h); x.globalAlpha = 1 } else if (q < .9) T.wipe(x, w, h, .5 + q / .9 * .5) }
  else if (title) { const a = seg.lead - .35; if (t < a) T.card(x, w, h, t, seg.name || seg.title, seg.name && seg.title !== seg.name ? seg.title : SHOW.sub[seg.kind] || '', seg); else T.wipe(x, w, h, .5 + (t - a) / .85 * .5) }
  else if (gfx) { x.save(); x.beginPath(); x.rect(0, 0, w, H); x.clip(); drawPanel(x, w, H, P.p, t - P.at, { full: true, now: c.now, line: l, seg, at: t }); if (q < .5 && shot.s <= P.at + .1) T.cutIn?.(x, w, H, q / .5); x.restore(); x.globalAlpha = 1 }
  else if (side) fx.side = inset(seg, t, c, x, w, h)
  const clean = !title && !op && !bump, s1 = seg._id ??= seg.kind === 'welcome' ? seg.lead + 1 : hash(seg.id) < .5 ? seg.lead + 1.6 : 1e9, ik = clean && !gfx && !seg.grave ? inout(t, s1, s1 + 5.2) : 0; set('l3', `<b>${esc(SHOW.host_name)}</b><span>${esc(SHOW.jobs[Math.floor(hash(seg.id) * SHOW.jobs.length)])}</span>`); show('l3', ik)
  const tag = clean ? SHOW.tag?.(seg, t, l, P) : null; if (tag) { $('tag').className = 'plate ' + (tag.cls || ''); set('tag', tag.html) } const tk = tag ? 1 : 0; $('tag').style.opacity = tk
  const sk = clean && !gfx && SHOW.strap ? SHOW.strap(seg, t, l, P) : null; if (sk) set('strap', sk.html); show('strap', sk ? inout(t, sk.a, sk.b) : 0)
  let cap = ''; if (l && c.captions && !title) { const p = pages(l.text), tot = l.text.length; let a = l.s, v = p.at(-1); for (const y of p) { a += (l.e - l.s) * y.length / tot; if (t < a) { v = y; break } } cap = `<span>${esc(v)}</span>` } set('cap', cap); $('cap').style.bottom = sk ? '22%' : ik > .3 ? '22%' : gfx && SHOW.capUp?.(P.p) ? '18%' : ''
  $('bug').style.opacity = op || title || bump || gfx && SHOW.hideBug?.(P.p) ? 0 : 1; $('bug').className = gfx ? 'up' : ''; $('sample').hidden = !c.sample
}
export { ticker, feedTicker, tickerReset } from './ticker.js'
