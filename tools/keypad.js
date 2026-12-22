// ---------- The arrow keys on the screen (Mac, Dec 18, 2026): shared by the arcade machines and the go-kart track (tools/keypad.js, put in by each build.py) ----------
// Computer: all the keys together at the bottom right. Tablet or phone: up (and down) and right at the bottom right, left at the bottom left.
// Left handed (Settings, tbHand()): up (and down) sit with the left key instead. makeKeypad({ down: true }) adds the down key.
function makeKeypad(opt) {
  const css = document.createElement('style');
  css.textContent = `
  #keypad { --k: 64px; --g: 9px; position: fixed; inset: 0; z-index: 6; pointer-events: none; }
  #keypad[hidden] { display: none; }
  #keypad .kp-side { position: absolute; bottom: calc(14px + env(safe-area-inset-bottom, 0px)); display: grid; gap: var(--g); grid-auto-columns: var(--k); grid-auto-rows: var(--k); touch-action: none; }
  #keypad .kp-l { left: calc(14px + env(safe-area-inset-left, 0px)); } #keypad .kp-r { right: calc(14px + env(safe-area-inset-right, 0px)); }
  #keypad .kp { position: relative; width: var(--k); height: var(--k); padding: 0; border: none; border-radius: var(--br); background: var(--shine), #d9d2e4; box-shadow: var(--b3d), 0 6px 0 #a99dbc, 0 8px 12px rgba(30, 20, 50, .25);
    pointer-events: auto; touch-action: none; -webkit-user-select: none; user-select: none; -webkit-touch-callout: none; transition: transform .06s, box-shadow .06s; cursor: pointer; }
  #keypad .kp i { position: absolute; inset: 4px 5px 9px; border-radius: 9px; background: linear-gradient(#ffffff, #f2eff6); display: flex; align-items: center; justify-content: center; }
  #keypad .kp svg { width: 50%; pointer-events: none; }
  #keypad .kp.on { transform: translateY(5px); box-shadow: var(--b3d), 0 1px 0 #a99dbc; } #keypad .kp.on i { background: linear-gradient(#fff6b0, #ffe98a); }
  #keypad .kp.blink:not(.on) { animation: kpBlink .9s ease-in-out infinite; }
  @keyframes kpBlink { 50% { box-shadow: var(--b3d), 0 6px 0 #a99dbc, 0 0 0 6px #ffe970, 0 0 18px 8px rgba(255, 233, 138, .9); } }
  @media (prefers-reduced-motion: reduce) { #keypad .kp.blink:not(.on) { animation-duration: 2s; } }`;
  document.head.appendChild(css);
  const held = { up: 0, down: 0, left: 0, right: 0 }, el = document.createElement('div'); el.id = 'keypad'; el.hidden = true; document.body.appendChild(el);
  const coarse = matchMedia('(pointer: coarse)'), ROT = { up: -90, down: 90, left: 180, right: 0 };
  const key = (k, c, r) => `<button class="kp" data-k="${k}" style="grid-column:${c};grid-row:${r}" aria-label="${k} arrow" tabindex="-1"><i><svg viewBox="0 0 24 24" style="transform:rotate(${ROT[k]}deg)"><path d="M5 12h13M12 5l7 7-7 7" fill="none" stroke="#4a3b5c" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg></i></button>`;
  const left = () => !!(window.tbHand && tbHand() === 'left'), api = { el, held, width: 0, height: 0, split: false };
  function build() {
    const t = coarse.matches, d = opt.down, r = d ? 2 : 1, short = Math.min(innerWidth, innerHeight);
    const k = t ? Math.max(54, Math.min(78, Math.round(short * .155))) : Math.max(48, Math.min(64, Math.round(innerWidth * .05)));
    el.style.setProperty('--k', k + 'px');
    if (!t) el.innerHTML = `<div class="kp-side kp-r">${key('up', 2, 1)}${key('left', 1, 2)}${d ? key('down', 2, 2) : ''}${key('right', 3, 2)}</div>`;
    else if (left()) el.innerHTML = `<div class="kp-side kp-l">${key('left', 1, r)}${key('up', 2, 1)}${d ? key('down', 2, 2) : ''}</div><div class="kp-side kp-r">${key('right', 1, 1)}</div>`;
    else el.innerHTML = `<div class="kp-side kp-l">${key('left', 1, 1)}</div><div class="kp-side kp-r">${key('up', 1, 1)}${d ? key('down', 1, 2) : ''}${key('right', 2, r)}</div>`;
    api.split = t; api.width = (t ? 2 * k + 9 : 3 * k + 18) + 26; api.height = (!t || d ? 2 * k + 9 : k) + 30;
    for (const n in held) held[n] = 0; touches.clear(); if (opt.onBuild) opt.onBuild(api);
  }
  // a thumb can slide from key to key, and one resting between two keys presses both (up and right together)
  const touches = new Map(), ptr = { up: 0, down: 0, left: 0, right: 0 };
  function refresh() {
    for (const n in held) ptr[n] = 0;
    el.querySelectorAll('.kp').forEach(b => { const q = b.getBoundingClientRect(); touches.forEach(p => { if (p.x > q.left - 9 && p.x < q.right + 9 && p.y > q.top - 9 && p.y < q.bottom + 12) ptr[b.dataset.k] = 1; }); });
    Object.assign(held, ptr);
  }
  el.addEventListener('pointerdown', e => { if (!e.target.closest('.kp')) return; e.preventDefault(); touches.set(e.pointerId, { x: e.clientX, y: e.clientY }); refresh(); if (opt.onPress) opt.onPress(); });
  addEventListener('pointermove', e => { const p = touches.get(e.pointerId); if (p) { p.x = e.clientX; p.y = e.clientY; refresh(); } });
  ['pointerup', 'pointercancel'].forEach(n => addEventListener(n, e => { if (touches.delete(e.pointerId)) refresh(); }));
  addEventListener('blur', () => { touches.clear(); refresh(); }); el.addEventListener('contextmenu', e => e.preventDefault());
  api.show = on => { el.hidden = !on; if (!on) { touches.clear(); refresh(); } };
  api.light = (on, blink) => el.querySelectorAll('.kp').forEach(b => { b.classList.toggle('on', !!on[b.dataset.k]); b.classList.toggle('blink', !!(blink && blink[b.dataset.k])); });
  build(); addEventListener('resize', build); coarse.addEventListener('change', build); addEventListener('tbhand', build);
  return api;
}
