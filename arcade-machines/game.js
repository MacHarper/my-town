// ---------- Arcade machines (Mac, Dec 18, 2026) ----------
// arcade-machines.html#yellow: Bloom Bot, a garden maze. #blue: Comet Crew, a space game. Both are our own games.
// Tap a machine in the Arcade: its front fills the screen, the view zooms into its screen, then an old black game screen. $5 a game.
const $ = id => document.getElementById(id), W = 320, H = 240;
const cv = $('view'), g = cv.getContext('2d'); g.imageSmoothingEnabled = false;
const beep = (n, t) => window.tbBeep && tbBeep(n, t || 'square');
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches, rnd = (a, b) => a + Math.random() * (b - a), clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const which = location.hash === '#blue' ? 'blue' : 'yellow';
const SAVE = {
  get(k, d) { const o = (window.tbData || {}).arcadeMachines || {}; return k in o ? o[k] : d; },
  set(k, v) { const t = window.tbData; if (!t) return; (t.arcadeMachines = t.arcadeMachines || {})[k] = v; tbSave(); },
};

// ---------- pixel letters: 5 by 5 dots, drawn here so the words look like an old game ----------
const FONT = {
  A: '01110 10001 11111 10001 10001', B: '11110 10001 11110 10001 11110', C: '01111 10000 10000 10000 01111', D: '11110 10001 10001 10001 11110', E: '11111 10000 11110 10000 11111',
  F: '11111 10000 11110 10000 10000', G: '01111 10000 10011 10001 01111', H: '10001 10001 11111 10001 10001', I: '11111 00100 00100 00100 11111', J: '00111 00001 00001 10001 01110',
  K: '10010 10100 11000 10100 10010', L: '10000 10000 10000 10000 11111', M: '10001 11011 10101 10001 10001', N: '10001 11001 10101 10011 10001', O: '01110 10001 10001 10001 01110',
  P: '11110 10001 11110 10000 10000', Q: '01110 10001 10101 10010 01101', R: '11110 10001 11110 10010 10001', S: '01111 10000 01110 00001 11110', T: '11111 00100 00100 00100 00100',
  U: '10001 10001 10001 10001 01110', V: '10001 10001 10001 01010 00100', W: '10001 10001 10101 11011 10001', X: '10001 01010 00100 01010 10001', Y: '10001 01010 00100 00100 00100', Z: '11111 00010 00100 01000 11111',
  0: '01110 10011 10101 11001 01110', 1: '00100 01100 00100 00100 01110', 2: '11110 00001 01110 10000 11111', 3: '11110 00001 00110 00001 11110', 4: '10010 10010 11111 00010 00010',
  5: '11111 10000 11110 00001 11110', 6: '01110 10000 11110 10001 01110', 7: '11111 00001 00010 00100 00100', 8: '01110 10001 01110 10001 01110', 9: '01110 10001 01111 00001 01110',
  $: '01111 10100 01110 00101 11110', '!': '00100 00100 00100 00000 00100', '.': '00000 00000 00000 00000 00100', '-': '00000 00000 01110 00000 00000', ' ': '00000 00000 00000 00000 00000',
};
const wide = (s, k = 1) => (s.length * 6 - 1) * k;
function txt(s, x, y, c = '#fff', k = 1, at = 'left', q = g) {
  s = String(s).toUpperCase(); x = Math.round(at === 'mid' ? x - wide(s, k) / 2 : at === 'right' ? x - wide(s, k) : x); q.fillStyle = c;
  for (const ch of s) { (FONT[ch] || FONT[' ']).split(' ').forEach((r, j) => { for (let i = 0; i < 5; i++) if (r[i] === '1') q.fillRect(x + i * k, y + j * k, k, k); }); x += 6 * k; }
}
function words(b, s) { const c = document.createElement('canvas'); c.width = wide(s); c.height = 5; txt(s, 0, 0, '#fff', 1, 'left', c.getContext('2d')); b.replaceChildren(c); b.setAttribute('aria-label', s.toLowerCase()); }

// ---------- little pixel pictures: one letter is one dot's color ----------
const INK = { w: '#ffffff', c: '#3fe0d0', d: '#15897f', y: '#ffd83d', o: '#ff8c2e', r: '#f0435a', p: '#b565f2', q: '#6d2fa8', b: '#4c8dff', n: '#1f4fb0', g: '#59d957', k: '#3a3f52', s: '#a9b4c9', t: '#8a6a50', u: '#5d4636', m: '#ff7ac8' };
function sprite(rows, swap) {
  const c = document.createElement('canvas'); c.width = Math.max(...rows.map(r => r.length)); c.height = rows.length; const q = c.getContext('2d');
  rows.forEach((r, y) => [...r].forEach((ch, x) => { const k = swap && swap[ch] || ch; if (INK[k]) { q.fillStyle = INK[k]; q.fillRect(x, y, 1, 1); } })); return c;
}
const put = (s, x, y, flip) => { x = Math.round(x - s.width / 2); y = Math.round(y - s.height / 2); if (!flip) return g.drawImage(s, x, y); g.save(); g.translate(x + s.width, y); g.scale(-1, 1); g.drawImage(s, 0, 0); g.restore(); };
const BOT = [sprite(['...yyy.....', '..y...y....', '.ccccccc..w', '.cccccccccw', '.cwccccccw.', '.cwcccccc..', '.ddddddd...', '.kskkksk...', '..k...k....']), sprite(['...yyy.....', '..y...y....', '.ccccccc..w', '.cccccccccw', '.cwccccccw.', '.cwcccccc..', '.ddddddd...', '.skkkkks...', '..k...k....'])];
const BUG = ['k..ppp..k', '.kpqppk..', '..pqpppp.', 'kkppqppkk', '..pppqpp.', '.kppppk..', 'k..ppp..k'];   // a beetle from above: shell and legs
const BUGS = [sprite(BUG), sprite(BUG, { p: 'o', q: 'r' }), sprite(BUG, { p: 'b', q: 'n' })];
const BLOOMS = ['r', 'y', 'm', 'w', 'b'].map(c => sprite(['.x.', 'xyx', '.x.', '.g.'].map(r => r), { x: c, y: c === 'y' ? 'o' : 'y' }));
const SPRAY = sprite(['..bwb..', '.b.w.b.', 'b.sss.b', '..sks..', '..sss..', '.kkkkk.']);
const SHIP = sprite(['.....w.....', '.....w.....', '....yyy....', '....ybb....', '...yybbb...', 'o..yyyyy..o', 'o.yyyyyyy.o', 'oyyyoooyyyo', 'oyy.ooo.yyo', '....r.r....']);
const ROCK = sprite(['....tttttt....', '..tttttttttt..', '.ttuuttttttttt', '.ttuutttttttt.', 'tttttttttuuttt', 'ttttttttuuuttt', 'tttttttttuuttt', '.tttuuttttttt.', '.ttttuttttttt.', '..tttttttttt..', '....tttttt....']);
const PEBBLE = sprite(['..ttt..', '.ttttt.', 'ttuuttt', 'ttttttt', '.ttuut.', '..ttt..']);
const DISH = sprite(['bbb..w..bbb', 'bnb..s..bnb', 'bbbssssssbbb'.slice(0, 11), 'bnb.sms.bnb', 'bbb..s..bbb']);   // a lost satellite
const DART = sprite(['r...r...r', 'rr.rrr.rr', '.rrrwrrr.', '..rrrrr..', '...rrr...', '...ooo...', '....o....', '....o....']);
const TUG = sprite(['......ssssssssssssss......', '....ssssssssssssssssss....', '..ssspppppppppppppppsss...', '.sssppppppppppppppppppsss.', 'ssskkppkkppkkppkkppkkppsss', 'sssssssssssssssssssssssss.', '.qqqqqqqqqqqqqqqqqqqqqqq..', '..qqq....qqqqqq....qqq....', '..ooo....oooooo....ooo....']);
const POWER = { two: sprite(['.yyyyy.', 'yw.w.wy', 'yw.w.wy', 'yw.w.wy', '.yyyyy.']), guard: sprite(['ccccccc', 'cwwwwwc', 'cwwwwwc', '.cwwwc.', '..ccc..', '...c...']) };
const bits = [];   // sparks and drops
const burst = (x, y, c, n = 10, v = 60) => { for (let i = 0; i < n; i++) { const a = rnd(0, 7), s = rnd(.3, 1) * v; bits.push({ x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, t: rnd(.25, .6), c: INK[c] }); } };
function drawBits(dt) { for (let i = bits.length; i--;) { const b = bits[i]; b.x += b.vx * dt; b.y += b.vy * dt; if ((b.t -= dt) < 0) { bits.splice(i, 1); continue; } g.fillStyle = b.c; g.fillRect(b.x | 0, b.y | 0, 2, 2); } }
const hud = (score, best, lives, icon) => { txt('score ' + score, 6, 6, '#fff'); txt('best ' + Math.max(best, score), W / 2, 6, '#ffd83d', 1, 'mid'); for (let i = 0; i < lives - 1; i++) g.drawImage(icon, W - 16 - i * 14, 4); };

// ---------- Bloom Bot: roll through the hedges; every bare spot you pass grows a flower. Bloom the whole garden. Beetles chase you; a sprinkler washes the close ones home ----------
const COLS = 25, ROWS = 17, T = 12, OX = 10, OY = 26, DIRS = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] }, BACK = { up: 'down', down: 'up', left: 'right', right: 'left' };
const bloom = {
  key: 'bloom', name: 'Bloom Bot', color: '#59d957', bug: 0,
  garden(level) {   // a new garden for every level: the left half is grown from a number, the right half mirrors it, and no path is a dead end
    let s = level * 7919 + 13; const r = n => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648 * n | 0;
    const m = Array.from({ length: ROWS }, () => Array(COLS).fill(1)), open = (x, y) => { m[y][x] = 0; m[y][COLS - 1 - x] = 0; };
    const stack = [[1, 1]]; open(1, 1);
    while (stack.length) {
      const [x, y] = stack[stack.length - 1], go = Object.values(DIRS).filter(([a, b]) => { const X = x + a * 2, Y = y + b * 2; return X > 0 && X < 12 && Y > 0 && Y < ROWS && m[Y][X]; });
      if (!go.length) { stack.pop(); continue; }
      const [a, b] = go[r(go.length)]; open(x + a, y + b); open(x + a * 2, y + b * 2); stack.push([x + a * 2, y + b * 2]);
    }
    [1, 7, 15, [3, 5][r(2)], [9, 11, 13][r(3)]].forEach(y => { m[y][12] = 0; });   // paths through the middle
    for (let y = 1; y < ROWS; y += 2) for (let x = 1; x < 12; x += 2) {   // open up the dead ends
      const shut = Object.values(DIRS).filter(([a, b]) => m[y + b][x + a]);
      if (shut.length === 3) { const ok = shut.filter(([a, b]) => x + a > 0 && x + a < 12 && y + b > 0 && y + b < ROWS - 1); if (ok.length) { const [a, b] = ok[r(ok.length)]; open(x + a, y + b); } }
    }
    return m;
  },
  start() { this.score = 0; this.lives = 3; this.level = 0; this.next(); },
  next() {
    this.level++; this.map = this.garden(this.level); this.left = 0; this.grown = {}; this.wash = [[3 + this.level % 3 * 2, 5], [21 - this.level % 3 * 2, 5], [12, 15]].map(([x, y]) => ({ x, y }));   // three sprinklers, in other places each garden
    this.map.forEach(r => r.forEach(v => { if (!v) this.left++; }));
    const c = this.back = document.createElement('canvas'); c.width = W; c.height = H; const q = c.getContext('2d');
    const tone = [['#1c7a3a', '#2fa653'], ['#1d6f78', '#2fa3a6'], ['#6a4a9c', '#9470cf'], ['#8a5a22', '#c48a3a']][(this.level - 1) % 4];
    this.map.forEach((r, y) => r.forEach((v, x) => { const X = OX + x * T, Y = OY + y * T; if (v) { q.fillStyle = tone[0]; q.fillRect(X, Y, T, T); q.fillStyle = tone[1]; q.fillRect(X + 1, Y + 1, T - 2, T - 5); q.fillStyle = tone[0]; q.fillRect(X + 3 + (x * 5 + y * 3) % 5, Y + 3 + (x + y) % 3, 2, 1); } else { q.fillStyle = '#5a3e29'; q.fillRect(X, Y, T, T); q.fillStyle = '#7a563a'; for (let i = 1; i < T; i += 4) q.fillRect(X, Y + i, T, 2); } }));   // bare soil in rows, ready to plant
    this.place(); this.say = 'Garden ' + this.level; this.hold = 1.6;
  },
  place() {
    this.me = { x: 9, y: 15, dir: null, p: 0, face: 'right' };
    this.bugs = Array.from({ length: Math.min(3, 1 + this.level) }, (_, i) => ({ i, x: 12, y: 7, dir: null, p: 0, wait: 1 + i * 3 }));
    this.want = null; this.clock = 0; this.hold = 1.2;
  },
  open(x, y, d) { const [a, b] = DIRS[d]; return this.map[y + b]?.[x + a] === 0; },
  at: o => { const [a, b] = o.dir ? DIRS[o.dir] : [0, 0]; return [o.x + a * o.p, o.y + b * o.p]; },
  walk(o, step, choose) {   // from path square to path square
    if (!o.dir) { choose(); if (!o.dir) return; }
    o.p += step;
    while (o.dir && o.p >= 1) { const [a, b] = DIRS[o.dir]; o.x += a; o.y += b; o.p -= 1; const was = o.dir; choose(); if (o.dir !== was && !o.dir) o.p = 0; }
  },
  grow(x, y) {
    const k = x + ',' + y; if (this.grown[k]) return; this.grown[k] = 1 + (x * 7 + y * 11) % 5; this.left--; this.score += 10;
    beep([[[392, 440, 523, 587, 659][this.left % 5], 0, .04]]);
  },
  step(dt, keys) {
    for (const d in DIRS) if (keys[d] && !this.was?.[d]) this.want = d; this.was = { ...keys };
    if (this.want && !keys[this.want]) { const h = Object.keys(DIRS).find(d => keys[d]); if (h) this.want = h; }
    if (this.hold > 0) { this.hold -= dt; if (this.hold <= 0) { this.say = ''; if (this.after) { const f = this.after; this.after = null; f(); } } return; }
    this.clock += dt; const me = this.me;
    if (me.dir && this.want === BACK[me.dir] && me.p > 0) { const [a, b] = DIRS[me.dir]; me.x += a; me.y += b; me.p = 1 - me.p; me.dir = this.want; }
    else if (me.dir && this.want && this.want !== me.dir && me.p < .35 && this.open(me.x, me.y, this.want)) { me.dir = this.want; me.p = 0; }   // a turn pressed a little late still counts
    this.walk(me, dt * 6.4, () => {
      this.grow(me.x, me.y);
      if (this.want && this.open(me.x, me.y, this.want)) me.dir = this.want; else if (me.dir && !this.open(me.x, me.y, me.dir)) me.dir = null;
      if (me.dir === 'left' || me.dir === 'right') me.face = me.dir;
    });
    const [mx, my] = this.at(me), w = this.wash.findIndex(s => s.x === me.x && s.y === me.y && me.p < .5);
    if (w >= 0) {
      this.wash.splice(w, 1); this.splash = { x: mx, y: my, t: 0 }; beep([[880, 0, .06], [660, .06, .06], [990, .12, .12]]);
      this.bugs.forEach(b => { const [x, y] = this.at(b); if (b.wait <= 0 && Math.hypot(x - mx, y - my) < 8) { burst(OX + x * T + 6, OY + y * T + 6, 'b', 14); Object.assign(b, { x: 12, y: 7, dir: null, p: 0, wait: 5 }); this.score += 100; } });
    }
    const rest = this.clock % 16 > 11, sp = Math.min(5.8, 3.7 + this.level * .35);
    this.bugs.forEach(b => {
      if ((b.wait -= dt) > 0) return;
      this.walk(b, dt * sp * (rest ? .8 : 1), () => {
        let go = Object.keys(DIRS).filter(d => this.open(b.x, b.y, d)); if (go.length > 1) go = go.filter(d => d !== BACK[b.dir]);
        let t = null;   // the first follows you, the second guards bare ground near you, the third wanders; now and then they all rest and wander
        if (!rest && b.i === 0) t = [me.x, me.y];
        if (!rest && b.i === 1) { let bd = 1e9; this.map.forEach((r, y) => r.forEach((v, x) => { if (!v && !this.grown[x + ',' + y]) { const d = Math.hypot(x - me.x, y - me.y) + (x + y) % 3; if (d > 2 && d < bd) { bd = d; t = [x, y]; } } })); }
        if (b.i === 2 && !rest && Math.random() < .35) t = [me.x, me.y];
        const far = d => Math.hypot(b.x + DIRS[d][0] - t[0], b.y + DIRS[d][1] - t[1]);
        b.dir = t ? go.sort((p, q) => far(p) - far(q))[0] : go[Math.random() * go.length | 0];
      });
      const [x, y] = this.at(b);
      if (Math.hypot(x - mx, y - my) < .65 && !this.after) {
        burst(OX + mx * T + 6, OY + my * T + 6, 'c', 22); beep([[330, 0, .12], [247, .12, .12], [165, .24, .25]]); this.hit = 1; this.lives--; this.hold = 1.3;
        this.after = () => { this.hit = 0; this.lives > 0 ? this.place() : over(this.score); };
      }
    });
    if (!this.left && !this.after) { this.score += 500; this.say = 'All in bloom!'; this.hold = 2; beep([[523, 0, .1], [659, .1, .1], [784, .2, .1], [1047, .3, .3]]); this.after = () => this.next(); }
  },
  draw(dt, t) {
    g.drawImage(this.back, 0, 0);
    for (const k in this.grown) { const [x, y] = k.split(',').map(Number); g.fillStyle = '#0f2f1a'; g.fillRect(OX + x * T, OY + y * T, T, T); put(BLOOMS[this.grown[k] - 1], OX + x * T + 6, OY + y * T + 6); }
    g.fillStyle = '#4a3323'; g.fillRect(OX + 12 * T + 1, OY + 7 * T + 1, T - 2, T - 2); g.fillStyle = '#140c08'; g.fillRect(OX + 12 * T + 3, OY + 7 * T + 3, T - 6, T - 6);   // the beetles' burrow
    this.wash.forEach(s => { if (t % .6 < .45) put(SPRAY, OX + s.x * T + 6, OY + s.y * T + 6); });
    if (this.splash) { const s = this.splash; s.t += dt; g.fillStyle = '#7fb4ff'; for (let i = 0; i < 40; i++) { const a = i * .157, r = s.t * 190 - (i % 3) * 7; if (r > 0) g.fillRect(OX + s.x * T + 6 + Math.cos(a) * r | 0, OY + s.y * T + 6 + Math.sin(a) * r | 0, 2, 2); } if (s.t > .5) this.splash = null; }
    this.bugs.forEach(b => { if (b.wait > 0) return; const [x, y] = this.at(b); g.save(); g.translate(OX + x * T + 6 | 0, OY + y * T + 6 | 0); if (b.dir === 'left' || b.dir === 'right') g.rotate(Math.PI / 2); g.translate(0, t * 8 % 2 | 0 ? .5 : 0); g.drawImage(BUGS[b.i], -4, -3); g.restore(); });
    const [x, y] = this.at(this.me); if (!this.hit) put(BOT[this.me.dir && t * 10 % 2 | 0 ? 1 : 0], OX + x * T + 6, OY + y * T + 5, this.me.face === 'left');
    g.fillStyle = '#000'; g.fillRect(0, 0, W, 20); hud(this.score, SAVE.get('bloom', 0), this.lives, BOT[0]);
  },
  attract(t) {   // the title's little show: the bot rolls along and flowers come up behind it, a beetle after it
    const x = t * 55 % 420 - 40; for (let i = 0; i < 17; i++) { const X = 16 + i * 18; if (X < x) put(BLOOMS[i % 5], X, 112); else { g.fillStyle = '#7a5a3c'; g.fillRect(X - 1, 112, 2, 2); } }
    put(BOT[t * 10 % 2 | 0], x, 110); g.save(); g.translate(x - 42 | 0, 111); g.rotate(Math.PI / 2); g.drawImage(BUGS[0], -4, -3); g.restore();
  },
};

// ---------- Comet Crew: your little ship shoots by itself; fly in every direction, break rocks, stop darts, catch what falls out ----------
const stars = Array.from({ length: 60 }, () => ({ x: rnd(0, W), y: rnd(0, H), v: rnd(8, 46) }));
const sky = dt => stars.forEach(s => { s.y += s.v * dt; if (s.y > H) { s.y = 0; s.x = rnd(0, W); } g.fillStyle = s.v > 32 ? '#fff' : s.v > 18 ? '#8d9ad6' : '#454f86'; g.fillRect(s.x | 0, s.y | 0, 1, 1); });
const comet = {
  key: 'comet', name: 'Comet Crew', color: '#ffd83d',
  start() { this.score = 0; this.lives = 3; this.wave = 0; this.me = { x: W / 2, y: 205, safe: 2, two: 0, guard: 0 }; this.foes = []; this.shots = []; this.bolts = []; this.gifts = []; this.gun = 0; this.after = null; this.next(); },
  next() {
    this.wave++; this.line = []; let at = 1.6; const n = 8 + this.wave * 2;
    if (this.wave % 4 === 0) this.line.push({ at, k: 'tug' });
    for (let i = 0; i < n; i++) { const r = Math.random(); this.line.push({ at, k: this.wave > 1 && r < .28 ? 'dart' : r < .62 ? 'dish' : 'rock' }); at += Math.max(.45, 1.15 - this.wave * .07) * rnd(.7, 1.3); }
    this.clock = 0; this.say = 'Wave ' + this.wave; this.sayT = 1.5;
  },
  add(k) {
    const x = rnd(28, W - 28), f = { k, x, y: -12, t: 0, hp: 1 };
    if (k === 'rock') Object.assign(f, { hp: 3, r: 7, s: ROCK, vx: rnd(-18, 18), vy: rnd(34, 48) + this.wave * 2, pts: 30 });
    if (k === 'dish') Object.assign(f, { r: 6, s: DISH, x0: clamp(x, 60, W - 60), vy: 32 + this.wave * 2, pts: 20, gun: rnd(1, 3) });
    if (k === 'dart') Object.assign(f, { r: 5, s: DART, vx: 0, vy: 60, pts: 50 });
    if (k === 'tug') Object.assign(f, { r: 13, s: TUG, x: W / 2, hp: 16 + this.wave * 2, pts: 500, gun: 1.5 });
    this.foes.push(f);
  },
  step(dt, keys) {
    const me = this.me; this.clock += dt; if ((this.sayT -= dt) < 0 && !this.after) this.say = '';
    if (this.after) { if ((this.wait -= dt) < 0) { const f = this.after; this.after = null; f(); } } else {
      const dx = (keys.right ? 1 : 0) - (keys.left ? 1 : 0), dy = (keys.down ? 1 : 0) - (keys.up ? 1 : 0), k = dx && dy ? .72 : 1;
      me.x = clamp(me.x + dx * k * 135 * dt, 8, W - 8); me.y = clamp(me.y + dy * k * 115 * dt, 90, H - 10);
      me.safe -= dt; me.two -= dt;
      if ((this.gun -= dt) < 0) { this.gun = .27; (me.two > 0 ? [-5, 5] : [0]).forEach(o => this.shots.push({ x: me.x + o, y: me.y - 7 })); beep([[740, 0, .025]]); }
    }
    while (this.line.length && this.line[0].at < this.clock) this.add(this.line.shift().k);
    this.shots = this.shots.filter(s => (s.y -= 230 * dt) > 16 && !s.gone); this.bolts = this.bolts.filter(b => { b.x += b.vx * dt; b.y += b.vy * dt; return b.y < H + 6 && !b.gone; });
    this.foes.forEach(f => {
      f.t += dt;
      if (f.k === 'rock' || f.k === 'bit') { f.x += f.vx * dt; f.y += f.vy * dt; if (f.x < 8 || f.x > W - 8) f.vx *= -1, f.x = clamp(f.x, 8, W - 8); }
      if (f.k === 'dish') { f.y += f.vy * dt; f.x = f.x0 + Math.sin(f.t * 2) * 42; }
      if (f.k === 'dart') { if (f.t < 1) f.y = Math.min(44, f.y + f.vy * dt); else if (f.t > 1.4) { if (!f.vx) f.vx = clamp((me.x - f.x) / 1.1, -90, 90) || .1; f.y += (130 + this.wave * 6) * dt; f.x += f.vx * dt; } }
      if (f.k === 'tug') { f.y = Math.min(48, f.y + 30 * dt); f.x = W / 2 + Math.sin(f.t * .8) * 110; }
      if (f.gun !== undefined && (f.k === 'tug' || this.wave > 2) && f.y < 130 && (f.gun -= dt) < 0) { f.gun = f.k === 'tug' ? .95 : rnd(2, 4); const d = Math.hypot(me.x - f.x, me.y - f.y) || 1; this.bolts.push({ x: f.x, y: f.y + 6, vx: (me.x - f.x) / d * 75, vy: Math.max(50, (me.y - f.y) / d * 85) }); }
      this.shots.forEach(s => { if (!s.gone && !f.gone && Math.abs(s.x - f.x) < f.r + 2 && Math.abs(s.y - f.y) < f.r + 2) { s.gone = 1; f.flash = .06; if (--f.hp <= 0) this.pop(f); } });
      if (!f.gone && Math.hypot(f.x - me.x, f.y - me.y) < f.r + 4 && this.bump()) { if (f.k !== 'tug') f.gone = 1; }
    });
    this.foes.push(...(this.more || [])); this.more = []; this.foes = this.foes.filter(f => !f.gone && f.y < H + 14);
    this.bolts.forEach(b => { if (Math.hypot(b.x - me.x, b.y - me.y) < 6 && this.bump()) b.gone = 1; });
    this.gifts = this.gifts.filter(p => { p.y += 38 * dt; if (!this.after && Math.hypot(p.x - me.x, p.y - me.y) < 12) { if (p.k === 'two') me.two = 9; else me.guard = 1; this.score += 50; beep([[523, 0, .06], [784, .06, .06], [1047, .12, .12]]); return false; } return p.y < H + 8; });
    if (!this.line.length && !this.foes.length && !this.after) { this.score += 100; this.next(); beep([[523, 0, .08], [659, .08, .08], [784, .16, .16]]); }
  },
  pop(f) {
    f.gone = 1; this.score += f.pts; burst(f.x, f.y, { rock: 't', bit: 't', dish: 'b', dart: 'r', tug: 'p' }[f.k], f.k === 'tug' ? 50 : 12, f.k === 'tug' ? 120 : 70); beep([[196, 0, .05], [130, .05, .08]]);
    if (f.k === 'rock') this.more = [...(this.more || []), ...[-1, 1].map(s => ({ k: 'bit', x: f.x, y: f.y, t: 0, hp: 1, r: 4, s: PEBBLE, vx: s * rnd(22, 42), vy: f.vy * 1.15, pts: 15 }))];
    if (f.k === 'tug' || Math.random() < .09) this.gifts.push({ x: f.x, y: f.y, k: Math.random() < .55 ? 'two' : 'guard' });
  },
  bump() {   // hit: the shield takes it, or you lose a ship
    const me = this.me; if (this.after || me.safe > 0) return false;
    if (me.guard) { me.guard = 0; me.safe = 1.2; burst(me.x, me.y, 'c', 16); beep([[440, 0, .08], [330, .08, .1]]); return true; }
    this.lives--; burst(me.x, me.y, 'y', 26, 90); beep([[262, 0, .12], [196, .12, .12], [131, .24, .25]]); this.wait = 1.3;
    this.after = () => { if (this.lives > 0) Object.assign(me, { x: W / 2, y: 205, safe: 2.2, two: 0 }); else over(this.score); }; return true;
  },
  draw(dt, t) {
    const me = this.me; sky(dt);
    this.shots.forEach(s => { g.fillStyle = '#3fe0d0'; g.fillRect(s.x - 1 | 0, s.y | 0, 2, 5); }); this.bolts.forEach(b => { g.fillStyle = t % .2 < .1 ? '#ff7ac8' : '#fff'; g.fillRect(b.x - 2 | 0, b.y - 2 | 0, 4, 4); });
    this.foes.forEach(f => { put(f.s, f.x, f.y); if (f.flash > 0) { f.flash -= dt; g.globalAlpha = .6; g.fillStyle = '#fff'; g.fillRect(f.x - f.r | 0, f.y - f.r / 2 | 0, f.r * 2, f.r); g.globalAlpha = 1; } });
    this.gifts.forEach(p => put(POWER[p.k], p.x, p.y));
    if (!this.after && (me.safe <= 0 || t % .2 < .12)) { put(SHIP, me.x, me.y); g.fillStyle = t % .1 < .05 ? '#ffd83d' : '#f0435a'; g.fillRect(me.x - 1 | 0, me.y + 5 | 0, 3, 3); if (me.guard) { g.strokeStyle = '#3fe0d0'; g.beginPath(); g.arc(me.x | 0, me.y | 0, 11, 0, 7); g.stroke(); } }
    g.fillStyle = '#000'; g.fillRect(0, 0, W, 17); hud(this.score, SAVE.get('comet', 0), this.lives, SHIP);
  },
  attract(t) {   // the title's little show: the ship breaks a rock
    const p = t % 3; put(SHIP, 60, 112); if (p < 1.5) { put(ROCK, 250, 111); g.fillStyle = '#3fe0d0'; for (let i = 0; i < 3; i++) { const x = 72 + (t * 150 + i * 60) % 170; g.fillRect(x | 0, 111, 5, 2); } } else { const q = (p - 1.5) * 34; put(PEBBLE, 250 + q, 111 - q * .5); put(PEBBLE, 250 + q, 111 + q * .3); }
  },
};

// ---------- the machine: title, play, game over ----------
const game = which === 'blue' ? comet : bloom; let mode = 'off', last = 0, endScore = 0, newBest = false, moved = false, note = '', noteT = 0;
const keys = {}, NAMES = { arrowup: 'up', arrowdown: 'down', arrowleft: 'left', arrowright: 'right', w: 'up', s: 'down', a: 'left', d: 'right' };
addEventListener('keydown', e => { const k = NAMES[e.key.toLowerCase()]; if (!k || mode === 'off') return; if (mode === 'play') { e.preventDefault(); keys[k] = 1; moved = true; } else if (k === 'up' || k === 'down') { e.preventDefault(); (k === 'up' ? $('mPlay') : $('mOut')).focus(); } });
addEventListener('keyup', e => { const k = NAMES[e.key.toLowerCase()]; if (k) keys[k] = 0; });
addEventListener('blur', () => { for (const k in keys) keys[k] = 0; });
const pad = makeKeypad({ down: true, onPress: () => { moved = true; }, onBuild: p => layout(p) });
function layout(p) {   // the game screen is as big as it can be without the arrow keys covering it
  const w = innerWidth, h = innerHeight, side = Math.min(w - 2 * p.width, h * 4 / 3), under = Math.min(w, (h - p.height - 72) * 4 / 3), s = Math.max(200, side, under), el = $('screen').style;
  el.width = s + 'px'; el.height = s * .75 + 'px'; el.left = (w - s) / 2 + 'px'; el.top = (side >= under ? (h - s * .75) / 2 : 72 + Math.max(0, h - p.height - 72 - s * .75) / 2) + 'px';
}
const paused = () => document.hidden || $('tbSet').classList.contains('open');
function menu(m) { mode = m; pad.show(false); for (const k in keys) keys[k] = 0; words($('mPlay'), (m === 'over' ? 'Play again' : 'Play') + ' $5'); words($('mOut'), 'Back to Arcade'); $('menu').hidden = false; }
function over(score) { endScore = score; newBest = score > SAVE.get(game.key, 0); if (newBest) SAVE.set(game.key, score); bits.length = 0; menu('over'); beep(newBest ? [[523, 0, .1], [659, .1, .1], [784, .2, .1], [1047, .3, .3]] : [[392, 0, .15], [330, .15, .15], [262, .3, .3]]); }
$('mPlay').onclick = () => {
  if (window.tbMoney && tbMoney() < 5) { note = 'You need $5 to play'; noteT = 3; beep([[220, 0, .12], [165, .12, .2]]); return; }
  if (window.tbSpend) tbSpend(5, 'Played an arcade game', { p: 'the Arcade' });
  $('menu').hidden = true; $('mPlay').blur(); note = ''; moved = false; bits.length = 0; mode = 'play'; pad.show(true); beep([[392, 0, .08], [523, .08, .08], [784, .16, .2]]); game.start();
};
const leave = () => { beep([[523, 0, .08], [392, .08, .12]]); try { sessionStorage.setItem('myTown.noCard', '1'); } catch (e) {} setTimeout(() => { location.href = '../index.html#playcenter'; }, 130); };
$('mOut').onclick = $('home').onclick = leave;
function tick(ms) {
  requestAnimationFrame(tick); const dt = Math.min(.04, (ms - last) / 1000 || 0), t = ms / 1000; last = ms;
  if (mode === 'off' || paused()) return;
  g.fillStyle = '#000'; g.fillRect(0, 0, W, H);
  if (mode === 'play') {
    const on = {}; for (const d in DIRS) on[d] = !!(keys[d] || pad.held[d]);
    pad.light(on, moved ? null : { up: 1, down: 1, left: 1, right: 1 });
    game.step(dt, on); if (mode !== 'play') return; game.draw(dt, t); drawBits(dt);
    if (game.say) { const w = wide(game.say, 2) + 20; g.fillStyle = '#000'; g.fillRect(W / 2 - w / 2, 106, w, 26); txt(game.say, W / 2, 114, game.color, 2, 'mid'); }
    return;
  }
  if (which === 'blue') sky(dt);
  if (mode === 'title') { txt(game.name, W / 2, 46, '#20304f', 5, 'mid'); txt(game.name, W / 2, 43, game.color, 5, 'mid'); game.attract(t); }
  else { txt('Game over', W / 2, 34, '#f0435a', 4, 'mid'); txt('Score ' + endScore, W / 2, 72, '#fff', 2, 'mid'); txt(newBest ? 'New best!' : 'Best ' + SAVE.get(game.key, 0), W / 2, 94, '#ffd83d', 2, 'mid'); }
  if ((noteT -= dt) > 0) txt(note, W / 2, 130, '#ffd83d', 1, 'mid'); else txt('You have $' + (window.tbMoney ? tbMoney() : 0), W / 2, 130, '#8d9ad6', 1, 'mid');
}

// ---------- the front of the machine, then into its screen ----------
const SPOT = { yellow: [.511, .353, 242 / 364], blue: [.536, .353, 248 / 384] }[which];   // the middle of its screen and how wide the screen is, as parts of the picture
$('floor').style.backgroundImage = `url(${ART.floor})`;
function turnOn() { $('crt').classList.add('on'); layout(pad); menu('title'); beep([[110, 0, .06], [880, .28, .05], [1175, .34, .1]]); }
const im = $('machine');
im.onload = () => {
  if (reduce) return setTimeout(turnOn, 500);
  setTimeout(() => {
    const r = im.getBoundingClientRect(), x = r.left + r.width * SPOT[0], y = r.top + r.height * SPOT[1], sw = r.width * SPOT[2], sh = sw * .75;
    $('cab').style.transformOrigin = `${x}px ${y}px`; const s = 1.5 * Math.max(innerWidth / sw, innerHeight / sh);
    $('cab').style.transform = `translate(${innerWidth / 2 - x}px, ${innerHeight / 2 - y}px) scale(${s})`; setTimeout(turnOn, 1000);
  }, 550);
};
im.src = ART[which]; requestAnimationFrame(tick);
