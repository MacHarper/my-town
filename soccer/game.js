// ---------- Soccer (Mac, Dec 6, 2026) ----------
// The near goal on the Rec Center's soccer field opens this. Mac's field with the goal far away, and Mac's ball on the center spot.
// Flick the ball with a finger (iPad) or click, drag and let go (track pad or mouse) toward the net. The way you flick is the way it goes;
// a harder flick goes higher (too hard flies over the bar, too soft stops short). A goal counts when the ball hits the target hanging in the goal. 5 kicks. Nothing is paid; saves soccer: played, best.
const NS = 'http://www.w3.org/2000/svg', room = document.getElementById('room'), $ = id => document.getElementById(id);
const beep = (n, t) => window.tbBeep && tbBeep(n, t);
const el = (tag, at, parent) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); if (parent) parent.appendChild(e); return e; };
const wait = ms => new Promise(r => setTimeout(r, ms));

// the field picture's own numbers (2000 x 1116): the goal's posts (inside edges 900 and 1102), the crossbar's underside (559) and the goal line (640).
// The picture is shown zoomed in a little (ZOOM about 1000, 300), so the goal looks closer (Mac, Dec 6, 2026).
// The ball rests on the grass at (1000, 820) in the picture, above the directions: the goal is about 2.8 times farther from you than the ball.
const KICKS = 5, ZOOM = 1.25, ZX = 1000, ZY = 300, BX = 1000, BG = 820, HOR = 541;   // HOR: the horizon where far things meet
const ZG = (BG - HOR) / (640 - HOR), R0 = 70 * (BG - HOR) / (1036 - HOR);           // ZG: how many times farther the goal is; R0: the ball's size here
const D0 = 1000, L = (ZG - 1) * D0;                                                  // near sizes: the ball is D0 from you, the goal line L past the ball
const POST = [(900 - BX) * ZG, (1102 - BX) * ZG], BAR = (640 - 559) * ZG;          // the goal in near sizes: posts and the crossbar's height
const NET = { x: 880, y: 545, w: 242, h: 103 };   // the white posts and net laid over a ball that is inside the goal (soccer/cut_art.py)
const GRAV = 1600, TR = 68;                       // gravity (near sizes a second, every second) and the target's size (a little smaller, Mac Dec 6, 2026)
const scr = (X, Y, z) => ({ x: BX + X / z, y: HOR + (BG - HOR - Y) / z, g: HOR + (BG - HOR) / z, r: R0 / z });   // near sizes at depth z -> the picture
const zoomed = (x, y) => ({ x: ZX + (x - ZX) * ZOOM, y: ZY + (y - ZY) * ZOOM });   // the picture -> the screen

let ball, kicks, goals, state = 'hello', flicked = false, drag = null, ballG, ballImg, ballSh, netImg, numGoals, numKicks, flash, world, target, tgt, spots = [];

function drawRoom() {
  room.innerHTML = '';
  world = el('g', { transform: `translate(${ZX * (1 - ZOOM)} ${ZY * (1 - ZOOM)}) scale(${ZOOM})` }, room);
  el('image', { href: ART.field, x: 0, y: 0, width: 2000, height: 1116 }, world);
  // the scoreboard shows your goals and the kicks left
  const word = (x, y, t, c, size) => { const e = el('text', { x, y, 'text-anchor': 'middle', 'dominant-baseline': 'central', 'font-family': 'Verdana, Geneva, sans-serif', 'font-weight': 'bold', 'font-size': size, fill: c }, world); e.textContent = t; return e; };
  word(920, 363, 'GOALS', '#5a3b0c', 12); word(1085, 363, 'KICKS', '#fff', 12);
  numGoals = word(919, 411, '0', '#ffd45c', 40); numKicks = word(1087, 411, KICKS, '#ff9a8f', 40);
  target = el('g', {}, world);   // the target hangs from the crossbar on two cords
  ballSh = el('ellipse', { fill: '#1d3a12', opacity: .3 }, world);
  ballG = el('g', {}, world);
  ballImg = el('image', { href: ART.ball, x: -1, y: -1, width: 2, height: 2 }, ballG);
  netImg = el('image', { href: ART.net, x: NET.x, y: NET.y, width: NET.w, height: NET.h, opacity: 0 }, world);   // only shows over a ball in the goal
  flash = el('text', { x: 1000, y: 820, 'text-anchor': 'middle', 'font-family': 'Verdana, Geneva, sans-serif', 'font-weight': 'bold', 'font-size': 120, fill: '#5fae7a', stroke: '#fff', 'stroke-width': 14, 'paint-order': 'stroke', opacity: 0, class: 'flash' }, room);
}
// the target's spot each kick: the 4 corners of the goal in a mixed-up order, then the middle (Mac, Dec 6, 2026)
function newTarget() {
  if (!spots.length) {
    const xs = [POST[0] + TR + 22, POST[1] - TR - 22], lo = TR + 4, hi = BAR - TR - 6;
    spots = [[xs[0], hi], [xs[1], hi], [xs[0], lo], [xs[1], lo]].sort(() => Math.random() - .5).concat([[(POST[0] + POST[1]) / 2, (lo + hi) / 2]]);
  }
  const k = Math.min(KICKS - (kicks ?? KICKS), spots.length - 1);
  tgt = { X: spots[k][0], Y: spots[k][1], pop: 0 };
  drawTarget(0);
}
function drawTarget(t) {
  const c = scr(tgt.X, tgt.Y - R0, ZG), r = TR / ZG, top = scr(tgt.X, BAR - R0, ZG).y;   // scr places a ball's bottom: take R0 off to place a center
  target.innerHTML = '';
  // hit: it pops, a quick puff bigger and gone, and stays gone until the next kick
  const p = tgt.pop ? Math.min(1, (t - tgt.pop) / 220) : 0; if (p >= 1) return;
  const g = el('g', { opacity: 1 - p }, target);
  if (!p) for (const dx of [-.6, .6]) el('line', { x1: c.x + dx * r, y1: top, x2: c.x + dx * r, y2: c.y - r * .8, stroke: '#5b6470', 'stroke-width': 1.2 }, g);
  const s = 1 + p * .6;   // the rings: red, white, red, white and a red middle
  [[1, '#d94c45'], [.8, '#fff'], [.6, '#d94c45'], [.4, '#fff'], [.2, '#d94c45']].forEach(([k, f]) => el('circle', { cx: c.x, cy: c.y, r: r * k * s, fill: f, stroke: k === 1 ? '#7a2622' : 'none', 'stroke-width': .9 }, g));
  if (p) for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, d = r * (1.1 + p * 1.2); el('circle', { cx: c.x + Math.cos(a) * d, cy: c.y + Math.sin(a) * d, r: r * .14 * (1 - p), fill: i % 2 ? '#fff' : '#d94c45' }, g); }
}
function draw(t) {
  const p = scr(ball.X, ball.Y, ball.z);
  ballG.setAttribute('transform', `translate(${p.x} ${p.y - p.r}) rotate(${ball.spin}) scale(${p.r})`);
  ballG.style.opacity = ball.fade;
  // its shadow sits on the grass right under it, smaller and lighter the higher it goes
  const up = Math.min(1, ball.Y / 500);
  ballSh.setAttribute('cx', p.x + p.r * .15); ballSh.setAttribute('cy', p.g - p.r * .04);
  ballSh.setAttribute('rx', p.r * (.95 - up * .35)); ballSh.setAttribute('ry', p.r * (.2 - up * .07));
  ballSh.setAttribute('opacity', (.3 - up * .15) * ball.fade);
  netImg.setAttribute('opacity', ball.inNet ? 1 : 0);
  // past the goal line the ball is behind the target; in front of it, the ball is in front
  const behind = ball.z > ZG;
  if (behind && target.nextSibling) world.appendChild(target);
  if (!behind && target.nextSibling !== ballSh) world.insertBefore(target, ballSh);
  if (tgt) drawTarget(t);
}

// ---------- the task bar: flick the ball, score a goal, take 5 kicks ----------
const CHECK = '<svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="17" fill="#5fae7a"/><path d="M10 18.5 L16 24 L26 12" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
function setTasks() {
  const stage = state === 'done' ? 3 : goals ? 2 : flicked ? 1 : 0;
  const pill = (i, words, pic) => `<div class="task${stage > i ? ' done' : stage === i ? ' cur pop' : ''}">${stage > i ? CHECK : `<img src="${pic}" alt="">`}<span>${words}</span></div>`;
  const html = [pill(0, 'Flick the ball', ART.ball), pill(1, 'Hit the target', ART.goal), pill(2, 'Take ' + KICKS + ' kicks', ART.ball)].join('<i class="trail"></i>');
  if ($('tasks').dataset.s !== String(stage)) { $('tasks').innerHTML = html; $('tasks').dataset.s = stage; }
}
let guideT;
function say(words) { const g = $('guide'); g.classList.add('hide'); clearTimeout(guideT); guideT = setTimeout(() => { g.textContent = words; g.classList.toggle('hide', !words); }, 180); }

// ---------- the flick: press on the ball, swipe toward the net, let go ----------
function toRoom(e) { const p = room.createSVGPoint(); p.x = e.clientX; p.y = e.clientY; const q = p.matrixTransform(room.getScreenCTM().inverse()); return { x: q.x, y: q.y, t: performance.now() }; }
room.addEventListener('pointerdown', e => {
  e.preventDefault(); if (state !== 'ready') return;
  const q = toRoom(e), p = scr(0, 0, 1), c = zoomed(p.x, p.y - p.r);
  if (Math.hypot(q.x - c.x, q.y - c.y) > p.r * ZOOM * 3.2 && q.y < 760) { say('Put your finger on the ball, then flick it.'); return; }   // near the ball, or anywhere low on the screen
  drag = [q]; try { room.setPointerCapture(e.pointerId); } catch (er) {}
});
room.addEventListener('pointermove', e => { if (drag) { drag.push(toRoom(e)); if (drag.length > 30) drag.shift(); } });
room.addEventListener('pointerup', e => {
  if (!drag) return; const q = toRoom(e); drag.push(q);
  const old = drag.find(d => q.t - d.t <= 110) || drag[0], first = drag[0]; drag = null;
  const dt = Math.max(.016, (q.t - old.t) / 1000);
  let vx = (q.x - old.x) / dt, vy = (q.y - old.y) / dt;
  if (Math.hypot(vx, vy) < 300) { vx = (q.x - first.x) / Math.max(.05, (q.t - first.t) / 1000); vy = (q.y - first.y) / Math.max(.05, (q.t - first.t) / 1000); }   // a slow drag still counts
  if (vy > -150) { say('Flick it up toward the net.'); return; }
  kick(vx, vy);
});
room.addEventListener('pointercancel', () => { drag = null; });

// ---------- the kick: real flight. The ball goes the way you flick, gravity pulls it down the whole time ----------
// On the screen, a line along the grass from the ball heads for one point on the horizon. The flick's line meets the horizon there,
// so the ball's shadow runs right along your flick and the ball crosses the goal line right above where you aimed.
let fly = null;
function kick(vx, vy) {
  state = 'flying'; kicks--; numKicks.textContent = kicks; say('');
  if (!flicked) { flicked = true; setTasks(); }
  const speed = Math.hypot(vx, vy), side = vx / -vy * (BG - HOR) / D0;   // sideways for each step forward
  let vd, vup = 0;
  if (speed < 1500) {   // a soft flick rolls along the grass: friction slows it (too soft stops short of the goal)
    const dist = L * (speed - 250) / 850; vd = Math.sqrt(2 * 900 * Math.max(60, dist));
  } else {              // a harder flick is in the air: it crosses the goal line higher (5% more float than before, Mac Dec 6, 2026)
    vd = Math.min(4500, Math.max(1800, speed)); const T = L / vd, H = .0368 * (speed - 1500);
    vup = H / T + GRAV * T / 2;   // the launch that, with gravity, crosses the goal line H high
  }
  beep([[330, 0, .06], [220, .03, .08]], 'triangle');
  Object.assign(ball, { D: 0, vd, vx: side * vd, vy: vup, rolling: vup === 0 });
  fly = { t: performance.now(), last: performance.now(), res: null, crossed: false, hitTarget: false, still: 0, at: 0 };
}
function step(dt) {
  const b = ball, f = fly, D1 = b.D + b.vd * dt;
  if (!f.crossed && b.vd > 0 && D1 >= L) {   // it reaches the goal line: where is it?
    const u = (L - b.D) / (b.vd * dt), X = b.X + b.vx * dt * u, Yc = b.Y + (b.vy - GRAV * dt * u / 2) * dt * u + R0;   // its center there
    f.crossed = true;
    const inX = X > POST[0] && X < POST[1], nearPost = Math.min(Math.abs(X - POST[0]), Math.abs(X - POST[1])) < R0 * .5;
    if (Yc < BAR + R0 * .5 && nearPost) f.res = 'post';
    else if (inX && Math.abs(Yc - BAR) < R0 * .5) f.res = 'bar';
    else if (inX && Yc < BAR) { f.res = 'goal'; f.hitTarget = Math.hypot(X - tgt.X, Yc - tgt.Y) < TR + R0 * .8; if (f.hitTarget) tgt.pop = performance.now(); }   // touching the target counts
    else f.res = Yc >= BAR ? 'high' : 'wide';
    if (f.res === 'post' || f.res === 'bar') {   // it bounces back off the frame
      b.D = L - 1; b.vd = -b.vd * .35; b.vx = -b.vx * .5 + (X < 0 ? 1 : -1) * (f.res === 'post' ? 140 : 0); if (f.res === 'bar') b.vy = -Math.abs(b.vy) * .4;
      beep([[880, 0, .05], [660, .04, .12]], 'square');
    }
    f.at = performance.now(); announce(f.res, f.hitTarget);   // the result shows the moment it gets there, not after the ball stops
  }
  if (f.res !== 'post' && f.res !== 'bar' || D1 < L) b.D = D1;
  if (f.res === 'goal' && b.D > L + 140) { b.D = L + 140; b.vd = 0; b.vx *= .2; b.vy = Math.min(b.vy, 0); }   // the net stops it; it drops inside
  b.X += b.vx * dt;
  if (b.rolling) { const v = Math.hypot(b.vd, b.vx), dv = Math.min(v, 900 * dt); if (v > 0) { b.vd -= b.vd / v * dv; b.vx -= b.vx / v * dv; } }
  else {
    b.vy -= GRAV * dt; b.Y += b.vy * dt;
    if (b.Y <= 0) {   // it lands and bounces a little lower each time, then rolls
      b.Y = 0; b.vy = -b.vy * .45;
      if (b.vy < 120) { b.vy = 0; b.rolling = true; }
    }
  }
  b.z = 1 + Math.max(-.5, b.D) / D0;
  b.spin += (Math.abs(b.vd) + Math.abs(b.vx)) * dt * .25 * (b.vx < 0 ? -1 : 1);
  if ((f.res === 'high' || f.res === 'wide') && b.D > L * 1.15) b.fade = Math.max(0, b.fade - dt * 2.5);
  b.inNet = f.res === 'goal' && b.D > L + 10;
  if (b.rolling && Math.hypot(b.vd, b.vx) < 30) f.still += dt; else f.still = 0;
}
function tick(t) {
  if (fly && ball) {
    const dt = Math.min(.05, (t - fly.last) / 1000); fly.last = t;
    for (let i = 0; i < 4; i++) step(dt / 4);
    const age = t - fly.t, f = fly;
    if (ball.fade <= 0 || f.still > .25 || age > 4000 || (f.at && t - f.at > 950)) end(f.res || (ball.D < L ? 'short' : 'wide'), f.hitTarget, !f.at);
  }
  if (ball) draw(t);
  requestAnimationFrame(tick);
}
async function end(res, hit, now) {
  fly = null;
  if (now) announce(res, hit);
  await wait(res === 'goal' && hit ? 350 : 700);
  if (kicks <= 0) return finish();
  // the ball fades away and a new one sits on the center spot
  for (let i = 1; i <= 6; i++) { ball.fade = Math.min(ball.fade, 1 - i / 6); await wait(25); }
  newBall(); newTarget();
  for (let i = 1; i <= 6; i++) { ball.fade = i / 6; await wait(25); }
  state = 'ready'; if (res === 'goal' && hit) say(kicks === 1 ? 'Last kick!' : 'Flick the ball at the target.');
}
function announce(res, hit) {
  if (res === 'goal' && hit) {
    goals++; numGoals.textContent = goals; numGoals.classList.remove('pop'); void numGoals.getBBox(); numGoals.classList.add('pop');
    beep([[523, 0, .1], [659, .1, .1], [784, .2, .1], [1047, .3, .3]]); flashText('Goal!', '#5fae7a'); setTasks();
  } else {
    beep([[392, 0, .14], [330, .12, .2]], 'sine');
    flashText({ goal: 'Missed the target', high: 'Over the bar', wide: 'Missed', post: 'Hit the post', bar: 'Hit the bar' }[res] || 'Too soft', '#4a9be0');
    say({ goal: 'So close! Aim right at the target.', high: 'A softer flick keeps it low.', wide: 'Flick it at the target.', post: 'Aim a little more inside the goal.', bar: 'A softer flick keeps it lower.' }[res] || 'Flick a little harder.');
  }
}
function flashText(words, c) {
  flash.textContent = words; flash.setAttribute('fill', c);
  flash.classList.remove('show'); void flash.getBBox(); flash.classList.add('show');
}
function finish() {
  state = 'done'; setTasks(); say('');
  SAVE.set('played', SAVE.get('played', 0) + 1); if (goals > SAVE.get('best', 0)) SAVE.set('best', goals);
  $('adPic').src = ART.ball;
  $('adTitle').textContent = goals >= 3 ? 'Great kicking!' : goals ? 'Nice kicking!' : 'Good try!';
  $('adText').textContent = `You scored ${goals} ${goals === 1 ? 'goal' : 'goals'} in ${KICKS} kicks.`;
  openOverlay($('allDone')); if (goals && window.tbSparkle) tbSparkle($('adTitle'), 22);
  beep(goals ? [[523, 0, .1], [659, .1, .1], [784, .2, .1], [1047, .3, .35]] : [[440, 0, .12], [392, .12, .2]]);
}

// ---------- the start and the end ----------
function openOverlay(o) { o.classList.add('open'); o.setAttribute('aria-hidden', 'false'); }
function closeOverlay(o) { o.classList.remove('open'); o.setAttribute('aria-hidden', 'true'); }
function newBall() { ball = { X: 0, Y: 0, D: 0, z: 1, vd: 0, vx: 0, vy: 0, spin: 0, fade: ball ? ball.fade : 1, inNet: false, rolling: true }; }
function newGame() {
  kicks = KICKS; goals = 0; flicked = false; fly = null; ball = null; spots = []; newBall(); if (target) newTarget(); state = 'hello';
  if (numGoals) { numGoals.textContent = '0'; numKicks.textContent = KICKS; }
  $('tasks').dataset.s = ''; setTasks();
}
function start() { state = 'ready'; say('Flick the ball at the target.'); }
$('adAgain').addEventListener('click', () => { closeOverlay($('allDone')); beep([[523, 0, .1], [659, .08, .15]]); newGame(); start(); });
$('adTown').addEventListener('click', () => { location.href = '../index.html#recField'; });   // back on the Rec Center's soccer field
$('hiGo').addEventListener('click', () => { closeOverlay($('hello')); beep([[523, 0, .1], [659, .08, .1], [784, .16, .2]]); start(); });
drawRoom(); newTarget();
