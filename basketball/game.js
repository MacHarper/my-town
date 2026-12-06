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

// The court picture's own numbers (2000 x 1116): the floor lines meet at the horizon (HOR 655); the rim's middle is at (1000, 386),
// 62.5 wide each way; the glass is 800 to 1200 across and 200 to 445 down. The ball waits at (1000, 890), above the directions.
// Sizes in the court: the ball is F away from you and the rim 1.75 times farther, so the ball looks 56 big in your hand and 32 at the rim.
const SECONDS = 30, POINTS = 3, HOR = 655, F = 1000, Z0 = 1000, ZR = 1750, RB = 56;
const YC = (905 - HOR) * ZR / F;                    // your eye's height: the floor under the rim is at 905 in the picture
const Y0 = YC + HOR - 890, YR = YC + (HOR - 386) * ZR / F, RR = 62.5 * ZR / F, RT = 5;   // the ball in your hand, the rim's height and size
const ZB = ZR + RR + 25, BW = 200 * ZB / F, BTOP = YC + (HOR - 200) * ZB / F, BBOT = YC + (HOR - 445) * ZB / F;   // the backboard
const GRAV = 5000, IDEAL = 2400;                    // gravity, and the flick speed that drops right into the rim
const scr = (X, Y, z) => ({ x: 1000 + X * F / z, y: HOR - (Y - YC) * F / z, g: HOR + YC * F / z, r: RB * F / z });   // the court -> the picture
const NET = { x: 925, y: 376, w: 150, h: 129 };     // the net laid over a ball dropping through (basketball/cut_art.py)
const SB = { x: 428, y: 215, w: 360, k: 360 / 868 };   // the scoreboard on the wall at the left of the hoop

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
  el('path', { d: 'M 937.5 386 A 62.5 7.8 0 0 0 1062.5 386', fill: 'none', stroke: '#d66136', 'stroke-width': 4.8, 'stroke-linecap': 'round' }, netG);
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
  if (Math.hypot(q.x - p.x, q.y - p.y) > p.r * 3.2 && q.y < 700) { say('Put your finger on the ball, then flick it up.'); return; }
  drag = [q]; try { room.setPointerCapture(e.pointerId); } catch (er) {}
});
room.addEventListener('pointermove', e => { if (drag) { drag.push(toRoom(e)); if (drag.length > 30) drag.shift(); } });
room.addEventListener('pointerup', e => {
  if (!drag) return; const q = toRoom(e); drag.push(q);
  const old = drag.find(d => q.t - d.t <= 110) || drag[0], first = drag[0]; drag = null;
  const dt = Math.max(.016, (q.t - old.t) / 1000);
  let vx = (q.x - old.x) / dt, vy = (q.y - old.y) / dt;
  if (Math.hypot(vx, vy) < 300) { vx = (q.x - first.x) / Math.max(.05, (q.t - first.t) / 1000); vy = (q.y - first.y) / Math.max(.05, (q.t - first.t) / 1000); }   // a slow drag still counts
  if (vy > -150 || state !== 'ready' || !hand) { if (state === 'ready') say('Flick it up at the hoop.'); return; }
  shoot(vx, vy);
});
room.addEventListener('pointercancel', () => { drag = null; });

// ---------- the shot: real flight. It heads where you flick; how hard you flick says how far it goes ----------
function shoot(vx, vy) {
  const b = hand; hand = null; shots++;
  if (!t0) { t0 = performance.now(); say(''); }   // the clock starts on the first shot
  setTasks();
  const p = Math.min(1.7, Math.max(.5, Math.hypot(vx, vy) / IDEAL));
  const zT = ZR + (p - 1) * 420;                             // where it comes down through the rim's height
  const aim = (vx / -vy) * (890 - 386) * .8;                 // the flick's line, carried up to the rim (a little help toward the middle)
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
  flashText(b.touched ? 'Nice shot!' : 'Swish!');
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
  SAVE.set('played', SAVE.get('played', 0) + 1); if (score > SAVE.get('best', 0)) SAVE.set('best', score);
  $('adPic').src = ART.ball;
  $('adTitle').textContent = made >= 8 ? 'Great shooting!' : made ? 'Nice shooting!' : 'Good try!';
  $('adText').textContent = `You made ${made} ${made === 1 ? 'basket' : 'baskets'} in ${SECONDS} seconds: ${score} points!`;
  openOverlay($('allDone')); if (made && window.tbSparkle) tbSparkle($('adTitle'), 22);
  beep(made ? [[523, 0, .1], [659, .1, .1], [784, .2, .1], [1047, .3, .35]] : [[440, 0, .12], [392, .12, .2]]);
}

// ---------- the start and the end ----------
function openOverlay(o) { o.classList.add('open'); o.setAttribute('aria-hidden', 'false'); }
function closeOverlay(o) { o.classList.remove('open'); o.setAttribute('aria-hidden', 'true'); }
function newGame() {
  for (const b of balls) { b.g.remove(); b.sh.remove(); }
  balls = []; hand = null; score = 0; made = 0; shots = 0; left = SECONDS; t0 = 0; state = 'hello';
  if (clockG) showBoard();
  $('tasks').dataset.s = ''; setTasks();
}
function start() { state = 'ready'; newHand(); say('Flick the ball up at the hoop.'); }
$('adAgain').addEventListener('click', () => { closeOverlay($('allDone')); beep([[523, 0, .1], [659, .08, .15]]); newGame(); start(); });
$('adTown').addEventListener('click', () => { location.href = '../index.html#recCourts'; });   // back on the Rec Center's courts
$('hiGo').addEventListener('click', () => { closeOverlay($('hello')); beep([[523, 0, .1], [659, .08, .1], [784, .16, .2]]); start(); });
drawRoom();
