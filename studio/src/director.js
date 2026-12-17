// The vision mixer. Reads the script and cuts the show. Same segment, same cuts, every time. Which camera suits which graphic comes from show.js
const hash = s => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return (h >>> 0) / 4294967296 }
/** Which graphic is up at a moment: {name, p, at, mode} or null. */
export const panelAt = (seg, t) => { let r = null; for (const c of seg.cues) { if (c.s > t) break; if (c.do === 'show') { const [n, m] = c.arg.split(' '); r = { name: n, p: seg.panels[n], at: c.s, mode: m || 'wall' } } if (c.do === 'hide') r = null } return r }
/** D: { dense: types you read, route(type, mode, seg) -> camera or {cam, full}, solo: [[camera, share]...], style(seg) -> 'news' | 'story' | '', side: camera that shows host and screen } */
export function direct(seg, D) {
  const out = [], L = seg.lines.filter(l => l.who !== 'do'), me = D.id; let rank = -1, busy = false                     // busy: something's in the host's hands, so the camera stays wide enough to see it
  const cut = (s, cam, o = {}) => { if (cam && typeof cam === 'object') { o = { ...cam, ...o }; cam = cam.cam } if (busy && cam === 'close') cam = 'main'; s = Math.max(0, +s.toFixed(2)); const p = out.at(-1), pri = o.pri || 0; if (p && s - p.s < (pri > 1 ? .6 : 1.5)) { if (pri >= rank) out.pop(); else return } else if (p && p.cam === cam && !!p.full === !!o.full && pri < 1) return; out.push({ s, cam, ...o }); rank = pri }
  if (seg.kind === 'opening') return [{ s: 0, e: seg.drop, cam: 'wide', full: 'opening' }, { s: seg.drop, e: seg.drop + 3.4, cam: 'wide', full: 'logo' }, { s: seg.drop + 3.4, e: seg.dur, cam: 'push', full: 'ending' }]
  const style = D.style?.(seg) || '', hot = style === 'news', story = style === 'story'; if (seg.lead > 1) cut(0, 'wide', { full: 'card' }); cut(Math.max(0, seg.lead - .25), hot || seg.grave ? 'host' : seg.kind === 'welcome' ? 'push' : story ? 'story' : 'main', { pri: 1 })
  const E = [...L.map((l, i) => ({ at: l.s, l, i })), ...seg.cues.map(c => ({ at: c.s, c }))].sort((a, b) => a.at - b.at), SOLO = story ? D.solo.map(([c, n]) => [c === 'main' ? 'story' : c, n]) : D.solo; let prev = '', P = null, seen = 0, held = null
  const solo = r => { for (const [c, n] of SOLO) { if (r < n) return c; r -= n } return 'host' }, side = () => D.side || 'over'
  for (const e of E) {
    if (e.c) { const c = e.c, r = hash(seg.id + c.s.toFixed(1))
      if (c.do === 'show') { P = panelAt(seg, c.s + .01); seen = c.s; const full = P.mode === 'full'; if (full) { const n = L.find(l => l.s >= c.s - .05); cut(c.s, side(), { full: 'panel', pri: 2 }); const q = n ? Math.min(Math.max(n.e - c.s, 3.4), D.linger?.(P.p.type) || 7) : 4; if (!D.dense[P.p.type]) cut(c.s + q, D.after?.(P.p.type) || 'host', { pri: 1 }) } else cut(c.s, D.route(P.p.type, P.mode, seg), { pri: 2 }) }
      else if (c.do === 'hide') { P = null; if (out.at(-1).full === 'panel' || D.screens[out.at(-1).cam]) cut(c.s + .05, r < .6 ? 'host' : 'main', { pri: 1 }) }
      else if (c.do === 'cam') { cut(c.s, c.arg, { pri: 2 }); held = c.arg === 'auto' ? null : c.s }
      else if (c.do === 'prop' && (busy = !!D.hands?.(c.arg), D.prop?.(c.arg))) cut(c.s + .1, D.prop(c.arg), { pri: 2 })
      else if (c.do === 'beat' && +c.arg >= .9 && P?.mode !== 'full') cut(Math.max(out.at(-1).s + 1.5, c.s + .04), +c.arg >= 1.1 ? 'close' : 'host', { pri: 1 })
      prev = c.do; continue }
    const l = e.l, r = hash(seg.id + e.i), d = l.e - l.s, at = l.s - .12, last = out.at(-1); if (l.who !== me) continue
    if (hot || seg.grave) { if (!P) cut(at, r < .5 ? 'close' : 'host', {}); prev = 'line'; continue }
    if (P && D.act?.(l.act) && P.mode !== 'full') { cut(at, D.act(l.act), { pri: 1 }); prev = 'line'; continue }
    if (P && l.look !== 'cam' && P.mode !== 'full') { const up = l.s - seen; if (D.dense[P.p.type] && up > 1.2) cut(at, side(), { full: 'panel', pri: last.full === 'panel' ? 0 : 1 }); else if (up > 3.5 && !last.full) cut(at, r < .5 ? side() : D.route(P.p.type, P.mode, seg)); prev = 'line'; continue }
    if (last.full === 'panel' && P?.mode === 'full' && at < last.s + 3) { prev = 'line'; continue }
    const A = D.act?.(l.act); if (A) cut(at, A, { pri: 1 }); else if (l.mood === 'whisper') cut(at, 'close', { pri: 1 }); else if (P && D.dense[P.p.type]) cut(at, side(), { pri: 1 }); else if (last.full || D.screens[last.cam]) cut(at, P ? side() : 'host', { pri: 1 }); else if (last.cam === 'close' && d < 4 && prev === 'beat' && l.mood !== 'excited') { prev = 'line'; continue } else if (prev !== 'line' || hash(e.i + seg.id) < .42) cut(at, l.mood === 'disbelief' && r < .4 ? 'slow' : solo(r))
    if (d > 6.5 && out.at(-1).s < l.s + d * .5 - 1.5) cut(l.s + d * .55, out.at(-1).cam === 'host' ? (story ? 'story' : 'main') : 'host'); prev = 'line' }
  return out.map((s, i) => ({ ...s, e: out[i + 1]?.s ?? seg.dur }))
}
export const shotAt = (S, t) => { let a = S[0]; for (const s of S) if (s.s <= t) a = s; return a }
