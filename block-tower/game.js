// ---------- The game ----------
// Block Tower (Mac, Dec 20, 2026), drawn with the blocks cut from Mac's own tower picture. You and the computer take turns: pull one block
// out of the tower (drag it), then put it on top. Whoever makes the tower fall loses. A block the tower needs makes it wobble while you pull,
// so you can push it back in. Blocks on the top layer can't be pulled (nor the one under it until the top layer is full).
const NS = 'http://www.w3.org/2000/svg', room = document.getElementById('room'), $ = id => document.getElementById(id);
const beep = (n, t) => window.tbBeep && tbBeep(n, t), other = w => w === 'you' ? 'cpu' : 'you', wait = ms => new Promise(r => setTimeout(r, ms));
const el = (tag, a, parent) => { const e = document.createElementNS(NS, tag); for (const k in a) e.setAttribute(k, a[k]); if (parent) parent.appendChild(e); return e; };
// the tower's own measures, in the pixels of Mac's picture; (0, 0) is the bottom front corner. Even layers point left (b), odd ones right (a)
const START = 6, PITCH = 174, BW = 687, BH = 499, LONG = { a: [525, 258], b: [-525, 258] }, kind = l => l % 2 ? 'a' : 'b';
const spot = (l, i) => ({ x: (l % 2 ? 181.5 : -181.5) * i, y: -88.5 * i - PITCH * l });   // a block's bottom front corner
const OX = 992, OY = 1012;                                                              // where that corner stands in the room
const SHAPE = { a: [[-525, -421], [-363, -499], [162, -244], [162, -81], [0, 0], [-525, -259]], b: [[525, -421], [363, -499], [-162, -244], [-162, -81], [0, 0], [525, -259]] };
const clack = (n = 1) => beep([[210 * n, 0, .05], [150 * n, .03, .06]], 'triangle');

let layers, turn, busy, over, drag = null, held = null, hot = null, ply = 0, gameN = 0, K = .5, lean = 0, wob = 0, pulled = false;
let world, towerG, ghostG, topG, shade;

function drawRoom() {
  room.innerHTML = '';
  el('defs', {}, room).innerHTML = '<filter id="blur" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="22"/></filter>';
  el('rect', { x: 0, y: 0, width: 1984, height: 1116, fill: '#f6e6da' }, room);            // the table
  world = el('g', {}, room);
  shade = el('polygon', { points: '0,26 590,-262 40,-560 -590,-262', fill: '#8a6a52', opacity: .3, filter: 'url(#blur)' }, world);
  towerG = el('g', {}, world); ghostG = el('g', {}, world); topG = el('g', {}, world);
}
const fitK = n => Math.min(.56, (OY - 36) / (PITCH * (n - 1) + BH + 177));                 // the whole tower always fits, with room for one more layer
function zoom(k) { K = k; world.setAttribute('transform', `translate(${OX} ${OY}) scale(${k})`); }
function zoomTo(k) { const k0 = K, n = gameN; if (Math.abs(k - k0) < .002) return; tween(500, e => n === gameN && zoom(k0 + (k - k0) * e)); }
function tween(ms, f) {
  const t0 = performance.now();
  return new Promise(done => { const step = now => { const k = Math.max(0, Math.min(1, (now - t0) / ms)); f(k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2, k); if (k < 1) requestAnimationFrame(step); else done(); }; requestAnimationFrame(step); });
}
function makeBlock(l, i) {
  const b = { l, i, t: kind(l), p: 0, x: 0, y: 0, sx: 1, g: null };
  b.g = el('g', { class: 'bk' }); b.img = el('image', { width: BW, height: BH }, b.g); face(b, b.t); return b;
}
function face(b, t) { b.t = t; b.img.setAttribute('href', ART[t]); b.img.setAttribute('x', t === 'a' ? -525 : -162); b.img.setAttribute('y', -BH); }
function put(b) { b.g.setAttribute('transform', `translate(${b.x} ${b.y}) scale(${b.sx} 1)`); }
const sway = l => (lean + wob) * l * l * 2.2;                                              // the higher, the more it moves
function place(b) { const s = spot(b.l, b.i), u = LONG[b.t]; b.x = s.x + u[0] * b.p + sway(b.l); b.y = s.y + u[1] * b.p; put(b); }
function paint() { layers.forEach(L => { for (let i = 2; i >= 0; i--) if (L[i]) towerG.appendChild(L[i].g); }); }   // back to front, bottom to top
const settle = () => layers.flat().forEach(b => b && place(b));

// ---------- the tower's balance ----------
const full = L => L.every(Boolean), topL = () => layers.length - 1;
const map = () => layers.map(L => L.map(b => b ? 1 : 0));
function stands(m) {                                     // at every layer, the middle of everything above must sit over the blocks that hold it
  for (let l = m.length - 2; l >= 0; l--) {
    let n = 0, c = 0; for (let k = l + 1; k < m.length; k++) for (let i = 0; i < 3; i++) if (m[k][i]) { n++; if (k % 2 === l % 2) c += i - 1; }
    if (!n) continue; c /= n;
    const on = [0, 1, 2].filter(i => m[l][i]); if (!on.length) return false;
    if (c < on[0] - 1.5 + .12 || c > on[on.length - 1] - .5 - .12) return false;
  }
  return true;
}
function canPull(b) { return b && b.l < topL() && (full(layers[topL()]) || b.l < topL() - 1); }
const pullable = () => layers.flat().filter(canPull);
function safe(b) { const m = map(); m[b.l][b.i] = 0; return stands(m); }
function slots() {                                       // the empty places on top (a new layer starts when the top one is full), without one that would tip it
  const t = topL(), L = full(layers[t]) ? [t + 1, [0, 1, 2]] : [t, [0, 1, 2].filter(i => !layers[t][i])];
  const ok = L[1].filter(i => { const m = map(); if (!m[L[0]]) m[L[0]] = [0, 0, 0]; m[L[0]][i] = 1; return stands(m); });
  return (ok.length ? ok : L[1]).map(i => ({ l: L[0], i }));
}

// ---------- turns, the task bar and the guide line ----------
function setTasks() {
  const pill = (who, name) => `<div class="task${turn === who ? ' cur pop' : ''}"><img src="${who === 'you' ? ART.a : ART.b}" alt=""><span>${name}</span></div>`;
  $('tasks').innerHTML = pill('you', 'Your turn') + '<i class="trail"></i>' + pill('cpu', "Computer's turn");
}
let guideT;
function say(words) { const g = $('guide'); g.classList.add('hide'); clearTimeout(guideT); guideT = setTimeout(() => { g.textContent = words; g.classList.toggle('hide', !words); }, 180); }
const mine = () => turn === 'you' && !busy && !over;
function glow(b) { if (b === hot) return; if (hot) hot.g.classList.remove('can'); hot = b || null; if (hot) hot.g.classList.add('can'); }
function ghosts() {                                      // faint blocks wait in the places on top where yours can go
  ghostG.innerHTML = ''; if (!held || turn !== 'you' || over) return;
  slots().reverse().forEach(s => { const q = spot(s.l, s.i), t = kind(s.l); el('image', { class: 'ghost', href: ART[t], x: q.x - (t === 'a' ? 525 : 162), y: q.y - BH, width: BW, height: BH }, ghostG); });
}
function setTurn(who) {
  turn = who; held = null; setTasks(); ghosts(); busy = who !== 'you';
  if (!pullable().length) { over = true; return endGame(null); }
  if (who === 'you') { say(ply ? 'Your turn!' : 'Pull out a block.'); if (!pulled) showHand(); } else { say("The computer's turn."); computerTurn(); }
}
function newGame() {
  gameN++; over = busy = false; drag = held = hot = null; ply = 0; lean = wob = 0; pulled = false; if (window.tbGuideOff) tbGuideOff();
  drawRoom(); layers = Array.from({ length: START }, (_, l) => [0, 1, 2].map(i => makeBlock(l, i)));
  zoom(fitK(START + 1)); paint(); settle(); setTurn('you');
}

// ---------- pulling a block and putting it on top ----------
let wobT = 0;
function wobble(on) {                                    // on: how far out a block is that the tower needs (0: stand still)
  cancelAnimationFrame(wobT); const n = gameN;
  if (!on) { const w0 = wob; tween(260, e => { if (n !== gameN || over) return; wob = w0 * (1 - e); settle(); }); return; }
  const step = now => { if (n !== gameN || over) return; wob = Math.sin(now / 85) * on * .5; settle(); wobT = requestAnimationFrame(step); }; wobT = requestAnimationFrame(step);
}
async function takeOut(b) {                              // it is all the way out: the tower stands, or falls
  const ok = safe(b); layers[b.l][b.i] = null; cancelAnimationFrame(wobT); topG.appendChild(b.g); b.p = 0; ply++; pulled = true;
  if (!ok) { fall(b); return false; }
  wob = 0; settle(); held = b; clack(); turnTo(b, kind(slots()[0].l));
  const L = slots()[0].l + 1; zoomTo(fitK(L)); return true;
}
function turnTo(b, t) { if (b.t === t) return; const n = gameN; let done = false; tween(240, (e, k) => { if (n !== gameN) return; if (k >= .5 && !done) { done = true; face(b, t); } b.sx = Math.max(.04, Math.abs(1 - 2 * k)); put(b); }); }
async function putOn(b, s, ms = 420) {
  const n = gameN, q = spot(s.l, s.i), x0 = b.x, y0 = b.y, up = ms > 200 ? 90 : 0; busy = true; ghostG.innerHTML = ''; say('');
  await tween(ms, (e, k) => { if (n !== gameN) return; b.x = x0 + (q.x - x0) * e; b.y = y0 + (q.y - y0) * e - Math.sin(k * Math.PI) * up; put(b); }); if (n !== gameN) return;
  if (!layers[s.l]) layers[s.l] = [null, null, null]; layers[s.l][s.i] = b; b.l = s.l; b.i = s.i; b.p = 0; b.sx = 1; face(b, kind(s.l)); held = null;
  b.g.classList.remove('up'); paint(); settle(); clack(1.2); if (turn === 'you') beep([[523, .04, .08], [659, .11, .14]]);
  await tween(420, (e, k) => { if (n === gameN) { wob = Math.sin(k * 12) * .05 * (1 - k); settle(); } }); if (n !== gameN) return; wob = 0; settle();
  setTurn(other(turn));
}
const REST = () => ({ x: 620 / K, y: -20 / K });         // a block you let go of waits here on the table
const EASY = { start: 4, add: .05 };                     // after this many turns the computer starts to make mistakes, a little more often each turn (bigger is easier)
async function computerTurn() {
  const n = gameN, stop = () => n !== gameN || over; await wait(900); if (stop()) return;
  const all = pullable(), good = all.filter(safe), bad = all.filter(b => !safe(b)), slip = Math.random() < (ply - EASY.start) * EASY.add;
  const from = !good.length || (slip && bad.length) ? bad : good, b = from[Math.floor(Math.random() * from.length)], risky = !safe(b);
  glow(b); await wait(350); if (stop()) return; if (risky) wobble(.4); clack(.9);
  await tween(risky ? 1300 : 950, e => { if (stop()) return; b.p = e; place(b); }); glow(null); if (stop()) return;
  if (!await takeOut(b) || stop()) return;
  b.g.classList.add('up'); await wait(260); if (stop()) return;
  const s = slots(); await putOn(b, s[Math.floor(Math.random() * s.length)], 850);
}

// ---------- your hand: drag a block out the way it points, then onto the top ----------
function toWorld(e) { const p = room.createSVGPoint(); p.x = e.clientX; p.y = e.clientY; const q = p.matrixTransform(room.getScreenCTM().inverse()); return { x: (q.x - OX) / K, y: (q.y - OY) / K }; }
function inBlock(b, q) {
  const s = SHAPE[b.t], x = q.x - b.x, y = q.y - b.y; let c = false;
  for (let i = 0, j = 5; i < 6; j = i++) if ((s[i][1] > y) !== (s[j][1] > y) && x < (s[j][0] - s[i][0]) * (y - s[i][1]) / (s[j][1] - s[i][1]) + s[i][0]) c = !c;
  return c;
}
function under(q) { for (let l = topL(); l >= 0; l--) for (let i = 0; i < 3; i++) { const b = layers[l][i]; if (b && inBlock(b, q)) return b; } return null; }
const mid = b => ({ x: b.x + (b.t === 'a' ? 81 : -81), y: b.y - 122 });                     // the middle of its near end
function nearSlot(q, d) { let best = null; slots().forEach(s => { const p = spot(s.l, s.i), c = { x: p.x + (kind(s.l) === 'a' ? -181 : 181), y: p.y - 250 }, h = Math.hypot(q.x - c.x, q.y - c.y); if (h < d && (!best || h < best.h)) best = { ...s, h }; }); return best; }
room.addEventListener('pointerdown', e => {
  if (!mine() || drag) return; e.preventDefault(); const q = toWorld(e);
  if (held) {                                            // it is out: pick it up again, or tap a place on top
    if (inBlock(held, q) || Math.hypot(q.x - held.x, q.y - held.y + 200) < 380) { drag = { b: held, id: e.pointerId, q, off: { x: held.x - q.x, y: held.y - q.y } }; held.g.classList.add('up'); grab(e); beep([[523, 0, .08]]); return; }
    const s = nearSlot(q, 330); if (s) putOn(held, s, 620); return;
  }
  const b = under(q); if (!b) return;
  if (!canPull(b)) { beep([[330, 0, .12], [262, .1, .18]], 'sine'); say('Pull a block from lower down.'); return; }
  drag = { b, id: e.pointerId, q, risky: !safe(b) }; glow(b); grab(e); beep([[440, 0, .05]]);
});
function grab(e) { try { room.setPointerCapture(e.pointerId); } catch (er) {} }
room.addEventListener('pointermove', e => {
  const q = toWorld(e);
  if (!drag) { if (mine() && !held && e.pointerType === 'mouse') { const b = under(q); glow(canPull(b) ? b : null); } return; }
  if (e.pointerId !== drag.id) return; const b = drag.b;
  if (!held) {                                           // still in the tower: it only slides along its own length
    const u = LONG[b.t], n = Math.hypot(u[0], u[1]), p = ((q.x - drag.q.x) * u[0] + (q.y - drag.q.y) * u[1]) / (n * n), was = b.p;
    b.p = Math.max(0, Math.min(1, p)); place(b);
    if (drag.risky && (b.p > .15) !== (was > .15)) { wobble(b.p > .15 ? .25 : 0); if (b.p > .15) say('It wobbles! Push it back in.'); }
    if (drag.risky && b.p > .15) { wobble(.15 + b.p * .5); }
    if (b.p >= .96) { glow(null); takeOut(b).then(ok => { if (!ok) { drag = null; return; } ghosts(); say('Put it on top.'); if (drag) { const w = toWorld(e); drag.off = { x: b.x - w.x, y: b.y - w.y }; b.g.classList.add('up'); } else rest(b); }); }
    return;
  }
  if (!drag.off) return;
  const s = nearSlot({ x: q.x + drag.off.x + (b.t === 'a' ? -181 : 181), y: q.y + drag.off.y - 250 }, 300) || nearSlot(q, 230);
  if (s && (!drag.to || s.l !== drag.to.l || s.i !== drag.to.i)) beep([[784, 0, .05]]);
  drag.to = s; const t = s ? spot(s.l, s.i) : { x: q.x + drag.off.x, y: q.y + drag.off.y }; b.x = t.x; b.y = t.y; put(b);   // near a place on top, it snaps on
});
function rest(b) {                                       // let go somewhere else: it waits on the table, glowing
  const n = gameN, r = REST(), x0 = b.x, y0 = b.y; tween(300, e => { if (n !== gameN || held !== b || drag) return; b.x = x0 + (r.x - x0) * e; b.y = y0 + (r.y - y0) * e; put(b); }).then(() => { if (n === gameN) clack(.8); }); b.g.classList.add('up');
}
function letGo(e) {
  const d = drag; if (!d || e.pointerId !== d.id) return; drag = null; const b = d.b;
  if (held) return void (d.to && e.type === 'pointerup' ? putOn(b, d.to, 120) : rest(b));
  if (over) return; glow(null); const p0 = b.p, n = gameN; wobble(0);                        // not all the way out: it slides back in
  if (p0 < .02) { tween(260, (x, k) => { if (n === gameN && layers[b.l][b.i] === b && !drag) { b.p = Math.sin(k * Math.PI) * .07; place(b); } }); return; }
  tween(200, x => { if (n === gameN && layers[b.l] && layers[b.l][b.i] === b) { b.p = p0 * (1 - x); place(b); } }); if (d.risky) { beep([[440, 0, .08], [523, .08, .12]]); say('Try a different block.'); }
}
room.addEventListener('pointerup', letGo);
room.addEventListener('pointercancel', letGo);
// the guided hand: at the start of a game until your first pull, and after two taps that get nowhere
function hint() {
  if (!mine() || drag || $('hello').classList.contains('open')) return null;
  const A = q => tbAt(room, OX + q.x * K, OY + q.y * K);
  if (held) { const s = slots()[0], q = spot(s.l, s.i), t = kind(s.l) === 'a' ? -181 : 181; return { k: 'up' + gameN + '-' + ply, from: A({ x: held.x + (held.t === 'a' ? -181 : 181), y: held.y - 250 }), to: A({ x: q.x + t, y: q.y - 250 }) }; }
  const b = pullable().filter(safe).sort((x, y) => Math.abs(x.l - 3) + Math.abs(x.i - 1) - Math.abs(y.l - 3) - Math.abs(y.i - 1))[0]; if (!b) return null;
  const m = mid(b), u = LONG[b.t]; return { k: 'bk' + gameN + '-' + ply, from: A(m), to: A({ x: m.x + u[0], y: m.y + u[1] }) };
}
function showHand() { const n = gameN; setTimeout(() => { if (n === gameN && !pulled && window.tbGuide && hint()) tbGuide(hint); }, 900); }
if (window.tbUnsure) tbUnsure('#room', hint);

// ---------- the tower falls ----------
function fall(b) {
  const n = gameN, who = turn; over = busy = true; drag = held = null; glow(null); ghostG.innerHTML = ''; say(''); cancelAnimationFrame(wobT); shade.setAttribute('opacity', layers.slice(0, b.l + 1).flat().some(Boolean) ? .3 : 0);
  const loose = layers.slice(b.l + 1).flat().filter(Boolean).reverse().concat(b), side = LONG[kind(b.l)][0] > 0 ? 1 : -1;
  // every block gets its own place on the table, as far from the others as it can
  const taken = [{ x: 0, y: -150 }], W = 900 / K;
  loose.forEach(c => { let best = null; for (let k = 0; k < 40; k++) { const p = { x: (Math.random() * 2 - 1) * (W - 560), y: -(Math.random() * 420) / K + 10 / K }, d = Math.min(...taken.map(o => Math.hypot((p.x - o.x), (p.y - o.y) * 1.9))); if (!best || d > best.d) best = { ...p, d }; } taken.push(best); c.end = best; });
  const order = loose.slice().sort((x, y) => x.end.y - y.end.y);
  tween(260, e => { if (n === gameN) { wob = side * .55 * e; settle(); } }).then(() => {
    if (n !== gameN) return; layers.slice(0, b.l + 1).flat().forEach(c => { if (c) { const w = wob; wob = 0; place(c); wob = w; } });
    order.forEach(c => topG.appendChild(c.g));           // the near ones land in front
    loose.forEach((c, k) => {
      const x0 = c.x, y0 = c.y, r = (Math.random() < .5 ? -1 : 1) * (200 + Math.random() * 160), ms = 620 + Math.random() * 260, hold = k * 14;
      setTimeout(() => { if (n !== gameN) return; const t0 = performance.now(); let hit = false;
        const step = now => { if (n !== gameN) return; const k = Math.min(1, (now - t0) / ms), j = Math.max(0, Math.min(1, (now - t0 - ms) / 260)), x = x0 + (c.end.x - x0) * k, y = y0 + (c.end.y - y0) * k * k - Math.sin(k * Math.PI) * 60 - Math.sin(j * Math.PI) * 46;
          c.g.setAttribute('transform', `translate(${x} ${y}) rotate(${r * (1 - k) * k * 2} 0 -230)`);
          if (k === 1 && !hit) { hit = true; if (Math.random() < .6) clack(.7 + Math.random() * .6); } if (j < 1) requestAnimationFrame(step); else { c.x = c.end.x; c.y = c.end.y; c.sx = 1; put(c); } };
        requestAnimationFrame(step); }, hold);
    });
  });
  setTimeout(() => { if (n === gameN) endGame(other(who)); }, 1900);
}

// ---------- the end: the win or lose card ----------
function endGame(who) {
  if (window.tbActivity) tbActivity('blocks');           // the health meter
  over = busy = true; const n = gameN; say('');
  if (who === 'you') beep([[523, 0, .1], [659, .1, .1], [784, .2, .1], [1047, .3, .35]]); else beep([[392, 0, .15], [330, .14, .18], [262, .3, .3]], 'sine');
  SAVE.set('played', SAVE.get('played', 0) + 1); if (who === 'you') SAVE.set('won', SAVE.get('won', 0) + 1);
  if (who === 'you') setTimeout(() => window.tbTrophy && tbTrophy(['bt1']), 1600);
  setTimeout(() => {
    if (n !== gameN) return;
    $('adTitle').textContent = who === 'you' ? 'You won!' : who === 'cpu' ? 'The computer won.' : "It's a tie!";
    $('adTitle').classList.toggle('lose', who !== 'you');
    $('adText').textContent = who === 'you' ? 'The computer knocked the tower down!' : who === 'cpu' ? 'The tower fell down. Try again. You can do it!' : 'No more blocks can come out!';
    openOverlay($('allDone'));
    if (who === 'you' && window.tbSparkle) { tbSparkle($('adTitle'), 22); setTimeout(() => tbSparkle($('adTitle'), 18), 350); }
  }, 900);
}
