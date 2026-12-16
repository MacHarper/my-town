// ---------- the swipe hint (Mac, Dec 6, 2026): a finger shows how to flick, so you don't need to read. Shared by Soccer and Basketball ----------
// swipeHint(parent, x, y, dx, dy, size): a white glove finger presses on (x, y) and flicks by (dx, dy), over and over, with a fading trail.
// swipeHintOff() takes it away (on the first flick). Copied into each game's game.js by its build (keep the two the same).
const SWIPE_HAND = 'M-10 62 V9 a10 10 0 0 1 20 0 V44 a9 9 0 0 1 18 0 V48 a9 9 0 0 1 18 0 V54 a8.5 8.5 0 0 1 17 0 V80 C63 100 50 112 30 112 H14 C0 112 -8 106 -16 95 L-37 66 C-44 55 -30 46 -21 54 Z M10 44 V60 M28 48 V62 M46 54 V64';
let swipeG = null, swipeRaf = 0;
function swipeHint(parent, x, y, dx, dy, size) {
  swipeHintOff();
  const NSs = 'http://www.w3.org/2000/svg', mk = (t, a, p) => { const e = document.createElementNS(NSs, t); for (const k in a) e.setAttribute(k, a[k]); p.appendChild(e); return e; };
  swipeG = mk('g', { 'pointer-events': 'none' }, parent);
  const shade = mk('line', { x1: x, y1: y, x2: x, y2: y, stroke: '#3d3354', 'stroke-width': 20 * size, 'stroke-linecap': 'round', opacity: 0 }, swipeG);   // a soft dark edge, so the swipe shows on light pictures too
  const trail = mk('line', { x1: x, y1: y, x2: x, y2: y, stroke: '#fff', 'stroke-width': 14 * size, 'stroke-linecap': 'round', opacity: 0 }, swipeG);
  const ring = mk('circle', { cx: x, cy: y, r: 30 * size, fill: 'none', stroke: '#fff', 'stroke-width': 6 * size, opacity: 0 }, swipeG);
  const hand = mk('g', {}, swipeG);
  mk('path', { d: SWIPE_HAND, fill: '#000', opacity: .18, transform: 'translate(6 8)' }, hand);
  mk('path', { d: SWIPE_HAND, fill: '#fff', stroke: '#3d3354', 'stroke-width': 5, 'stroke-linejoin': 'round' }, hand);
  const t0 = performance.now(), ease = k => 1 - Math.pow(1 - k, 3);
  const frame = t => {
    if (!swipeG) return;
    const c = ((t - t0) / 1000) % 1.9;   // press .3 s, flick .45 s, fade .35 s, rest
    const press = Math.min(1, c / .3), go = ease(Math.min(1, Math.max(0, (c - .3) / .45))), fade = Math.max(0, Math.min(1, (c - .75) / .35));
    const hx = x + dx * go, hy = y + dy * go, a = Math.min(press * 1.5, 1) * (1 - fade);
    hand.setAttribute('transform', `translate(${hx} ${hy}) scale(${size * (c < .3 ? 1.1 - .1 * press : 1)})`);
    hand.setAttribute('opacity', a);
    ring.setAttribute('r', 30 * size * (1 + press * .4)); ring.setAttribute('opacity', c < .3 ? .9 * (1 - press * .6) : 0);
    [shade, trail].forEach((l, i) => { l.setAttribute('x2', hx); l.setAttribute('y2', hy); l.setAttribute('opacity', c > .3 ? (i ? .75 : .16) * (1 - fade) : 0); });
    swipeRaf = requestAnimationFrame(frame);
  };
  swipeRaf = requestAnimationFrame(frame);
}
function swipeHintOff() { if (swipeG) { swipeG.remove(); swipeG = null; cancelAnimationFrame(swipeRaf); } }
