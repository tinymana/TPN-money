// The tape: real numbers, each with where it came from and the day it's for. It runs along the bottom and never invents a move.
const D = { groups: [], charts: [], sample: false }; let t0 = 0, strip = null, W = 0, key = ''
export const data = D
export const feedTicker = d => { if (d?.groups) D.groups = d.groups; if (d?.charts) D.charts = d.charts; D.sample = !!d?.sample }, tickerReset = s => { t0 = s || 0 }
const UP = '#4fd08a', DN = '#ff7d6b', GOLD = '#e6bd62', F = '"Barlow Condensed"'
function build(H) {
  const L = [], c = document.createElement('canvas'), g = c.getContext('2d'); let x = 40; const put = (s, col, z, w, gap = 14) => { L.push([s, col, z, w, x]); g.font = `${w} ${z}px ${F}`; x += g.measureText(s).width + gap }
  for (const G of D.groups) { L.push(['◆', GOLD, 20, 700, x]); x += 34; put(G.name.toUpperCase(), GOLD, 34, 700, 26); for (const i of G.items) { put(i.s, '#cfd8cf', 34, 500, 12); put(i.v, '#ffffff', 38, 700, 12); if (i.c != null) put(`${i.c > 0 ? '▲' : i.c < 0 ? '▼' : '●'} ${i.ct}`, i.c > 0 ? (i.inv ? DN : UP) : i.c < 0 ? (i.inv ? UP : DN) : '#b9b9a8', 32, 700, 12); put(i.d, '#93a399', 25, 500, 46) } x += 26 }
  W = Math.max(1, Math.ceil(x)); const tiles = []; for (let a = 0; a < W; a += 4096) { const k = document.createElement('canvas'); k.width = Math.min(4096, W - a); k.height = H; const q = k.getContext('2d'); q.textBaseline = 'middle'; for (const [s, col, z, w, X] of L) { if (X > a + 4096 || X + 900 < a) continue; q.font = `${w} ${z}px ${F}`; q.fillStyle = col; q.fillText(s, X - a, H * .54) } tiles.push([a, k]) } strip = tiles }
export function ticker(now) {
  const cv = document.getElementById('tick'); if (!cv) return; const g = cv.getContext('2d'), w = cv.width, H = cv.height, k = JSON.stringify(D.groups); if (k !== key) { key = k; build(H) }
  const G = g.createLinearGradient(0, 0, 0, H); G.addColorStop(0, '#0c231b'); G.addColorStop(1, '#04100c'); g.fillStyle = G; g.fillRect(0, 0, w, H); const B = g.createLinearGradient(0, 0, 0, 7); B.addColorStop(0, '#fff0c0'); B.addColorStop(1, '#8a5f1c'); g.fillStyle = B; g.fillRect(0, 0, w, 6)
  if (!strip || W < 60) return; const s = ((now / 1000 - t0) * 120) % W; for (let o = -s; o < w; o += W) for (const [a, t] of strip) if (o + a < w && o + a + t.width > 0) g.drawImage(t, Math.round(o + a), 0)
}
