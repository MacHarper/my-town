// ---------- Soccer (Mac, Dec 6, 2026) ----------
// The near goal on the Rec Center's soccer field opens this. Mac's field with the goal far away, and Mac's ball on the center spot.
// Flick the ball with a finger (iPad) or click, drag and let go (track pad or mouse) toward the net. The way you flick is the way it goes;
// a harder flick goes higher (too hard flies over the bar, too soft stops short). Kick it past the goalie (Mac's goalie, Dec 6, 2026): he starts
// in the middle and dives the way the ball is going, to the spots in Mac's pictures; her save map says which kicks he stops. 5 kicks. Nothing is paid; saves soccer: played, best.
const NS = 'http://www.w3.org/2000/svg', room = document.getElementById('room'), $ = id => document.getElementById(id);
const beep = (n, t) => window.tbBeep && tbBeep(n, t);
const el = (tag, at, parent) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); if (parent) parent.appendChild(e); return e; };
const wait = ms => new Promise(r => setTimeout(r, ms));

// the field picture's own numbers (2000 x 1116, Mac's bigger net, Dec 6, 2026): the goal's posts (inside edges 864 and 1142), the crossbar's underside (519) and the goal line (640).
// The picture is shown zoomed in (ZOOM about 1000, 603), so the goal looks closer and the ball still sits above the directions (Mac, Dec 6, 2026).
// The ball rests on the grass at (1000, 820) in the picture, above the directions: the goal is about 2.8 times farther from you than the ball.
const KICKS = 5, ZOOM = 1.6, ZX = 1000, ZY = 603, BX = 1000, BG = 820, HOR = 541;   // HOR: the horizon where far things meet
const ZG = (BG - HOR) / (640 - HOR), R0 = 70 * (BG - HOR) / (1036 - HOR);           // ZG: how many times farther the goal is; R0: the ball's size here
const D0 = 1000, L = (ZG - 1) * D0;                                                  // near sizes: the ball is D0 from you, the goal line L past the ball
const POST = [(864 - BX) * ZG, (1142 - BX) * ZG], BAR = (640 - 519) * ZG;          // the goal in near sizes: posts and the crossbar's height
const NET = { x: 850, y: 505, w: 310, h: 145 };   // the white posts and net laid over a ball that is inside the goal (soccer/cut_art.py)
const GRAV = 1600, SHRINK = 1.5;                  // gravity (near sizes a second, every second); the ball gets smaller than plain distance says as it goes: at the net it is the size of the ball the goalie holds (Mac's pictures, Dec 6, 2026)
const ballR = z => R0 / Math.pow(Math.max(.5, z), SHRINK);
const scr = (X, Y, z) => ({ x: BX + X / z, y: HOR + (BG - HOR - Y) / z, g: HOR + (BG - HOR) / z, r: R0 / z });   // near sizes at depth z -> the picture
const zoomed = (x, y) => ({ x: ZX + (x - ZX) * ZOOM, y: ZY + (y - ZY) * ZOOM });   // the picture -> the screen

let ball, kicks, goals, state = 'hello', flicked = false, drag = null, ballG, ballImg, ballSh, ballLayer, netImg, numGoals, numKicks, flash, world, keeper, kpImg, kpSh, kp;

function drawRoom() {
  room.innerHTML = '';
  world = el('g', { transform: `translate(${ZX * (1 - ZOOM)} ${ZY * (1 - ZOOM)}) scale(${ZOOM})` }, room);
  el('image', { href: ART.field, x: 0, y: 0, width: 2000, height: 1116 }, world);
  // the scoreboard shows your goals and the kicks left
  const word = (x, y, t, c, size) => { const e = el('text', { x, y, 'text-anchor': 'middle', 'dominant-baseline': 'central', 'font-family': 'Verdana, Geneva, sans-serif', 'font-weight': 'bold', 'font-size': size, fill: c }, world); e.textContent = t; return e; };
  word(920, 363, 'GOALS', '#5a3b0c', 12); word(1085, 363, 'KICKS', '#fff', 12);
  numGoals = word(919, 411, '0', '#ffd45c', 40); numKicks = word(1087, 411, KICKS, '#ff9a8f', 40);
  netImg = el('image', { href: ART.net, x: NET.x, y: NET.y, width: NET.w, height: NET.h, opacity: 0 }, world);   // only shows over a ball in the goal
  keeper = el('g', {}, world);   // the goalie stands on the goal line, in front of the net
  kpSh = el('ellipse', { fill: '#1d3a12', opacity: .25 }, keeper);
  kpImg = el('image', { href: ART.goalie5 }, keeper);
  ballLayer = el('g', {}, world);
  ballSh = el('ellipse', { fill: '#1d3a12', opacity: .3 }, ballLayer);
  ballG = el('g', {}, ballLayer);
  ballImg = el('image', { href: ART.ball, x: -1, y: -1, width: 2, height: 2 }, ballG);
  flash = el('text', { x: 1000, y: 820, 'text-anchor': 'middle', 'font-family': 'Verdana, Geneva, sans-serif', 'font-weight': 'bold', 'font-size': 120, fill: '#5fae7a', stroke: '#fff', 'stroke-width': 14, 'paint-order': 'stroke', opacity: 0, class: 'flash' }, room);
}
// ---------- the goalie (Mac's 9 poses, soccer/cut_goalie.py) ----------
// Each pose: the point of it that meets the ball (on Mac's sheet), and whether he is in the air (a dive) or on his feet.
// 1 dives high to his left (your right), 2 jumps up, 3 dives high to your left, 4 dives low to your left (turned around: low to your right),
// 5 ready in the middle (where he starts), 6 holds a caught ball, 7 reaches up to your right, 8 scoops up a low ball, 9 punches to your left.
const POSES = [[500, 190, 1], [755, 110, 0], [950, 300, 1], [90, 1100, 1], [756, 1000, 0], [1225, 970, 0], [510, 1445, 1], [762, 1860, 0], [1030, 1490, 1]];
const GK = 86 / GOALIE[4].h, GC = 1003, GROUND = 643;   // the ready goalie is 86 tall in the picture, as in Mac's pictures (Dec 6, 2026)
// Mac's save map (Dec 6, 2026, from her 13 pictures, measured by scratch zones.py): for each pose, where he is (cx, cy: his middle in the picture),
// red boxes he saves (pose 6 holds the ball; the others knock it back out) and teal boxes that go in while he tries that save.
// A ball outside every box takes the nearest box. Boxes are x0, y0, x1, y1 in the picture (posts 864 and 1142, bar 519, goal line 640).
const READY = { cx: 1001.0, cy: 604.1 };
const SAVES = [{"pi":3,"flip":0,"cx":946.4,"cy":610.8,"red":[[917.4,573.4,939.7,600.2],[896.8,616.0,913.6,643.3]],"teal":[[865.0,601.7,944.5,638.2]]},{"pi":0,"flip":0,"cx":1044.0,"cy":614.9,"red":[[1062.9,581.6,1104.0,621.2]],"teal":[[1102.0,558.8,1140.7,621.2],[1118.5,621.2,1140.7,644.0]]},{"pi":3,"flip":1,"cx":1053.4,"cy":617.5,"red":[[1063.1,621.5,1124.0,644.6]],"teal":[[1124.0,621.5,1141.7,644.6],[1066.3,558.5,1096.2,581.3]]},{"pi":8,"flip":0,"cx":933.3,"cy":604.1,"red":[[883.7,574.0,917.1,601.4]],"teal":[[864.6,574.0,883.7,601.4]]},{"pi":5,"flip":0,"cx":996.0,"cy":599.2,"red":[[939.4,564.6,958.5,622.4],[958.5,587.4,980.7,622.4],[976.0,557.0,1016.0,641.5]],"teal":[]},{"pi":1,"flip":0,"cx":998.2,"cy":600.7,"red":[[962.6,553.1,1031.6,586.8]],"teal":[[962.6,519.6,1031.6,553.1]]},{"pi":2,"flip":0,"cx":960.0,"cy":585.2,"red":[[897.1,544.5,962.6,573.4]],"teal":[[864.6,519.6,962.6,544.5],[864.6,544.5,897.1,573.4]]},{"pi":6,"flip":0,"cx":1013.7,"cy":594.4,"red":[[1031.9,544.2,1073.3,582.2]],"teal":[[1031.9,519.9,1142.6,544.2],[1073.3,544.2,1142.6,558.5]]},{"pi":5,"flip":0,"cx":1025.6,"cy":606.1,"red":[[1009.7,583.8,1028.8,644.6],[1044.7,582.2,1062.8,644.6],[1004.0,564.0,1047.2,648.2]],"teal":[]},{"pi":7,"flip":0,"cx":994.2,"cy":611.3,"red":[[944.5,621.5,1044,656.4]],"teal":[]}];

function at(pi, flip, cx, cy) { const g = GOALIE[pi]; return { pi, flip, w: g.w * GK, h: g.h * GK, cx, cy, air: POSES[pi][2], landed: 0 }; }
function pickSave(tx, ty) {   // the box the ball (middle at tx, ty) lands in, or the nearest one
  let best = null, bd = 1e9;
  for (const s of SAVES) for (const [kind, list] of [['red', s.red], ['teal', s.teal]]) for (const [x0, y0, x1, y1] of list) {
    const d = Math.hypot(Math.max(x0 - tx, 0, tx - x1), Math.max(y0 - ty, 0, ty - y1));
    if (d < bd || (d === 0 && bd === 0 && kind === 'red')) { bd = d; best = { s, save: kind === 'red' }; }
  }
  return best;
}
function keeperReady() { kp = Object.assign(at(4, 0, READY.cx, READY.cy), { from: null, t0: 0, dur: 0, plan: null }); }
function keeperGo(next, t0, dur) {   // he moves from where he is to the new pose over dur seconds
  const from = { cx: kp.cx, cy: kp.cy }; Object.assign(kp, next, { from, t0, dur });
}
function keeperAt(t) {   // his place right now
  if (!kp.from) return kp;
  const k = Math.min(1, (t - kp.t0) / (kp.dur * 1000)), e = 1 - Math.pow(1 - Math.max(0, k), 3);
  if (k >= 1 && kp.air && !kp.landed && (!fly || fly.res)) { kp.landed = 1; keeperGo({ cy: GROUND + 5 - kp.h / 2 }, t, .3); kp.landed = 1; }   // a dive lands on the grass once the ball has got there
  return { cx: kp.from.cx + (kp.cx - kp.from.cx) * e, cy: kp.from.cy + (kp.cy - kp.from.cy) * e };
}
function drawKeeper(t) {
  const { cx, cy } = keeperAt(t), x = cx - kp.w / 2, y = cy - kp.h / 2;
  kpImg.setAttribute('href', ART['goalie' + (kp.pi + 1)]); kpImg.setAttribute('width', kp.w); kpImg.setAttribute('height', kp.h);
  kpImg.setAttribute('x', kp.flip ? -kp.w / 2 : x); kpImg.setAttribute('y', y);
  kpImg.setAttribute('transform', kp.flip ? `translate(${cx} 0) scale(-1 1)` : '');
  const off = Math.max(0, GROUND - (y + kp.h));   // his shadow on the grass, smaller the higher he is
  kpSh.setAttribute('cx', cx); kpSh.setAttribute('cy', GROUND - 1); kpSh.setAttribute('rx', kp.w * .34 * Math.max(.4, 1 - off / 90)); kpSh.setAttribute('ry', 3.5);
  kpSh.setAttribute('opacity', .25 * Math.max(.3, 1 - off / 90));
}
function predict() {   // where the kicked ball will cross the goal line (a quick dry run of its flight), or null if it stops short
  const b = Object.assign({}, ball); let T = 0;
  for (; T < 5 && b.D < L; T += 1 / 120) {
    const dt = 1 / 120; b.D += b.vd * dt; b.X += b.vx * dt;
    if (b.rolling) { const v = Math.hypot(b.vd, b.vx), dv = Math.min(v, 900 * dt); if (v > 0) { b.vd -= b.vd / v * dv; b.vx -= b.vx / v * dv; } if (v < 5) return null; }
    else { b.vy -= GRAV * dt; b.Y += b.vy * dt; if (b.Y <= 0) { b.Y = 0; b.vy = -b.vy * .45; if (b.vy < 120) { b.vy = 0; b.rolling = true; } } }
  }
  return b.D >= L ? { X: b.X, Y: b.Y, T } : null;
}
function keeperPlan() {   // he dives the way the ball is going, to the spot in Mac's pictures; her red boxes are saves, teal ones go in
  const p = predict(); kp.plan = null;
  if (!p) return;   // too soft to reach him: he stays ready
  const r = ballR(ZG), q = scr(p.X, p.Y, ZG), pick = pickSave(q.x, q.y - r);
  const inGoal = p.X > POST[0] && p.X < POST[1] && p.Y + R0 < BAR - R0 * .35;
  kp.plan = { save: inGoal && pick.save, hold: inGoal && pick.save && (pick.s.pi === 5 || pick.s.pi === 7), to: at(pick.s.pi, pick.s.flip, pick.s.cx, pick.s.cy) };
  const plan = kp.plan;
  // a catch: he gets in front of it ready, and only holds it once it gets to him (so there are never two balls)
  const go = plan.hold ? at(4, 0, plan.to.cx, READY.cy) : plan.to;
  setTimeout(() => { if (state === 'flying' && kp.plan === plan) keeperGo(go, performance.now(), Math.min(.32, Math.max(.12, p.T - .18))); }, 120);   // a quick moment to see it coming
}
function draw(t) {
  const p = scr(ball.X, ball.Y, ball.z); p.r = ballR(ball.z);
  ballG.setAttribute('transform', `translate(${p.x} ${p.y - p.r}) rotate(${ball.spin}) scale(${p.r})`);
  ballG.style.opacity = ball.fade;
  // its shadow sits on the grass right under it, smaller and lighter the higher it goes
  const up = Math.min(1, ball.Y / 500);
  ballSh.setAttribute('cx', p.x + p.r * .15); ballSh.setAttribute('cy', p.g - p.r * .04);
  ballSh.setAttribute('rx', p.r * (.95 - up * .35)); ballSh.setAttribute('ry', p.r * (.2 - up * .07));
  ballSh.setAttribute('opacity', (.3 - up * .15) * ball.fade);
  netImg.setAttribute('opacity', ball.inNet ? 1 : 0);
  // past the goal line the ball is behind the goalie and the net; in front of it, the ball is in front of him
  const behind = ball.z > ZG;
  if (behind && ballLayer.nextSibling !== netImg) world.insertBefore(ballLayer, netImg);
  if (!behind && ballLayer.nextSibling) world.appendChild(ballLayer);
  drawKeeper(t);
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
  const q = toRoom(e), p = scr(0, 0, 1), c = zoomed(p.x, p.y - p.r);
  if (Math.hypot(q.x - c.x, q.y - c.y) > p.r * ZOOM * 3.2 && q.y < 760) { showSwipe(); return; }   // near the ball, or anywhere low on the screen
  drag = [q]; try { room.setPointerCapture(e.pointerId); } catch (er) {}
});
room.addEventListener('pointermove', e => { if (drag) { drag.push(toRoom(e)); if (drag.length > 30) drag.shift(); } });
room.addEventListener('pointerup', e => {
  if (!drag) return; const q = toRoom(e); drag.push(q);
  const old = drag.find(d => q.t - d.t <= 110) || drag[0], first = drag[0]; drag = null;
  const dt = Math.max(.016, (q.t - old.t) / 1000);
  let vx = (q.x - old.x) / dt, vy = (q.y - old.y) / dt;
  if (Math.hypot(vx, vy) < 300) { vx = (q.x - first.x) / Math.max(.05, (q.t - first.t) / 1000); vy = (q.y - first.y) / Math.max(.05, (q.t - first.t) / 1000); }   // a slow drag still counts
  if (vy > -150) { showSwipe(); return; }
  kick(vx, vy);
});
room.addEventListener('pointercancel', () => { drag = null; });

// ---------- the kick: real flight. The ball goes the way you flick, gravity pulls it down the whole time ----------
// On the screen, a line along the grass from the ball heads for one point on the horizon. The flick's line meets the horizon there,
// so the ball's shadow runs right along your flick and the ball crosses the goal line right above where you aimed.
let fly = null;
function kick(vx, vy) {
  state = 'flying'; kicks--; numKicks.textContent = kicks; say(''); swipeHintOff();
  if (!flicked) { flicked = true; setTasks(); }
  const speed = Math.hypot(vx, vy), side = vx / -vy * (BG - HOR) / D0;   // sideways for each step forward
  let vd, vup = 0;
  if (speed < 1500) {   // a soft flick rolls along the grass: friction slows it (too soft stops short of the goal)
    const dist = Math.max(L * 1.08, L * (speed - 250) / 850); vd = Math.sqrt(2 * 900 * dist);   // even a very soft flick rolls all the way to the goal (Mac, Dec 6, 2026)
  } else {              // a harder flick is in the air: it crosses the goal line higher (5% more float than before, Mac Dec 6, 2026)
    vd = Math.min(4500, Math.max(1800, speed)); const T = L / vd, H = .055 * (speed - 1500);   // the net is taller now (Dec 6, 2026): the same flick reaches the same part of it
    vup = H / T + GRAV * T / 2;   // the launch that, with gravity, crosses the goal line H high
  }
  beep([[330, 0, .06], [220, .03, .08]], 'triangle');
  Object.assign(ball, { D: 0, vd, vx: side * vd, vy: vup, rolling: vup === 0 });
  fly = { t: performance.now(), last: performance.now(), res: null, crossed: false, still: 0, at: 0 };
  keeperPlan();
}
function step(dt) {
  const b = ball, f = fly, D1 = b.D + b.vd * dt;
  if (!f.crossed && b.vd > 0 && D1 >= L) {   // it reaches the goal line: where is it?
    const u = (L - b.D) / (b.vd * dt), X = b.X + b.vx * dt * u, Yc = b.Y + (b.vy - GRAV * dt * u / 2) * dt * u + R0;   // its center there
    f.crossed = true;
    const inX = X > POST[0] && X < POST[1], nearPost = Math.min(Math.abs(X - POST[0]), Math.abs(X - POST[1])) < R0 * .5;
    if (Yc < BAR + R0 * .65 && nearPost) f.res = 'post';
    else if (inX && Math.abs(Yc - BAR - R0 * .15) < R0 * .5) f.res = 'bar';   // the bar's margin sits a little higher (Mac, Dec 6, 2026): a ball just under it goes in
    else if (inX && Yc < BAR) {   // under the bar between the posts: did the goalie get to it?
      const now = performance.now(), r = ballR(ZG), q = scr(X, Yc - R0, ZG);
      const plan = kp.plan;
      if (plan && plan.save) {
        if (kp.pi !== plan.to.pi || kp.from && now - kp.t0 < kp.dur * 1000) keeperGo(plan.to, now, .04);   // he is there as it arrives
        f.res = 'save';
        if (plan.hold) { b.fade = 0; b.vd = b.vx = b.vy = 0; b.rolling = true; }   // he catches it: the ball is now the one in his hands
        else {   // it bounces off him and back out
          const side = q.x >= kp.cx ? 1 : -1;
          b.D = L - 1; b.vd = -Math.max(300, b.vd * .35); b.vx = side * (150 + Math.random() * 250); if (!b.rolling) b.vy = Math.abs(b.vy) * .3 + 150;
          beep([[262, 0, .06], [196, .04, .1]], 'triangle');
        }
      } else f.res = 'goal';
    }
    else f.res = Yc >= BAR ? 'high' : 'wide';
    if (f.res === 'post' || f.res === 'bar') {   // it bounces back off the frame
      b.D = L - 1; b.vd = -b.vd * .35; b.vx = -b.vx * .5 + (X < 0 ? 1 : -1) * (f.res === 'post' ? 140 : 0); if (f.res === 'bar') b.vy = -Math.abs(b.vy) * .4;
      beep([[880, 0, .05], [660, .04, .12]], 'square');
    }
    f.at = performance.now(); announce(f.res);   // the result shows the moment it gets there, not after the ball stops
  }
  if (!['post', 'bar', 'save'].includes(f.res) || D1 < L) b.D = D1;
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
    if ((ball.fade <= 0 && f.res !== 'save') || f.still > .25 || age > 4000 || (f.at && t - f.at > 950)) end(f.res || (ball.D < L ? 'short' : 'wide'), !f.at);
  }
  if (ball) draw(t);
  requestAnimationFrame(tick);
}
async function end(res, now) {
  fly = null;
  if (now) announce(res);
  await wait(res === 'goal' ? 350 : 700);
  if (kicks <= 0) return finish();
  // the ball fades away and a new one sits on the center spot
  for (let i = 1; i <= 6; i++) { ball.fade = Math.min(ball.fade, 1 - i / 6); await wait(25); }
  newBall(); keeperGo(at(4, 0, READY.cx, READY.cy), performance.now(), .35);   // he walks back to the middle
  for (let i = 1; i <= 6; i++) { ball.fade = i / 6; await wait(25); }
  state = 'ready'; if (res === 'goal') say(kicks === 1 ? 'Last kick!' : '');
}
function announce(res) {
  if (res === 'goal') {
    goals++; numGoals.textContent = goals; numGoals.classList.remove('pop'); void numGoals.getBBox(); numGoals.classList.add('pop');
    beep([[523, 0, .1], [659, .1, .1], [784, .2, .1], [1047, .3, .3]]); flashText('Goal!', '#5fae7a'); setTasks();
  } else {
    beep([[392, 0, .14], [330, .12, .2]], 'sine');
    flashText({ save: 'Saved!', high: 'Over the bar', wide: 'Missed', post: 'Hit the post', bar: 'Hit the bar' }[res] || 'Too soft', '#4a9be0');
    say({ save: 'Aim away from the goalie.', high: 'A softer flick keeps it low.', wide: 'Flick it at the net.', post: 'Aim a little more inside the goal.', bar: 'A softer flick keeps it lower.' }[res] || 'Flick a little harder.');
  }
}
function flashText(words, c) {
  flash.textContent = words; flash.setAttribute('fill', c);
  flash.classList.remove('show'); void flash.getBBox(); flash.classList.add('show');
}
function finish() {
  state = 'done'; setTasks(); say('');
  if (window.tbActivity) tbActivity('soccer');   // the health meter (Mac, Dec 16, 2026)
  SAVE.set('played', SAVE.get('played', 0) + 1); if (goals > SAVE.get('best', 0)) SAVE.set('best', goals);
  setTimeout(() => window.tbTrophy && tbTrophy([goals >= 1 && 'sc1', goals >= 3 && 'sc2', goals >= 4 && 'sc3'].filter(Boolean)), 1300);   // trophies (Mac, Dec 6, 2026)
  $('adPic').src = ART.ball;
  $('adTitle').textContent = goals >= 3 ? 'Great kicking!' : goals ? 'Nice kicking!' : 'Good try!';
  $('adText').textContent = `You scored ${goals} ${goals === 1 ? 'goal' : 'goals'} in ${KICKS} kicks.`;
  openOverlay($('allDone')); if (goals && window.tbSparkle) tbSparkle($('adTitle'), 22);
  beep(goals ? [[523, 0, .1], [659, .1, .1], [784, .2, .1], [1047, .3, .35]] : [[440, 0, .12], [392, .12, .2]]);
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
function newBall() { ball = { X: 0, Y: 0, D: 0, z: 1, vd: 0, vx: 0, vy: 0, spin: 0, fade: ball ? ball.fade : 1, inNet: false, rolling: true }; }
function newGame() {
  kicks = KICKS; goals = 0; flicked = false; fly = null; ball = null; newBall(); keeperReady(); state = 'hello';
  if (numGoals) { numGoals.textContent = '0'; numKicks.textContent = KICKS; }
  $('tasks').dataset.s = ''; setTasks();
}
function start() { state = 'ready'; say(''); showSwipe(); }
function showSwipe() { const c = zoomed(BX, BG - R0); swipeHint(room, c.x, c.y, 0, -300, 1.25); }   // the finger shows the flick at the goal (no words)
$('adAgain').addEventListener('click', () => { closeOverlay($('allDone')); beep([[523, 0, .1], [659, .08, .15]]); newGame(); start(); });
$('adTown').addEventListener('click', () => { location.href = '../index.html#recField'; });   // back on the Rec Center's soccer field
$('hiGo').addEventListener('click', () => { closeOverlay($('hello')); beep([[523, 0, .1], [659, .08, .1], [784, .16, .2]]); start(); });
drawRoom(); keeperReady();
