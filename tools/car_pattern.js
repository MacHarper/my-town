// Finds the town cars' driving pattern: steady speeds and starting places so no two cars ever come close (Mac, Dec 18, 2026).
// Paste into the browser's console on the town map (or run it there); it returns the PATTERN line for index.html. No stopping is ever needed.
(() => {
  const T = 14, N = 280, dt = T / N;                 // seconds the whole pattern takes; moments checked
  const laps = [1, 1, 1, 1, 2, 1, 2];                 // turns each car takes in that time (ring, ring, then the roads through town, roundabout twice)
  const speeds = [225, 235, 245, 215, 255];           // for the cars passing through
  const S = CAR_SCALE, R = ROUTES.map((_, i) => { const p = document.getElementById('route' + i), L = p.getTotalLength(), n = Math.ceil(L / 2);
    const a = p.getPointAtLength(0), b = p.getPointAtLength(L);
    return { L, loop: Math.hypot(a.x - b.x, a.y - b.y) < 5, P: Array.from({ length: n + 1 }, (_, k) => p.getPointAtLength(L * k / n)), n }; });
  const at = (r, d) => { const g = k => r.P[Math.max(0, Math.min(r.n, Math.round(k / r.L * r.n)))], w = k => r.loop ? (k + r.L) % r.L : k, p = g(d), q = g(w(d + 5)), o = g(w(d - 5)); const a = Math.atan2(q.y - o.y, q.x - o.x); return [p.x, p.y, Math.cos(a), Math.sin(a)]; };
  const poses = (i, v) => Array.from({ length: N }, (_, k) => { const r = R[i], u = (k * laps[i] / N) % 1, d = r.loop ? u * r.L : u * T / laps[i] * v; return d > r.L ? null : at(r, d); });
  // space between two cars at one moment, as boxes (below 0 = touching); cars passing the other way only need not to touch
  const gap = (A, B, hA, hB) => { const dx = B[0] - A[0], dy = B[1] - A[1]; if (dx * dx + dy * dy > 40000) return 99;
    const c = Math.abs(A[2] * B[2] + A[3] * B[3]), s = Math.abs(A[2] * B[3] - A[3] * B[2]), w = 16.4;
    const g = Math.max(Math.abs(dx * A[2] + dy * A[3]) - hA - hB * c - w * s, Math.abs(dy * A[2] - dx * A[3]) - w - hB * s - w * c,
      Math.abs(dx * B[2] + dy * B[3]) - hB - hA * c - w * s, Math.abs(dy * B[2] - dx * B[3]) - w - hA * s - w * c);
    return A[2] * B[2] + A[3] * B[3] < -.5 ? g + 40 : g; };
  const half = i => (R[i].loop ? 47 : 70) * S / 2;
  const opts = R.map((r, i) => (r.loop ? [r.L * laps[i] / T] : speeds.filter(v => r.L / v <= T / laps[i] - .3)).map(v => ({ v, P: poses(i, v) })));
  const table = {};                                     // worst gap for every difference between two cars' starts
  const tab = (i, a, j, b) => table[[i, a, j, b]] || (table[[i, a, j, b]] = Array.from({ length: N }, (_, o) => { let m = 99;
    for (let k = 0; k < N; k++) { const A = opts[i][a].P[k], B = opts[j][b].P[(k + o) % N]; if (A && B) m = Math.min(m, gap(A, B, half(i), half(j))); } return m; }));
  let best = { g: -99 };
  const t0 = performance.now(), order = [6, 0, 1, 2, 5, 3, 4];
  const go = (n, set, g) => {
    if (g <= best.g || performance.now() - t0 > 60000) return;
    if (n === 7) { best = { g, set: set.slice() }; return; }
    const i = order[n], list = [];
    opts[i].forEach((_, a) => { for (let o = 0; o < (n ? N : 1); o++) { let m = g; for (const [j, b, q] of set) { m = Math.min(m, tab(j, b, i, a)[(o - q + N) % N]); if (m <= best.g) break; } if (m > best.g) list.push([m, a, o]); } });
    list.sort((x, y) => y[0] - x[0] || Math.random() - .5);
    for (const [m, a, o] of list.slice(0, 60)) go(n + 1, [...set, [i, a, o]], m);
  };
  go(0, [], 99);
  if (!best.set) return 'nothing found';
  const out = best.set.sort((x, y) => x[0] - y[0]).map(([i, a, o]) => `{ laps: ${laps[i]}, start: ${+((o * laps[i] / N) % 1).toFixed(4)}, speed: ${Math.round(opts[i][a].v)} }`);
  return `smallest space between cars: ${best.g.toFixed(1)}\nconst LOOP_S = ${T}, PATTERN = [${out.join(', ')}];`;
})()
