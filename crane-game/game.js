// ---------- The crane game (Mac, Nov 29, 2026) ----------
// The Arcade's crane machine. Hold the joystick and push it left, right, up (to the back) or down (to the front) to move the claw, then press the red button ($5 a try, Mac Dec 4, 2026).
// The claw goes down, closes, and lifts the toy under it, carries it to the chute, and drops it in. It comes out of the prize door
// and goes into your backpack. Pictures are in play-center-art/crane/ (cut from Mac's Gemini pictures).
const NS = 'http://www.w3.org/2000/svg', room = document.getElementById('room'), $ = id => document.getElementById(id);
const beep = (n, t) => window.tbBeep && tbBeep(n, t);
const el = (tag, at, parent) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); if (parent) parent.appendChild(e); return e; };
// numbers are in the machine picture's own frame (2000 wide); the whole picture sits 8 to the left so it is centered in 1984
const MX = 588, MY = 11, MW = 826, MH = 1099;   // the machine picture
const RAIL = 212, REST = 226, LEFT = 790, RIGHT = 1290, CHUTE = 806, FLOOR = 748;
const K = .24, CLAW = { open: [791, 910, 395], closed: [590, 909, 295.5] };   // picture width, height, rod center
const JOY = { x: 798, y: 720, w: 70, h: 100, px: 833, py: 816 };   // the joystick's top part turns around its base
const BTN = { x: 1140, y: 818, r: 52 };
const DOOR = { x: 708, y: 942, w: 157, h: 133 };
const TOYS = [   // id, height in the machine, row (0 back, 1 front)
  ['plush-bear', 195, 0], ['plush-bunny', 210, 0], ['plush-puppy', 160, 0], ['plush-potato', 155, 0],
  ['plush-yellow', 128, 1], ['plush-pink', 128, 1], ['plush-mint', 128, 1], ['plush-blue', 128, 1]];
const SPOTS = [[[985, 706], [1085, 706], [1185, 706], [1272, 706]], [[968, FLOOR], [1064, FLOOR], [1160, FLOOR], [1258, FLOOR]]];
const SIZE = {};
const TOP = {};   // the top of each toy across 40 columns (filled in by build.py), for the claw's shadow on its head   // picture sizes, read when the pictures load

let clawZ = 1, tiltZ = 0, shadow;   // depth (Mac, Nov 29, 2026): 0 is the back row, 1 the front row; the claw is smaller at the back
const zScale = () => .8 + .2 * clawZ,   // the claw is clearly smaller over the back row (Mac, Dec 3, 2026)
  zFloor = () => SPOTS[0][0][1] + (FLOOR - SPOTS[0][0][1]) * clawZ;
let shadowMask, shadowMaskImg, rowG, toys, toyLayer, clawG, clawImg, clawFront, heldLayer, rope, carriage, joyG, arrow, btnG;
let clawX = CHUTE, clawY = REST, tilt = 0, busy = false, moved = false, won = null, joyHeld = null, lastT = 0, firstGo = true;

function drawRoom() {
  room.innerHTML = ''; busy = false; moved = false; won = null; clawX = CHUTE; clawY = REST; tilt = 0; clawZ = 1; tiltZ = 0;
  const all = el('g', { transform: 'translate(-8 0)' }, room);
  // the Arcade's wall and wood floor; the machine stands on the floor
  el('rect', { x: 0, y: 0, width: 2000, height: 1116, fill: '#fbe6d3' }, all);
  el('rect', { x: 0, y: 1040, width: 2000, height: 76, fill: '#e3a06b' }, all);
  el('rect', { x: 0, y: 1040, width: 2000, height: 6, fill: '#d38f5c' }, all);
  el('ellipse', { cx: 1000, cy: 1104, rx: 430, ry: 14, fill: '#b87445', opacity: .35 }, all);
  el('image', { href: ART.machine, x: MX, y: MY, width: MW, height: MH }, all);
  // the sign: what a try costs
  const sign = el('text', { x: 1000, y: 132, 'text-anchor': 'middle', 'font-family': 'Verdana, Geneva, sans-serif', 'font-weight': 'bold', 'font-size': 62, fill: '#e0574f' }, all);
  sign.textContent = 'Crane Game  $5';
  // the rail along the top of the glass and the claw's little cart on it
  el('rect', { x: 655, y: RAIL - 6, width: 692, height: 12, rx: 6, fill: '#a9aeb8' }, all);
  carriage = el('rect', { y: RAIL - 12, width: 44, height: 22, rx: 8, fill: '#9599a6' }, all);
  // the toys in a pile on the floor of the glass box, the animals at the back and the round ones in front
  toyLayer = el('g', {}, all);
  // the back row, then the claw's shadow, then the front row: at the back, the shadow is on the back row's floor, behind the front toys (Mac, Dec 3, 2026)
  rowG = [el('g', {}, toyLayer), el('g', {}, toyLayer)];
  // a soft shadow shows where the claw will come down: on the top of the toy's head when it is over one (Mac, Dec 3, 2026), else on the floor.
  // On a toy it is cut to the toy's own shape, so it never hangs in the air past its head
  shadow = el('ellipse', { rx: 34, ry: 9, fill: '#3a2a4a', opacity: .3 }, toyLayer);
  shadowMask = el('mask', { id: 'headMask', maskUnits: 'userSpaceOnUse', x: 0, y: 0, width: 2000, height: 1116, style: 'mask-type: alpha' }, toyLayer);
  shadowMaskImg = el('image', {}, shadowMask);
  const back = TOYS.filter(t => !t[2]).sort(() => Math.random() - .5), front = TOYS.filter(t => t[2]).sort(() => Math.random() - .5);
  toys = [];
  [back, front].forEach((row, r) => row.forEach(([id, h], i) => {
    const s = r ? 1 : .9, [w0, h0] = SIZE[id], H = h * s, W = H * w0 / h0, [cx, by] = SPOTS[r][i];
    const t = { id, w: W, h: H, x: cx, y: by - H / 2, row: r };
    t.img = el('image', { href: ART[id], width: W, height: H }, rowG[r]); placeToy(t); toys.push(t);
  }));
  // the claw on its rope
  rope = el('line', { stroke: '#a3a6b4', 'stroke-width': 14, 'stroke-linecap': 'round' }, all);
  // the claw is in two layers around the toy it holds (Mac, Nov 29, 2026): the whole claw behind the toy (so the middle prong
  // is hidden behind it), then only the two side prongs again in front, so they wrap around the toy and hold it
  clawG = el('g', {}, all);
  clawImg = el('image', {}, clawG);
  heldLayer = el('g', {}, all);
  const frontG = el('g', {}, all), cp = el('clipPath', { id: 'sideProngs', clipPathUnits: 'userSpaceOnUse' }, frontG);
  el('path', { d: 'M0 380 H248 V790 H342 V380 H590 V909 H0 Z' }, cp);   // in the closed claw picture: left prong, right prong, and the tips that meet under the toy
  clawFront = el('image', { href: ART.clawClosed, width: CLAW.closed[0], height: CLAW.closed[1], 'clip-path': 'url(#sideProngs)' }, frontG);
  setClaw('open');
  // the glass shine goes over the toys
  el('path', { d: 'M1112 708 L1318 494', stroke: '#ffffff', 'stroke-opacity': .4, 'stroke-width': 26, 'stroke-linecap': 'round' }, all);
  // the joystick and the red button
  joyG = el('g', { class: 'joy' }, all);
  el('rect', { x: JOY.x - 60, y: JOY.y - 30, width: JOY.w + 120, height: JOY.h + 60, fill: 'transparent' }, joyG);   // easy to grab
  // the stick and the ball are drawn apart so pushing to the back or front can look like it (Mac, Dec 1, 2026)
  const knob = el('g', {}, joyG), jd = el('defs', {}, knob);
  el('rect', { x: JOY.x - 20, y: JOY.y + 62, width: JOY.w + 40, height: JOY.h }, el('clipPath', { id: 'joyStick', clipPathUnits: 'userSpaceOnUse' }, jd));
  el('rect', { x: JOY.x - 20, y: JOY.y - 20, width: JOY.w + 40, height: 87 }, el('clipPath', { id: 'joyBall', clipPathUnits: 'userSpaceOnUse' }, jd));
  el('image', { href: ART.joystick, x: JOY.x, y: JOY.y, width: JOY.w, height: JOY.h, 'clip-path': 'url(#joyStick)' }, el('g', {}, knob));
  el('image', { href: ART.joystick, x: JOY.x, y: JOY.y, width: JOY.w, height: JOY.h, 'clip-path': 'url(#joyBall)' }, el('g', {}, knob));
  btnG = el('g', { class: 'btn' }, all);
  el('circle', { cx: BTN.x, cy: BTN.y, r: BTN.r + 18, fill: 'transparent' }, btnG);
  // the first time: the yellow arrow points at the joystick, centered over it (Mac, Nov 29, 2026)
  arrow = el('g', { class: 'pick-arrow' }, all);
  arrow.innerHTML = `<g transform="translate(${JOY.x + JOY.w / 2} 682) scale(1.2)"><path d="M-15 -80 H15 V-42 H36 L0 0 L-36 -42 H-15 Z" transform="translate(0 7)" fill="#d9a531" stroke="#d9a531" stroke-width="12" stroke-linejoin="round"/><path d="M-15 -80 H15 V-42 H36 L0 0 L-36 -42 H-15 Z" fill="#ffc94d" stroke="#ffc94d" stroke-width="12" stroke-linejoin="round"/><path d="M-6 -74 V-48" stroke="#fff1c2" stroke-width="7" stroke-linecap="round"/></g>`;
  arrow.style.display = 'none';
  drawClaw(); setTasks();
}
const placeToy = t => t.img.setAttribute('transform', `translate(${(t.x - t.w / 2).toFixed(1)} ${(t.y - t.h / 2).toFixed(1)})`);
function setClaw(k) { const [w, h] = CLAW[k], s = zScale(); clawImg.setAttribute('href', k === 'open' ? ART.clawOpen : ART.clawClosed); clawImg.setAttribute('width', w * K * s); clawImg.setAttribute('height', h * K * s); clawImg.dataset.k = k; drawClaw(); }
const holding = () => clawImg.dataset.k === 'closed' && won;
function drawClaw() {
  const k = clawImg.dataset.k || 'open', [w, h, rc] = CLAW[k], s = zScale();
  clawImg.setAttribute('width', w * K * s); clawImg.setAttribute('height', h * K * s);
  clawImg.setAttribute('x', clawX - rc * K * s); clawImg.setAttribute('y', clawY);
  carriage.setAttribute('width', 44 * s); carriage.setAttribute('height', 22 * s);
  shadow.setAttribute('cx', clawX); shadow.setAttribute('cy', zFloor()); shadow.setAttribute('rx', 34 * s); shadow.setAttribute('ry', 9 * s);
  shadow.style.display = busy ? 'none' : '';
  const row = clawZ < .5 ? 0 : 1, aim = busy ? null : toys.filter(t => t.row === row && Math.abs(t.x - clawX) < 52).sort((a, b) => Math.abs(a.x - clawX) - Math.abs(b.x - clawX))[0];
  if (aim && TOP[aim.id]) {   // on the toy's head, right under the claw, drawn just in front of that toy's row
    const col = Math.max(0, Math.min(39, Math.floor((clawX - (aim.x - aim.w / 2)) / aim.w * 40))), f = TOP[aim.id][col];
    if (f < 1) {
      shadow.setAttribute('cy', aim.y - aim.h / 2 + aim.h * f + 12 * s); shadow.setAttribute('opacity', .38);
      Object.entries({ href: ART[aim.id], x: aim.x - aim.w / 2, y: aim.y - aim.h / 2, width: aim.w, height: aim.h }).forEach(([k, v]) => shadowMaskImg.setAttribute(k, v));
      shadow.setAttribute('mask', 'url(#headMask)');
      const after = rowG[aim.row].nextSibling; if (shadow !== after) toyLayer.insertBefore(shadow, after);
    } else onFloor();
  } else onFloor();
  function onFloor() {   // at the back, the floor shadow is behind the front toys
    shadow.removeAttribute('mask'); shadow.setAttribute('opacity', .3);
    if (clawZ < .5) { if (shadow.nextSibling !== rowG[1]) toyLayer.insertBefore(shadow, rowG[1]); }
    else if (toyLayer.lastChild !== shadow) toyLayer.appendChild(shadow);
  }
  rope.setAttribute('x1', clawX); rope.setAttribute('x2', clawX); rope.setAttribute('y1', RAIL); rope.setAttribute('y2', clawY + 4);
  carriage.setAttribute('x', clawX - 22 * s);
  clawFront.setAttribute('transform', `translate(${clawX - CLAW.closed[2] * K * s} ${clawY}) scale(${K * s})`);
  clawFront.style.display = holding() ? '' : 'none';
  if (won) { won.x = clawX; won.y = clawY + 162 * s; placeToy(won); }
}
// pushing to the back or front leans the stick away or toward you: it looks a little shorter, and its base stays on the machine (Mac, Nov 29, 2026: it came off)
function setJoy(a, z = 0) {   // left and right: the stick leans; back (z < 0): the ball goes up and gets smaller; front (z > 0): it comes down toward you and gets bigger
  const knob = joyG.lastChild, stick = knob.children[1], ball = knob.children[2], cx = JOY.x + JOY.w / 2, cy = JOY.y + 36;
  knob.setAttribute('transform', `rotate(${a * 24} ${JOY.px} ${JOY.py})`);
  const sy = z > 0 ? 1 - .75 * z : 1 - .45 * z, dy = z > 0 ? 22 * z : 14 * z, s = 1 + (z > 0 ? .22 : .2) * z;
  stick.setAttribute('transform', `translate(${JOY.px} ${JOY.py}) scale(${1 - .15 * Math.abs(z)} ${sy}) translate(${-JOY.px} ${-JOY.py})`);
  ball.setAttribute('transform', `translate(0 ${dy}) translate(${cx} ${cy}) scale(${s}) translate(${-cx} ${-cy})`);
}

// ---------- task bar and guide ----------
const CHECK = '<svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="17" fill="#5fae7a"/><path d="M10 18.5 L16 24 L26 12" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
function setTasks(stage) {   // 0 move the claw, 1 press the button, 2 the claw is working, 3 won
  stage = stage ?? (busy ? 2 : moved ? 1 : 0);
  const pill = (i, words, pic) => `<div class="task${stage > i ? ' done' : stage === i ? ' cur pop' : ''}">${stage > i ? CHECK : `<img src="${pic}" alt="">`}<span>${words}</span></div>`;
  $('tasks').innerHTML = [pill(0, 'Move the claw', ART.clawOpen), pill(1, 'Press the button', ART.joystick), pill(2, 'Win a toy', ART['plush-bear'])].join('<i class="trail"></i>');
}
let guideT;
function say(words) { const g = $('guide'); g.classList.add('hide'); clearTimeout(guideT); guideT = setTimeout(() => { g.textContent = words; g.classList.toggle('hide', !words); }, 180); }
function no(msg) { beep([[330, 0, .15], [262, .12, .2]], 'sine'); if (window.tbToast) tbToast(msg); }

// ---------- the joystick: hold it and push left or right, or up (back) and down (front); the claw keeps moving while you hold it over ----------
function toSvg(e) { const p = room.createSVGPoint(); p.x = e.clientX; p.y = e.clientY; return p.matrixTransform(room.getScreenCTM().inverse()); }
room.addEventListener('pointerdown', e => {
  if (e.target.closest('.btn')) { e.preventDefault(); drop(); return; }
  if (!e.target.closest('.joy') || busy) return;
  e.preventDefault(); const p0 = toSvg(e); joyHeld = { x: p0.x, y: p0.y }; room.setPointerCapture?.(e.pointerId);
  if (firstGo) { firstGo = false; arrow.style.display = 'none'; }
  beep([[523, 0, .06]]);
});
room.addEventListener('pointermove', e => {
  if (!joyHeld) return;
  const p = toSvg(e); tilt = Math.max(-1, Math.min(1, (p.x - joyHeld.x) / 70)); tiltZ = Math.max(-1, Math.min(1, (p.y - joyHeld.y) / 70)); setJoy(tilt, tiltZ);
});
const letGo = () => { if (!joyHeld) return; joyHeld = null; tilt = 0; tiltZ = 0; setJoy(0); };
room.addEventListener('pointerup', letGo);
room.addEventListener('pointercancel', letGo);
// arrow keys work too, and the space bar presses the button
const keys = {};
addEventListener('keydown', e => {
  if (document.querySelector('.overlay.open')) return;
  if (/^Arrow(Left|Right|Up|Down)$/.test(e.key)) { keys[e.key] = true; e.preventDefault(); if (firstGo) { firstGo = false; arrow.style.display = 'none'; } }
  if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); drop(); }
});
addEventListener('keyup', e => { delete keys[e.key]; });
function tick(t) {
  const dt = Math.min(.05, (t - lastT) / 1000 || 0); lastT = t;
  let v = tilt, vz = tiltZ; if (!joyHeld) { v = (keys.ArrowRight ? 1 : 0) - (keys.ArrowLeft ? 1 : 0); vz = (keys.ArrowDown ? 1 : 0) - (keys.ArrowUp ? 1 : 0); setJoy(v, vz); }
  if ((v || vz) && !busy) {
    const nx = Math.max(LEFT, Math.min(RIGHT, clawX + v * 420 * dt)), nz = Math.max(0, Math.min(1, clawZ + vz * 1.3 * dt));
    if (nx !== clawX || nz !== clawZ) { clawX = nx; clawZ = nz; drawClaw(); if (!moved) { moved = true; setTasks(); say('Press the red button.'); } }
  }
  requestAnimationFrame(tick);
}

// ---------- the red button: the claw goes down, grabs, and brings the toy to the chute ----------
const wait = ms => new Promise(r => setTimeout(r, ms));
function glide(to, ms, set) {   // move a number smoothly
  return new Promise(res => {
    const from = set(), t0 = performance.now();
    const step = t => { const k = Math.min(1, (t - t0) / ms), e = k < .5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2; set(from + (to - from) * e); k < 1 ? requestAnimationFrame(step) : res(); };
    requestAnimationFrame(step);
  });
}
const moveY = (to, ms) => glide(to, ms, v => { if (v !== undefined) { clawY = v; drawClaw(); } return clawY; });
const moveX = (to, ms) => glide(to, ms, v => { if (v !== undefined) { clawX = v; drawClaw(); } return clawX; });
async function drop() {
  if (busy || document.querySelector('.overlay.open')) return;
  if (window.tbBagFull && tbBagFull()) return no('Your backpack is full.');
  if (!paid) return askBuy();   // a try is bought first with the Buy button, so you see you are spending money (Mac, Dec 4, 2026)
  busy = true; paid = false; letGo(); setTasks(2); say(''); firstGo = false; arrow.style.display = 'none';
  btnG.classList.remove('press'); void btnG.getBBox(); btnG.classList.add('press');
  beep([[392, 0, .08], [523, .07, .1]]);
  // the toy right under the claw (the closest one; in front first)
  // the claw comes down in the row it is over (back or front), so it has to be over the right row too
  const row = clawZ < .5 ? 0 : 1, rowOff = Math.abs(clawZ - row) * 2;   // 0 right over the row, 1 halfway between rows
  const near = toys.filter(t => t.row === row && Math.abs(t.x - clawX) < 52).sort((a, b) => Math.abs(a.x - clawX) - Math.abs(b.x - clawX));
  const target = near[0], zs = zScale();
  const downTo = target ? target.y - 162 * zs : zFloor() - 222 * zs;
  await moveY(downTo, 1100);
  await wait(200); setClaw('closed'); beep([[330, 0, .06], [262, .05, .08]]); await wait(350);
  // it takes some skill (Mac, Nov 29, 2026): the claw has to be close to the middle of the toy. A little off and the toy
  // is lifted, then slips out and falls back; farther off and the claw closes on nothing.
  const ease = row ? 1 : 1.05, off = target ? Math.hypot(target.x - clawX, rowOff * 45) / ease : 99, grip = off <= 20 ? 1 : off <= 40 ? .2 : 0;   // the back row is 5% easier (Mac, Dec 22, 2026)
  if (target && off <= 40) {
    const home = { x: target.x, y: target.y };
    won = target; toys.splice(toys.indexOf(target), 1); heldLayer.appendChild(target.img); drawClaw();
    if (Math.random() >= grip) {   // it slips out partway up and drops back onto the pile
      await moveY(downTo - 120 - Math.random() * 90, 800);
      setClaw('open'); won = null; drawClaw(); beep([[523, 0, .08], [392, .07, .12]], 'sine');
      target.x = home.x; rowG[target.row].appendChild(target.img);
      await glide(home.y, 380, v => { if (v !== undefined) { target.y = v; placeToy(target); } return target.y; });
      toys.push(target);
      await moveY(REST, 800);
      busy = false; drawClaw(); setTasks(0); moved = false; say('It slipped! Get the claw right over the middle of a toy.'); askBuy(1800); return;
    }
  }
  await moveY(REST, 1100);
  if (!won) {   // nothing in the claw: it opens and you try again
    setClaw('open'); busy = false; drawClaw(); setTasks(0); moved = false; say(target ? 'So close! Get the claw right over the middle of a toy.' : 'Missed! Try again.'); askBuy(1800); return;
  }
  await wait(150); const backMs = Math.abs(clawX - CHUTE) * 2.4 + 300;
  await Promise.all([moveX(CHUTE, backMs), glide(1, backMs, v => { if (v !== undefined) { clawZ = v; drawClaw(); } return clawZ; })]);
  // the toy drops down into the chute (it goes inside, behind the chute's wall)
  setClaw('open'); const toy = won; won = null;
  const cp = el('clipPath', { id: 'chuteClip' }, room); el('rect', { x: 0, y: 0, width: 2000, height: 712 }, cp);
  toy.img.setAttribute('clip-path', 'url(#chuteClip)');
  beep([[784, 0, .06], [587, .06, .08]]);
  await glide(712 + toy.h / 2 + 4, 550, v => { if (v !== undefined) { toy.y = v; placeToy(toy); } return toy.y; });
  toy.img.remove(); cp.remove();
  await wait(350);
  // it comes out of the prize door
  const dcp = el('clipPath', { id: 'doorClip' }, room); el('rect', { x: DOOR.x, y: DOOR.y, width: DOOR.w, height: DOOR.h }, dcp);
  const s = Math.min(.85, (DOOR.h - 14) / toy.h);
  const out = el('image', { href: ART[toy.id], width: toy.w * s, height: toy.h * s, 'clip-path': 'url(#doorClip)' }, room.firstChild);
  const ox = DOOR.x + DOOR.w / 2 - toy.w * s / 2, endY = DOOR.y + DOOR.h - 6 - toy.h * s;
  let oy = DOOR.y - toy.h * s; out.setAttribute('x', ox); out.setAttribute('y', oy);
  await glide(endY, 450, v => { if (v !== undefined) { oy = v; out.setAttribute('y', v); } return oy; });
  beep([[523, 0, .1], [659, .1, .1], [784, .2, .1], [1047, .3, .35]]);
  await wait(700);
  // into the backpack
  const it = (window.tbItems || []).find(i => i.id === toy.id) || { name: 'toy' };
  const r = out.getBoundingClientRect(), bag = window.tbBagButton && tbBagButton();
  const fly = document.createElement('img'); fly.src = ART[toy.id]; fly.className = 'fly';
  Object.assign(fly.style, { left: r.left + 'px', top: r.top + 'px', width: r.width + 'px', height: r.height + 'px' });
  document.body.appendChild(fly); out.remove(); dcp.remove(); void fly.offsetWidth;
  if (bag) { const b = bag.getBoundingClientRect(); fly.style.transform = `translate(${b.left + b.width / 2 - r.left - r.width / 2}px, ${b.top + b.height / 2 - r.top - r.height / 2}px) scale(.4)`; fly.style.opacity = '0'; }
  await wait(760); fly.remove();
  if (window.tbAddItem) tbAddItem(toy.id);
  SAVE.set('won', SAVE.get('won', 0) + 1);
  busy = false; moved = false; setTasks(3);
  $('adPic').src = ART[toy.id]; $('adTitle').textContent = `You won the ${it.name}!`;
  await wait(500);
  openOverlay($('allDone')); if (window.tbSparkle) tbSparkle($('adTitle'), 22);
}

// ---------- the end ----------
function openOverlay(o) { o.classList.add('open'); o.setAttribute('aria-hidden', 'false'); }
function closeOverlay(o) { o.classList.remove('open'); o.setAttribute('aria-hidden', 'true'); }
function newGame() { drawRoom(); }
function start() { arrow.style.display = firstGo ? '' : 'none'; say('Push the joystick to move the claw.'); }
// Buy (Mac, Dec 4, 2026): every try is bought with a green Buy button that shows the money card and $5
let paid = false;
function buy() {
  if (window.tbBagFull && tbBagFull()) { no('Your backpack is full.'); return false; }
  if (window.tbMoney && tbMoney() < 5) { no('You need $5 to play.'); return false; }
  if (window.tbSpend) tbSpend(5, 'Played the crane game', { p: 'the Arcade' });
  paid = true; return true;
}
function askBuy(ms = 0) {   // the card with the Buy button comes back for the next try
  setTimeout(() => { if (busy || paid || document.querySelector('.overlay.open')) return;
    $('hiTitle').textContent = 'Try again.'; openOverlay($('hello')); }, ms);
}
const cardIc = document.querySelector('#tbCard .tb-plain');
document.querySelectorAll('.ok.buy .buy-ic').forEach(b => { b.innerHTML = cardIc ? cardIc.outerHTML : ''; });
$('adAgain').addEventListener('click', () => { if (!buy()) return; closeOverlay($('allDone')); beep([[523, 0, .1], [659, .08, .15]]); if (toys.length < 3) newGame(); setTasks(0); start(); });
$('adTown').addEventListener('click', () => { location.href = '../index.html#playcenter'; });   // back inside the Arcade (Mac, Nov 29, 2026)
$('hiGo').addEventListener('click', () => { if (!buy()) return; closeOverlay($('hello')); beep([[523, 0, .1], [659, .08, .1], [784, .16, .2]]); start(); });
