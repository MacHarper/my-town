// ---------- Tennis and Pickleball (Mac, Dec 24, 2026) ----------
// The tennis court in the Rec Center's courts opens this: tennis.html#tennis or #pickleball. It plays like Table Tennis on Mac's two courts:
// the computer (a blue racket floating over the far end) serves and hits the ball back; you move your racket (mouse, track pad, finger or
// arrow keys) in front of the ball. First to 5 points wins. Nothing is paid; saves tennis: <game>Played, <game>Won, <game>Gear.
// Rackets and paddles from the Department Store: a toolbar item with gear: 'tennis' or 'pickleball' that you own can be picked on the first card
// (items/<id>.webp is its front view, standing straight up, cut to its edges, like tennis/art/racket-tennis.webp).
const NS = 'http://www.w3.org/2000/svg', room = document.getElementById('room'), $ = id => document.getElementById(id);
const beep = (n, t) => window.tbBeep && tbBeep(n, t);
const el = (tag, at, parent) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); if (parent) parent.appendChild(e); return e; };
const wait = ms => new Promise(r => setTimeout(r, ms));
const GAME = location.hash === '#pickleball' ? 'pickleball' : 'tennis', PIC = ART[GAME];
addEventListener('hashchange', () => location.reload());

// ---------- the court in meters, measured from Mac's pictures ----------
// X across (0 = middle), Y up from the floor, D from the near back line to the far one. F, CAM, HOR, Z0: the picture's own camera.
// PD, CD: your racket's plane and the computer's; NEAR, FAR: where shots land; LOW, HIGH: how far down and up your racket goes
const C = {
  tennis: { F: 1524, CAM: 3.3, HOR: 555, Z0: 7.3, HALF: 4.115, NETD: 11.9, NETH: 1.27, PD: 2.2, CD: 22, NEAR: [4.6, 6.6], FAR: [16, 18.7], LOW: .3, HIGH: 2.4, REST: 1.2, CY: 1.5, REACH: 2.4, UP: .78, net: [490, 700, 1020, 128] },
  pickleball: { F: 1650, CAM: 1.92, HOR: 541, Z0: 4.75, HALF: 3.05, NETD: 6.7, NETH: .82, PD: 2.1, CD: 13.1, NEAR: [3.5, 4.6], FAR: [9.4, 11.2], LOW: .1, HIGH: 1.6, REST: .75, CY: .8, REACH: 1.4, UP: .62, net: [490, 688, 1020, 146] },
}[GAME];
const WIN = 5, G = 9.8, U = C.HALF / .7625, { PD, CD, NETD, NETH } = C;   // U: how many times wider this court is than the ping-pong table
const FASTEST = 1.24, SLOWEST = 1.42;   // seconds a ball takes to its bounce
const kAt = D => C.F / (C.Z0 + D), KME = kAt(PD), RACKET = 165, RW = RACKET / KME;   // your racket is 165 wide on the screen; RW is that in meters
const size = k => (k / KME) ** .65;   // far things shrink a little less than they really would, so the computer's racket and the ball stay easy to see
const ballR = D => 25 * size(kAt(D)) / kAt(D);
const scr = (X, Y, D) => { const k = kAt(D); return { x: 1000 + X * k, y: C.HOR + (C.CAM - Y) * k, k }; };
const BOARD = { x: 34, y: 30, w: 380 };

let ball = null, me, cpu, you = 0, them = 0, state = 'hello', hits = 0, wonPoint = false, flight = 0;
let layers = {}, ring, ringOn = 0, ballG, ballSh, meImg, cpuImg, numYou, numThem, flash, lastT = 0, keys = {};

// ---------- your racket: the one Mac drew, or one you bought at the Department Store ----------
const myGear = () => (window.tbItems || []).filter(i => i.gear === GAME && window.tbOwns && tbOwns(i.id));
const gearId = () => { const id = SAVE.get(GAME + 'Gear', ''); return myGear().some(i => i.id === id) ? id : ''; };
const gearPic = () => gearId() ? tbItemPic(gearId()) : PIC.racket;
function showGear() {   // the choice is only there when you own one
  const own = myGear(), now = gearId(), noun = GAME === 'tennis' ? 'racket' : 'paddle';
  $('gear').hidden = $('gearSay').hidden = !own.length; $('gearSay').textContent = `Pick your ${noun}.`;
  $('gear').innerHTML = [{ id: '', name: `Gray ${noun}`, pic: PIC.racket }, ...own.map(i => ({ id: i.id, name: i.name, pic: tbItemPic(i.id) }))]
    .map(i => `<button class="gear-b" data-id="${i.id}" aria-label="${i.name}" aria-pressed="${i.id === now}"><img src="${i.pic}" alt=""></button>`).join('');
  $('hiPic').src = gearPic(); if (meImg) [meImg, ...ghosts].forEach(g => g.setAttribute('href', gearPic()));
}
$('gear').addEventListener('click', e => { const b = e.target.closest('.gear-b'); if (!b) return; SAVE.set(GAME + 'Gear', b.dataset.id); beep([[659, 0, .08], [784, .06, .12]]); showGear(); });

function drawRoom() {
  room.innerHTML = '';
  el('image', { href: PIC.court, x: 0, y: 0, width: 2000, height: 1116, preserveAspectRatio: 'none' }, room);
  ring = el('ellipse', { fill: '#ffe970', 'fill-opacity': .35, stroke: '#ffe970', 'stroke-width': 5, opacity: 0 }, room);   // where your shot will land
  ballSh = el('ellipse', { fill: '#12233f', opacity: 0 }, room);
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
  el('image', { href: PIC.net, x: C.net[0], y: C.net[1], width: C.net[2], height: C.net[3] }, room);
  for (const k of ['near', 'me']) layers[k] = el('g', {}, room);
  cpuImg = el('image', { href: PIC.blue, width: 356, height: 723 }, layers.cpu);
  ghosts.length = past.length = 0; for (let i = 0; i < 3; i++) ghosts.push(el('image', { href: gearPic(), width: 356, height: 723, preserveAspectRatio: 'xMidYMin meet', opacity: 0 }, layers.me));
  meImg = el('image', { href: gearPic(), width: 356, height: 723, preserveAspectRatio: 'xMidYMin meet' }, layers.me);
  ballG = el('g', {}, layers.near);
  el('image', { href: PIC.ball, x: -1, y: -1, width: 2, height: 2 }, ballG);
  flash = el('text', { x: 1000, y: 600, 'text-anchor': 'middle', 'font-family': 'Verdana, Geneva, sans-serif', 'font-weight': 'bold', 'font-size': 110, fill: '#5fae7a', stroke: '#fff', 'stroke-width': 14, 'paint-order': 'stroke', opacity: 0, class: 'flash' }, room);
}
// a racket: its head is the top 390 of the picture, centered at (178, 196); the hand holds it at (178, 610).
// the swing (Mac, Dec 24, 2026: swatted, not bounced off a stiff board): a is how far it has swung, -1 pulled back, 0 at the ball, 1 swung through
// (times its direction). It turns from the hand, comes closer when pulled back, reaches away into the court when swung, and its face turns a little.
function placeRacket(img, p, a, back, lean) {
  const sc = RACKET * size(p.k) / 356, n = Math.min(1.2, Math.abs(a)), z = 1 + (back ? .1 : -.13) * n, turn = 1 - .24 * n;
  img.setAttribute('transform', `translate(${p.x} ${p.y - (back ? -14 : 26) * n * size(p.k)}) scale(${sc}) translate(0 414) rotate(${a * (back ? 38 : 56) + lean}) scale(${z * turn} ${z}) translate(-178 -610)`);
}
const ease = v => v * v * (3 - 2 * v), WIND = .52, SWAT = .13;
const windUp = t => t > WIND ? 0 : t > SWAT ? -ease((WIND - t) / (WIND - SWAT)) : -Math.max(0, t / SWAT);   // t: seconds until the ball is there
const swingOn = t => t < .1 ? 1 - (1 - t / .1) ** 2 : t < .2 ? 1 : t < .55 ? 1 - ease((t - .2) / .35) : 0;   // t: seconds since the hit
function swing(m, dt, until, dir) {   // m: you or the computer
  if (m.stop > 0) { m.a += (0 - m.a) * Math.min(1, dt * 60); return; }   // the ball is on the strings: the head meets it
  m.fw += dt;
  const on = m.fw < .55, want = on ? swingOn(m.fw) * m.dir * m.amp : windUp(until) * dir;
  m.a += (want - m.a) * Math.min(1, dt * (on ? 40 : 26)); m.back = !on && m.a * dir < 0;
}
const ghosts = [], past = [];
function draw(t) {
  const c = scr(cpu.X, cpu.Y, CD); placeRacket(cpuImg, c, cpu.a, cpu.back, cpu.X / U * 6);
  const m = scr(me.X, me.Y, PD); 
  // the head trails a little behind a quick hand, like a loose wrist; a fast swing leaves a soft blur of the racket behind it
  const loose = Math.max(-1, Math.min(1, me.px / 2200)) * (me.fw < .55 ? 0 : -13);
  me.lean += (loose - me.lean) * .3; placeRacket(meImg, m, me.a, me.back, me.X / U * -10 + me.lean);
  past.unshift(meImg.getAttribute('transform')); past.length = Math.min(past.length, 4);
  const fast = me.fw < .16 ? me.amp : 0; ghosts.forEach((g, i) => { g.setAttribute('opacity', fast * (.26 - i * .07)); if (past[i + 1]) g.setAttribute('transform', past[i + 1]); });
  ring.setAttribute('opacity', ringOn);
  if (!ball || ball.D < 1.6 - C.Z0) { ballG.style.display = 'none'; ballSh.setAttribute('opacity', 0); return; }
  ballG.style.display = '';
  const p = scr(ball.X, ball.Y, ball.D), r = ballR(ball.D) * p.k;
  const layer = ball.D > CD ? layers.behind : ball.D > NETD ? layers.far : layers.near;
  if (ballG.parentNode !== layer) layer.appendChild(ballG);
  ballG.setAttribute('transform', `translate(${p.x} ${p.y}) rotate(${ball.spin}) scale(${r * (me.stop > 0 ? 1.16 : 1)} ${r * (me.stop > 0 ? .9 : 1)})`);
  ballG.style.opacity = ball.fade;
  // its shadow on the floor right under it, smaller and lighter the higher it goes
  const s = scr(ball.X, 0, ball.D), up = Math.min(1, ball.Y / 3);
  ballSh.setAttribute('cx', s.x); ballSh.setAttribute('cy', s.y); ballSh.setAttribute('rx', r * (1 - up * .4)); ballSh.setAttribute('ry', r * (.4 - up * .15));
  ballSh.setAttribute('opacity', (.36 - up * .18) * ball.fade);
}

// ---------- the task bar: hit the ball back, win a point, play to 5 ----------
const CHECK = '<svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="17" fill="#5fae7a"/><path d="M10 18.5 L16 24 L26 12" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
function setTasks() {
  const stage = state === 'done' ? 3 : wonPoint ? 2 : hits ? 1 : 0;
  const pill = (i, words, pic) => `<div class="task${stage > i ? ' done' : stage === i ? ' cur pop' : ''}">${stage > i ? CHECK : `<img src="${pic}" alt="">`}<span>${words}</span></div>`;
  const html = [pill(0, 'Hit the ball back', PIC.ball), pill(1, 'Win a point', gearPic()), pill(2, 'Play to ' + WIN, ART.board)].join('<i class="trail"></i>');
  if ($('tasks').dataset.s !== String(stage)) { $('tasks').innerHTML = html; $('tasks').dataset.s = stage; }
}
let guideT;
function say(words) { const g = $('guide'); g.classList.add('hide'); clearTimeout(guideT); guideT = setTimeout(() => { g.textContent = words; g.classList.toggle('hide', !words); }, 180); }

// ---------- your paddle follows the mouse, track pad or finger (a finger holds it a little above, so you can see it) ----------
function toRoom(e) { const p = room.createSVGPoint(); p.x = e.clientX; p.y = e.clientY; return p.matrixTransform(room.getScreenCTM().inverse()); }
const REACHX = 860 / KME;
function aim(e) {
  const q = toRoom(e), y = q.y - (e.pointerType === 'touch' ? 90 : 0);
  me.tx = Math.max(-REACHX, Math.min(REACHX, (q.x - 1000) / KME)); me.ty = Math.max(C.LOW, Math.min(C.HIGH, C.CAM - (y - C.HOR) / KME));
}
room.addEventListener('pointermove', e => { if (me) aim(e); });
room.addEventListener('pointerdown', e => { e.preventDefault(); if (me) aim(e); });
addEventListener('keydown', e => { if (e.key.startsWith('Arrow')) { keys[e.key] = 1; e.preventDefault(); } });
addEventListener('keyup', e => { delete keys[e.key]; });

// ---------- shots: the ball flies in an arc to a spot on the court, over the net ----------
function shoot(Xt, Dt, T) {
  const b = ball;
  for (let i = 0; i < 12; i++, T += .06) {   // a slower, higher shot until it clears the net
    const vd = (Dt - b.D) / T, vy = (ballR(Dt) - b.Y + .5 * G * T * T) / T, tn = (NETD - b.D) / vd;
    if (tn <= 0 || b.Y + vy * tn - .5 * G * tn * tn > NETH + .25) break;
  }
  b.vx = (Xt - b.X) / T; b.vd = (Dt - b.D) / T; b.vy = (ballR(Dt) - b.Y + .5 * G * T * T) / T; b.bounced = 0; b.hitBy = b.vd > 0 ? 'me' : 'cpu';
}
async function serve() {
  state = 'serve'; ball = null; await wait(700);
  if (state !== 'serve') return;
  // the computer tosses the ball up over its end and hits it to you
  ball = { X: cpu.X, Y: cpu.Y + .2, D: CD - .1, vx: 0, vy: 0, vd: 0, spin: 0, fade: 0, bounced: 0 };
  for (let i = 1; i <= 6; i++) { ball.fade = i / 6; await wait(30); }
  flight = SLOWEST; cpuHit(); state = 'play';
  say(hits ? '' : `Move your ${GAME === 'tennis' ? 'racket' : 'paddle'} to hit the ball. Swipe to aim it!`);
}
function cpuHit() {
  cpu.fw = 0; cpu.dir = cpu.X > 0 ? -1 : 1; beep([[620, 0, .05]], 'triangle');
  shoot((Math.random() * 2 - 1) * .48 * U, C.NEAR[0] + Math.random() * (C.NEAR[1] - C.NEAR[0]), flight);
}
// aiming (Mac, Dec 24, 2026): the ball goes the way you swipe as you hit it. Chasing the ball is not a swipe: only how much faster than the ball
// your racket moves counts, and so does the follow-through (keep swiping for a moment after the hit and the ball follows). No swipe: it goes
// back toward the middle of the court. Swipe up for a long shot, down for a short one. A yellow ring shows where it will land.
const FOLLOW = .3, soft = (v, dead, full) => Math.sign(v) * Math.max(0, Math.min(1, (Math.abs(v) - dead) / (full - dead)));
function meHit(dx) {
  const b = ball;
  // how hard you swing: a quick swipe is a fast, long shot, a gentle one an easy return
  const hard = Math.max(0, Math.min(1, (Math.hypot(me.sw, me.py) - 350) / 1900));
  me.fw = 0; me.amp = .7 + hard * .5; me.stop = .055 + hard * .03;   // the ball sits on the strings for a blink
  hits++; setTasks(); beep([[700 - hard * 180, 0, .05], [230 - hard * 50, 0, .07 + hard * .04]], 'triangle');
  b.aim = soft(me.sw, 420, 1500); me.sw = 0; me.on = 9; b.from = b.X / U * .3 + Math.max(-1, Math.min(1, dx / RW)) * .1; b.tx0 = me.tx; b.since = 0;
  const up = Math.max(-1, Math.min(1, soft(me.py, 300, 1600) + hard * .25));
  flight = Math.max(FASTEST, flight * .98);
  b.Dt = Math.min(C.FAR[1], Math.max(C.FAR[0], (C.FAR[0] + C.FAR[1]) / 2 + up * (C.FAR[1] - C.FAR[0]) / 2));
  shoot(U * land(b), b.Dt, flight + .05 - hard * .36); steer(0);
  if (hits === 1) say('');
}
const slide = b => (scr(b.X, 0, b.D).x - scr(b.X - b.vx * .05, 0, b.D - b.vd * .05).x) / .05;   // how fast the ball slides across the screen
const land = b => Math.max(-.7, Math.min(.7, b.from + b.aim * .7));   // the spot across the court, 0 is the middle
function steer(dt) {   // the follow-through turns the ball toward where you keep swiping
  const b = ball; b.since += dt;
  const more = soft((me.tx - b.tx0) * KME, 50, 260);
  if (Math.abs(more) > Math.abs(b.aim) || more * b.aim < 0 && Math.abs(more) > .5) b.aim += (more - b.aim) * Math.min(1, dt * 14);
  const X = U * land(b), left = (b.Dt - b.D) / b.vd; if (left > .1) b.vx = (X - b.X) / left;
  me.dir = Math.abs(b.aim) > .1 ? Math.sign(b.aim) : b.X > 0 ? -1 : 1;   // no swipe: it swings toward the middle
  const q = scr(X, 0, b.Dt), r = 62 * size(q.k); ring.setAttribute('cx', q.x); ring.setAttribute('cy', q.y); ring.setAttribute('rx', r); ring.setAttribute('ry', r * .3); ringOn = .95;
}

// ---------- every frame ----------
function tick(t) {
  const dt = Math.max(0, Math.min(.1, (t - (lastT || t)) / 1000)); lastT = t;
  if (me) {
    const kx = 1425 / KME * dt, ky = 1018 / KME * dt;
    if (keys.ArrowLeft) me.tx = Math.max(-REACHX, me.tx - kx); if (keys.ArrowRight) me.tx = Math.min(REACHX, me.tx + kx);
    if (keys.ArrowUp) me.ty = Math.min(C.HIGH, me.ty + ky); if (keys.ArrowDown) me.ty = Math.max(C.LOW, me.ty - ky);
    // how fast you swipe, in screen pixels a second, over the last moment
    const q = Math.min(1, dt * 18); me.px += (((me.tx - me.lx) * KME) / Math.max(dt, .001) - me.px) * q; me.py += (((me.ty - me.ly) * KME) / Math.max(dt, .001) - me.py) * q; me.lx = me.tx; me.ly = me.ty;
    // help reaching the ball (Mac, Dec 24, 2026): as it comes over the net your racket leans toward where the ball will be, when you are on the right side of it
    // a swipe that starts a little early still counts: it is remembered for a moment, and a racket that was just at the ball stays with it
    let gx = me.tx, gy = me.ty; me.sw *= Math.exp(-dt * 3.5); me.on += dt;
    if (ball && ball.vd < 0) { const v = me.px - slide(ball); if (Math.abs(v) > Math.abs(me.sw)) me.sw = v; }
    if (ball && state === 'play' && ball.vd < 0 && ball.D < NETD + 1) {
      const D = Math.min(ball.D, PD + C.REACH * .6), wait = (D - ball.D) / ball.vd, X = ball.X + ball.vx * wait;
      if (Math.min(Math.abs(X - gx), Math.abs(ball.X - gx)) < RW * 1.2) me.on = 0;
      const stay = me.on < .3, near = stay ? 1 : Math.max(0, 1 - Math.max(0, Math.abs(X - gx) / RW - 1.6) / 1.4), soon = Math.min(1, (NETD + 1 - ball.D) / (NETD - PD) * 1.6);
      const late = ball.D < PD + C.REACH ? scr(ball.X, ball.Y, ball.D) : null;
      gx += (X - gx) * near * (stay ? Math.min(1, soon * 1.3) * .9 : soon * .75);
      if (late) gy += (C.CAM - (late.y - C.HOR) / KME - gy) * near * .8;
    }
    if (me.stop > 0 && ball) { const q = scr(ball.X, ball.Y, ball.D); gx = (q.x - 1000) / KME; gy = C.CAM - (q.y - C.HOR) / KME; }   // held on the ball while they touch
    me.X += (gx - me.X) * Math.min(1, dt * 22); me.Y += (gy - me.Y) * Math.min(1, dt * 22);
    {   // pull back as the ball comes, swat as it gets there; away from your swipe, or from the middle of the court
      const b = ball, on = b && state === 'play' && b.vd < 0, v = on ? me.px - slide(b) : 0, dir = Math.abs(v) > 450 ? Math.sign(v) : on && b.X > 0 ? -1 : 1;
      swing(me, dt, on && Math.abs(b.X - me.X) < RW * 3 ? (b.D - PD - C.REACH) / -b.vd : 9, dir);
    }
    if (ball && state === 'play' && ball.vd > 0 && ball.since !== undefined && ball.since < FOLLOW && !ball.bounced) steer(dt);
    if (!(ball && ball.vd > 0 && !ball.bounced)) ringOn = Math.max(0, ringOn - dt * 3);
    // the computer's paddle floats over its end, bobbing a little, and slides over to meet the ball
    let goal = 0;
    if (ball && state === 'play' && ball.vd > 0) { goal = ball.X + ball.vx * (CD - ball.D) / ball.vd + cpu.err; cpu.wait -= dt; }
    if (!(cpu.wait > 0)) cpu.X += Math.max(-cpu.speed * dt, Math.min(cpu.speed * dt, goal - cpu.X));
    cpu.Y = C.CY + Math.sin(t / 600) * .08; swing(cpu, dt, ball && state === 'play' && ball.vd > 0 ? (CD - ball.D) / ball.vd : 9, cpu.X > 0 ? -1 : 1);
  }
  if (me && me.stop > 0) me.stop -= dt;
  else if (ball && (state === 'play' || state === 'point')) for (let i = 0; i < 4; i++) if (ball) step(dt / 4);
  if (me) draw(t);
  requestAnimationFrame(tick);
}
function step(dt) {
  const b = ball, D0 = b.D;
  b.X += b.vx * dt; b.D += b.vd * dt; b.vy -= G * dt; b.Y += b.vy * dt; b.spin += (b.vd > 0 ? 190 : -190) * dt;
  const low = ballR(b.D);
  if (b.Y < low && b.vy < 0) {   // a bounce on the court
    b.Y = low; b.vy = -b.vy * C.UP; b.bounced++; if (b.bounced < 3) beep([[b.D > NETD ? 520 : 600, 0, .04]], 'triangle');
  }
  if (state !== 'play') { if (b.D < PD - 1.5 || b.D > CD + 4) b.fade = Math.max(0, b.fade - dt * 4); return; }
  // it reaches your paddle. The ball is hit when it LOOKS like it touches your paddle on the screen, in its last stretch
  // before your paddle (Mac, Dec 6, 2026): the ball keeps sliding down the screen as it comes closer, so chasing it down works
  if (b.vd < 0 && b.D < PD + C.REACH) {
    const p = scr(me.X, me.Y, PD), q = scr(b.X, b.Y, b.D), face = RACKET / 2;
    if (Math.hypot(q.x - p.x, q.y - p.y) < face * 1.35 + ballR(b.D) * q.k) { meHit(b.X - me.X); return; }
    if (b.D < PD - .9 || b.D < PD && b.bounced > 1) {   // a moment past your racket still counts, then it is gone
      const dx = b.X - me.X, dy = b.Y - me.Y;
      if (Math.abs(dx) < RW * 1.1 && Math.abs(dy) < RW * 1.5) meHit(dx);
      else point('cpu');
    }
  }
  // it reaches the computer's paddle; now and then the computer can't get there in time
  else if (b.vd > 0 && D0 <= CD && b.D > CD) {
    if (Math.abs(b.X - cpu.X) < .14 * U) { b.D = CD; flight = Math.max(FASTEST, flight * .97); newCpuMiss(); cpuHit(); }
    else point('me');
  }
}
function newCpuMiss() {   // how the computer plays the next ball: a short wait before it moves, a little off sometimes
  cpu.wait = .3 + Math.random() * .22; cpu.err = U * (Math.random() < .12 ? (Math.random() < .5 ? -1 : 1) * (.12 + Math.random() * .08) : (Math.random() - .5) * .06);
}
async function point(who) {
  state = 'point';
  if (who === 'me') { you++; numYou.textContent = you; pop(numYou); wonPoint = true; setTasks(); flashText('Your point!', '#5fae7a'); beep([[523, 0, .1], [659, .1, .1], [784, .2, .2]]); }
  else { them++; numThem.textContent = them; pop(numThem); flashText('Blue scored', '#4a9be0'); beep([[392, 0, .14], [330, .12, .2]], 'sine'); say(`Move your ${GAME === 'tennis' ? 'racket' : 'paddle'} in front of the ball.`); }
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
  if (window.tbActivity) tbActivity(GAME);   // the health meter
  const won = you > them;
  SAVE.set(GAME + 'Played', SAVE.get(GAME + 'Played', 0) + 1); if (won) SAVE.set(GAME + 'Won', SAVE.get(GAME + 'Won', 0) + 1);
  { const p = GAME === 'tennis' ? 'tn' : 'pb'; setTimeout(() => window.tbTrophy && tbTrophy([won && p + 1, you - them >= 3 && p + 2, won && !them && p + 3].filter(Boolean)), 1300); }   // trophies (Mac, Dec 24, 2026)
  $('adPic').src = gearPic();
  $('adTitle').textContent = won ? 'You won!' : 'Good try!';
  $('adText').textContent = won ? `You beat the computer ${you} to ${them}.` : `You scored ${you}. Play again to beat it!`;
  openOverlay($('allDone')); if (won && window.tbSparkle) tbSparkle($('adTitle'), 22);
  beep(won ? [[523, 0, .1], [659, .1, .1], [784, .2, .1], [1047, .3, .35]] : [[440, 0, .12], [392, .12, .2]]);
}

// ---------- the start and the end ----------
function openOverlay(o) { o.classList.add('open'); o.setAttribute('aria-hidden', 'false'); }
function closeOverlay(o) { o.classList.remove('open'); o.setAttribute('aria-hidden', 'true'); }
function newGame() {
  you = 0; them = 0; hits = 0; wonPoint = false; ball = null; state = 'hello'; ringOn = 0; flight = SLOWEST;
  me = me || { X: 0, Y: C.REST, tx: 0, ty: C.REST, px: 0, py: 0, sw: 0, on: 9, lx: 0, ly: C.REST, fw: 9, a: 0, dir: 1, amp: 1, lean: 0, stop: 0 };
  cpu = { X: 0, Y: C.CY, speed: .85 * U, wait: 0, err: 0, fw: 9, a: 0, dir: 1, amp: .9 };
  if (numYou) { numYou.textContent = '0'; numThem.textContent = '0'; }
  $('tasks').dataset.s = ''; setTasks();
}
function start() { say(`Move your ${GAME === 'tennis' ? 'racket' : 'paddle'} to hit the ball. Swipe to aim it!`); serve(); }
$('adAgain').addEventListener('click', () => { closeOverlay($('allDone')); beep([[523, 0, .1], [659, .08, .15]]); newGame(); if (myGear().length) { showGear(); openOverlay($('hello')); } else start(); });
$('adTown').addEventListener('click', () => { location.href = '../index.html#recCourts'; });   // back at the courts
$('hiGo').addEventListener('click', () => { closeOverlay($('hello')); beep([[523, 0, .1], [659, .08, .1], [784, .16, .2]]); start(); });
const NAME = GAME === 'tennis' ? 'Tennis' : 'Pickleball';
document.title = NAME; document.querySelectorAll('.game-name').forEach(n => { n.textContent = NAME; }); room.setAttribute('aria-label', NAME);
$('hiTitle').textContent = `Play ${GAME}!`;
$('hiText').textContent = `Move your ${GAME === 'tennis' ? 'racket' : 'paddle'} in front of the ball to hit it back. Swipe left or right to aim. First to 5 points wins!`;
drawRoom(); showGear();
