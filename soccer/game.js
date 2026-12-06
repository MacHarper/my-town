// ---------- Soccer (Mac, Dec 6, 2026) ----------
// The near goal on the Rec Center's soccer field opens this. Mac's field with the goal far away, and Mac's ball on the center spot.
// Flick the ball with a finger (iPad) or click, drag and let go (track pad or mouse) toward the net. The way you flick is the way it goes;
// a harder flick goes higher (too hard flies over the bar, too soft stops short). 5 kicks. Nothing is paid; saves soccer: played, best.
const NS = 'http://www.w3.org/2000/svg', room = document.getElementById('room'), $ = id => document.getElementById(id);
const beep = (n, t) => window.tbBeep && tbBeep(n, t);
const el = (tag, at, parent) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); if (parent) parent.appendChild(e); return e; };
const wait = ms => new Promise(r => setTimeout(r, ms));

// the field picture's own numbers (2000 x 1116): the goal's posts (inside edges 900 and 1102), the crossbar's underside (559) and the goal line (640);
// the ball rests on the center spot (1000, 1036)
const KICKS = 5, R0 = 70, BX = 1000, BG = 1036;
const ZG = 5, HOR = BG - (BG - 640) * ZG / (ZG - 1);   // the goal is 5 times farther than the ball: the horizon where far things meet
const POST = [(900 - BX) * ZG, (1102 - BX) * ZG], BAR = (640 - 559) * ZG;   // the goal in near sizes: posts at x -500 and 510, the bar 405 high
const NET = { x: 880, y: 545, w: 242, h: 103 };   // the white posts and net laid over a ball that is inside the goal (soccer/cut_art.py)
const scr = (X, Y, z) => ({ x: BX + X / z, y: HOR + (BG - HOR - Y) / z, g: HOR + (BG - HOR) / z, r: R0 / z });   // near sizes at depth z -> the picture

let ball, kicks, goals, state = 'hello', flicked = false, drag = null, ballG, ballImg, ballSh, netImg, numGoals, numKicks, flash;

function drawRoom() {
  room.innerHTML = '';
  el('image', { href: ART.field, x: 0, y: 0, width: 2000, height: 1116 }, room);
  // the scoreboard shows your goals and the kicks left
  const word = (x, y, t, c, size) => { const e = el('text', { x, y, 'text-anchor': 'middle', 'dominant-baseline': 'central', 'font-family': 'Verdana, Geneva, sans-serif', 'font-weight': 'bold', 'font-size': size, fill: c }, room); e.textContent = t; return e; };
  word(920, 363, 'GOALS', '#5a3b0c', 12); word(1085, 363, 'KICKS', '#fff', 12);
  numGoals = word(919, 411, '0', '#ffd45c', 40); numKicks = word(1087, 411, KICKS, '#ff9a8f', 40);
  ballSh = el('ellipse', { fill: '#1d3a12', opacity: .3 }, room);
  ballG = el('g', {}, room);
  ballImg = el('image', { href: ART.ball, x: -1, y: -1, width: 2, height: 2 }, ballG);
  netImg = el('image', { href: ART.net, x: NET.x, y: NET.y, width: NET.w, height: NET.h, opacity: 0 }, room);   // only shows over a ball in the goal
  flash = el('text', { x: 1000, y: 820, 'text-anchor': 'middle', 'font-family': 'Verdana, Geneva, sans-serif', 'font-weight': 'bold', 'font-size': 120, fill: '#5fae7a', stroke: '#fff', 'stroke-width': 14, 'paint-order': 'stroke', opacity: 0, class: 'flash' }, room);
}
function draw() {
  const p = scr(ball.X, ball.Y, ball.z);
  ballG.setAttribute('transform', `translate(${p.x} ${p.y - p.r}) rotate(${ball.spin}) scale(${p.r})`);
  ballG.style.opacity = ball.fade;
  // its shadow sits on the grass right under it, smaller and lighter the higher it goes
  const up = Math.min(1, ball.Y / 500);
  ballSh.setAttribute('cx', p.x + p.r * .15); ballSh.setAttribute('cy', p.g - p.r * .04);
  ballSh.setAttribute('rx', p.r * (.95 - up * .35)); ballSh.setAttribute('ry', p.r * (.2 - up * .07));
  ballSh.setAttribute('opacity', (.3 - up * .15) * ball.fade);
  netImg.setAttribute('opacity', ball.inNet ? 1 : 0);
}

// ---------- the task bar: flick the ball, score a goal, take 5 kicks ----------
const CHECK = '<svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="17" fill="#5fae7a"/><path d="M10 18.5 L16 24 L26 12" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
function setTasks() {
  const stage = state === 'done' ? 3 : goals ? 2 : flicked ? 1 : 0;
  const pill = (i, words, pic) => `<div class="task${stage > i ? ' done' : stage === i ? ' cur pop' : ''}">${stage > i ? CHECK : `<img src="${pic}" alt="">`}<span>${words}</span></div>`;
  const html = [pill(0, 'Flick the ball', ART.ball), pill(1, 'Score a goal', ART.goal), pill(2, 'Take ' + KICKS + ' kicks', ART.ball)].join('<i class="trail"></i>');
  if ($('tasks').dataset.s !== String(stage)) { $('tasks').innerHTML = html; $('tasks').dataset.s = stage; }
}
let guideT;
function say(words) { const g = $('guide'); g.classList.add('hide'); clearTimeout(guideT); guideT = setTimeout(() => { g.textContent = words; g.classList.toggle('hide', !words); }, 180); }

// ---------- the flick: press on the ball, swipe toward the net, let go ----------
function toRoom(e) { const p = room.createSVGPoint(); p.x = e.clientX; p.y = e.clientY; const q = p.matrixTransform(room.getScreenCTM().inverse()); return { x: q.x, y: q.y, t: performance.now() }; }
room.addEventListener('pointerdown', e => {
  e.preventDefault(); if (state !== 'ready') return;
  const q = toRoom(e), p = scr(0, 0, 1);
  if (Math.hypot(q.x - p.x, q.y - (p.y - p.r)) > p.r * 1.9) { say('Put your finger on the ball, then flick it.'); return; }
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

// ---------- the kick: the ball flies toward the goal, getting smaller as it goes ----------
let anim = null;
function kick(vx, vy) {
  state = 'flying'; kicks--; numKicks.textContent = kicks; say('');
  if (!flicked) { flicked = true; setTasks(); }
  const speed = Math.hypot(vx, vy);
  const aim = vx / -vy;                                              // how far sideways for each step up
  const Xg = aim * 1150;                                             // where it crosses the goal line, in near sizes
  const Yg = Math.max(0, Math.min(700, (speed - 1500) * .05));      // a harder flick goes higher (a very hard one goes over the bar)
  const reach = Math.min(1, (speed - 250) / 850);                   // a soft flick stops short of the goal
  beep([[330, 0, .06], [220, .03, .08]], 'triangle');
  anim = { t0: performance.now(), dur: 650 + 500 * (1 - Math.min(1, speed / 4500)), Xg, Yg, reach, spin: aim * 260 + 200 };
}
function result() {   // where the ball meets the goal line
  const { Xg, Yg, reach } = anim;
  if (reach < 1) return 'short';
  if (Yg + R0 > BAR) return 'high';
  if (Xg - R0 * .6 < POST[0] || Xg + R0 * .6 > POST[1]) return 'wide';
  return 'goal';
}
function tick(t) {
  if (anim && ball) {
    const a = anim, u = Math.min(1, (t - a.t0) / a.dur), res = result();
    if (res === 'short') {   // it rolls along the grass and slows to a stop
      const e = 1 - Math.pow(1 - u, 2.2), z = 1 + (ZG - 1) * a.reach * .8 * e;
      Object.assign(ball, { z, X: a.Xg * (z - 1) / (ZG - 1), Y: 0, spin: a.spin * e * 1.6 });
      if (u >= 1) end('short');
    } else {
      // two parts: to the goal line, then on (into the net, over the bar, or past the post)
      const k = res === 'goal' ? 1.12 : res === 'high' ? 1.5 : 1.45, z = 1 + (ZG * k - 1) * u, f = (z - 1) / (ZG - 1);
      let Y = a.Yg * f * (2.05 - f * 1.05);                                     // up in an arc
      if (res === 'goal' && z > ZG) Y = Math.max(0, a.Yg * (1 - (z - ZG) / (ZG * .12)));  // the net stops it: it drops inside
      if (res !== 'goal' && f > 1) Y = Math.max(0, Y);
      Object.assign(ball, { z, X: a.Xg * f, Y, spin: a.spin * u * 3, inNet: res === 'goal' && z > ZG + .02 });
      if (res !== 'goal' && f > 1.15) ball.fade = Math.max(0, 1 - (f - 1.15) * 3.5);
      if (u >= 1) end(res);
    }
  }
  if (ball) draw();
  requestAnimationFrame(tick);
}
async function end(res) {
  anim = null;
  if (res === 'goal') {
    goals++; numGoals.textContent = goals; numGoals.classList.remove('pop'); void numGoals.getBBox(); numGoals.classList.add('pop');
    beep([[523, 0, .1], [659, .1, .1], [784, .2, .1], [1047, .3, .3]]); flashText('Goal!', '#5fae7a'); setTasks();
  } else {
    beep([[392, 0, .14], [330, .12, .2]], 'sine');
    flashText(res === 'high' ? 'Over the bar' : res === 'wide' ? 'Missed' : 'Too soft', '#4a9be0');
    say(res === 'high' ? 'A softer flick keeps it low.' : res === 'wide' ? 'Flick it straight at the net.' : 'Flick a little harder.');
  }
  await wait(1300);
  if (kicks <= 0) return finish();
  // the ball fades away and a new one sits on the center spot
  for (let i = 1; i <= 8; i++) { ball.fade = Math.min(ball.fade, 1 - i / 8); await wait(25); }
  newBall();
  for (let i = 1; i <= 8; i++) { ball.fade = i / 8; await wait(25); }
  state = 'ready'; if (res === 'goal') say(kicks === 1 ? 'Last kick!' : 'Flick the ball into the net.');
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
function newBall() { ball = { X: 0, Y: 0, z: 1, spin: 0, fade: ball ? ball.fade : 1, inNet: false }; }
function newGame() {
  kicks = KICKS; goals = 0; flicked = false; anim = null; ball = null; newBall(); state = 'hello';
  if (numGoals) { numGoals.textContent = '0'; numKicks.textContent = KICKS; }
  $('tasks').dataset.s = ''; setTasks();
}
function start() { state = 'ready'; say('Flick the ball into the net.'); }
$('adAgain').addEventListener('click', () => { closeOverlay($('allDone')); beep([[523, 0, .1], [659, .08, .15]]); newGame(); start(); });
$('adTown').addEventListener('click', () => { location.href = '../index.html#recField'; });   // back on the Rec Center's soccer field
$('hiGo').addEventListener('click', () => { closeOverlay($('hello')); beep([[523, 0, .1], [659, .08, .1], [784, .16, .2]]); start(); });
drawRoom();
