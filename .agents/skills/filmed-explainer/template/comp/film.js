// THIS REEL'S SCENES. This demo runs on any take and any script, so the first render works before a scene is written. Replace it line by line:
// real pages instead of the demo cards, and one move, thing or word landing on every phrase. Worked example: examples/shopify/comp/film.js in the skill.
const AI = T.lines.map((_, i) => i).filter(i => i && lineFace(i) < 0);              // the lines his AI voice says, on the desk
const HOOK = GROUPS[0][GROUPS[0].length - 1], CLOSE = GROUPS[1] && GROUPS[1][0];    // the window opens from the last hook line's finger, closes into the first closer line's
const T0 = faceEnd(GROUPS[0]) - .95, T1 = T0 + .35, T2 = T1 + .78;                   // pops up, opens, is full
const Z1 = CLOSE ? FC[CLOSE].t - .02 : T.dur + 9, Z2 = Z1 + .72, OUT = Z2 + .55;     // the desk shrinks back, drops into his finger
const DX = 1250, row = k => Math.floor(k / 4), sx = k => (row(k) % 2 ? 3 - k % 4 : k % 4) * DX, sy = k => row(k) * 1700 + (k % 2 ? 300 : -300), S = [];   // one stop per line, four to a row, there and back
let VIEW, CAM, cards = [], follow; const CLK = [], WAY = [{ t: 0, p: () => [700, 1250] }];
function build() {
  CAM = { t: T0, init: [sx(0), sy(0), 1.32], p: .02, moves: AI.slice(1).map((li, i) => ({ t0: T.lines[li][0] - .45, t1: T.lines[li][0] + .5, to: [sx(i + 1), sy(i + 1), 1.32, i % 2 ? .6 : -.6], p: .02, dip: .16 })) };
  const D = $('#Wc'); cursor('maya', '#ff3d7f', '', 'Maya');
  AI.forEach((li, k) => { const a = T.lines[li][0], b = T.lines[li][1], x = sx(k) - 270, y = sy(k) - 400, kind = k % 4; ev('air', a - .1);
    if (kind === 0) {        // a page slides in, she types, she clicks, an arrow points
      const c = card(D, { x, y, h: 680, r: -1.2, html: '<div style="position:absolute;left:44px;top:60px;font:800 58px/1 TTS">A real page</div><div class="field" style="left:44px;top:170px;width:452px"><span></span><i></i></div><div class="btn" style="position:absolute;left:44px;top:290px;width:452px;height:84px;border-radius:42px;background:#111;color:#fff;text-align:center;font:700 32px/84px TTS">Press it</div><div style="position:absolute;left:44px;top:470px;font:600 34px/1.3 TTS">the line he talks about</div>' });
      const m = mark(c, [44, 470, 400, 44]), tx = 'typed on the word', ty = a + .35, te = Math.min(b - .5, ty + 1.2); CLK.push(te + .15); ev('type', ty, { d: te - ty }); ev('click', te + .15); WAY.push({ t: ty - .05, p: () => VIEW.p(x + 300, y + 215) }, { t: te + .1, p: () => VIEW.p(x + 280, y + 335), d: .4 });
      arrow({ t0: te + .45, t1: b + .1, to: () => VIEW.p(x + 250, y + 540), from: [180, 120], bend: .25 });
      S.push(t => { k ? c.drop(t, a - .1, k % 8 ? 1 : -1) : (c.style.opacity = 1); c.querySelector('span').textContent = typed(tx, t, ty, te); c.querySelector('i').style.opacity = t < te + .15 && caretOn(t, ty, te) ? 1 : 0; c.querySelector('.btn').style.transform = `scale(${press(t, te + .15)})`; m.run(t, te + .4); });
    } else if (kind === 1) {  // two cards turn over: first this, then that
      const f = ['?', 'YOU'].map((q, i) => flipCard(D, { x: sx(k) - 320 + i * 350, y: y + 100, w: 290, h: 516, tag: ['first', 'then'][i], front: `<div class="big" style="${i ? 'background:#111;color:#fff;font-size:100px' : ''}">${q}</div>`, back: `<div class="big" style="font-size:64px;background:${i ? '#d9f2e3' : '#ffe9a8'}">${['a tool', 'a sale'][i]}</div>` })), m = lerp(a, b, .45); ev('enter', m); ev('enter', m + .6);
      S.push(t => f.forEach((e, i) => { e.pop(t, a - .1 + i * .15); e.flip(t, m + i * .6); }));
    } else if (kind === 2) {  // two numbers grow
      const box = div('abs', { left: px(sx(k)), top: px(sy(k) + 220) }, '<div style="position:absolute;left:-325px;top:0;width:650px;height:8px;border-radius:4px;background:#1b1b1b"></div><div class="bar" style="left:-320px;top:-300px;width:270px;height:300px;background:#7ab55c"></div><div class="bar" style="left:50px;top:-560px;width:270px;height:560px;background:#111"></div><div class="num" style="left:-370px;width:370px;color:#3f7d22"></div><div class="num" style="left:0;width:370px"></div><div class="lab" style="left:-370px;width:370px;top:26px">one thing</div><div class="lab" style="left:0;width:370px;top:26px">another thing</div>'); D.appendChild(box); const [b1, b2] = box.querySelectorAll('.bar'), [n1, n2] = box.querySelectorAll('.num');
      S.push(t => { const k1 = E(t, a + .1, a + 1, ease.cubicOut), k2 = E(t, a + .7, a + 1.9, ease.cubicOut); b1.style.transform = `scaleY(${Math.max(.001, k1)})`; b2.style.transform = `scaleY(${Math.max(.001, k2)})`; n1.textContent = counted(300, k1); n2.textContent = counted(560, k2); n1.style.top = px(-300 * k1 - 112); n2.style.top = px(-560 * k2 - 112); n1.style.opacity = clamp(k1 * 6); n2.style.opacity = clamp(k2 * 6); });
    } else {                 // small pages point at one page
      const c = card(D, { x: sx(k) - 125, y: y + 120, w: 250, h: 460, html: '<div class="big" style="font-size:58px">your<br>page</div>' }), sv = document.createElementNS(NS, 'svg'); sv.style.cssText = `left:0;top:0;overflow:visible`; D.appendChild(sv);
      const w = [[-1, 0], [1, 130], [-1, 330], [1, 460]].map(([s, dy], i) => { const q = card(D, { x: sx(k) + s * 248 - 75, y: y + 60 + dy, w: 150, h: 110, r: s * 2, html: '<div class="big" style="font-size:38px">site</div>' }); return [q, wire(sv, [sx(k) + s * 173, y + 115 + dy], [sx(k) + s * 118, y + 180 + dy * .8]), s, i]; });
      S.push(t => { c.pop(t, a - .1); w.forEach(([q, l, s, i]) => { q.drop(t, a + .15 + i * .13, s, 500); l(t, a + .7 + i * .16); }); });
    } });
  ev('air', T0); ev('air', T1 + .2); if (CLOSE) { ev('air', Z1 + .2); ev('air', OUT); const g = GROUPS[1], z = g[g.length - 1], j = g.length > 1 ? joinT(z) : faceEnd(g) - 1.2; follow = followPill({ show: Math.min(OUT + .3, j - .2), morph: j, press: Math.min(j + .85, T.dur - .5) }); }
}
function seek(t) {
  const el = $('#W'), sh = $('#shW'), on = t >= T0 && t < OUT + .3; if (follow) follow(t); if (!on) { hideWin(el, sh); CUR.maya.style.display = 'none'; return; }
  if (t < T2) winFromTip(el, sh, HOOK, t, { pop: T0, open: T1, full: T2 }); else if (t >= Z1) winToTip(el, sh, CLOSE, t, { start: Z1, end: Z2, out: OUT }); else setWin(el, sh, FULL);
  VIEW = applyCam($('#Wc'), cam(CAM, t), t); S.forEach(f => f(t)); walk(CUR.maya, WAY, CLK, t, T2 - .1, Z1);
}
start({ build, seek });
