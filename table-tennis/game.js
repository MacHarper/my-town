// ---------- Table Tennis (Mac, Dec 6, 2026) ----------
// The ping-pong table in the Rec Center's lobby opens this. Mac's table seen from your end, the room behind it blurred.
// The computer is a blue paddle floating over the far end; it serves and hits the ball back to you. You move your red paddle
// (mouse, track pad, finger, or the arrow keys) into the ball's way to hit it back. The ball gets bigger as it comes to you
// and smaller as it goes away. First to 5 points wins. Nothing is paid; saves tableTennis: played, won.
const NS = 'http://www.w3.org/2000/svg', room = document.getElementById('room'), $ = id => document.getElementById(id);
const beep = (n, t) => window.tbBeep && tbBeep(n, t);
const el = (tag, at, parent) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); if (parent) parent.appendChild(e); return e; };
const wait = ms => new Promise(r => setTimeout(r, ms));

// ---------- the table in meters, seen through Mac's picture (table-tennis/cut_art.py) ----------
// X across (0 = middle), Y up from the table top, D along the table from your end (0) to the far end (2.74). The picture's own camera:
// your end is 3.35 m away, 1.2 m above the table top; 3946 picture pixels for 1 m at 1 m away; the middle of the table is at x 910.
const WIN = 5, HALF = .7625, LEN = 2.74, NETD = LEN / 2, NETH = .19, Z0 = 3.35, CAM = 1.2, F = 3946, CX = 910, CY = 220;
const S = .8, OX = 1000 - CX * S, OY = 1116 - 1010 * S;   // the table picture (from y 990 of Mac's picture) drawn 0.8 as big, at the bottom
const FASTEST = .55;   // the shortest time (slow-motion seconds) a ball takes to cross the table in a rally
const PD = -.25, CD = LEN + .2, BR = .028, G = 9.8, SLOW = .4725;   // your paddle's plane, the computer's plane, the ball's size, gravity, slow motion
const scr = (X, Y, D) => { const z = Z0 + D, k = F / z; return { x: OX + (CX + X * k) * S, y: OY + (CY + (CAM - Y) * k - 990) * S, k: k * S }; };
const NETBOX = { x: OX + 150 * S, y: OY + 65 * S, w: 1515 * S, h: 215 * S };   // the net laid over a ball behind it
const BOARD = { x: 34, y: 30, w: 380 };

let ball = null, me, cpu, you = 0, them = 0, state = 'hello', hits = 0, wonPoint = false, flight = 0, server = 'cpu';
let layers = {}, ballG, ballSh, meImg, cpuImg, numYou, numThem, flash, lastT = 0, keys = {};

function drawRoom() {
  room.innerHTML = '';
  el('image', { href: ART.back, x: 0, y: 0, width: 2000, height: 1116 }, room);
  el('image', { href: ART.table, x: OX, y: OY, width: 1830 * S, height: 1010 * S }, room);
  ballSh = el('ellipse', { fill: '#173d24', opacity: 0 }, room);
  // the scoreboard: your points on the red pad, the computer's on the blue one (you are red)
  const bh = BOARD.w * 1076 / 1485;
  el('image', { href: ART.board, x: BOARD.x, y: BOARD.y, width: BOARD.w, height: bh }, room);
  const word = (x, y, t, size) => { const e = el('text', { x, y, 'text-anchor': 'middle', 'dominant-baseline': 'central', 'font-family': 'Verdana, Geneva, sans-serif', 'font-weight': 'bold', 'font-size': size, fill: '#fff' }, room); e.textContent = t; return e; };
  // the scoreboard rule (Mac, Dec 6, 2026): no YOU or COMPUTER words, the red and blue pads say who is who;
  // First to 5 sits in the middle of the board, between the pads, in a rounded box
  const mx = BOARD.x + .5 * BOARD.w, my = BOARD.y + .64 * bh;
  el('rect', { x: mx - 40, y: my - 34, width: 80, height: 68, rx: 14, fill: '#e9eff7', stroke: '#13202f', 'stroke-width': 3 }, room);
  const fw = word(mx, my - 14, 'First to', 15); fw.setAttribute('fill', '#24364d');
  const fn = word(mx, my + 13, WIN, 28); fn.setAttribute('fill', '#24364d');
  numYou = word(BOARD.x + .237 * BOARD.w, BOARD.y + .66 * bh, '0', 84); numThem = word(BOARD.x + .762 * BOARD.w, BOARD.y + .66 * bh, '0', 84);
  // back to front: a ball past the computer, the computer's paddle, a ball on the far side, the net, a ball on your side, your paddle
  for (const k of ['behind', 'cpu', 'far']) layers[k] = el('g', {}, room);
  el('image', { href: ART.net, x: NETBOX.x, y: NETBOX.y, width: NETBOX.w, height: NETBOX.h }, room);
  for (const k of ['near', 'me']) layers[k] = el('g', {}, room);
  cpuImg = el('image', { href: ART.paddleBlue, width: 367, height: 589 }, layers.cpu);
  meImg = el('image', { href: ART.paddleRed, width: 367, height: 589 }, layers.me);   // solid, not see-through (Mac, Dec 6, 2026)
  ballG = el('g', {}, layers.near);
  el('image', { href: ART.ball, x: -1, y: -1, width: 2, height: 2 }, ballG);
  flash = el('text', { x: 1000, y: 600, 'text-anchor': 'middle', 'font-family': 'Verdana, Geneva, sans-serif', 'font-weight': 'bold', 'font-size': 110, fill: '#5fae7a', stroke: '#fff', 'stroke-width': 14, 'paint-order': 'stroke', opacity: 0, class: 'flash' }, room);
}
// a paddle: its face (0.155 m across) is the top 365 pixels of the picture, centered at (183, 180)
function placePaddle(img, p, tilt) {
  const sc = p.k * .155 / 367;
  img.setAttribute('transform', `translate(${p.x} ${p.y}) rotate(${tilt}) scale(${sc}) translate(-183 -180)`);
}
function draw(t) {
  const c = scr(cpu.X, cpu.Y, CD); placePaddle(cpuImg, c, cpu.swing * -25 + cpu.X * 6);
  const m = scr(me.X, me.Y, PD); placePaddle(meImg, m, me.X * -10 + me.swing * 25);
  if (!ball) { ballG.style.display = 'none'; ballSh.setAttribute('opacity', 0); return; }
  ballG.style.display = '';
  const p = scr(ball.X, ball.Y, ball.D), r = BR * p.k;
  const layer = ball.D > CD ? layers.behind : ball.D > NETD ? layers.far : layers.near;
  if (ballG.parentNode !== layer) layer.appendChild(ballG);
  ballG.setAttribute('transform', `translate(${p.x} ${p.y}) rotate(${ball.spin}) scale(${r})`);
  ballG.style.opacity = ball.fade;
  // its shadow on the table right under it, smaller and lighter the higher it goes
  const onTable = Math.abs(ball.X) < HALF && ball.D > 0 && ball.D < LEN;
  if (onTable) {
    const s = scr(ball.X, 0, ball.D), up = Math.min(1, ball.Y / .5);
    ballSh.setAttribute('cx', s.x); ballSh.setAttribute('cy', s.y); ballSh.setAttribute('rx', r * (1 - up * .4)); ballSh.setAttribute('ry', r * (.4 - up * .15));
    ballSh.setAttribute('opacity', (.32 - up * .2) * ball.fade);
  } else ballSh.setAttribute('opacity', 0);
}

// ---------- the task bar: hit the ball back, win a point, play to 5 ----------
const CHECK = '<svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="17" fill="#5fae7a"/><path d="M10 18.5 L16 24 L26 12" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
function setTasks() {
  const stage = state === 'done' ? 3 : wonPoint ? 2 : hits ? 1 : 0;
  const pill = (i, words, pic) => `<div class="task${stage > i ? ' done' : stage === i ? ' cur pop' : ''}">${stage > i ? CHECK : `<img src="${pic}" alt="">`}<span>${words}</span></div>`;
  const html = [pill(0, 'Hit the ball back', ART.ball), pill(1, 'Win a point', ART.paddleRed), pill(2, 'Play to ' + WIN, ART.board)].join('<i class="trail"></i>');
  if ($('tasks').dataset.s !== String(stage)) { $('tasks').innerHTML = html; $('tasks').dataset.s = stage; }
}
let guideT;
function say(words) { const g = $('guide'); g.classList.add('hide'); clearTimeout(guideT); guideT = setTimeout(() => { g.textContent = words; g.classList.toggle('hide', !words); }, 180); }

// ---------- your paddle follows the mouse, track pad or finger (a finger holds it a little above, so you can see it) ----------
function toRoom(e) { const p = room.createSVGPoint(); p.x = e.clientX; p.y = e.clientY; return p.matrixTransform(room.getScreenCTM().inverse()); }
function aim(e) {
  const q = toRoom(e), z = Z0 + PD, k = F / z;
  const xs = (q.x - OX) / S, ys = (q.y - (e.pointerType === 'touch' ? 90 : 0) - OY) / S + 990;
  me.tx = Math.max(-1.05, Math.min(1.05, (xs - CX) / k)); me.ty = Math.max(-.12, Math.min(.6, CAM - (ys - CY) / k));
}
room.addEventListener('pointermove', e => { if (me) aim(e); });
room.addEventListener('pointerdown', e => { e.preventDefault(); if (me) aim(e); });
addEventListener('keydown', e => { if (e.key.startsWith('Arrow')) { keys[e.key] = 1; e.preventDefault(); } });
addEventListener('keyup', e => { delete keys[e.key]; });

// ---------- shots: the ball flies in an arc to a spot on the table, over the net ----------
function shoot(Xt, Dt, T) {
  const b = ball;
  for (let i = 0; i < 12; i++, T += .06) {   // a slower, higher shot until it clears the net
    const vd = (Dt - b.D) / T, vy = (BR - b.Y + .5 * G * T * T) / T, tn = (NETD - b.D) / vd;
    if (tn <= 0 || b.Y + vy * tn - .5 * G * tn * tn > NETH + .05) break;
  }
  b.vx = (Xt - b.X) / T; b.vd = (Dt - b.D) / T; b.vy = (BR - b.Y + .5 * G * T * T) / T; b.bounced = 0; b.hitBy = b.vd > 0 ? 'me' : 'cpu';
}
async function serve() {
  state = 'serve'; ball = null; await wait(700);
  if (state !== 'serve') return;
  // the computer tosses the ball up over its end and hits it to you
  ball = { X: cpu.X, Y: cpu.Y + .05, D: CD - .05, vx: 0, vy: 0, vd: 0, spin: 0, fade: 0, bounced: 0 };
  for (let i = 1; i <= 6; i++) { ball.fade = i / 6; await wait(30); }
  flight = .62; cpuHit(); state = 'play';
  say(hits ? '' : 'Move your paddle to hit the ball back.');
}
function cpuHit() {
  cpu.swing = 1; beep([[620, 0, .05]], 'triangle');
  shoot((Math.random() * 2 - 1) * .55, .3 + Math.random() * .35, flight);
}
function meHit(dx) {
  me.swing = 1; hits++; setTasks(); beep([[700, 0, .05]], 'triangle');
  // where the ball meets your paddle steers it: the edge sends it to the side; moving the paddle adds to it
  // more aim (Mac, Dec 6, 2026): the way you swipe your paddle sends the ball that way much more, and there is almost no luck in it
  const Xt = Math.max(-.72, Math.min(.72, dx / .15 * .5 + me.vx * .24 + (Math.random() - .5) * .03));
  // the rally speeds up a little each hit, but never past FASTEST, so it never gets too hard (Mac, Dec 6, 2026)
  flight = Math.max(FASTEST, flight * .97);
  // a faster swipe is a faster shot (Mac, Dec 6, 2026); it always lands on the computer's half, never past the table
  const power = Math.max(0, Math.min(1, (Math.hypot(me.vx, me.vy) - .6) / 3));
  shoot(Xt, 1.95 + Math.random() * .4 + power * .15, flight - power * (flight - .4));
  if (hits === 1) say('');
}

// ---------- every frame ----------
function tick(t) {
  const dt = Math.min(.1, (t - (lastT || t)) / 1000); lastT = t;
  if (me) {
    if (keys.ArrowLeft) me.tx = Math.max(-1.05, me.tx - 1.4 * dt); if (keys.ArrowRight) me.tx = Math.min(1.05, me.tx + 1.4 * dt);
    if (keys.ArrowUp) me.ty = Math.min(.6, me.ty + 1 * dt); if (keys.ArrowDown) me.ty = Math.max(-.12, me.ty - 1 * dt);
    const ox = me.X, oy = me.Y; me.X += (me.tx - me.X) * Math.min(1, dt * 22); me.Y += (me.ty - me.Y) * Math.min(1, dt * 22);
    me.vx = me.vx * .8 + (me.X - ox) / Math.max(dt, .001) * .2; me.vy = (me.vy || 0) * .8 + (me.Y - oy) / Math.max(dt, .001) * .2; me.swing = Math.max(0, me.swing - dt * 5);
    // the computer's paddle floats over its end, bobbing a little, and slides over to meet the ball
    const gt = dt * SLOW;
    let goal = 0;
    if (ball && state === 'play' && ball.vd > 0) { goal = ball.X + ball.vx * (CD - ball.D) / ball.vd + cpu.err; cpu.wait -= gt; }
    if (!(cpu.wait > 0)) cpu.X += Math.max(-cpu.speed * gt, Math.min(cpu.speed * gt, goal - cpu.X));
    cpu.Y = .3 + Math.sin(t / 600) * .03; cpu.swing = Math.max(0, cpu.swing - dt * 4);
  }
  if (ball && (state === 'play' || state === 'point')) for (let i = 0; i < 4; i++) if (ball) step(dt * SLOW / 4);
  if (me) draw(t);
  requestAnimationFrame(tick);
}
function step(dt) {
  const b = ball, D0 = b.D;
  b.X += b.vx * dt; b.D += b.vd * dt; b.vy -= G * dt; b.Y += b.vy * dt; b.spin += (b.vd > 0 ? 400 : -400) * dt;
  if (b.Y < BR && b.vy < 0 && Math.abs(b.X) < HALF && b.D > 0 && b.D < LEN) {   // a bounce on the table
    b.Y = BR; b.vy = -b.vy * .72; b.bounced++; beep([[b.D > NETD ? 900 : 1000, 0, .03]], 'square');
  }
  if (state !== 'play') { if (b.D < -1.1 || b.D > LEN + 1.6 || b.Y < -.9) b.fade = Math.max(0, b.fade - dt * 4); return; }
  // it reaches your paddle. The ball is hit when it LOOKS like it touches your paddle on the screen, in its last stretch
  // before your paddle (Mac, Dec 6, 2026): the ball keeps sliding down the screen as it comes closer, so chasing it down works
  if (b.vd < 0 && b.D < PD + .45) {
    const p = scr(me.X, me.Y, PD), q = scr(b.X, b.Y, b.D), face = p.k * .0775;
    if (Math.hypot(q.x - p.x, q.y - p.y) < face * 1.35 + BR * q.k) { meHit(b.X - me.X); return; }
    if (D0 >= PD && b.D < PD) {
      const dx = b.X - me.X, dy = b.Y - me.Y;
      if (Math.abs(dx) < .17 && Math.abs(dy) < .28) { b.D = PD; meHit(dx); }
      else point('cpu');
    }
  }
  // it reaches the computer's paddle; now and then the computer can't get there in time
  else if (b.vd > 0 && D0 <= CD && b.D > CD) {
    if (Math.abs(b.X - cpu.X) < .14) { b.D = CD; flight = Math.max(FASTEST, flight * .97); newCpuMiss(); cpuHit(); }
    else point('me');
  }
}
// 5% harder (Mac, Dec 22, 2026): the whole game runs 5% faster (SLOW) and the computer misses 5% less often
function newCpuMiss() {   // how the computer plays the next ball: a short wait before it moves, a little off sometimes
  cpu.wait = .18 + Math.random() * .12; cpu.err = Math.random() < .2375 ? (Math.random() < .5 ? -1 : 1) * (.12 + Math.random() * .08) : (Math.random() - .5) * .06;
}
async function point(who) {
  state = 'point';
  if (who === 'me') { you++; numYou.textContent = you; pop(numYou); wonPoint = true; setTasks(); flashText('Your point!', '#5fae7a'); beep([[523, 0, .1], [659, .1, .1], [784, .2, .2]]); }
  else { them++; numThem.textContent = them; pop(numThem); flashText('Blue scored', '#4a9be0'); beep([[392, 0, .14], [330, .12, .2]], 'sine'); say('Move your paddle in front of the ball.'); }
  await wait(1500);
  if (you >= WIN || them >= WIN) return finish();
  ball = null; newCpuMiss(); serve();
}
function pop(n) { n.classList.remove('pop'); void n.getBBox(); n.classList.add('pop'); }
function flashText(words, c) {
  flash.textContent = words; flash.setAttribute('fill', c);
  flash.classList.remove('show'); void flash.getBBox(); flash.classList.add('show');
}
function finish() {
  state = 'done'; ball = null; setTasks(); say('');
  if (window.tbActivity) tbActivity('pingpong');   // the health meter (Mac, Dec 16, 2026)
  const won = you > them;
  SAVE.set('played', SAVE.get('played', 0) + 1); if (won) SAVE.set('won', SAVE.get('won', 0) + 1);
  setTimeout(() => window.tbTrophy && tbTrophy([won && 'tt1', you - them >= 3 && 'tt2'].filter(Boolean)), 1300);   // trophies (Mac, Dec 6, 2026)
  $('adPic').src = ART.paddleRed;
  $('adTitle').textContent = won ? 'You won!' : 'Good try!';
  $('adText').textContent = won ? `You beat the computer ${you} to ${them}.` : `You scored ${you}. Play again to beat it!`;
  openOverlay($('allDone')); if (won && window.tbSparkle) tbSparkle($('adTitle'), 22);
  beep(won ? [[523, 0, .1], [659, .1, .1], [784, .2, .1], [1047, .3, .35]] : [[440, 0, .12], [392, .12, .2]]);
}

// ---------- the start and the end ----------
function openOverlay(o) { o.classList.add('open'); o.setAttribute('aria-hidden', 'false'); }
function closeOverlay(o) { o.classList.remove('open'); o.setAttribute('aria-hidden', 'true'); }
function newGame() {
  you = 0; them = 0; hits = 0; wonPoint = false; ball = null; state = 'hello'; flight = .62;
  me = me || { X: 0, Y: .15, tx: 0, ty: .15, vx: 0, vy: 0, swing: 0 };
  cpu = { X: 0, Y: .3, speed: .85, wait: 0, err: 0, swing: 0 };
  if (numYou) { numYou.textContent = '0'; numThem.textContent = '0'; }
  $('tasks').dataset.s = ''; setTasks();
}
function start() { say('Move your paddle to hit the ball back.'); serve(); }
$('adAgain').addEventListener('click', () => { closeOverlay($('allDone')); beep([[523, 0, .1], [659, .08, .15]]); newGame(); start(); });
$('adTown').addEventListener('click', () => { location.href = '../index.html#rec'; });   // back in the Rec Center's lobby
$('hiGo').addEventListener('click', () => { closeOverlay($('hello')); beep([[523, 0, .1], [659, .08, .1], [784, .16, .2]]); start(); });
drawRoom();
