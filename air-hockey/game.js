// ---------- Air Hockey (Mac, Dec 3, 2026) ----------
// The air hockey table in the middle of the Arcade. The table stands up and down (Mac, Dec 20, 2026): you are red (bottom), the computer is blue (top).
// The math below still lies on its side, like the table picture: x runs from your goal (0) to the blue goal, y across. Only the drawing,
// the pointer and the arrow keys are turned (toScreen, toTable, tick).
// Move your paddle (mouse, finger or arrow keys) to hit the puck into the blue goal. The first to score 3 wins.
// Pictures are Mac's (play-center-art/air-hockey/, cut by air-hockey/cut_art.py): the table, two paddles and the puck seen from above,
// and the scoreboard. Nothing is paid; the game saves how many games you played and won (airHockey: played, won).
const NS = 'http://www.w3.org/2000/svg', room = document.getElementById('room'), $ = id => document.getElementById(id);
const beep = (n, t) => window.tbBeep && tbBeep(n, t);
const el = (tag, at, parent) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); if (parent) parent.appendChild(e); return e; };
const wait = ms => new Promise(r => setTimeout(r, ms));
// ---------- sounds like a real table (Mac, Dec 6, 2026): a plastic clack when the puck is hit or meets a wall, not a computer beep ----------
let actx, noiseBuf;
function audio() { try { actx = actx || new (window.AudioContext || window.webkitAudioContext)(); if (actx.state === 'suspended') actx.resume(); return actx; } catch (e) { return null; } }
function clack(vol, tone, at = 0) {   // a tiny burst of noise through a band filter, with a short knock under it
  const a = audio(); if (!a) return; const t = a.currentTime + at;
  if (!noiseBuf) { noiseBuf = a.createBuffer(1, a.sampleRate * .08 | 0, a.sampleRate); const d = noiseBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / d.length, 4); }
  const n = a.createBufferSource(), f = a.createBiquadFilter(), g = a.createGain();
  n.buffer = noiseBuf; f.type = 'bandpass'; f.frequency.value = tone; f.Q.value = 3;
  g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0001, t + .05);
  n.connect(f).connect(g).connect(a.destination); n.start(t); n.stop(t + .08);
  const o = a.createOscillator(), og = a.createGain(); o.type = 'sine';
  o.frequency.setValueAtTime(tone * .3, t); o.frequency.exponentialRampToValueAtTime(tone * .18, t + .04);
  og.gain.setValueAtTime(vol * .35, t); og.gain.exponentialRampToValueAtTime(.0001, t + .04);
  o.connect(og).connect(a.destination); o.start(t); o.stop(t + .06);
}
function goalSound(mine) {   // the puck drops into the goal slot: a deep clunk and a rattle down the chute; your goal also rings a bell
  const a = audio(); if (!a) return; const t = a.currentTime;
  const o = a.createOscillator(), g = a.createGain(); o.type = 'sine';
  o.frequency.setValueAtTime(150, t); o.frequency.exponentialRampToValueAtTime(70, t + .18);
  g.gain.setValueAtTime(.5, t); g.gain.exponentialRampToValueAtTime(.0001, t + .22); o.connect(g).connect(a.destination); o.start(t); o.stop(t + .25);
  clack(.7, 700); [.13, .22, .29, .34].forEach((d, i) => clack(.45 - i * .09, 900 - i * 60, d));
  if (mine) [[1319, .42], [1760, .56]].forEach(([fr, d]) => [1, 2.76].forEach((h, j) => {   // two bright bell notes
    const b = a.createOscillator(), bg = a.createGain(); b.type = 'sine'; b.frequency.value = fr * h;
    bg.gain.setValueAtTime(.0001, t + d); bg.gain.exponentialRampToValueAtTime(j ? .03 : .12, t + d + .01); bg.gain.exponentialRampToValueAtTime(.0001, t + d + (j ? .3 : .9));
    b.connect(bg).connect(a.destination); b.start(t + d); b.stop(t + d + 1);
  }));
}

// the table picture's own numbers (1878 x 1126): the ice inside the walls, and the two goal slots
const TBL = { w: 1878, h: 1126 }, L = 124, R = 1754, T = 93, B = 1030, CX = 939, CY = 561, CORNER = 100;
const GOAL = { t: 392, b: 730, depth: 226 };   // the dark slot at each end: from the wall to x 226 (left) or 1652 (right)
const RP = 46.2, RM = 69.3, WIN = 3;            // puck and paddle sizes (radius); 5% bigger (Mac, Dec 22, 2026)
const HITV = 2565;                              // the fastest a paddle counts as moving when it hits the puck (Mac's hit strength, Dec 7, 2026)
// where the table and the scoreboard sit in the room (1984 x 1116); the directions go under the table
const TS = .552, TX = 992 - TBL.h * TS / 2, TY = 4;
const toScreen = o => ({ x: o.y, y: TBL.w - o.x });   // the table turned so your side is at the bottom
const SB = { w: 560, x: 58, y: 300 }, SBK = SB.w / 900;   // the scoreboard picture is 900 x 501
const SB_RED = [207, 276], SB_BLUE = [688, 276], SB_MID = [450, 276];   // the middle of the board, level with the numbers

let shutout = false;
let puck, me, cpu, score, state = 'hello', hit = false, freeze = 0, warm = 0, pointer = null, keys = {}, last = 0, wallT = 0, clackT = 0;
// quieter hits (Mac, Dec 6, 2026): every clack is softer, and hits that come quickly one after another (the puck stuck in a corner) are softer still
function tap(vol, tone, t) { const gap = t - clackT; if (gap < 80) return; clackT = t; clack(vol * .55 * Math.min(1, gap / 500), tone); }
let puckEl, meEl, cpuEl, numRed, numBlue, flash;

function drawRoom() {
  room.innerHTML = '';
  const all = el('g', { transform: 'translate(-8 0)' }, room);
  // the Arcade's wall and wood floor; the table stands on the floor
  el('rect', { x: 0, y: 0, width: 2000, height: 1116, fill: '#fbe6d3' }, all);
  el('rect', { x: 0, y: 1040, width: 2000, height: 76, fill: '#e3a06b' }, all);
  el('rect', { x: 0, y: 1040, width: 2000, height: 6, fill: '#d38f5c' }, all);
  el('ellipse', { cx: 1000, cy: 1044, rx: 322, ry: 14, fill: '#b87445', opacity: .35 }, all);
  // the scoreboard on the wall: red is you, blue is the computer
  el('image', { href: ART.scoreboard, x: SB.x + 8, y: SB.y, width: SB.w, height: 501 * SBK }, room);
  const num = (p, c) => { const t = el('text', { x: SB.x + 8 + p[0] * SBK, y: SB.y + p[1] * SBK + 36, 'text-anchor': 'middle', 'font-family': 'Verdana, Geneva, sans-serif', 'font-weight': 'bold', 'font-size': 100, fill: c }, room); t.textContent = '0'; return t; };
  numRed = num(SB_RED, '#ff8a80'); numBlue = num(SB_BLUE, '#7cc8f2');
  // the scoreboard rule (Mac, Dec 6, 2026): First to 3 sits in the middle of the board in a rounded box; the colors say who is who
  const bx = SB.x + 8 + SB_MID[0] * SBK, by = SB.y + SB_MID[1] * SBK;
  el('rect', { x: bx - 100 * SBK, y: by - 34 * SBK, width: 200 * SBK, height: 68 * SBK, rx: 18 * SBK, fill: '#4a3b34', stroke: '#2f2521', 'stroke-width': 6 * SBK }, room);
  const mid = el('text', { x: bx, y: by, 'text-anchor': 'middle', 'dominant-baseline': 'central', 'font-family': 'Verdana, Geneva, sans-serif', 'font-weight': 'bold', 'font-size': 19, fill: '#fff' }, room);
  mid.textContent = 'First to ' + WIN;
  // the table, seen from above
  const tg = el('g', { transform: `translate(${TX + 8} ${TY}) scale(${TS})` }, all);
  el('image', { href: ART.table, x: 0, y: 0, width: TBL.w, height: TBL.h, transform: `translate(0 ${TBL.w}) rotate(-90)` }, tg);
  // the paddles and puck slide on their own layer above the table (Mac, Dec 22, 2026: no delay), so the room picture is never drawn again while you play
  const layer = document.createElement('div'); layer.style.cssText = 'position: absolute; inset: 0; z-index: 1; pointer-events: none; overflow: hidden;';
  const piece = (src, r) => {
    const d = document.createElement('div'); d.style.cssText = 'position: absolute; left: 0; top: 0; will-change: transform;';
    d.innerHTML = '<i style="position: absolute; border-radius: 50%; background: #1e2a3a; opacity: .18;"></i><img alt="" draggable="false" style="position: absolute; left: 0; top: 0; width: 100%; height: 100%; max-width: none;">';
    d.lastChild.src = src; d.r = r; layer.appendChild(d); return d;
  };
  cpuEl = piece(ART.malletBlue, RM); puckEl = piece(ART.puck, RP); meEl = piece(ART.malletRed, RM);
  room.after(layer);
  const top = el('svg', { viewBox: '0 0 1984 1116', style: 'position: absolute; inset: 0; width: 100%; height: 100%; z-index: 2; pointer-events: none;' }); layer.after(top);
  flash = el('text', { x: 1000, y: 560, 'text-anchor': 'middle', 'font-family': 'Verdana, Geneva, sans-serif', 'font-weight': 'bold', 'font-size': 100, fill: '#5fae7a', stroke: '#fff', 'stroke-width': 14, 'paint-order': 'stroke', opacity: 0, class: 'flash' }, top);
  new ResizeObserver(sizePieces).observe(room); sizePieces();
}
let K = 0;   // screen pixels for one room unit
function sizePieces() {
  K = room.clientWidth / 1984;
  [cpuEl, puckEl, meEl].forEach(d => {
    const r = d.r * TS * K, s = d.firstChild.style; d.style.width = d.style.height = r * 2 + 'px';
    s.width = r * 1.92 + 'px'; s.height = r * 1.8 + 'px'; s.left = r * .04 + 7 * TS * K + 'px'; s.top = r * .1 + 10 * TS * K + 'px';   // a soft shadow just under it, so it sits on the ice
  });
  if (puck) draw();
}
function place(d, o) { const p = toScreen(o); d.style.transform = `translate3d(${(TX + (p.x - d.r) * TS) * K}px, ${(TY + (p.y - d.r) * TS) * K}px, 0)`; }
function draw() {
  place(meEl, me); place(cpuEl, cpu); place(puckEl, puck);
  const v = puck.gone ? 'hidden' : ''; if (puckEl.style.visibility !== v) puckEl.style.visibility = v;
}

// ---------- the task bar: hit the puck, score a goal, get to 3 ----------
const CHECK = '<svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="17" fill="#5fae7a"/><path d="M10 18.5 L16 24 L26 12" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
function setTasks() {
  const stage = state === 'done' ? 3 : score && score[0] ? 2 : hit ? 1 : 0;
  const pill = (i, words, pic) => `<div class="task${stage > i ? ' done' : stage === i ? ' cur pop' : ''}">${stage > i ? CHECK : `<img src="${pic}" alt="">`}<span>${words}</span></div>`;
  const html = [pill(0, 'Hit the puck', ART.puck), pill(1, 'Score a goal', ART.malletRed), pill(2, 'First to ' + WIN, ART.scoreboard)].join('<i class="trail"></i>');
  if ($('tasks').dataset.s !== String(stage)) { $('tasks').innerHTML = html; $('tasks').dataset.s = stage; }
}
let guideT;
function say(words) { const g = $('guide'); g.classList.add('hide'); clearTimeout(guideT); guideT = setTimeout(() => { g.textContent = words; g.classList.toggle('hide', !words); }, 180); }

// ---------- moving your paddle: it follows the mouse or your finger, on your half of the table ----------
function toTable(e) {   // e: where the mouse or finger is on the screen; worked out once a frame (tick), not on every tiny move
  const b = room.getBoundingClientRect(), k = 1984 / b.width;
  return { x: TBL.w - ((e.y - b.top) * k - TY) / TS, y: ((e.x - b.left) * k - TX) / TS };
}
const at = e => ({ x: e.clientX, y: e.clientY });
room.addEventListener('pointerdown', e => { e.preventDefault(); pointer = at(e); try { room.setPointerCapture(e.pointerId); } catch (er) {} });
room.addEventListener('pointermove', e => { if (e.pointerType === 'mouse' || e.buttons || e.pressure) pointer = at(e); });
addEventListener('keydown', e => { if (/^Arrow/.test(e.key) && state === 'play') { keys[e.key] = 1; e.preventDefault(); pointer = null; } });
addEventListener('keyup', e => { keys[e.key] = 0; });
const clampMe = p => ({ x: Math.max(L + RM, Math.min(CX - RM, p.x)), y: Math.max(T + RM, Math.min(B - RM, p.y)) });

// ---------- the puck bounces off the walls (rounded corners) and goes into a goal slot ----------
function walls(o, r, bounce) {   // keep a round thing inside the ice; bounce says how lively the bounce is
  let hitWall = false;
  const inMouth = o.y > GOAL.t + r * .4 && o.y < GOAL.b - r * .4;
  if (o.x < L + r && !(bounce && inMouth)) { o.x = L + r; if (o.vx < 0) { o.vx *= -bounce; hitWall = true; } }
  if (o.x > R - r && !(bounce && inMouth)) { o.x = R - r; if (o.vx > 0) { o.vx *= -bounce; hitWall = true; } }
  if (o.y < T + r) { o.y = T + r; if (o.vy < 0) { o.vy *= -bounce; hitWall = true; } }
  if (o.y > B - r) { o.y = B - r; if (o.vy > 0) { o.vy *= -bounce; hitWall = true; } }
  // the rounded corners
  const cx = o.x < L + CORNER ? L + CORNER : o.x > R - CORNER ? R - CORNER : null, cy = o.y < T + CORNER ? T + CORNER : o.y > B - CORNER ? B - CORNER : null;
  if (cx !== null && cy !== null) {
    const dx = o.x - cx, dy = o.y - cy, d = Math.hypot(dx, dy), max = CORNER - r;
    if (d > max) {
      const nx = dx / d, ny = dy / d; o.x = cx + nx * max; o.y = cy + ny * max;
      const vn = o.vx * nx + o.vy * ny; if (vn > 0) { o.vx -= (1 + bounce) * vn * nx; o.vy -= (1 + bounce) * vn * ny; hitWall = true; }
    }
  }
  return hitWall;
}
function strike(m, mine) {   // a paddle hits the puck: the puck bounces off and takes the paddle's speed
  const dx = puck.x - m.x, dy = puck.y - m.y, d = Math.hypot(dx, dy), min = RM + RP;
  if (d >= min || d === 0) return false;
  const nx = dx / d, ny = dy / d; puck.x = m.x + nx * min; puck.y = m.y + ny * min;
  const mv = Math.hypot(m.vx, m.vy), c = mv > HITV ? HITV / mv : 1, mvx = m.vx * c, mvy = m.vy * c;   // the paddle keeps up with your hand; hits stay as strong as before
  const rvx = puck.vx - mvx, rvy = puck.vy - mvy, vn = rvx * nx + rvy * ny;
  if (vn < 0) { puck.vx -= 1.85 * vn * nx; puck.vy -= 1.85 * vn * ny; }
  // a faster swipe hits harder (Mac, Dec 6, 2026): your paddle's speed toward the puck adds a little extra push
  const push = mvx * nx + mvy * ny;
  if (mine && vn < 0 && push > 300) { const extra = Math.min(500, (push - 300) * .35); puck.vx += nx * extra; puck.vy += ny * extra; }
  if (mine && puck.vx < 0) { puck.vx *= .3; puck.vy *= .6; }   // hitting it back toward your own goal by accident is soft (Mac, Dec 4, 2026)
  const sp = Math.hypot(puck.vx, puck.vy), MAX = mine ? 2400 : 1867;   // the computer's shots 10% slower (Dec 6), 5% more (Dec 7)
  // 5% slower (Mac, Dec 3); your hardest swipes a bit faster (Dec 6)
  if (sp > MAX) { puck.vx *= MAX / sp; puck.vy *= MAX / sp; }
  return vn < -40 ? -vn : 0;   // how hard it was hit (0: just touching)
}

// ---------- the computer: guards its goal, and hits the puck when it comes to its side. Not too fast, so you can win ----------
function cpuTarget() {
  const home = { x: R - 170, y: CY + (puck.y - CY) * .45 };
  if (puck.x < CX - 40 || freeze) return home;
  if (puck.x > cpu.x - 20) return { x: Math.min(R - RM, puck.x + RM + RP + 10), y: puck.y + (puck.y > CY ? -RM * 2 : RM * 2) };   // the puck got behind it: go around
  return { x: puck.x + RP * .6, y: puck.y };   // go at the puck from behind, toward your goal
}
function moveMallet(m, to, maxV, dt) {
  const dx = to.x - m.x, dy = to.y - m.y, d = Math.hypot(dx, dy), step = Math.min(d, maxV * dt);
  const ox = m.x, oy = m.y; if (d > 0) { m.x += dx / d * step; m.y += dy / d * step; }
  m.vx = (m.x - ox) / dt; m.vy = (m.y - oy) / dt;
}

function tick(t) {
  const dt = Math.min(.05, Math.max(1, (t - last) || 16) / 1000); last = t;
  if (state === 'play' && puck) {
    const n = Math.max(4, Math.ceil(dt * 300)), h = dt / n;   // small steps, also when the screen is slow
    const kx = (keys.ArrowUp ? 1 : 0) - (keys.ArrowDown ? 1 : 0), ky = (keys.ArrowRight ? 1 : 0) - (keys.ArrowLeft ? 1 : 0);   // up is toward the blue goal
    const want = pointer ? clampMe(toTable(pointer)) : clampMe({ x: me.x + kx * 60, y: me.y + ky * 60 });
    for (let i = 0; i < n; i++) {
      // your paddle is right under your mouse or finger by the end of every frame, gliding there evenly (Mac, Dec 22, 2026: no delay)
      moveMallet(me, want, pointer ? Math.min(12000, Math.hypot(want.x - me.x, want.y - me.y) / (h * (n - i))) : 760, h);
      if (warm) keepOff(me);   // the first 2 s: move your paddle around, but it can't touch the puck yet
      const ct = cpuTarget(); moveMallet(cpu, { x: Math.max(CX + RM, Math.min(R - RM, ct.x)), y: Math.max(T + RM, Math.min(B - RM, ct.y)) }, 613, h);   // computer 10% slower again, 10% easier (Mac, Dec 4); 10% easier again (Dec 6); 5% easier (Dec 7)
      if (freeze || warm) continue;
      puck.x += puck.vx * h * .95; puck.y += puck.vy * h * .95;   // the whole puck 5% slower
      const k = Math.pow(.62, h); puck.vx *= k; puck.vy *= k;   // the air keeps it gliding a long time
      const sp = Math.hypot(puck.vx, puck.vy), loud = v => Math.min(.9, .18 + v / 2600);   // harder hits are louder
      if (walls(puck, RP, .88) && t - wallT > 150) { wallT = t; tap(loud(sp) * .7, 1300, t); }
      let s = strike(me, true); if (s) { tap(loud(s), 2100, t); if (!hit) { hit = true; setTasks(); say('Hit it into the blue goal.'); } }
      s = strike(cpu); if (s) tap(loud(s), 1900, t);
      walls(puck, RP, .88); keepOff(me, 0); keepOff(cpu, 0);   // a puck squeezed against the wall stays on the ice; the paddle stops at its edge
      // in a goal slot: a goal
      const inMouth = puck.y > GOAL.t && puck.y < GOAL.b;
      if (inMouth && puck.x < GOAL.depth - RP * .2) { goal(1); break; }
      if (inMouth && puck.x > TBL.w - GOAL.depth + RP * .2) { goal(0); break; }
      if (inMouth) { if (puck.x < L + RP) puck.x = L + RP; if (puck.x > R - RP) puck.x = R - RP; }
    }
    // a puck sitting still on the computer's side wakes it up; one sitting still in the middle line gets a tiny push your way
    if (!freeze && Math.hypot(puck.vx, puck.vy) < 6 && Math.abs(puck.x - CX) < RP) { puck.vx = -60; }
  }
  if (puck) draw();
  requestAnimationFrame(tick);
}

async function goal(who) {   // who: 0 you scored (blue goal), 1 the computer scored (red goal)
  freeze = 1; puck.gone = true; puck.vx = puck.vy = 0; score[who]++;
  if (!who && score[0] === 3 && score[1] === 0) shutout = true;   // 3-0 for you: the big trophy if you go on to win
  const n = who ? numBlue : numRed; n.textContent = score[who];
  n.classList.remove('pop'); void n.getBBox(); n.classList.add('pop');
  goalSound(!who);
  if (!who) flashText('Goal!', '#5fae7a');
  else flashText('Blue scored', '#4a9be0');
  setTasks();
  if (score[who] >= WIN) { await wait(1100); return finish(); }
  await wait(1200);
  // the one who was scored on gets the puck, still, on their own side; the paddles go back home
  Object.assign(puck, { x: who ? CX - 300 : CX + 300, y: CY, vx: 0, vy: 0, gone: false });
  Object.assign(cpu, { x: R - 170, y: CY });
  freeze = 0;
  say(who ? 'Your turn. Hit the puck.' : '');
}
function flashText(words, c) {
  flash.textContent = words; flash.setAttribute('fill', c);
  flash.classList.remove('show'); void flash.getBBox(); flash.classList.add('show');
}
function finish() {
  state = 'done'; setTasks(); say('');
  if (window.tbActivity) tbActivity('airhockey');   // the health meter (Mac, Dec 16, 2026)
  const won = score[0] >= WIN;
  SAVE.set('played', SAVE.get('played', 0) + 1); if (won) SAVE.set('won', SAVE.get('won', 0) + 1);
  setTimeout(() => window.tbTrophy && tbTrophy([won && 'ah1', won && shutout && 'ah2'].filter(Boolean)), 1300);   // trophies (Mac, Dec 6, 2026)
  $('adPic').src = won ? ART.malletRed : ART.malletBlue;
  $('adTitle').textContent = won ? 'You won!' : 'Blue won this time';
  $('adText').textContent = won ? `You beat the computer ${score[0]} to ${score[1]}.` : `You scored ${score[0]}. Play again to beat it!`;
  $('adTitle').style.color = won ? '' : '#4a9be0';
  openOverlay($('allDone')); if (won && window.tbSparkle) tbSparkle($('adTitle'), 22);
  beep(won ? [[523, 0, .1], [659, .1, .1], [784, .2, .1], [1047, .3, .35]] : [[440, 0, .12], [392, .12, .2]]);
}

// ---------- the start and the end ----------
function openOverlay(o) { o.classList.add('open'); o.setAttribute('aria-hidden', 'false'); }
function closeOverlay(o) { o.classList.remove('open'); o.setAttribute('aria-hidden', 'true'); }
function newGame() {
  score = [0, 0]; shutout = false; hit = false; freeze = 0; pointer = null; state = 'ready';
  puck = { x: CX - 300, y: CY, vx: 0, vy: 0 }; me = { x: L + 170, y: CY, vx: 0, vy: 0 }; cpu = { x: R - 170, y: CY, vx: 0, vy: 0 };
  if (numRed) { numRed.textContent = numBlue.textContent = '0'; }
  $('tasks').dataset.s = ''; setTasks();
}
function keepOff(m, gap = 6) {   // push your paddle back so it stops at the puck's edge
  const dx = m.x - puck.x, dy = m.y - puck.y, d = Math.hypot(dx, dy) || 1, min = RM + RP + gap;
  if (d < min) { m.x = puck.x + dx / d * min; m.y = puck.y + dy / d * min; if (gap) m.vx = m.vy = 0; }
}
let startN = 0;
async function start() {   // 2 s to try your paddle before the puck can be hit (Mac, Dec 4, 2026)
  const go = ++startN; state = 'play'; warm = 1; say('Move your red paddle.');
  await wait(2000); if (go !== startN || state !== 'play') return;
  warm = 0; flashText('Go!', '#5fae7a'); beep([[784, 0, .12]], 'triangle'); say('Hit the puck.');
}
$('adAgain').addEventListener('click', () => { closeOverlay($('allDone')); beep([[523, 0, .1], [659, .08, .15]]); newGame(); start(); });
$('adTown').addEventListener('click', () => { location.href = '../index.html#playcenter'; });   // back inside the Arcade
$('hiGo').addEventListener('click', () => { closeOverlay($('hello')); beep([[523, 0, .1], [659, .08, .1], [784, .16, .2]]); start(); });
drawRoom();
Object.assign($('hiPic').style, { aspectRatio: '1', objectFit: 'contain', transform: 'rotate(-90deg)' });   // the start card's table stands up too
