// ---------- Basketball (Mac, Dec 6, 2026) ----------
// The basketball court at the Rec Center opens this. Mac's gym with the hoop, Mac's ball and Mac's scoreboard.
// Flick the ball up at the hoop like the soccer kick (finger, or click, drag and let go): the way you flick is the way it goes,
// a harder flick goes farther (too soft falls short, too hard bounces off the backboard, and sometimes in). It bounces off the rim,
// the backboard and the floor. The clock starts on your first shot: as many baskets as you can in 30 seconds, 3 points each.
// The scoreboard's top counts down the seconds, the bottom counts up the points. Nothing is paid; saves basketball: played, best.
const NS = 'http://www.w3.org/2000/svg', room = document.getElementById('room'), $ = id => document.getElementById(id);
const beep = (n, t) => window.tbBeep && tbBeep(n, t);
const el = (tag, at, parent) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); if (parent) parent.appendChild(e); return e; };
const wait = ms => new Promise(r => setTimeout(r, ms));

// The court picture's own numbers (2000 x 1116; Mac's flatter court, Dec 18, 2026): the floor lines meet at the horizon (HOR 558); the rim's middle is at
// (1000, 350), 51.5 wide each way; the backboard is 859 to 1141 across and 214 to 401 down. The ball waits at (1000, 890), above the directions.
// Sizes in the court: the ball is F away from you and the rim 2.124 times farther, so the ball looks 56 big in your hand and 26 at the rim (the same ball and rim as before).
const SECONDS = 30, POINTS = 3, HOR = 558, F = 1000, Z0 = 1000, ZR = 2124, RB = 56;
const YC = (755 - HOR) * ZR / F;                    // your eye's height: the floor under the rim is at 755 in the picture
const Y0 = YC + HOR - 890, YR = YC + (HOR - 350) * ZR / F, RR = 51.5 * ZR / F, RT = 5;   // the ball in your hand, the rim's height and size
const ZB = ZR + RR + 25, BW = 141 * ZB / F, BTOP = YC + (HOR - 214) * ZB / F, BBOT = YC + (HOR - 401) * ZB / F;   // the backboard
const GRAV = 5000, IDEAL = 2400;                    // gravity, and the flick speed that drops right into the rim
const scr = (X, Y, z) => ({ x: 1000 + X * F / z, y: HOR - (Y - YC) * F / z, g: HOR + YC * F / z, r: RB * F / z });   // the court -> the picture
const NET = { x: 940, y: 350, w: 120, h: 94 };     // the net laid over a ball dropping through (basketball/cut_art.py)
const SB = { x: 1324, y: 262, w: 408, k: 408 / 868 };   // the scoreboard on the wall at the right of the hoop, where the banner hangs

let balls = [], hand = null, score = 0, made = 0, shots = 0, left = SECONDS, t0 = 0, state = 'hello', drag = null;
let back, front, shadows, netG, netT = 0, clockG, scoreG, flash;

function drawRoom() {
  room.innerHTML = '';
  el('image', { href: ART.court, x: 0, y: 0, width: 2000, height: 1116 }, room);
  // the scoreboard: Mac's board, with its own lights drawn over the number windows
  const sb = el('g', { transform: `translate(${SB.x} ${SB.y}) scale(${SB.k})` }, room);
  el('image', { href: ART.board, x: 0, y: 0, width: 868, height: 479 }, sb);
  el('rect', { x: 266, y: 76, width: 336, height: 134, fill: '#111830' }, sb);
  el('rect', { x: 362, y: 232, width: 176, height: 144, fill: '#111830' }, sb);
  clockG = el('g', {}, sb); scoreG = el('g', {}, sb);
  shadows = el('g', {}, room); back = el('g', {}, room);
  netG = el('g', {}, room);   // the front of the rim and the net, over a ball that drops through
  el('image', { href: ART.net, x: NET.x, y: NET.y, width: NET.w, height: NET.h }, netG);
  el('path', { d: 'M 949.5 351 A 50.5 9 0 0 0 1050.5 351', fill: 'none', stroke: '#c25c19', 'stroke-width': 3.6, 'stroke-linecap': 'round' }, netG);
  front = el('g', {}, room);
  flash = el('text', { x: 1000, y: 640, 'text-anchor': 'middle', 'font-family': 'Verdana, Geneva, sans-serif', 'font-weight': 'bold', 'font-size': 110, fill: '#e8742c', stroke: '#fff', 'stroke-width': 14, 'paint-order': 'stroke', opacity: 0, class: 'flash' }, room);
  showBoard();
}

// ---------- the scoreboard's lights: seven bars a number, the ones that are off stay dim ----------
const SEGS = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg' };
function digit(g, x, y, w, h, n, on) {
  const t = w * .2, m = t * .55, hh = h / 2, bar = (x1, y1, x2, y2) => {   // a bar with pointed ends
    const pts = x1 === x2 ? [[x1, y1], [x1 + t / 2, y1 + t / 2], [x1 + t / 2, y2 - t / 2], [x1, y2], [x1 - t / 2, y2 - t / 2], [x1 - t / 2, y1 + t / 2]]
                          : [[x1, y1], [x1 + t / 2, y1 - t / 2], [x2 - t / 2, y1 - t / 2], [x2, y1], [x2 - t / 2, y1 + t / 2], [x1 + t / 2, y1 + t / 2]];
    return pts.map(p => p.join(',')).join(' ');
  };
  const L = x + t / 2, R = x + w - t / 2, T = y + t / 2, M = y + hh, B = y + h - t / 2;
  const at = { a: bar(L + m, T, R - m, T), g: bar(L + m, M, R - m, M), d: bar(L + m, B, R - m, B),
    f: bar(L, T + m, L, M - m), b: bar(R, T + m, R, M - m), e: bar(L, M + m, L, B - m), c: bar(R, M + m, R, B - m) };
  const lit = n === null ? '' : SEGS[n];
  for (const k in at) el('polygon', { points: at[k], fill: lit.includes(k) ? on : '#262f4d' }, g);
}
function showBoard() {
  clockG.innerHTML = ''; scoreG.innerHTML = '';
  const s = Math.max(0, Math.ceil(left)), Y = '#ffd21a', Rd = '#ff3b36';
  const m = Math.floor(s / 60), ss = s % 60;
  digit(clockG, 279, 90, 58, 104, null, Y); digit(clockG, 349, 90, 58, 104, m, Y);
  el('circle', { cx: 432, cy: 122, r: 7, fill: Y }, clockG); el('circle', { cx: 432, cy: 162, r: 7, fill: Y }, clockG);
  digit(clockG, 456, 90, 58, 104, Math.floor(ss / 10), Y); digit(clockG, 526, 90, 58, 104, ss % 10, Y);
  digit(scoreG, 376, 246, 66, 116, score >= 10 ? Math.floor(score / 10) % 10 : null, Rd); digit(scoreG, 456, 246, 66, 116, score % 10, Rd);
}

// ---------- the task bar: flick the ball, make a basket, beat the clock ----------
const CHECK = '<svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="17" fill="#5fae7a"/><path d="M10 18.5 L16 24 L26 12" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
function setTasks() {
  const stage = state === 'done' ? 3 : made ? 2 : shots ? 1 : 0;
  const pill = (i, words, pic) => `<div class="task${stage > i ? ' done' : stage === i ? ' cur pop' : ''}">${stage > i ? CHECK : `<img src="${pic}" alt="">`}<span>${words}</span></div>`;
  const html = [pill(0, 'Flick the ball', ART.ball), pill(1, 'Make a basket', ART.ball), pill(2, SECONDS + ' seconds', ART.board)].join('<i class="trail"></i>');
  if ($('tasks').dataset.s !== String(stage)) { $('tasks').innerHTML = html; $('tasks').dataset.s = stage; }
}
let guideT;
function say(words) { const g = $('guide'); g.classList.add('hide'); clearTimeout(guideT); guideT = setTimeout(() => { g.textContent = words; g.classList.toggle('hide', !words); }, 180); }

// ---------- the balls ----------
function makeBall(g) {
  const b = { X: 0, Y: Y0, z: Z0, vX: 0, vY: 0, vz: 0, spin: 0, fade: 0, flying: false, scored: false, touched: false, crossed: false, floor: 0, age: 0 };
  b.sh = el('ellipse', { fill: '#5a3a1c', opacity: 0 }, shadows);
  b.g = el('g', {}, g || front); el('image', { href: ART.ball, x: -1, y: -1, width: 2, height: 2 }, b.g);
  balls.push(b); return b;
}
async function newHand() {
  hand = makeBall();
  for (let i = 1; i <= 6; i++) { if (!hand) return; hand.fade = i / 6; await wait(25); }
}
function drawBall(b) {
  const p = scr(b.X, b.Y, b.z);
  b.g.setAttribute('transform', `translate(${p.x} ${p.y}) rotate(${b.spin}) scale(${p.r})`);
  b.g.style.opacity = b.fade;
  const up = Math.min(1, (b.Y - RB) / 900);   // its shadow on the floor right under it, smaller and lighter the higher it is
  b.sh.setAttribute('cx', p.x); b.sh.setAttribute('cy', p.g); b.sh.setAttribute('rx', p.r * (.9 - up * .4)); b.sh.setAttribute('ry', p.r * (.22 - up * .1));
  b.sh.setAttribute('opacity', (.32 - up * .2) * b.fade);
  // inside the hoop, under the rim, or behind it: the rim's front and the net cover it
  const inHoop = Math.hypot(b.X, b.z - ZR) < RR + RB && b.Y < YR + RB * .4, behind = b.z > ZR && b.Y < YR + RB;
  const layer = b.flying && (inHoop || behind) ? back : front;
  if (b.g.parentNode !== layer) layer.appendChild(b.g);
}

// ---------- the flick: press on the ball (or low on the screen), swipe up at the hoop, let go ----------
function toRoom(e) { const p = room.createSVGPoint(); p.x = e.clientX; p.y = e.clientY; const q = p.matrixTransform(room.getScreenCTM().inverse()); return { x: q.x, y: q.y, t: performance.now() }; }
room.addEventListener('pointerdown', e => {
  e.preventDefault(); if (state !== 'ready' || !hand) return;
  const q = toRoom(e), p = scr(0, Y0, Z0);
  if (Math.hypot(q.x - p.x, q.y - p.y) > p.r * 3.2 && q.y < 700) { showSwipe(); return; }
  drag = [q]; try { room.setPointerCapture(e.pointerId); } catch (er) {}
});
room.addEventListener('pointermove', e => { if (drag) { drag.push(toRoom(e)); if (drag.length > 30) drag.shift(); } });
room.addEventListener('pointerup', e => {
  if (!drag) return; const q = toRoom(e); drag.push(q);
  const old = drag.find(d => q.t - d.t <= 110) || drag[0], first = drag[0]; drag = null;
  const dt = Math.max(.016, (q.t - old.t) / 1000);
  let vx = (q.x - old.x) / dt, vy = (q.y - old.y) / dt;
  if (Math.hypot(vx, vy) < 300) { vx = (q.x - first.x) / Math.max(.05, (q.t - first.t) / 1000); vy = (q.y - first.y) / Math.max(.05, (q.t - first.t) / 1000); }   // a slow drag still counts
  if (vy > -150 || state !== 'ready' || !hand) { if (state === 'ready') showSwipe(); return; }
  shoot(vx, vy);
});
room.addEventListener('pointercancel', () => { drag = null; });

// ---------- the shot: real flight. It heads where you flick; how hard you flick says how far it goes ----------
function shoot(vx, vy) {
  const b = hand; hand = null; shots++;
  if (!t0) { t0 = performance.now(); say(''); }   // the clock starts on the first shot
  swipeHintOff();
  setTasks();
  const p = Math.min(1.7, Math.max(.5, Math.hypot(vx, vy) / IDEAL));
  const zT = ZR + (p - 1) * 420;                             // where it comes down through the rim's height
  const aim = (vx / -vy) * (890 - 350) * .646;                // the flick's line, carried up to the rim (a little help toward the middle; 5% less help, Mac Dec 6, 2026; the same help as on the closer court)
  const YA = YR + 330 * Math.min(1.25, p);                   // the top of its arc
  const up = Math.sqrt(2 * GRAV * (YA - Y0)), T = up / GRAV + Math.sqrt(2 * (YA - YR) / GRAV);
  Object.assign(b, { flying: true, vY: up, vz: (zT - Z0) / T, vX: aim * zT / F / T, fade: 1 });
  beep([[294, 0, .05], [392, .03, .07]], 'triangle');
  setTimeout(() => { if (state === 'ready' || state === 'over') { if (state === 'ready') newHand(); } }, 420);   // the next ball comes right up
}
function step(b, dt) {
  const pY = b.Y;
  b.vY -= GRAV * dt; b.X += b.vX * dt; b.Y += b.vY * dt; b.z += b.vz * dt;
  // the rim: a ring the ball can hit anywhere around it
  const dx = b.X, dz = b.z - ZR, d = Math.hypot(dx, dz) || 1e-6;
  const nx = b.X - dx / d * RR, ny = b.Y - YR, nz = b.z - (ZR + dz / d * RR), dist = Math.hypot(nx, ny, nz);
  if (dist < RB + RT) {
    const ux = nx / dist, uy = ny / dist, uz = nz / dist, push = RB + RT - dist;
    b.X += ux * push; b.Y += uy * push; b.z += uz * push;
    const vn = b.vX * ux + b.vY * uy + b.vz * uz;
    if (vn < 0) {
      b.vX -= 1.6 * vn * ux; b.vY -= 1.6 * vn * uy; b.vz -= 1.6 * vn * uz;
      if (vn < -250) beep([[180 + Math.random() * 40, 0, .06], [140, .03, .1]], 'square');
      b.touched = true;
    }
  }
  // the backboard
  if (b.vz > 0 && b.z + RB > ZB && b.z < ZB + 40 && Math.abs(b.X) < BW + RB * .5 && b.Y > BBOT - RB && b.Y < BTOP + RB) {
    b.z = ZB - RB; b.vz = -b.vz * .62; b.touched = true;
    beep([[150, 0, .08]], 'triangle');
  }
  // through the hoop: falling down past the rim with its middle inside the ring
  if (!b.scored && pY >= YR && b.Y < YR && b.vY < 0 && Math.hypot(b.X, b.z - ZR) < RR - RT) { b.scored = true; basket(b); }
  // the first time it comes down to the rim's height without going in: which way it missed, for a hint
  if (!b.crossed && pY >= YR && b.Y < YR && b.vY < 0) { b.crossed = true; if (!b.scored) b.miss = b.z < ZR - RR * .4 ? 'short' : b.z > ZR + RR * .4 ? 'long' : 'side'; }
  // the floor
  if (b.Y < RB) { b.Y = RB; if (b.vY < 0) { b.vY = -b.vY * .55; b.vX *= .85; b.vz *= .85; b.floor++; if (b.floor < 3 && Math.abs(b.vY) > 300) beep([[110, 0, .07]], 'sine'); } }
  b.spin -= (b.vz > 0 ? 1 : -1) * Math.hypot(b.vz, b.vY) * dt * .12;
}
function basket(b) {
  made++; score += POINTS; showBoard(); netT = performance.now(); setTasks();
  beep([[523, 0, .08], [659, .07, .08], [784, .14, .16]]);
  flashText('+3');   // every basket is a 3-point shot
  say('');
}
function flashText(words) { flash.textContent = words; flash.classList.remove('show'); void flash.getBBox(); flash.classList.add('show'); }

let last = 0, hintT = 0;
function tick(t) {
  const dt = Math.min(.05, (t - (last || t)) / 1000); last = t;
  for (const b of balls.slice()) {
    if (b.flying) {
      for (let i = 0; i < 8; i++) step(b, dt / 8);
      b.age += dt;
      if (b.miss && !b.hinted && state === 'ready') { b.hinted = true; if (t - hintT > 2500) { hintT = t; say({ short: 'Flick a little harder.', long: 'A softer flick.', side: 'Flick it straight at the hoop.' }[b.miss]); } }
      const p = scr(b.X, b.Y, b.z);
      if (b.floor >= 3 || b.age > 3.2 || b.z < Z0 * .75 || p.x < -100 || p.x > 2100) b.fade -= dt * 4;   // done: it fades away
      if (b.fade <= 0) { b.g.remove(); b.sh.remove(); balls.splice(balls.indexOf(b), 1); continue; }
    }
    drawBall(b);
  }
  // the net swings when a ball drops through
  const k = netT ? Math.exp(-(t - netT) / 260) * Math.sin((t - netT) / 45) : 0;
  netG.setAttribute('transform', `translate(0 ${NET.y}) scale(1 ${1 + .1 * k}) translate(0 ${-NET.y})`);
  // the clock
  if (t0 && state === 'ready') {
    const l = Math.max(0, SECONDS - (t - t0) / 1000);
    if (Math.ceil(l) !== Math.ceil(left)) { left = l; showBoard(); if (left <= 5 && left > 0) beep([[880, 0, .05]], 'square'); }
    left = l;
    if (left <= 0) timeUp();
  }
  requestAnimationFrame(tick);
}
async function timeUp() {
  state = 'over'; showBoard(); say('');
  beep([[220, 0, .5], [233, 0, .5]], 'sawtooth');   // the buzzer
  if (hand) { const h = hand; hand = null; for (let i = 1; i <= 6; i++) { h.fade = 1 - i / 6; await wait(25); } }
  for (let i = 0; i < 40 && balls.some(b => b.flying && b.fade > 0 && b.age < 3); i++) await wait(100);   // a ball in the air still counts
  await wait(500); finish();
}
function finish() {
  state = 'done'; setTasks(); say('');
  if (window.tbActivity) tbActivity('basketball');   // the health meter (Mac, Dec 16, 2026)
  SAVE.set('played', SAVE.get('played', 0) + 1); if (score > SAVE.get('best', 0)) SAVE.set('best', score);
  $('adPic').src = ART.ball;
  $('adTitle').textContent = made >= 8 ? 'Great shooting!' : made ? 'Nice shooting!' : 'Good try!';
  $('adText').textContent = `You made ${made} ${made === 1 ? 'basket' : 'baskets'} in ${SECONDS} seconds: ${score} points!`;
  const mathMs = showMath();
  openOverlay($('allDone')); if (made && window.tbSparkle) tbSparkle($('adTitle'), 22);
  setTimeout(() => window.tbTrophy && tbTrophy([score >= 15 && 'bb1', score >= 30 && 'bb2', score >= 45 && 'bb3'].filter(Boolean)), mathMs + 900);   // trophies (Mac, Dec 6, 2026), after the math finishes (Dec 7, 2026)
  beep(made ? [[523, 0, .1], [659, .1, .1], [784, .2, .1], [1047, .3, .35]] : [[440, 0, .12], [392, .12, .2]]);
}

// ---------- the points as a times problem (Mac, Dec 6, 2026): 3 points x your baskets = your points, coming in one piece at a time ----------
function showMath() {
  let m = $('bbMath');
  if (!m) {
    const st = document.createElement('style');
    st.textContent = `.bb-math{display:flex;align-items:center;justify-content:center;gap:10px;margin:6px 0 12px;font:bold clamp(22px,3.4vw,34px) Verdana,Geneva,sans-serif;color:#3d3354}
.bb-math>span{opacity:0;transform:scale(.4);transition:opacity .3s,transform .35s cubic-bezier(.3,1.6,.5,1)}.bb-math>span.in{opacity:1;transform:none}
.bb-math .n{display:inline-flex;flex-direction:column;align-items:center;justify-content:center;box-sizing:border-box;width:clamp(96px,11vw,126px);height:clamp(86px,10vw,108px);background:#fff4e8;border:3px solid #ed802f;border-radius:14px;padding:4px 6px}
#allDone .panel{width:min(94%,860px)}
.bb-math .n small{font-size:11px;white-space:nowrap;color:#8a6a4c;font-weight:bold;letter-spacing:.02em}.bb-math .n img{width:22px;height:22px;vertical-align:-3px;margin-left:3px}
.bb-math .ans{background:#5fae7a;border-color:#4b9363;color:#fff}.bb-math .ans small{color:#eafff0}`;
    document.head.appendChild(st);
    m = document.createElement('div'); m.id = 'bbMath';   // the end card is wider so the problem fits on one line, every box the same size (Mac, Dec 7, 2026)
    m.className = 'bb-math'; $('adText').after(m);
  }
  m.style.display = made ? '' : 'none'; if (!made) return 0;
  const ball = `<img src="${ART.ball}" alt="">`;
  m.innerHTML = `<span class="n">${POINTS}<small>3-point shot</small></span><span>×</span><span class="n">${made}${ball}<small>${made === 1 ? 'basket' : 'baskets'}</small></span><span>=</span><span class="n ans"><b>0</b><small>points</small></span>`;
  const parts = [...m.children];
  parts.forEach((p, i) => setTimeout(() => { p.classList.add('in'); if (i < 4) beep([[392 + i * 66, 0, .07]], 'triangle'); }, 450 + i * 380));
  const b = m.querySelector('.ans b'), tStart = 450 + 4 * 380;
  for (let k = 1; k <= made; k++) setTimeout(() => { b.textContent = k * POINTS; beep([[523 + k * 20, 0, .05]], 'triangle'); }, tStart + 120 + k * Math.min(160, 900 / made));
  return tStart + 120 + made * Math.min(160, 900 / made);   // when the answer is all counted up
}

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

// ---------- the start and the end ----------
function openOverlay(o) { o.classList.add('open'); o.setAttribute('aria-hidden', 'false'); }
function closeOverlay(o) { o.classList.remove('open'); o.setAttribute('aria-hidden', 'true'); }
function newGame() {
  for (const b of balls) { b.g.remove(); b.sh.remove(); }
  swipeHintOff(); balls = []; hand = null; score = 0; made = 0; shots = 0; left = SECONDS; t0 = 0; state = 'hello';
  if (clockG) showBoard();
  $('tasks').dataset.s = ''; setTasks();
}
function start() { state = 'ready'; newHand(); say(''); showSwipe(); }
function showSwipe() { swipeHint(room, 1000, 880, 0, -330, 1.25); }   // the finger shows the flick up at the hoop (no words)
$('adAgain').addEventListener('click', () => { closeOverlay($('allDone')); beep([[523, 0, .1], [659, .08, .15]]); newGame(); start(); });
$('adTown').addEventListener('click', () => { location.href = '../index.html#recCourts'; });   // back on the Rec Center's courts
$('hiGo').addEventListener('click', () => { closeOverlay($('hello')); beep([[523, 0, .1], [659, .08, .1], [784, .16, .2]]); start(); });
drawRoom();
