// The same model as src/straw/model.py. tests/test_straw.py checks that both give the same answers.
export const PLANS = ['direct', 'open', 'covered', 'mix']
const imul = Math.imul, hyp = (x, y) => Math.sqrt(x * x + y * y), { floor, ceil, min } = Math
const rng = s => { s >>>= 0; return () => { s = s + 0x6D2B79F5 >>> 0; let t = imul(s ^ s >>> 15, s | 1); t = (t ^ t + imul(t ^ t >>> 7, t | 61)) >>> 0; return ((t ^ t >>> 14) >>> 0) / 4294967296 } }
const best = (n, f) => { let b = 0, v = f(0); for (let i = 1; i < n; i++) { const w = f(i); if (w < v) { v = w; b = i } } return b }
export function land(c) { const u = rng(12), out = [], h = c.region / 2; while (out.length < c.villages) { const x = (u() * 2 - 1) * h, y = (u() * 2 - 1) * h; if (hyp(x, y) > 7 && out.every(v => hyp(x - v.x, y - v.y) > 6)) out.push({ x, y }) } return out }
export function season(c, year) { const u = rng(year * 6151 + 9), [a, b] = c.straw, v = land(c).map(p => ({ ...p, tonnes: a + (b - a) * u(), start: floor(u() * c.harvest) })); return [v, Array.from({ length: c.harvest + c.window }, () => u() < c.rain_in_harvest)] }
export function place(c, n = c.depots) {
  const v = land(c), d0 = [v[best(v.length, i => hyp(v[i].x, v[i].y))]]; while (d0.length < n) d0.push(v[best(v.length, i => -Math.min(...d0.map(q => hyp(v[i].x - q.x, v[i].y - q.y))))]); let d = d0.map(p => [p.x, p.y])
  for (let k = 0; k < 40; k++) { const g = d.map(() => []); for (const p of v) g[best(n, i => hyp(p.x - d[i][0], p.y - d[i][1]))].push(p); d = g.map((q, i) => q.length ? [q.reduce((s, p) => s + p.x, 0) / q.length, q.reduce((s, p) => s + p.y, 0) / q.length] : d[i]) } return d
}
const trip = (c, a, b) => 2 * hyp(a[0] - b[0], a[1] - b[1]) * c.winding / c.speed + c.turn
export function run(c, year, plan, depots, log) {
  const [v, rain] = season(c, year), direct = plan === 'direct', cover = plan === 'covered' || plan === 'mix', mill = plan === 'mix' ? c.mill : 0, spots = direct ? [[0, 0]] : depots ?? place(c), left = v.map(p => p.tonnes)
  let stock = spots.map(() => 0), store = 0, bought = 0, lost = 0, hours = 0, touched = 0, fed = 0, milled = 0
  const way = v.map(p => { const i = best(spots.length, k => trip(c, [p.x, p.y], spots[k])); return [trip(c, [p.x, p.y], spots[i]), i] }), order = v.map((_, i) => i).sort((a, b) => way[a][0] - way[b][0]), home = spots.map(s => trip(c, s, [0, 0])), near = spots.map((_, i) => i).sort((a, b) => home[a] - home[b]), want = (c.need - mill) * 365 * c.spare
  for (let day = 0; day < 365; day++) {
    let free = c.trucks * c.hours; const moves = []
    if (!direct) for (const i of near) while (store < c.buffer * c.need && stock[i] > 0 && free >= home[i]) { const q = min(c.load, stock[i]); stock[i] -= q; store += q; touched += q; free -= home[i]; hours += home[i]; moves.push([-1, i]) }
    if (day < rain.length && !rain[day]) for (const i of order) if (v[i].start <= day && day < v[i].start + c.window && left[i] > 0 && bought < want) { const [h, k] = way[i], n = min(floor(free / h), ceil(left[i] / c.load)); if (n) { const q = min(left[i], n * c.load); left[i] -= q; bought += q; touched += q; free -= n * h; hours += n * h; if (direct) store += q; else stock[k] += q; moves.push([i, k]) } }
    const wet = c.monsoon[0] <= day && day < c.monsoon[1], rate = c.loss[(cover ? 'covered' : 'open') + (wet ? '_wet' : '')]; lost += (stock.reduce((s, q) => s + q, 0) + store) * rate; stock = stock.map(s => s * (1 - rate)); store *= 1 - rate
    const use = min(store, c.need - mill); store -= use; fed += use + mill; milled += mill; log?.push({ stock: [...stock], store, left: [...left], moves, fed: use + mill, wet: wet || !!rain[day], fedSum: fed })
  }
  const k = c.cost, cost = bought * k.straw + hours * k.truck_hour + touched * k.touch + milled * k.mill + (cover ? bought * k.cover : 0) + (direct ? 0 : spots.length * k.depot)
  return { days: fed / c.need, cost: cost / fed, bought, lost }
}
export function average(c, plan, depots) { const r = Array.from({ length: c.years }, (_, y) => run(c, y + 1, plan, depots)), m = k => r.reduce((s, x) => s + x[k], 0) / r.length; return { days: m('days'), cost: m('cost'), bought: m('bought'), lost: m('lost'), worst: Math.min(...r.map(x => x.days)) } }
