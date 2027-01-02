// filmed-explainer kit: everything that repeats from reel to reel. film.js holds one reel's scenes. Every value is a function of t.
// Numbers come from the Shopify reel (27 Dec 2026, "this is the best edit"). Uses onetake's motion.js (window.OM).
const { ease, clamp, lerp } = OM;
const T = window.TIMING, FC = T.face, TK = window.TRACK, CT = window.CLIPTRACK || {};
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const seg = (t, a, b) => clamp((t - a) / (b - a), 0, 1), E = (t, a, b, f = ease.cubicInOut) => f(seg(t, a, b));
const px = v => (Math.round(v * 100) / 100) + 'px', f4 = n => String(n).padStart(4, '0');
const spring = (tau, kind = 'snappy', d = .5) => tau <= 0 ? 0 : OM.swiftSpring(tau, kind, { duration: d });
const nrm = s => s.toLowerCase().replace(/[^a-z0-9]/g, '');
// W(line, 'word', n): when that word is said. Every move hangs on a word, never on a typed-in second.
function W(li, w, n = 0) { const h = T.words.filter(x => x.li === li && nrm(x.w) === nrm(w)); if (!h.length) throw new Error('no word ' + li + ' ' + w); return h[Math.min(n, h.length - 1)].t0; }
const EV = [], ev = (k, t, x = {}) => EV.push({ k, t: +t.toFixed(3), ...x });      // sound cues: 'click' 'enter' 'air' 'type' {d}
const div = (cls = '', css = {}, html = '') => { const e = document.createElement('div'); e.className = cls; Object.assign(e.style, css); e.innerHTML = html; return e; };
const frameSrc = (im, src, jobs) => { if (im.getAttribute('src') !== src) im.src = src; jobs.push(im.decode().catch(() => {})); };

// footage as frames (tools/clip.py): clip(img, 'box', t, t0, n, jobs) shows it from t0; tracked('box', t, t0, x, y) = where the point (x, y) of frame 1 is now
const clipN = (t, t0, n) => clamp(Math.floor((t - t0) * 30) + 1, 1, n), clip = (im, name, t, t0, n, jobs) => frameSrc(im, `clips/${name}/${f4(clipN(t, t0, n))}.jpg`, jobs);
const tracked = (name, t, t0, x, y) => { const m = CT[name][clipN(t, t0, CT[name].length) - 1]; return [m[0] * x + m[1] * y + m[2], m[3] * x + m[4] * y + m[5]]; };

/* ---------- camera: a hand that never fully rests + keyed moves {t0, t1, to: [cx, cy, zoom, roll]} with a slow push while it holds ---------- */
const FY = 880;                                                                     // the point the camera looks at sits at (540, 880): captions need the space below
const hand = t => ({ x: 4.5 * Math.sin(t * .93 + .3) + 2.4 * Math.sin(t * 2.17 + 1.7), y: 4 * Math.sin(t * .71 + 2.2) + 2 * Math.sin(t * 1.83), r: .16 * Math.sin(t * .61 + .5) + .06 * Math.sin(t * 1.4 + 2) });
function cam(def, t) {
  const push = (c, tt) => [c.v[0], c.v[1], c.v[2] * Math.exp((c.p ?? .012) * Math.max(0, tt - c.t)), c.v[3] || 0];
  let cur = { v: def.init, t: def.t, p: def.p };
  for (const m of def.moves) {
    if (t < m.t0) break;
    const a = push(cur, m.t0), b = m.to.length > 3 ? m.to : [...m.to, 0];
    if (t < m.t1) {
      const u = seg(t, m.t0, m.t1), k = (m.e || ease.smoother)(u), z = Math.exp(lerp(Math.log(a[2]), Math.log(b[2]), k)) * (1 - (m.dip || 0) * Math.sin(Math.PI * k));
      const lr = Math.abs(Math.log(b[2] / a[2])); let w = k; if (lr > .12 && !m.dip) w = lerp(k, clamp((1 / a[2] - 1 / z) / (1 / a[2] - 1 / b[2])), m.foc ?? .8);
      return { cx: lerp(a[0], b[0], w), cy: lerp(a[1], b[1], w), z, r: lerp(a[3], b[3], k) };
    }
    cur = { v: b, t: m.t1, p: m.p };
  }
  const v = push(cur, t); return { cx: v[0], cy: v[1], z: v[2], r: v[3] };
}
// moves el; returns { p(x, y) -> screen point } so cursors, arrows and tags can stick to things on the desk
function applyCam(el, c, t, h = 1) {
  const q = hand(t), r = c.r + q.r * h, hx = q.x * h, hy = q.y * h; el.style.transform = `translate(${540 + hx}px,${FY + hy}px) rotate(${r}deg) scale(${c.z}) translate(${-c.cx}px,${-c.cy}px)`;
  const R = r * Math.PI / 180, C = Math.cos(R), S = Math.sin(R);
  return { p: (x, y) => { const X = (x - c.cx) * c.z, Y = (y - c.cy) * c.z; return [540 + hx + X * C - Y * S, FY + hy + X * S + Y * C]; }, z: c.z, r };
}

/* ---------- a whole layer seen through a window {x, y, w, h}: how one place opens out of another without a cut ---------- */
const FULL = { x: 0, y: 0, w: 1080, h: 1920 };
const mix = (a, b, k) => { const w = lerp(a.w, b.w, k), h = lerp(a.h, b.h, k), cx = lerp(a.x + a.w / 2, b.x + b.w / 2, k), cy = lerp(a.y + a.h / 2, b.y + b.h / 2, k); return { x: cx - w / 2, y: cy - h / 2, w, h }; };
function setWin(el, sh, r, rad = 0, al = 1) {
  el.style.display = 'block'; el.style.opacity = al;
  if (r === FULL) { el.style.transform = 'none'; el.style.clipPath = 'none'; if (sh) sh.style.display = 'none'; return; }
  const s = Math.max(r.w / 1080, r.h / 1920), tx = r.x + r.w / 2 - 540 * s, ty = r.y + r.h / 2 - 960 * s; el.style.transform = `translate(${tx}px,${ty}px) scale(${s})`;
  el.style.clipPath = `inset(${px((r.y - ty) / s)} ${px(1080 - (r.x + r.w - tx) / s)} ${px(1920 - (r.y + r.h - ty) / s)} ${px((r.x - tx) / s)} round ${px(rad / s)})`;
  if (sh) { sh.style.display = 'block'; sh.style.opacity = al; Object.assign(sh.style, { left: px(r.x), top: px(r.y), width: px(r.w), height: px(r.h), borderRadius: px(rad) }); }
}
const hideWin = (el, sh) => { el.style.display = 'none'; if (sh) sh.style.display = 'none'; };
// a window that pops up over his fingertip at `pop`, starts to open at `open` and fills the frame at `full`
function winFromTip(el, sh, id, t, { pop, open, full, w = 236, h = 372 }) {
  if (t >= full) return setWin(el, sh, FULL); const k = spring(t - pop, 'bouncy', .55), s = .3 + .7 * k, o = E(t, open, full); setWin(el, sh, mix(tipBox(id, t, w * s, h * s, w), FULL, o), lerp(30, 0, o * o), clamp((t - pop) / .08));
}
// the frame shrinks back to a window over his fingertip (start -> end), stays there, and drops into the finger at `out`. false = it is gone
function winToTip(el, sh, id, t, { start, end, out, w = 268, h = 420 }) {
  if (t > out + .2) { hideWin(el, sh); return false; } const o = E(t, start, end), q = spring(t - out, 'snappy', .3), r = mix(FULL, tipBox(id, t, w, h, w), o), s = 1 - .7 * q;
  setWin(el, sh, { x: r.x + r.w * (1 - s) / 2, y: r.y + r.h * (1 - s), w: r.w * s, h: r.h * s }, lerp(0, 34, Math.min(1, o * 1.6)), 1 - clamp((t - out) / .16)); return true;
}
function tipBox(id, t, w, h, w1) { const [X, Y] = tipAt(id, t), L = X < 540, lo = L ? w1 / 2 + 118 : 760, hi = L ? 400 : 980 - w1 / 2, y = clamp(Y - 26, 250 + h, 1190); return { x: clamp(X, Math.min(lo, hi), hi) - w / 2, y: y - h, w, h }; }

/* ---------- his filmed lines: slow zoom, eye-aligned dissolves between neighbours, things behind his head ---------- */
const FO = Object.keys(FC).sort((a, b) => FC[a].t - FC[b].t), GROUPS = [];
FO.forEach(id => { const g = GROUPS[GROUPS.length - 1], p = g && g[g.length - 1]; if (p && FC[id].t - FC[p].t - FC[p].len < .4) g.push(id); else GROUPS.push([id]); });
const faceEnd = g => { const l = g[g.length - 1]; return FC[l].t + FC[l].len; }, joinT = id => FC[id].t - .03;
const fi = (id, t) => clamp(Math.floor((t - FC[id].t + FC[id].inFrames) * 30) + 1, 1, TK[id].last);
function fBase(id, t) { const u = t - FC[id].t, s = 1.04 + .012 * u + .012 * Math.sin(t * .9); return { s, tx: 540 - 540 * s, ty: 1000 - 1000 * s }; }
const fEyes = (id, t) => { const e = TK[id].eyes[fi(id, t) - 1], b = fBase(id, t); return { x: (e[0] + e[2]) / 2 * b.s + b.tx, y: (e[1] + e[3]) / 2 * b.s + b.ty, d: Math.hypot(e[2] - e[0], e[3] - e[1]) * b.s }; };
const tipAt = (id, t) => { const p = (TK[id].tip || [[300, 1100]])[TK[id].tip ? fi(id, t) - 1 : 0], b = fBase(id, t); return [p[0] * b.s + b.tx, p[1] * b.s + b.ty]; };
function fX(id, t, o, k) {                                                          // o = the neighbour, k: 0 = own framing, 1 = the neighbour's
  const b = fBase(id, t); if (!o || k <= 0) return b; const a = fEyes(id, t), c = fEyes(o, t), s = lerp(a.d, c.d, k) / a.d, X = lerp(a.x, c.x, k), Y = lerp(a.y, c.y, k), S = Math.max(1, b.s * s), e = TK[id].eyes[fi(id, t) - 1];
  return { s: S, tx: clamp(X - (e[0] + e[2]) / 2 * S, 1080 - 1080 * S, 0), ty: clamp(Y - (e[1] + e[3]) / 2 * S, 1920 - 1920 * S, 0) };
}
const MID = {};                                                                     // mid(id): a layer between his room and his head, inside his own zoom (needs cut=True)
function mid(id) { if (!TK[id].cut) throw new Error(id + ' has no cut-out: set cut=True in reel.py and run tools/face.py ' + id); return MID[id] || (MID[id] = div('abs', { inset: 0 })); }
function buildFace() { FO.forEach((id, i) => { const e = div('fw'); e.id = 'f_' + id; e.innerHTML = '<img class="b">'; if (MID[id]) e.appendChild(MID[id]); if (MID[id]) e.insertAdjacentHTML('beforeend', '<img class="c">'); $('#F').appendChild(e); }); }
// #behind is the other way to stand behind him: it stays while two filmed lines dissolve (an address bar, a pill). Lines with a cut-out redraw his head over it.
function seekFace(t, jobs) {
  const F = $('#F'), gi = GROUPS.findIndex(g => t > FC[g[0]].t - 1.3 && t < faceEnd(g) + 1.3), last = GROUPS.length - 1, g = gi < 0 ? (t < 1 ? GROUPS[0] : null) : GROUPS[gi]; F.style.display = g ? 'block' : 'none'; $('#over').style.display = 'none'; $('#behind').style.display = g ? 'block' : 'none'; if (!g) return null;
  let cur = g[0]; g.forEach(id => { if (t >= joinT(id)) cur = id; }); const show = [], J = g.slice(1).map((b, i) => [g[i], b, joinT(b)]).find(j => Math.abs(t - j[2]) < .34);
  if (J) { const [a, b, tj] = J, k = E(t, tj - .34, tj + .34, ease.sineInOut), al = E(t, tj - .1, tj + .1, ease.smooth); show.push([a, 1, b, k], [b, al, a, 1 - k]); } else show.push([cur, 1, null, 0]);
  $$('#F .fw').forEach(e => e.style.display = 'none');
  show.forEach(([id, al, o, k], i) => {
    const e = $('#f_' + id), x = fX(id, t, o, k), n = f4(fi(id, t)); e.style.display = al > 0 ? 'block' : 'none'; e.style.opacity = al; e.style.zIndex = i + 1; e.style.transform = `translate(${x.tx}px,${x.ty}px) scale(${x.s})`; frameSrc(e.querySelector('.b'), `face/${id}/${n}.jpg`, jobs);
    if (MID[id]) frameSrc(e.querySelector('.c'), `face/${id}_cut/${n}.webp`, jobs);
    else if (TK[id].cut) { const v = $('#ovc'); $('#over').style.display = 'block'; $('#over').style.opacity = al; v.style.transform = e.style.transform; frameSrc(v, `face/${id}_cut/${n}.webp`, jobs); }
  });
  return cur;
}
// the closer: his web address on a white pill behind his head turns into a blue Follow button and gets pressed
function followPill({ show, morph, press, text = 'yourwebsite.com', y = 262 }) {
  const e = div('pill', { top: px(y) }, `<div>${text}</div><div>Follow</div><div>Following</div>`); $('#behind').appendChild(e); ev('click', press); const mc = (a, b, k) => `rgb(${a.map((v, i) => Math.round(lerp(v, b[i], k))).join(',')})`;
  return t => { const k = spring(t - show, 'bouncy', .5), m = E(t, morph - .05, morph + .33), done = E(t, press, press + .16, ease.cubicOut), pr = t > press ? Math.exp(-(t - press) * 9) * Math.cos((t - press) * 26) : 0, w = lerp(620, 400, m), m2 = E(t, morph, morph + .16);
    e.style.display = t >= show ? 'block' : 'none'; e.style.width = px(w); e.style.transform = `translate(${px(-w / 2)},${px(-30 * (1 - k))}) scale(${(.9 + .1 * k) * (1 - .07 * pr)})`; e.style.opacity = clamp((t - show) / .1);
    e.style.background = done > 0 ? mc([24, 119, 242], [238, 240, 242], done) : mc([255, 255, 255], [24, 119, 242], m2); e.style.color = done > .5 || m2 < .5 ? '#111' : '#fff'; const o = [1 - E(t, morph - .04, morph + .06), E(t, morph + .07, morph + .17) * (1 - done), done]; [...e.children].forEach((d, i) => d.style.opacity = o[i]); };
}

/* ---------- things on the desk ---------- */
// a card: a real page, cropped so every edge ends in empty space. drop(t, t0, side): it slides in from the left (-1) or right (1)
function card(parent, { x, y, w = 540, h, r = 0, img = '', html = '' }) {
  const e = div('card', { left: px(x), top: px(y), width: px(w), height: px(h) }, img ? `<img src="${img}" style="width:${w}px">` : html); parent.appendChild(e);
  e.drop = (t, t0, side = x < 0 ? -1 : 1, far = 900) => { const k = spring(t - t0, 'smooth', .75); e.style.transform = `translate(${px(side * far * (1 - k))},${px(120 * (1 - k))}) rotate(${r + side * 9 * (1 - k)}deg)`; e.style.opacity = clamp((t - t0) / .1); };
  e.pop = (t, t0) => { const k = spring(t - t0, 'bouncy', .55); e.style.opacity = clamp((t - t0) / .08); e.style.transform = `translateY(${px(90 * (1 - k))}) rotate(${r}deg) scale(${.9 + .1 * k})`; };
  e.style.transform = `rotate(${r}deg)`; return e;
}
// yellow marker over a line of a real page: rect = [x, y, w, h] in the card's own pixels (cap_web.py prints it)
function mark(parent, [x, y, w, h]) { const m = div('mk', { left: px(x - 4), top: px(y - 2), width: px(w + 8), height: px(h + 4) }); parent.appendChild(m); m.run = (t, t0, d = .4) => { m.style.transform = `scaleX(${E(t, t0, t0 + d, ease.cubicOut)})`; }; return m; }
// a card with two sides
function flipCard(parent, { x, y, w = 370, h = 658, front, back, tag = '' }) {
  const e = div('stop', { left: px(x), top: px(y), width: px(w), height: px(h) }, `<div class="in"><div class="fc">${front}</div><div class="fc bk">${back}</div></div>${tag ? `<div class="tag" style="left:50%;top:-50px;transform:translateX(-50%)">${tag}</div>` : ''}`); parent.appendChild(e);
  e.flip = (t, t0) => { const k = spring(t - t0, 'snappy', .62); e.firstChild.style.transform = `rotateY(${180 * k}deg) scale(${1 + .06 * Math.sin(Math.PI * clamp(k))})`; const g = e.querySelector('.tag'); if (g) g.style.opacity = E(t, t0 + .15, t0 + .4); };
  e.pop = (t, t0) => { const k = spring(t - t0, 'bouncy', .55); e.style.opacity = clamp((t - t0) / .08); e.style.transform = `translateY(${px(90 * (1 - k))}) scale(${.9 + .1 * k})`; }; return e;
}
// a line that grows from one thing to another and ends in a dot (a link, a path). from / to in desk units
const NS = 'http://www.w3.org/2000/svg';
function wire(svg, [x0, y0], [x1, y1], c = '#1f6bff') {
  const p = document.createElementNS(NS, 'path'), d = document.createElementNS(NS, 'circle'); p.setAttribute('d', `M${x0} ${y0} C${lerp(x0, x1, .55)} ${y0 - 40} ${lerp(x0, x1, .5)} ${y1} ${x1} ${y1}`); for (const [k, v] of [['fill', 'none'], ['stroke', c], ['stroke-width', 11], ['stroke-linecap', 'round']]) p.setAttribute(k, v);
  d.setAttribute('fill', c); d.setAttribute('cx', x1); d.setAttribute('cy', y1); svg.append(p, d); const L = p.getTotalLength(); return (t, t0) => { const k = E(t, t0, t0 + .6); p.style.strokeDasharray = `${L} ${L + 50}`; p.style.strokeDashoffset = L * (1 - k); p.style.opacity = k > 0 ? 1 : 0; d.setAttribute('r', Math.max(0, 17 * spring(t - t0 - .52, 'bouncy', .4))); };
}
const typed = (text, t, t0, t1) => text.slice(0, clamp(Math.floor(lerp(0, text.length + .99, seg(t, t0, t1))), 0, text.length));
const caretOn = (t, t0, t1) => (t > t0 && t < t1) || (t * 1.9 % 1) < .55;              // steady while typing, blinks while waiting
const counted = (v, k, dig = 0) => (Math.round(v * k * 10 ** dig) / 10 ** dig).toLocaleString('en-US');
const press = (t, t0) => 1 - .06 * (t > t0 ? Math.exp(-(t - t0) * 8) * Math.sin(Math.min(1, (t - t0) / .14) * Math.PI / 2) : 0);     // scale of a pressed button

/* ---------- named cursors, click rings, red arrows, tags: all in screen pixels, stuck to the desk through view.p(x, y) ---------- */
const CUR = {};
function cursor(id, col, img, name) { const d = div('cur', {}, `<svg width="46" height="56" viewBox="0 0 23 28"><path d="M2 2 L2 21.5 L7.2 16.8 L10.6 24.6 L14.4 23 L11 15.3 L18 15.3 Z" fill="${col}" stroke="#fff" stroke-width="2" stroke-linejoin="round"/></svg><div class="nm" style="background:${col}">${img ? `<img src="${img}">` : '<i></i>'}${name}</div>`); d.col = col; $('#stage').appendChild(d); return CUR[id] = d; }
function placeCur(e, x, y, t, al = 1, s = 1, clicks = []) {                          // the name moves to the left of the arrow before it leaves the safe area
  const nm = e.querySelector('.nm'); if (al > 0 && !e.nw) { e.style.display = 'block'; e.nw = nm.offsetWidth; } const edge = 990 - ((e.nw || 0) + 34) * s; if (e.nw) nm.style.transform = `translateX(${px(-(e.nw + 40) * E(x, edge - 40, edge + 40, ease.smooth))})`;
  e.style.display = al > 0 ? 'block' : 'none'; e.style.opacity = al; const pr = clicks.reduce((q, c) => t >= c && t < c + .3 ? Math.exp(-(t - c) * 12) : q, 0); e.style.transform = `translate(${px(x)},${px(y)}) scale(${s * (1 - .14 * pr)})`;
}
// way = [{ t, p: t => [x, y], d }]: she arrives at each point AT t, on a slightly bent path. The hand moves before the word, the click lands on it.
function along(way, t) { let i = 0; while (i < way.length - 1 && t >= way[i + 1].t) i++; const a = way[i], b = way[i + 1], pa = a.p(t); if (!b) return pa; const d = Math.min(b.d || .55, b.t - a.t), k = E(t, b.t - d, b.t), pb = b.p(t), arc = Math.sin(Math.PI * k) * (b.arc ?? 26), L = Math.hypot(pb[0] - pa[0], pb[1] - pa[1]) || 1; return [lerp(pa[0], pb[0], k) + (pb[1] - pa[1]) / L * arc, lerp(pa[1], pb[1], k) - (pb[0] - pa[0]) / L * arc]; }
function walk(e, way, clicks, t, t0, t1) {                                          // the whole life of one cursor
  if (t <= t0 || t >= t1) { e.style.display = 'none'; return; } const [x, y] = along(way, t), k = spring(t - t0, 'bouncy', .5); placeCur(e, x, y + 40 * (1 - k), t, clamp((t - t0) / .1) * (1 - E(t, t1 - .3, t1)), .8 + .2 * k, clicks); ring(clicks, x, y, e.col, t);
}
function ring(clicks, x, y, col, t) { const c = clicks.find(c => t >= c && t < c + .42), g = $('#ring'); if (c == null) return; const u = ease.cubicOut((t - c) / .42), r = 16 + 46 * u; g.style.display = 'block'; Object.assign(g.style, { left: px(x - r + 4), top: px(y - r + 4), width: px(2 * r - 10), height: px(2 * r - 10), borderColor: col, opacity: 1 - u }); }
const ARW = [];                                                                     // arrow({ t0, t1, to: () => [x, y], from: [dx, dy], bend, c }): a hand-drawn arrow that points at one thing while he says it
function arrow(a) { const g = document.createElementNS(NS, 'g'); g.style.filter = 'drop-shadow(0 3px 5px rgba(0,0,0,.3))'; $('#ar').appendChild(g); a.g = g; a.el = [['#fff', 21], ['#fff', 21], [a.c || '#ff3b30', 11], [a.c || '#ff3b30', 11]].map(([c, w]) => { const e = document.createElementNS(NS, 'path'); for (const [k, v] of [['fill', 'none'], ['stroke', c], ['stroke-width', w], ['stroke-linecap', 'round'], ['stroke-linejoin', 'round']]) e.setAttribute(k, v); g.appendChild(e); return e; }); ARW.push(a); }
function seekArrows(t) {
  for (const a of ARW) { const on = t >= a.t0 && t < a.t1 + .15; a.g.style.display = on ? '' : 'none'; if (!on) continue;
    let [ex, ey] = a.to(t), sx = ex + a.from[0], sy = ey + a.from[1]; const L = Math.hypot(ex - sx, ey - sy), nx = (ex - sx) / L, ny = (ey - sy) / L, b = (a.bend ?? .25) * L; let cx = (sx + ex) / 2 - ny * b, cy = (sy + ey) / 2 + nx * b, dx = ex - cx, dy = ey - cy; const dl = Math.hypot(dx, dy); dx /= dl; dy /= dl;
    const u = t - a.t0 - .4, o = u > 0 ? 10 * Math.sin(u * 2 * Math.PI * 1.6) * Math.exp(-u * 2.2) : 0; ex += dx * o; ey += dy * o; sx += dx * o; sy += dy * o;
    const H = 38, A = .58, hp = s => [ex - H * (dx * Math.cos(s * A) - dy * Math.sin(s * A)), ey - H * (dx * Math.sin(s * A) + dy * Math.cos(s * A))], shaft = `M${sx} ${sy} Q${cx} ${cy} ${ex} ${ey}`, head = `M${hp(1)} L${ex} ${ey} L${hp(-1)}`, p1 = E(t, a.t0, a.t0 + .3, ease.cubicOut), p2 = E(t, a.t0 + .24, a.t0 + .38, ease.cubicOut);
    for (const [e, d, p] of [[a.el[0], shaft, p1], [a.el[1], head, p2], [a.el[2], shaft, p1], [a.el[3], head, p2]]) { e.setAttribute('d', d); const l = e.getTotalLength(); e.style.strokeDasharray = `${l} ${l + 60}`; e.style.strokeDashoffset = l * (1 - p); e.style.opacity = p > 0 ? 1 : 0; } a.g.style.opacity = 1 - seg(t, a.t1, a.t1 + .15); }
}
function tag(text, bg = '#ffd60a') { const d = div('tag', { background: bg, zIndex: 58, fontSize: '44px', display: 'none' }, text); $('#stage').appendChild(d); d.seek = (t, t0, t1, p) => { const on = t > t0 && t < t1 + .35; d.style.display = on ? 'block' : 'none'; if (!on) return; const k = spring(t - t0, 'bouncy', .45); d.style.left = px(p[0]); d.style.top = px(p[1]); d.style.opacity = clamp((t - t0) / .08) * (1 - E(t, t1, t1 + .35)); d.style.transform = `translate(-50%,-50%) scale(${.85 + .15 * k}) rotate(-3deg)`; }; return d; }

/* ---------- captions (white, black outline, one coloured key word) and the hook title ---------- */
const RING = (() => { const s = []; for (const r of [2.8, 5.6]) for (let a = 0; a < 24; a++) s.push(`${(r * Math.cos(a * Math.PI / 12)).toFixed(2)}px ${(r * Math.sin(a * Math.PI / 12)).toFixed(2)}px 0 #000`); s.push('0 5px 16px rgba(0,0,0,.6)'); return s.join(','); })();
const CAPS = [], CAP_SIZE = 66, CAP_MAX = 860;
const lineFace = li => GROUPS.findIndex(g => T.lines[li][0] > FC[g[0]].t - .3 && T.lines[li][0] < faceEnd(g) - .05);       // -1 = his AI voice
function layoutCaptions(yOf) {
  const ms = $('#measure'), host = $('#cap'), dflt = li => { const g = lineFace(li); return g < 0 ? 1352 : g === 0 ? 1400 : 540; };                                               // desk / hook / closer (over his head)
  for (const ch of T.chunks) { const el = div(); el.style.display = 'none'; host.appendChild(el); const words = ch.lines.flat().map(w => w.s).filter(Boolean), plain = words.map(w => w.replace(/^[rgy]:/, '')).join(' '); ms.textContent = plain; const w = ms.getBoundingClientRect().width * CAP_SIZE / 100, size = w > CAP_MAX ? CAP_SIZE * CAP_MAX / w : CAP_SIZE;
    el.appendChild(div('ln', { fontSize: px(size), top: px((yOf && yOf(ch.li)) || dflt(ch.li)), textShadow: RING }, words.map(w => { const m = w.match(/^([rgy]):(.*)$/); return m ? `<span class="${m[1]}">${m[2]}</span>` : w; }).join(' '))); CAPS.push({ t0: ch.t0, t1: ch.t1, el }); }
}
function seekText(t) {
  for (const c of CAPS) c.el.style.display = t >= c.t0 - .05 && t < c.t1 - .05 ? 'block' : 'none'; const e = GROUPS[0][1] ? joinT(GROUPS[0][1]) : Math.min(2.6, faceEnd(GROUPS[0])), a = $('#title'), o = T.title ? 1 - E(t, e - .2, e + .1) : 0;
  a.style.display = o > 0 ? 'block' : 'none'; a.style.opacity = o; a.style.transform = `translateX(-50%) scale(${.92 + .08 * spring(t + .16, 'snappy', .45)})`;
}

/* ---------- the onetake contract: start({ build, seek(t, jobs), capY }) ---------- */
function start({ build, seek, capY }) {
  const all = async t => { const jobs = []; $('#ring').style.display = 'none'; seekFace(t, jobs); seek(t, jobs); seekArrows(t); seekText(t); await Promise.all(jobs); return true; };
  window.__meta = { dur: T.dur, fps: 30 }; window.__seek = all; window.__events = () => EV.sort((a, b) => a.t - b.t);
  window.__ready = document.fonts.load('800 60px TTS').then(() => document.fonts.ready).then(async () => { const ti = $('#title'); ti.textContent = T.title || ''; if (ti.offsetWidth > 870) ti.style.fontSize = px(54 * 870 / ti.offsetWidth); build(); buildFace(); layoutCaptions(capY);
    const bg = $$('*').map(e => (getComputedStyle(e).backgroundImage.match(/url\("([^"]+)"\)/) || [])[1]).filter(Boolean); await Promise.all($$('img').filter(i => i.getAttribute('src')).map(i => i.decode().catch(() => { throw new Error('missing picture ' + i.getAttribute('src')); }))); await Promise.all([...new Set(bg)].map(s => { const i = new Image(); i.src = s; return i.decode().catch(() => {}); })); return all(0); });
  const qs = new URLSearchParams(location.search); if (qs.has('t')) window.__ready.then(() => all(parseFloat(qs.get('t')))); if (qs.has('play')) window.__ready.then(() => { const t0 = performance.now(), f = async () => { await all((performance.now() - t0) / 1000 % T.dur); requestAnimationFrame(f); }; f(); });
}
