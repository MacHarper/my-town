// ---------- The game ----------
// Checkers on Mac's 6 by 6 board (Dec 20, 2026). You are red, at the bottom, and go first: drag a piece (or tap it, then tap a square)
// one square forward, slanted, on the dark squares. Jump over a black piece to take it; when you can jump, you must, and one piece can
// keep jumping. A piece that gets to the far side becomes a king and can also go backward. Take every piece, or leave none that can move, to win.
const NS = 'http://www.w3.org/2000/svg', room = document.getElementById('room'), $ = id => document.getElementById(id);
const N = 6, BS = 950, BX = (1984 - BS) / 2, BY = 28, SQ = BS * 800 / 5100, OFF = BS * 50 / 1700;   // the board picture: a 50 px frame around squares of 266.7 px (1700 px wide)
const at = (r, c) => ({ x: BX + OFF + (c + .5) * SQ, y: BY + OFF + (r + .5) * SQ }), PD = 124, TP = 118;   // the middle of a square; piece sizes on the board and in a tray
const TRAY = { you: { x: 70, y: 260, w: 320, h: 470, label: 'You took', c: '#e0457b' }, cpu: { x: 1594, y: 260, w: 320, h: 470, label: 'Computer took', c: '#4a9be0' } };
const beep = (n, t) => window.tbBeep && tbBeep(n, t);
const el = (tag, a, parent) => { const e = document.createElementNS(NS, tag); for (const k in a) e.setAttribute(k, a[k]); if (parent) parent.appendChild(e); return e; };
const other = w => w === 'you' ? 'cpu' : 'you', pic = p => ART[(p.who === 'you' ? 'red' : 'black') + (p.king ? 'King' : '')];

let grid, turn, busy, over, chain = null, sel = null, drag = null, quiet = 0, ply = 0, gameN = 0, took;
let ghostG, piecesG;

function drawRoom() {
  room.innerHTML = '';
  el('defs', {}, room).innerHTML = `<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="#4a3b5c" flood-opacity=".16"/></filter>`;
  el('rect', { x: 0, y: 0, width: 1984, height: 1116, fill: '#f6e6da' }, room);      // the table, seen from above
  el('rect', { x: BX, y: BY, width: BS, height: BS, fill: '#cd9155', filter: 'url(#soft)' }, room);
  el('image', { href: ART.board, x: BX, y: BY, width: BS, height: BS }, room);
  for (const who of ['you', 'cpu']) {                   // the trays hold the pieces each side took
    const t = TRAY[who], lw = t.label.length * 17 + 56;
    el('rect', { x: t.x, y: t.y, width: t.w, height: t.h, rx: 40, fill: '#fffaf6', filter: 'url(#soft)' }, room);
    el('rect', { x: t.x + t.w / 2 - lw / 2, y: t.y - 26, width: lw, height: 52, rx: 26, fill: t.c }, room);
    el('text', { x: t.x + t.w / 2, y: t.y + 9, 'text-anchor': 'middle', 'font-family': 'Verdana, Geneva, sans-serif', 'font-weight': 'bold', 'font-size': 26, fill: '#fff' }, room).textContent = t.label;
  }
  ghostG = el('g', {}, room); piecesG = el('g', {}, room);
}
function makePiece(who, r, c) {
  const p = { who, king: false, r, c, s: 1 };
  p.g = el('g', { class: 'ck' }, piecesG);
  el('circle', { cx: 0, cy: 7, r: PD / 2 - 1, fill: '#000', opacity: .28 }, p.g);      // its shadow on the board
  p.img = el('image', { href: pic(p), x: -PD / 2, y: -PD / 2, width: PD, height: PD }, p.g);
  put(p, at(r, c)); return p;
}
function put(p, q, s = 1) { p.x = q.x; p.y = q.y; p.s = s; p.g.setAttribute('transform', `translate(${q.x} ${q.y}) scale(${s})`); }
function glide(p, q, ms, hop = 0, s1 = 1) {             // a smooth move; hop makes it lift over a piece
  const x0 = p.x, y0 = p.y, s0 = p.s, t0 = performance.now(); piecesG.appendChild(p.g);
  return new Promise(done => {
    const step = now => {
      const k = Math.max(0, Math.min(1, (now - t0) / ms)), e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2, up = Math.sin(k * Math.PI) * hop;
      put(p, { x: x0 + (q.x - x0) * e, y: y0 + (q.y - y0) * e - up * 40 }, s0 + (s1 - s0) * e + up * .16);
      if (k < 1) requestAnimationFrame(step); else { put(p, q, s1); done(); }
    };
    requestAnimationFrame(step);
  });
}

// ---------- the rules (they work on plain boards, so the computer can think ahead) ----------
const inside = (r, c) => r >= 0 && r < N && c >= 0 && c < N;
function movesFrom(g, r, c) {                            // one piece: its steps and its jumps
  const p = g[r][c], steps = [], jumps = [], fwd = p.who === 'you' ? -1 : 1;
  for (const dr of p.king ? [fwd, -fwd] : [fwd]) for (const dc of [-1, 1]) {
    const r1 = r + dr, c1 = c + dc, r2 = r1 + dr, c2 = c1 + dc;
    if (!inside(r1, c1)) continue;
    if (!g[r1][c1]) steps.push({ r, c, r2: r1, c2: c1 });
    else if (g[r1][c1].who !== p.who && inside(r2, c2) && !g[r2][c2]) jumps.push({ r, c, r2, c2, hit: [r1, c1] });
  }
  return { steps, jumps };
}
function allMoves(g, who, from) {                        // a jump must be taken; from: the piece that is in the middle of jumping
  if (from) return movesFrom(g, from[0], from[1]).jumps;
  const steps = [], jumps = [];
  for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) if (g[r][c] && g[r][c].who === who) { const m = movesFrom(g, r, c); steps.push(...m.steps); jumps.push(...m.jumps); }
  return jumps.length ? jumps : steps;
}
const lastRow = who => who === 'you' ? 0 : N - 1;
function tryMove(g, m) {                                 // a copy of the board after a move, and whether the same piece jumps again
  const n = g.map(row => row.slice()), p = n[m.r][m.c], crowned = !p.king && m.r2 === lastRow(p.who);
  n[m.r][m.c] = null; n[m.r2][m.c2] = { who: p.who, king: p.king || crowned }; if (m.hit) n[m.hit[0]][m.hit[1]] = null;
  return { g: n, again: m.hit && !crowned && movesFrom(n, m.r2, m.c2).jumps.length ? [m.r2, m.c2] : null };
}

// ---------- the computer: looks a few moves ahead, but not perfectly, so you can win ----------
function worth(g) {                                      // above 0 is good for the computer
  let s = 0;
  for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) { const p = g[r][c]; if (!p) continue; const v = p.king ? 5 : 3 + (p.who === 'cpu' ? r : N - 1 - r) * .12; s += p.who === 'cpu' ? v : -v; }
  return s;
}
function look(g, who, from, depth) {
  const ms = allMoves(g, who, from); if (!ms.length) return who === 'cpu' ? -60 - depth : 60 + depth;
  if (depth <= 0 && !ms[0].hit) return worth(g);
  let best = who === 'cpu' ? -Infinity : Infinity;
  for (const m of ms) { const t = tryMove(g, m), v = t.again ? look(t.g, who, t.again, depth) : look(t.g, other(who), null, depth - 1); best = who === 'cpu' ? Math.max(best, v) : Math.min(best, v); }
  return best;
}
let EASY = 4.5;                                          // how often it makes a so-so move (bigger is easier)
function pickMove() {
  const score = m => { const t = tryMove(grid, m); return (t.again ? look(t.g, 'cpu', t.again, 1) : look(t.g, 'you', null, 1)) + Math.random() * EASY; };
  return allMoves(grid, 'cpu', chain).map(m => [score(m), m]).reduce((a, b) => b[0] > a[0] ? b : a)[1];
}

// ---------- turns, the task bar and the guide line ----------
function setTasks() {
  const pill = (who, name) => `<div class="task${turn === who ? ' cur pop' : ''}"><img src="${who === 'you' ? ART.red : ART.black}" alt=""><span>${name}</span></div>`;
  $('tasks').innerHTML = pill('you', 'Your turn') + '<i class="trail"></i>' + pill('cpu', "Computer's turn");
}
let guideT;
function say(words) { const g = $('guide'); g.classList.add('hide'); clearTimeout(guideT); guideT = setTimeout(() => { g.textContent = words; g.classList.toggle('hide', !words); }, 180); }
const myMoves = () => turn === 'you' && !busy && !over ? allMoves(grid, 'you', chain) : [];
function glow() {                                        // the pieces you can move glow
  const ms = myMoves(); grid.flat().forEach(p => p && p.g.classList.toggle('can', !drag && ms.some(m => m.r === p.r && m.c === p.c)));
}
function ghosts(p) {                                     // a faint copy of your piece waits on each square it can go to
  ghostG.innerHTML = ''; if (!p) return;
  myMoves().filter(m => m.r === p.r && m.c === p.c).forEach(m => { const q = at(m.r2, m.c2); el('image', { class: 'ghost', href: pic(p), x: q.x - PD / 2, y: q.y - PD / 2, width: PD, height: PD }, ghostG); });
}
function setTurn(who) {
  turn = who; sel = null; chain = null; setTasks();
  const ms = allMoves(grid, who);
  if (!ms.length) return endGame(other(who));            // no pieces left, or none that can move
  if (quiet >= 30) return endGame(null);                 // only kings walking around for a long time: a tie
  busy = who !== 'you'; glow();
  if (who === 'you') say(ms[0].hit ? 'Jump over a black piece!' : ply ? 'Your turn!' : 'Move a red piece.');
  else { say("The computer's turn."); computerTurn(); }
}
function newGame() {
  gameN++; grid = Array.from({ length: N }, () => Array(N).fill(null)); took = { you: 0, cpu: 0 };
  over = false; busy = false; sel = drag = chain = null; quiet = ply = 0; drawRoom();
  for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) if ((r + c) % 2 && (r < 2 || r > N - 3)) grid[r][c] = makePiece(r < 2 ? 'cpu' : 'you', r, c);
  setTurn('you');
}

// ---------- one move: slide or jump, take the piece, crown a king, then jump again or pass the turn ----------
async function play(m, placed) {                         // placed: you already dragged it onto its square
  const n = gameN, p = grid[m.r][m.c]; busy = true; sel = null; ghosts(null); say(''); ply++;
  grid[m.r][m.c] = null; grid[m.r2][m.c2] = p; p.r = m.r2; p.c = m.c2; glow();
  quiet = m.hit || !p.king ? 0 : quiet + 1;
  await glide(p, at(m.r2, m.c2), placed ? 110 : m.hit ? 520 : 400, !placed && m.hit ? 1 : 0); if (n !== gameN) return;
  beep([[p.who === 'you' ? 523 : 392, 0, .07]], 'sine');
  if (m.hit) {
    const h = grid[m.hit[0]][m.hit[1]], t = TRAY[p.who], i = took[p.who]++; grid[m.hit[0]][m.hit[1]] = null;
    beep(p.who === 'you' ? [[659, 0, .08], [880, .08, .14]] : [[392, 0, .1], [330, .09, .14]], 'sine');
    await glide(h, { x: t.x + 92 + i % 2 * 136, y: t.y + 106 + Math.floor(i / 2) * 132 }, 560, .6, TP / PD); if (n !== gameN) return;
  }
  const crowned = !p.king && p.r === lastRow(p.who);
  if (crowned) {
    p.king = true; p.img.setAttribute('href', pic(p)); p.g.classList.add('crown');
    beep([[659, 0, .1], [784, .1, .1], [1047, .2, .25]]); if (p.who === 'you') { say('You got a king! It can go backward too.'); if (window.tbSparkle) tbSparkle(p.g, 16); }
    await new Promise(r => setTimeout(r, p.who === 'you' ? 1900 : 700)); if (n !== gameN) return;
  }
  if (m.hit && !crowned && movesFrom(grid, p.r, p.c).jumps.length) {   // the same piece jumps again
    chain = [p.r, p.c];
    if (p.who === 'cpu') return computerTurn();
    busy = false; glow(); say('Jump again!'); return;
  }
  setTurn(other(p.who));
}
function computerTurn() { const n = gameN; setTimeout(() => { if (n === gameN && !over) play(pickMove()); }, chain ? 250 : 800); }

// ---------- moving your piece: drag it to a square, or tap it and then tap the square ----------
function toSvg(e) { const p = room.createSVGPoint(); p.x = e.clientX; p.y = e.clientY; return p.matrixTransform(room.getScreenCTM().inverse()); }
const near = (q, r, c, d) => { const a = at(r, c); return Math.hypot(q.x - a.x, q.y - a.y) < d; };
room.addEventListener('pointerdown', e => {
  const ms = myMoves(); if (!ms.length || drag) return; e.preventDefault();
  const q = toSvg(e), go = sel && ms.find(m => m.r === sel.r && m.c === sel.c && near(q, m.r2, m.c2, SQ * .55));
  if (go) return void play(go);                          // the second tap: go to that square
  const m = ms.find(m => near(q, m.r, m.c, SQ * .55)); if (!m) { sel = null; ghosts(null); return; }
  const p = sel = grid[m.r][m.c]; drag = { p, q0: q, moved: false, to: null, id: e.pointerId }; ghosts(p); glow(); piecesG.appendChild(p.g); put(p, p, 1.1);
  beep([[523, 0, .08], [659, .06, .1]]);
  try { room.setPointerCapture(e.pointerId); } catch (er) {}
});
room.addEventListener('pointermove', e => {
  if (!drag || e.pointerId !== drag.id) return; const q = toSvg(e), d = drag, p = d.p;
  if (!d.moved && Math.hypot(q.x - d.q0.x, q.y - d.q0.y) < 14) return; d.moved = true;
  const to = myMoves().find(m => m.r === p.r && m.c === p.c && near(q, m.r2, m.c2, SQ * .6));
  if (to && (!d.to || to.r2 !== d.to.r2 || to.c2 !== d.to.c2)) beep([[784, 0, .05]]);
  d.to = to || null; put(p, to ? at(to.r2, to.c2) : q, 1.1);   // near a square it can go to, it snaps on
});
function letGo(e) {
  const d = drag; if (!d || e.pointerId !== d.id) return; drag = null;
  if (d.to && e.type === 'pointerup') return void play(d.to, true);
  if (d.moved) { sel = null; ghosts(null); beep([[440, 0, .08], [330, .06, .12]], 'sine'); }   // not a square it can go to: back home
  glide(d.p, at(d.p.r, d.p.c), d.moved ? 220 : 90); glow();
}
room.addEventListener('pointerup', letGo);
room.addEventListener('pointercancel', letGo);
// two taps that get nowhere: the guided hand shows a move
if (window.tbUnsure) tbUnsure('#room', () => {
  const ms = myMoves(); if (!ms.length) return null; const m = sel && ms.find(x => x.r === sel.r && x.c === sel.c) || ms[0], a = at(m.r, m.c), b = at(m.r2, m.c2);
  return { k: 'ck' + gameN + '-' + ply + (sel ? 's' + sel.r + sel.c : ''), from: tbAt(room, a.x, a.y), to: tbAt(room, b.x, b.y) };
});

// ---------- the end: the winner's pieces glow, then the win or lose card ----------
function endGame(who) {
  if (window.tbActivity) tbActivity('checkers');         // the health meter
  over = true; busy = true; const n = gameN; say('');
  grid.flat().forEach(p => p && p.g.classList.toggle('can', p.who === who));
  if (who === 'you') beep([[523, 0, .1], [659, .1, .1], [784, .2, .1], [1047, .3, .35]]);
  else beep([[392, 0, .15], [330, .14, .18], [262, .3, .3]], 'sine');
  SAVE.set('played', SAVE.get('played', 0) + 1); if (who === 'you') SAVE.set('won', SAVE.get('won', 0) + 1);
  if (who === 'you') setTimeout(() => window.tbTrophy && tbTrophy(['ch1']), 2200);
  const all = who && took[who] === 6;
  setTimeout(() => {
    if (n !== gameN) return;
    $('adTitle').textContent = who === 'you' ? 'You won!' : who === 'cpu' ? 'The computer won.' : "It's a tie!";
    $('adTitle').classList.toggle('lose', who !== 'you');
    $('adText').textContent = who === 'you' ? (all ? 'You took all the black pieces!' : 'The black pieces can\'t move!') : who === 'cpu' ? (all ? 'Try again. You can do it!' : 'Your pieces can\'t move. Try again!') : 'Nobody can catch the last pieces.';
    openOverlay($('allDone'));
    if (who === 'you' && window.tbSparkle) { tbSparkle($('adTitle'), 22); setTimeout(() => tbSparkle($('adTitle'), 18), 350); }
  }, 1500);
}
