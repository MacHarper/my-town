// ---------- The go-kart track (Mac, Dec 1, 2026) ----------
// The Arcade's door opens onto the track. You drive a ride you bought at the Department Store's Sports sign (wagon, bike,
// go kart, bumper car). You see the front of your ride as if you sit in it, and the track moves toward you (the ride stays put).
// Hold the up arrow to drive; let go and it rolls slower and slower, like in neutral. Turn with the left and right arrows (Mac, Dec 4, 2026).
// The same keys sit at the bottom right (tools/keypad.js): they light up while pressed and can be pressed on the screen (iPads have no arrow keys).
// The track (Mac's drawing): a long straight with the checkered finish gate, then up and over a big hump, an S down through a dip
// and over a small hump, and back down onto the straight. One lap ends at the finish gate.
const $ = id => document.getElementById(id);
const beep = (n, t) => window.tbBeep && tbBeep(n, t);
// each ride: its front picture's width (part of the screen) and where the picture was cut from Mac's sheet (part of its height, from
// go-kart/cut_vehicles.py). Everything below the cut sits under the screen's bottom edge, with room to spare, so the cut edges never show,
// even while the ride leans in a turn (Mac, Dec 3, 2026)
// 5% smaller (Mac, Dec 22, 2026): more room to steer around the cones without touching the grass
const RIDES = [
  { id: 'vehicle-wagon', name: 'Wagon', w: .342, cut: 1 },
  { id: 'vehicle-bike', name: 'Bike', w: .475, cut: .8 },
  { id: 'vehicle-kart', name: 'Go Kart', w: .57, cut: .667 },
  { id: 'vehicle-bumper', name: 'Bumper Car', w: .5225, cut: .812 },
];
const FRONT = { 'vehicle-wagon': ART.frontWagon, 'vehicle-bike': ART.frontBike, 'vehicle-kart': ART.frontKart, 'vehicle-bumper': ART.frontBumper };
const pic = id => (window.tbItemPic ? tbItemPic(id) : '../items/' + id + '.webp');
const owned = () => RIDES.filter(r => (window.tbGames ? tbGames() : []).includes(r.id));
const touch = matchMedia('(pointer: coarse)').matches;

// ---------- the track: segments of road, each with how much it curves (minus is left) ----------
const SEG = 200, RW = 1600, CAM_H = 950, DEPTH = 1 / Math.tan(50 * Math.PI / 180), DRAW = 230, SPEED = 3000;
const segs = [], STRAIGHTS = [], TURN = 3;
// curve: how hard it pulls and bends; turn and len: only for the little map, which keeps the shape of Mac's drawing
const addSeg = (curve, turn, len) => segs.push({ i: segs.length, curve, turn, len, things: [] });
function road(enter, hold, leave, curve) {
  const ease = (a, b, p) => a + (b - a) * (.5 - Math.cos(p * Math.PI) / 2), add = c => addSeg(c, c / Math.abs(curve) * TURN, 1);
  for (let i = 0; i < enter; i++) add(ease(0, curve, i / enter));
  for (let i = 0; i < hold; i++) add(curve);
  for (let i = 0; i < leave; i++) add(ease(curve, 0, i / leave));
}
const straight = (n, map) => { STRAIGHTS.push(segs.length); for (let i = 0; i < n; i++) addSeg(0, 0, map / n); };   // map: how long it is on the little map
const big = c => road(12, 20, 12, c), small = c => road(8, 8, 8, c);   // a quarter turn, an eighth
// curves are gentle or sharp (Mac, Dec 22, 2026): at full speed the sharp ones carry you off the road, so let go of the up arrow for a moment
straight(24, 20); big(-3.4); straight(18, 6); big(-4.6); small(-3); straight(18, 4); big(5.2); straight(18, 4); small(-3); straight(20, 6); big(-3.4); straight(18, 4); big(-4.8); straight(32, 28);
const N = segs.length, TRACK = N * SEG, START = TRACK - 16 * SEG;   // you start a little before the finish gate and see it ahead
// hills (Mac, Dec 22, 2026): [where the top is, half its length, how high]; minus is a dip. The straight with the gate is flat
const HILLS = [[92, 62, 2300], [190, 46, -1300], [262, 40, 1500], [330, 34, -900]];
const ground = i => HILLS.reduce((h, [at, half, up]) => Math.abs(i - at) < half ? h + up * (.5 + Math.cos((i - at) / half * Math.PI) / 2) : h, 0);
segs.forEach(s => { s.y = ground(s.i); });
const groundAt = p => { const f = p / SEG, i = Math.floor(f); return segs[i % N].y + (segs[(i + 1) % N].y - segs[i % N].y) * (f - i); };

// ---------- things on the track and beside it (Mac, Dec 22, 2026). off: across the road, -1 and 1 are its edges ----------
const CONES = [], BOOSTS = [];
const cone = (st, n, off) => { const c = { seg: STRAIGHTS[st] + n, off, hit: 0 }; CONES.push(c); segs[c.seg].things.push({ im: 'cone', off, h: 620, cone: c }); };
const boost = (st, n, off) => { BOOSTS.push({ seg: STRAIGHTS[st] + n, off }); for (let k = 0; k < 9; k++) segs[STRAIGHTS[st] + n + k].boost = { off, k }; };   // yellow arrows painted on the road: a burst of speed
boost(0, 9, -.45); cone(0, 20, .5);
cone(1, 4, -.55); cone(1, 13, .5);
boost(2, 3, .45); cone(2, 5, -.45);
cone(3, 4, .05); cone(3, 13, -.6);
boost(4, 4, -.45); cone(4, 6, .4); cone(4, 16, -.1);
cone(5, 5, -.6); cone(5, 5, -.05);
boost(6, 5, .45); cone(6, 13, -.5);
// trees and bushes all the way around, tall lights by the long straight, flags at the gate. They stand behind the wall (1.62)
{ let r = 7; const rnd = () => (r = r * 16807 % 2147483647) / 2147483647;
  for (let i = 3; i < N - 2; i += 4) for (const side of [-1, 1]) {
    const flat = i < 20 || i > N - 30, q = rnd(), far = rnd();
    if (flat && i % 12 === 3) segs[i].things.push({ im: 'light', off: side * 2.5, h: 7600, flip: side > 0 });
    else if (q < .5) segs[i].things.push({ im: 'tree', off: side * (2.7 + far * 2.6), h: 3600 + rnd() * 1500, flip: rnd() < .5 });
    else if (q < .75) segs[i].things.push({ im: 'bush', off: side * (2.3 + far * 1.2), h: 800 + rnd() * 300, flip: rnd() < .5 });
  }
  for (const i of [0, 4, 8, N - 4, N - 8]) for (const side of [-1, 1]) segs[i].things.push({ im: 'flag', off: side * 1.85, h: 1900 });
}
const PICS = {}; ['tree', 'bush', 'cone', 'light', 'flag', 'treeline'].forEach(k => { PICS[k] = new Image(); PICS[k].src = ART[k]; });

// the little map: walk the track (every curve turns you; together they make one full turn) and draw it from above
const MAP = (() => {
  const tot = segs.reduce((a, s) => a + s.turn, 0), pts = [];
  let x = 0, y = 0, h = 0;
  segs.forEach(s => { pts.push([x, y]); h += s.turn / tot * 2 * Math.PI; x += Math.cos(h) * s.len; y -= Math.sin(h) * s.len; });
  const ex = x / N, ey = y / N;   // close the loop: spread the small gap left at the end over the whole track
  return pts.map(([px, py], i) => [px - ex * i, py - ey * i]);
})();

// ---------- drawing ----------
const cv = $('road'), g = cv.getContext('2d'), mapCv = $('map'), mg = mapCv.getContext('2d');
let W = 0, H = 0, HZ = 0, mapBase = null;
function sizeUp() {
  const r = cv.getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1);
  W = cv.width = Math.max(1, Math.round(r.width * d)); H = cv.height = Math.max(1, Math.round(r.height * d)); HZ = H * .42;
  const m = mapCv.getBoundingClientRect(); mapCv.width = Math.max(1, Math.round(m.width * d)); mapCv.height = Math.max(1, Math.round(m.height * d)); mapBase = null;
}
new ResizeObserver(sizeUp).observe(cv);
const CLOUDS = [[.08, .1, 1], [.42, .17, .7], [.7, .07, 1.2], [1.05, .14, .9], [1.4, .09, 1.1], [1.7, .16, .8]];
function cloud(x, y, s) {
  g.fillStyle = 'rgba(255, 255, 255, .85)';
  [[0, 0, 1], [.9, -.35, .8], [1.8, 0, .9], [.9, .15, 1.1]].forEach(([dx, dy, r]) => { g.beginPath(); g.arc(x + dx * 40 * s * W / 1000, y + dy * 40 * s * W / 1000, r * 40 * s * W / 1000, 0, 7); g.fill(); });
}
function quad(x1, y1, x2, y2, x3, y3, x4, y4, c) { g.fillStyle = c; g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.lineTo(x3, y3); g.lineTo(x4, y4); g.closePath(); g.fill(); }
// a strip across the road between two offsets (parts of the half width), from the near edge (a) to the far edge (b)
function strip(a, b, o1, o2, c) { const by = b.y - 1; quad(a.x + o1 * a.w, a.y, a.x + o2 * a.w, a.y, b.x + o2 * b.w, by, b.x + o1 * b.w, by, c); }   // 1 px of overlap: no seams
function barrier(a, b, side, red) {   // the red and white blocks out on the grass: the side facing the road, then the top
  const o1 = 1.5 * side, o2 = 1.62 * side, ha = a.w * .15, hb = b.w * .15;
  quad(a.x + o1 * a.w, a.y, b.x + o1 * b.w, b.y, b.x + o1 * b.w, b.y - hb, a.x + o1 * a.w, a.y - ha, red ? '#c44c4f' : '#dfe6ee');
  quad(a.x + o1 * a.w, a.y - ha, b.x + o1 * b.w, b.y - hb, b.x + o2 * b.w, b.y - hb, a.x + o2 * a.w, a.y - ha, red ? '#d9676a' : '#f4f7fa');
}
function gate(p) {   // the checkered finish gate over the road
  const pw = Math.max(2, p.w * .05), top = p.y - p.w * 1.35, bh = p.w * .34, l = p.x - p.w * 1.3, r = p.x + p.w * 1.3;
  g.fillStyle = '#9da5b0'; g.fillRect(l - pw / 2, top, pw, p.y - top); g.fillRect(r - pw / 2, top, pw, p.y - top);
  g.fillStyle = '#c2c8d0'; g.fillRect(l - pw / 2, top, pw * .35, p.y - top); g.fillRect(r - pw / 2, top, pw * .35, p.y - top);
  const cols = 18, rows = 3, cw = (r - l - pw) / cols, ch = bh / rows;
  for (let i = 0; i < cols; i++) for (let j = 0; j < rows; j++) { g.fillStyle = (i + j) % 2 ? '#fdfdfd' : '#4a4a58'; g.fillRect(l + pw / 2 + i * cw, top + pw + j * ch, cw + .5, ch + .5); }
}
function thing(t, p, wx) {   // a picture standing on the ground, as big as it is far away
  const im = PICS[t.im], u = p.w / RW; let h = t.h * u, x = p.x + t.off * p.w, y = p.y, rot = 0;
  if (!im.naturalWidth || h < 2) return;
  const w = h * im.naturalWidth / im.naturalHeight; if (h > H * 6) return;
  if (t.cone && t.cone.hit) {   // a cone you hit flies off to the side
    const a = (last - t.cone.hit) / 1000; if (a > 1) return;
    x += t.cone.dir * a * 2600 * u; y -= Math.sin(Math.min(1, a) * Math.PI) * 1500 * u; rot = t.cone.dir * a * 7;
  }
  if (x + w < 0 || x - w > W) return;
  if (t.im !== 'flag' && !rot) { g.fillStyle = 'rgba(40, 60, 30, .22)'; g.beginPath(); g.ellipse(x, y, w * (t.im === 'light' ? .16 : t.im === 'tree' ? .3 : .52), h * (t.im === 'bush' ? .1 : t.im === 'cone' ? .09 : .02), 0, 0, 7); g.fill(); }   // it stands on the ground
  g.save(); g.translate(x, y); if (rot) { g.translate(0, -h / 2); g.rotate(rot); g.translate(0, h / 2); } if (t.flip) g.scale(-1, 1);
  g.drawImage(im, t.im === 'flag' ? 0 : -w / 2, t.im === 'cone' ? -h * .9 : -h * .985, w, h); g.restore();
}
function render() {
  if (W < 2) return;
  const sky = g.createLinearGradient(0, 0, 0, HZ); sky.addColorStop(0, '#9fcdee'); sky.addColorStop(1, '#bfe0f5');
  g.fillStyle = sky; g.fillRect(0, 0, W, HZ);
  CLOUDS.forEach(([x, y, s]) => { const sx = (((x - skyX) % 2) + 2) % 2 - .25; cloud(sx * W, y * H, s); });
  const tl = PICS.treeline;   // far trees behind the wall, going by as you turn
  if (tl.naturalWidth) { const th = H * .1, tw = th * tl.naturalWidth / tl.naturalHeight; for (let x = -((skyX * W) % tw + tw) % tw; x < W; x += tw) g.drawImage(tl, x, HZ - H * .055 - th, tw + 1, th); }
  g.fillStyle = '#909cab'; g.fillRect(0, HZ - H * .075, W, H * .075);   // the gray wall around the track
  g.fillStyle = '#7f8a99'; g.fillRect(0, HZ - H * .012, W, H * .012);
  g.fillStyle = '#74a83f'; g.fillRect(0, HZ, W, H - HZ);
  const base = Math.floor(pos / SEG), pct = (pos % SEG) / SEG, camX = pX * RW, camY = CAM_H + groundAt(pos), list = [];
  let x = 0, dx = -segs[base % N].curve * pct;
  const proj = (z, wx, wy) => { const s = DEPTH / (z - pos); return { x: W / 2 + s * (wx - camX) * W / 2, y: HZ + s * (camY - wy) * H / 2, w: s * RW * W / 2 }; };
  for (let n = 0; n < DRAW; n++) {
    const k = base + n, sg = segs[k % N], z1 = k * SEG, z2 = z1 + SEG;
    if (z1 - pos > DEPTH) list.push([sg, proj(z1, x, sg.y), proj(z2, x + dx, segs[(k + 1) % N].y)]);
    x += dx; dx += sg.curve;
  }
  for (let j = list.length - 1; j >= 0; j--) {   // far to near, so near things cover far ones
    const [sg, a, b] = list[j], grp = Math.floor(sg.i / 3) % 2;
    if (b.y >= a.y) { sg.things.forEach(t => thing(t, a)); if (sg.i === 0) gate(a); continue; }   // the far side of a hill: hidden
    g.fillStyle = grp ? '#6ea13b' : '#74a83f'; g.fillRect(0, b.y, W, a.y - b.y + 1);
    const cb = Math.floor(sg.i / 2) % 2;
    strip(a, b, -1.13, -1, cb ? '#c84d4f' : '#e6edf3'); strip(a, b, 1, 1.13, cb ? '#c84d4f' : '#e6edf3');
    if (sg.i === 0 || sg.i === 1) {   // the checkered line under the gate
      const cols = 16;
      for (let c = 0; c < cols; c++) strip(a, b, -1 + 2 * c / cols, -1 + 2 * (c + 1) / cols, (c + sg.i) % 2 ? '#fdfdfd' : '#4a4a58');
    } else {
      strip(a, b, -1, 1, '#5b5e6c');
      strip(a, b, -.985, -.955, '#f6f6f6'); strip(a, b, .955, .985, '#f6f6f6');
      if (cb) strip(a, b, -.018, .018, '#f6f6f6');
      if (sg.boost) {   // three arrow points painted flat on the road, each 3 pieces of road long: [inside near, inside far, outside near, outside far]
        const o = sg.boost.off, [i1, i2, o1, o2] = [[.32, .16, .32, .32], [.16, 0, .32, .16], [0, 0, .16, 0]][sg.boost.k % 3];
        for (const d of [-1, 1]) quad(a.x + (o + d * i1) * a.w, a.y, a.x + (o + d * o1) * a.w, a.y, b.x + (o + d * o2) * b.w, b.y - 1, b.x + (o + d * i2) * b.w, b.y - 1, '#ffd43b');
      }
    }
    const red = Math.floor(sg.i / 3) % 2 === 0;
    barrier(a, b, -1, red); barrier(a, b, 1, red);
    sg.things.forEach(t => thing(t, a)); if (sg.i === 0) gate(a);
  }
  drawMap();
}
function drawMap() {
  const mw = mapCv.width, mh = mapCv.height; if (mw < 2) return;
  const xs = MAP.map(p => p[0]), ys = MAP.map(p => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const pad = mw * .1, s = Math.min((mw - 2 * pad) / (x1 - x0), (mh - 2 * pad) / (y1 - y0)), ox = (mw - s * (x1 - x0)) / 2, oy = (mh - s * (y1 - y0)) / 2;
  const at = i => [ox + (MAP[i][0] - x0) * s, oy + (MAP[i][1] - y0) * s];
  if (!mapBase) {
    mapBase = document.createElement('canvas'); mapBase.width = mw; mapBase.height = mh; const m = mapBase.getContext('2d');
    const line = (c, wd) => { m.strokeStyle = c; m.lineWidth = wd; m.lineJoin = m.lineCap = 'round'; m.beginPath(); MAP.forEach((_, i) => { const [px, py] = at(i); i ? m.lineTo(px, py) : m.moveTo(px, py); }); m.closePath(); m.stroke(); };
    line('#ffffff', mw * .075); line('#5b5e6c', mw * .045);
    const [gx, gy] = at(0); m.fillStyle = '#fff'; m.fillRect(gx - mw * .012, gy - mw * .04, mw * .024, mw * .08); m.fillStyle = '#4a4a58'; m.fillRect(gx - mw * .012, gy - mw * .04, mw * .012, mw * .04); m.fillRect(gx, gy, mw * .012, mw * .04);
  }
  mg.clearRect(0, 0, mw, mh); mg.drawImage(mapBase, 0, 0);
  const f = pos / SEG, i = Math.floor(f) % N, [ax, ay] = at(i), [bx, by] = at((i + 1) % N), t = f - Math.floor(f);
  mg.fillStyle = '#e0457b'; mg.strokeStyle = '#fff'; mg.lineWidth = mw * .018;
  mg.beginPath(); mg.arc(ax + (bx - ax) * t, ay + (by - ay) * t, mw * .04, 0, 7); mg.fill(); mg.stroke();
}

// ---------- driving ----------
const WALL = 1.25;   // how far out you can go: the ride's side touches the wall (the wall stands at 1.5 of the road's half width)
const TOP = SPEED * 1.7;
let gasT = 0, ride = null, state = 'pick', pos = START, pX = 0, speed = 0, traveled = 0, skyX = 0, lean = 0, shake = 0, lastBump = 0, last = 0, boostT = 0, time = 0, timing = false;
const GRASS = .92, NOSE = 1150;   // past .92 (.9 before the rides got 5% smaller) two wheels are on the grass; NOSE: how far ahead your front wheels touch the road
const pad = makeKeypad({});   // the arrow keys at the bottom right, or by your thumbs on a tablet or phone (Mac, Dec 18, 2026; tools/keypad.js)
const held = { key: 0, ptr: 0, pad: pad.held }, keys = {};
const steer = () => Math.max(-1, Math.min(1, held.key + held.ptr + held.pad.right - held.pad.left));
const gas = () => !!(keys.arrowup || keys.w || held.pad.up);
function tick(t) {
  const dt = Math.min(.05, ((t - last) || 16) / 1000); last = t;
  if (state === 'drive' || state === 'done') {
    // up arrow held: it speeds up to 10% faster than before; let go: it rolls on and slows down by itself, like in neutral (Mac, Dec 4, 2026)
    // Dec 6, 2026 (Mac): the longer you hold the up arrow, the faster it goes, up to TOP
    boostT = Math.max(0, boostT - dt);
    if (state === 'drive' && boostT) speed = Math.min(TOP * 1.3, speed + 5200 * dt);   // over the yellow arrows
    else if (state === 'drive' && gas()) { gasT += dt; speed = speed > TOP ? Math.max(TOP, speed - 1600 * dt) : Math.min(TOP, speed + (1100 + 260 * gasT) * dt); }
    else { gasT = 0; speed += (0 - speed) * Math.min(1, dt * (state === 'drive' ? .7 : 1.4)); }
    if (speed < 5 && !(state === 'drive' && gas())) speed = 0;
    const sp = speed / SPEED, step = speed * dt; pos += step; traveled += step;
    const sg = segs[Math.floor(pos / SEG) % N];
    pX += steer() * dt * 1.6 * (speed ? Math.max(.5, sp) : 0);   // turning
    pX -= dt * sp * sp * sg.curve * .25;   // a curve pulls you toward its outside, more when you go faster: you have to turn yourself (Mac, Dec 6, 2026)
    // you may drive onto the grass (Mac, Dec 3, 2026): it is bumpy and a little slower; the red and white wall stops you and you bump off it
    // Dec 22, 2026 (Mac): the grass is really slow, and the wall nearly stops you
    if (Math.abs(pX) > GRASS) { const cap = SPEED * .5; boostT = 0; if (speed > cap) speed = Math.max(cap, speed - 5000 * dt); if (speed > 200) shake = Math.max(shake, .06); }
    if (Math.abs(pX) > WALL) {
      const hard = t - lastBump > 700; pX = Math.sign(pX) * (WALL - .12);
      if (hard) { lastBump = t; if (state === 'drive') { speed *= .35; gasT = 0; shake = .35; beep([[196, 0, .09], [165, .07, .1]], 'sine'); } }
    }
    if (state === 'drive') touchThings(step);
    if (timing) { time += dt; showTime(); }
    skyX += dt * sp * sg.curve * .02;
    if (state === 'drive' && !timing && traveled >= TRACK - START) { timing = true; beep([[659, 0, .08], [880, .08, .14]]); }   // the clock starts at the gate
    if (state === 'drive' && traveled >= TRACK - START + TRACK) finish();
  }
  lean += (steer() * Math.min(1, speed / SPEED + .3) - lean) * Math.min(1, dt * 10); shake = Math.max(0, shake - dt);
  const r = $('ride');
  if (ride) {
    const bob = speed > 50 ? Math.sin(t / 90) * .6 * speed / SPEED : 0, sh = shake ? (Math.random() - .5) * 8 : 0;
    r.style.transform = `translateX(calc(-50% + ${lean * 12 + sh}px)) translateY(${bob}px) rotate(${lean * 4.5}deg) perspective(900px) rotateX(12deg)`;   // the front turns more with the arrows (Mac, Dec 4, 2026)   // tipped a little forward, onto the road
  }
  padShow();
  render();
  requestAnimationFrame(tick);
}
function touchThings(step) {   // your front wheels reach a cone or the arrows (Mac, Dec 22, 2026)
  const z1 = pos + NOSE, z0 = z1 - step, half = ride.w * .72, over = seg => { const z = seg * SEG, k = Math.floor(z1 / TRACK) * TRACK; return z + k > z0 && z + k <= z1; };
  CONES.forEach(c => {
    if (c.hit || !over(c.seg) || Math.abs(c.off - pX) > half + .08) return;
    c.hit = last; c.dir = c.off >= pX ? 1 : -1; speed *= .55; gasT = 0; boostT = 0; shake = .25; beep([[262, 0, .07], [196, .06, .1]], 'sine');
  });
  BOOSTS.forEach(b => { if ((over(b.seg) || over(b.seg + 4)) && Math.abs(b.off - pX) < .5) { if (!boostT) beep([[523, 0, .07], [784, .06, .07], [1047, .12, .14]]); boostT = 1.1; } });
}
// ---------- the lap clock (Mac, Dec 22, 2026): your time, and your best one below it ----------
const clockEl = document.createElement('div'); clockEl.id = 'lapClock'; clockEl.hidden = true; clockEl.innerHTML = '<b></b><span></span>'; mapCv.after(clockEl);
const say = s => { const t = Math.floor(s * 10 + 1e-6); return Math.floor(t / 600) + ':' + String(Math.floor(t / 10) % 60).padStart(2, '0') + '.' + t % 10; };
function showTime() { const b = clockEl.firstChild, s = say(time); if (b.textContent !== s) b.textContent = s; }
function resetLap() { time = 0; timing = false; boostT = 0; CONES.forEach(c => { c.hit = 0; }); showTime(); const best = SAVE.get('best', 0); clockEl.lastChild.textContent = best ? 'Best ' + say(best) : ''; clockEl.lastChild.hidden = !best; clockEl.hidden = false; }
addEventListener('keydown', e => {
  if (!['ArrowLeft', 'ArrowRight', 'ArrowUp', 'a', 'd', 'w', 'A', 'D', 'W'].includes(e.key)) return;
  e.preventDefault(); keys[e.key.toLowerCase()] = 1; held.key = (keys.arrowright || keys.d ? 1 : 0) - (keys.arrowleft || keys.a ? 1 : 0);
});
addEventListener('keyup', e => { keys[e.key.toLowerCase()] = 0; held.key = (keys.arrowright || keys.d ? 1 : 0) - (keys.arrowleft || keys.a ? 1 : 0); });
addEventListener('blur', () => { for (const k in keys) keys[k] = 0; held.key = held.ptr = 0; });
// touch: hold the left or right side of the screen
const side = e => { const r = cv.getBoundingClientRect(); return e.clientX < r.left + r.width / 2 ? -1 : 1; };
cv.addEventListener('pointerdown', e => { e.preventDefault(); held.ptr = side(e); cv.setPointerCapture?.(e.pointerId); });
cv.addEventListener('pointermove', e => { if (held.ptr) held.ptr = side(e); });
['pointerup', 'pointercancel'].forEach(n => cv.addEventListener(n, () => { held.ptr = 0; }));

// ---------- task bar ----------
const CHECK = '<svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="17" fill="#5fae7a"/><path d="M10 18.5 L16 24 L26 12" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const FLAG = 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><rect x="8" y="5" width="3" height="31" rx="1.5" fill="#9da5b0"/><g transform="translate(11 6)"><rect width="22" height="15" fill="#fff"/><g fill="#4a4a58"><rect width="5.5" height="5"/><rect x="11" width="5.5" height="5"/><rect x="5.5" y="5" width="5.5" height="5"/><rect x="16.5" y="5" width="5.5" height="5"/><rect y="10" width="5.5" height="5"/><rect x="11" y="10" width="5.5" height="5"/></g></g></svg>');
function setTasks(stage) {   // 0 pick a ride, 1 drive a lap, 2 done
  const p = (i, words, img) => `<div class="task${stage > i ? ' done' : stage === i ? ' cur pop' : ''}"${i === 0 && stage > 0 ? ' data-pick="1" style="cursor:pointer"' : ''}>${stage > i ? CHECK : `<img src="${img}" alt="">`}<span>${words}</span></div>`;
  $('tasks').innerHTML = [p(0, 'Pick a ride', pic(ride ? ride.id : 'vehicle-kart')), p(1, 'Drive a lap', ride ? FRONT[ride.id] : ART.frontKart), p(2, 'Finish line', FLAG)].join('<i class="trail"></i>');
}
$('tasks').addEventListener('click', e => { if (e.target.closest('[data-pick]') && state !== 'drive') showPick(); });   // tapping Pick a ride picks again

// ---------- pop-ups ----------
function openOverlay(o) { o.classList.add('open'); o.setAttribute('aria-hidden', 'false'); }
function closeOverlay(o) { o.classList.remove('open'); o.setAttribute('aria-hidden', 'true'); }
const LOCK = '<svg viewBox="0 0 24 24"><path d="M8 11V8.5a4 4 0 0 1 8 0V11" fill="none" stroke="#8f8a9b" stroke-width="2.6" stroke-linecap="round"/><rect x="5.5" y="10.5" width="13" height="10" rx="3" fill="#8f8a9b"/><circle cx="12" cy="15.5" r="1.6" fill="#ecebef"/></svg>';
const DEPT_BTN = `<button class="ok to-dept" id="goDept"><img class="bl-logo" src="${ART.dept}" alt="">Go to the Department Store</button>`;
function goDept() { beep([[523, 0, .1], [659, .08, .1], [784, .16, .2]]); try { sessionStorage.setItem('myTown.openShop', 'sports'); } catch (e) {} location.href = '../index.html#department'; }
function showPick() {   // your rides look normal; the ones you don't have are gray with a lock (like the Arcade's games shelf)
  state = 'pick'; clockEl.hidden = true; closeOverlay($('hello')); closeOverlay($('allDone'));
  const mine = owned();
  $('pickGrid').innerHTML = RIDES.map(r => mine.includes(r)
    ? `<button class="ride-card" data-ride="${r.id}" aria-label="${r.name}"><img src="${pic(r.id)}" alt=""><span class="rc-name">${r.name}</span></button>`
    : `<button class="ride-card locked" data-ride="${r.id}" aria-label="${r.name}, locked"><img src="${pic(r.id)}" alt=""><i class="lockcov">${LOCK}</i><span class="rc-name">${r.name}</span></button>`).join('');
  $('pickNote').hidden = $('pickDept').hidden = mine.length > 0;
  setTasks(0); openOverlay($('pick'));
}
$('pickGrid').addEventListener('click', e => {
  const c = e.target.closest('.ride-card'); if (!c) return;
  const r = RIDES.find(x => x.id === c.dataset.ride);
  if (c.classList.contains('locked')) {   // pop-up: buy it at the Department Store, with a button that takes you there
    closeOverlay($('pick'));
    card($('hello'), r, 'This ride is locked.', 'You must buy it at the Department Store.', DEPT_BTN + '<button class="ok back-pick" id="backPick">Back</button>', 'lose');
    $('goDept').onclick = goDept; $('backPick').onclick = () => { beep([[587, 0, .08]]); showPick(); };
    beep([[330, 0, .15], [262, .12, .2]], 'sine'); return;
  }
  beep([[523, 0, .1], [659, .08, .1], [784, .16, .2]]); closeOverlay($('pick')); choose(r);
});
$('pickDept').addEventListener('click', goDept);
function card(o, r, title, text, btns, cls) {
  o.querySelector('.ad-pic img').src = pic(r.id);
  const t = o.querySelector('.ad-title'); t.textContent = title; t.classList.toggle('lose', cls === 'lose');
  o.querySelector('.ad-text').textContent = text; o.querySelector('.ad-btns').innerHTML = btns;
  openOverlay(o);
}
function choose(r) {   // you sit in your ride before the gate; a pop-up says how to turn
  ride = r; state = 'ready'; pos = START; pX = 0; speed = 0; traveled = 0; gasT = 0; resetLap();
  const im = $('ride'); im.onload = placeRide; im.src = FRONT[r.id]; im.hidden = false; placeRide();
  setTasks(1);
  card($('hello'), r, 'Ready to drive!', '', `<button class="ok" id="hiGo">Let's drive</button>`);
  showHow(r);
  $('hiGo').onclick = () => { closeOverlay($('hello')); beep([[523, 0, .1], [659, .08, .1], [784, .16, .2]]); state = 'drive'; };
}
// how to drive, with no words (Mac, Dec 4, 2026): the four arrow keys of a keyboard. The up key presses in and the road rolls by under the ride,
// then the left key turns it left and the right key turns it right, with the up key still held.
const HOW_CSS = `
  .kc { position: relative; width: var(--k, 60px); aspect-ratio: 1; border-radius: var(--br); background: var(--shine), #d9d2e4; box-shadow: var(--b3d), 0 6px 0 #a99dbc, 0 8px 12px rgba(74, 59, 92, .2);
    border: none; padding: 0; transition: transform .06s, box-shadow .06s; touch-action: none; -webkit-user-select: none; user-select: none; }
  .kc i { position: absolute; inset: 4px 5px 9px; border-radius: 9px; background: linear-gradient(#ffffff, #f2eff6); box-shadow: inset 0 -2px 0 rgba(74, 59, 92, .08);
    display: flex; align-items: center; justify-content: center; transition: background .06s; }   /* the key's top, a little lighter than its sides, like a computer key */
  .kc svg { width: 50%; pointer-events: none; }
  .kc.on { transform: translateY(5px); box-shadow: var(--b3d), 0 1px 0 #a99dbc, 0 2px 4px rgba(74, 59, 92, .2); }
  .kc.on i { background: linear-gradient(#fff6b0, #ffe98a); }
  .kc.blink { animation: kcBlink .9s ease-in-out infinite; }
  .kc.blink i { animation: kcBlinkTop .9s ease-in-out infinite; }
  @keyframes kcBlink { 0%, 100% { box-shadow: var(--b3d), 0 6px 0 #a99dbc, 0 8px 12px rgba(74, 59, 92, .2); } 50% { box-shadow: var(--b3d), 0 6px 0 #a99dbc, 0 0 0 6px #ffe970, 0 0 18px 8px rgba(255, 233, 138, .9); } }
  @keyframes kcBlinkTop { 0%, 100% { background: linear-gradient(#ffffff, #f2eff6); } 50% { background: linear-gradient(#fff6b0, #ffe98a); } }
  .keys { display: grid; grid-template-columns: repeat(3, var(--k)); grid-template-rows: repeat(2, var(--k)); gap: calc(var(--k) * .14); }
  .keys .k-up { grid-column: 2; grid-row: 1; } .keys .k-left { grid-column: 1; grid-row: 2; } .keys .k-down { grid-column: 2; grid-row: 2; } .keys .k-right { grid-column: 3; grid-row: 2; }
  .how { display: flex; align-items: center; justify-content: center; gap: clamp(16px, 4vw, 40px); padding: 4px 0 10px; --k: clamp(46px, 6.6vw, 64px); }
  .how .kc { animation: 6s linear infinite; } .how .kc i { animation: 6s linear infinite; }
  .how .k-up { animation-name: howUp; } .how .k-up i { animation-name: howUpTop; }
  .how .k-left { animation-name: howL; } .how .k-left i { animation-name: howLTop; }
  .how .k-right { animation-name: howR; } .how .k-right i { animation-name: howRTop; }
  @keyframes howUp { 0%, 7%, 92%, 100% { transform: none; } 8%, 91% { transform: translateY(5px); box-shadow: var(--b3d), 0 1px 0 #a99dbc, 0 2px 4px rgba(74, 59, 92, .2); } }
  @keyframes howUpTop { 0%, 7%, 92%, 100% { background: linear-gradient(#ffffff, #f2eff6); } 8%, 91% { background: linear-gradient(#fff6b0, #ffe98a); } }
  @keyframes howL { 0%, 33%, 52%, 100% { transform: none; } 34%, 51% { transform: translateY(5px); box-shadow: var(--b3d), 0 1px 0 #a99dbc, 0 2px 4px rgba(74, 59, 92, .2); } }
  @keyframes howLTop { 0%, 33%, 52%, 100% { background: linear-gradient(#ffffff, #f2eff6); } 34%, 51% { background: linear-gradient(#fff6b0, #ffe98a); } }
  @keyframes howR { 0%, 63%, 82%, 100% { transform: none; } 64%, 81% { transform: translateY(5px); box-shadow: var(--b3d), 0 1px 0 #a99dbc, 0 2px 4px rgba(74, 59, 92, .2); } }
  @keyframes howRTop { 0%, 63%, 82%, 100% { background: linear-gradient(#ffffff, #f2eff6); } 64%, 81% { background: linear-gradient(#fff6b0, #ffe98a); } }
  .how .car { width: clamp(150px, 22vw, 210px); height: clamp(96px, 14vw, 132px); display: flex; align-items: flex-end; justify-content: center; border-radius: 18px; overflow: hidden;
    background: #5b5e6c repeating-linear-gradient(#f6f6f6 0 16px, transparent 16px 40px) 50% 0 / 6px 40px repeat-y; animation: howRoad 6s linear infinite; }   /* a bit of road whose middle line rolls by while the up key is held */
  .how .car img { width: 92%; transform-origin: 50% 100%; animation: howTurn 6s ease-in-out infinite; }
  @keyframes howRoad { 0%, 8% { background-position: 50% 0; } 91%, 100% { background-position: 50% 480px; } }
  @keyframes howTurn { 0%, 34%, 52%, 64%, 82%, 100% { transform: none; } 38%, 48% { transform: translateX(-10%) rotate(-12deg); } 68%, 78% { transform: translateX(10%) rotate(12deg); } }
  @media (prefers-reduced-motion: reduce) { .how .kc, .how .kc i, .how .car, .how .car img { animation-duration: 12s; } }
  #lapClock { position: absolute; right: 1.6%; top: 3%; min-width: 5.6em; padding: .35em .7em .4em; border-radius: 16px; background: rgba(255, 255, 255, .9); box-shadow: 0 6px 16px rgba(74, 59, 92, .18); color: #4a3b5c; text-align: center; pointer-events: none; font-size: clamp(16px, 2.6vw, 30px); line-height: 1.2; }
  #lapClock[hidden], #lapClock span[hidden] { display: none; }
  #lapClock b { display: block; font-variant-numeric: tabular-nums; } #lapClock span { display: block; font-size: .56em; font-weight: bold; color: #7a6b8d; }
  .lap-time { display: block; font-size: 1.7em; font-weight: bold; color: #4a3b5c; line-height: 1.3; }
  html.driving body #tb { display: none !important; }   /* no toolbar while you drive (Mac, Dec 18, 2026) */
`;
document.head.insertAdjacentHTML('beforeend', `<style>${HOW_CSS}</style>`);
const ARROW = rot => `<svg viewBox="0 0 24 24" style="transform:rotate(${rot}deg)"><path d="M5 12h13M12 5l7 7-7 7" fill="none" stroke="#4a3b5c" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const KEY = (k, rot, tag = 'div') => `<${tag} class="kc k-${k}" data-k="${k}"${tag === 'button' ? ` aria-label="${k} arrow"` : ''}><i>${ARROW(rot)}</i></${tag}>`;
function showHow(r) {
  const t = $('hello').querySelector('.ad-text');   // just the keys, no driving car (Mac, Dec 6, 2026)
  t.innerHTML = `<div class="how" role="img" aria-label="Hold the up arrow to drive. Use the left and right arrows to turn."><div class="keys">${KEY('up', -90)}${KEY('left', 180)}${KEY('down', 90)}${KEY('right', 0)}</div></div>`;
}
function padShow() {   // pressed keys light up; the up key blinks while you're driving and not pressing it. The toolbar is away while you drive
  const on = state === 'drive', html = document.documentElement;
  if (html.classList.contains('driving') !== (state === 'drive')) { html.classList.toggle('driving', state === 'drive'); if (window.tbTopFit) tbTopFit(); fitFrame(); dispatchEvent(new Event('resize')); }
  if (pad.el.hidden === on) pad.show(on);
  if (on) pad.light({ up: gas(), left: steer() < 0, right: steer() > 0 }, { up: state === 'drive' });
}
function placeRide() {   // the cut line sits 7% of the screen below the bottom edge
  const im = $('ride'), r = ride, f = $('play'); if (!r || !im.naturalWidth || !f.clientHeight) return;
  const h = r.w * f.clientWidth * im.naturalHeight / im.naturalWidth / f.clientHeight;
  im.style.width = r.w * 100 + '%'; im.style.top = (1.07 - r.cut * h) * 100 + '%';
}
new ResizeObserver(placeRide).observe($('play'));
function finish() {   // over the finish line: the ride slows to a stop, then the card
  state = 'done'; setTasks(2); timing = false; time = Math.floor(time * 10 + 1e-6) / 10;
  const old = SAVE.get('best', 0), first = !old, newBest = first || time < old; if (newBest) SAVE.set('best', time);
  if (window.tbActivity) tbActivity('gokart');   // the health meter (Mac, Dec 16, 2026)
  beep([[523, 0, .1], [659, .08, .1], [784, .16, .1], [1047, .24, .3]]);
  SAVE.set('laps', SAVE.get('laps', 0) + 1);
  setTimeout(() => window.tbTrophy && tbTrophy(['gk1', SAVE.get('best', 99) < 20 && 'gk2'].filter(Boolean)), 2600);   // trophies: a lap (Mac, Dec 6, 2026), a lap in under 20 seconds (Mac, Dec 22, 2026; it was 5 laps)
  setTimeout(() => {
    card($('allDone'), ride, newBest && !first ? 'New best time!' : 'You did a lap!', '',
      `<button class="ok" id="adAgain">Drive again</button><button class="ok ad-town" id="adTown"><img class="bl-logo" src="../items/logo-play-center.webp" alt="">Back to Arcade</button>`);
    $('allDone').querySelector('.ad-text').innerHTML = `<b class="lap-time">${say(time)}</b>${first ? 'Drive again to beat your time!' : newBest ? 'Your old best was ' + say(old) + '.' : 'Your best is ' + say(old) + '.'}`;
    if (newBest && !first && window.tbSparkle) tbSparkle($('allDone').querySelector('.ad-title'), 22);
    $('adAgain').onclick = () => { closeOverlay($('allDone')); beep([[523, 0, .1], [659, .08, .15]]); owned().length > 1 ? showPick() : choose(ride); };
    $('adTown').onclick = () => { location.href = '../index.html#playcenter'; };   // back inside the Arcade
  }, 1600);
}
function boot() {   // ?v= a ride you picked in the Arcade; one ride: straight to it; otherwise pick
  const v = new URLSearchParams(location.search).get('v'), mine = owned(), r = mine.find(x => x.id === v) || (mine.length === 1 ? mine[0] : null);
  sizeUp(); requestAnimationFrame(tick);
  if (r) choose(r); else showPick();
}
