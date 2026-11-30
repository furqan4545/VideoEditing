// talkinghead_yap_v1 engine. Everything is a pure function of t (onetake contract: __seek, __ready, __meta, __motion, __events).
// The reel itself lives in reel.js: it sets window.REEL = { statics, matte, zoom, covered, needs, behind, front, caps, darkInk, capY, fast, events, times }.
const { clamp, lerp, seg, ease } = OM;
const W = 1080, H = 1920, FPS = 30, VO = window.VO, DUR = VO.dur;
const SAFE0 = 130, SAFE1 = 950;                  // Instagram fullscreen crops to x 97-983: keep 30 px of air inside that, always
const CAPY = 1296;                               // caption centre line: 0.675 of the height, on his chest (the four reference reels)
const EYE = [540, 945], PW = 1240, K = PW / 1080; // where tools/plate.py puts his eyes, and the plate's size
window.__meta = { dur: DUR, fps: FPS, w: W, h: H };
const P = {}; VO.pieces.forEach(p => (P[p.id] = p));
const WD = {}; (VO.words || []).forEach(w => (WD[w.id] = w.words));
const clean = s => s.toLowerCase().replace(/[^a-z0-9]/g, '');
// film time of the nth time `word` is said in line `id`
function wd(id, word, nth = 0) { let k = 0; for (const [w, a] of WD[id] || []) if (clean(w) === clean(word) && k++ === nth) return a; throw new Error('no word ' + id + ' ' + word); }
const mid = (a, b) => (P[a].s1 + P[b].s0) / 2;     // the middle of the pause between two lines: where changes go
const so = ease.sineInOut, eo = ease.expoOut, eio = ease.expoInOut, co = ease.cubicOut, cio = ease.cubicInOut;
const spr = (t, t0, z = 0.58, w = 18) => (t <= t0 ? 0 : OM.spring(t - t0, z, w));
const CREAM = '#fff6d8', WHITE = '#ffffff', ORANGE = '#ff7a2f', GREEN = '#35c46a', RED = '#ff4b3a', INK = '#1d1a16';

// ───────── canvas ─────────
const cv = document.getElementById('cv'); let g = cv.getContext('2d'), DPR = 1;
function setupCanvas() { DPR = window.devicePixelRatio || 1; cv.width = Math.round(W * DPR); cv.height = Math.round(H * DPR); }
const base = () => g.setTransform(DPR, 0, 0, DPR, 0, 0);
function rr(x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, Math.max(0, Math.min(r, w / 2, h / 2))); }
function shadow(blur, dy, a) { g.shadowColor = `rgba(0,0,0,${a})`; g.shadowBlur = blur * DPR; g.shadowOffsetX = 0; g.shadowOffsetY = dy * DPR; }
const noShadow = () => { g.shadowColor = 'transparent'; g.shadowBlur = 0; g.shadowOffsetY = 0; };

// ───────── images: STATIC['x.jpg'] from film/img, got('clip/0001') from film/frames (asked for in REEL.needs) ─────────
const STATIC = {}, IMG = new Map(); let USED = [];
const pad4 = k => String(k).padStart(4, '0');
function want(key, ext = 'jpg') { let e = IMG.get(key); if (!e) { const im = new Image(); im.src = 'frames/' + key + '.' + ext; e = { im, p: im.decode().catch(() => {}) }; IMG.set(key, e); } USED.push(key); return e.p; }
const got = key => { const e = IMG.get(key); return e && e.im.naturalWidth ? e.im : null; };
function trimCache() { const keep = new Set(USED.slice(-60)); for (const k of IMG.keys()) if (!keep.has(k)) IMG.delete(k); }
const loadStatic = names => Promise.all(names.map(n => { const im = new Image(); im.src = 'img/' + n; STATIC[n] = im; return im.decode(); }));

// ───────── his face: the vertical plates, with the flow morphs at the joins ─────────
function faceKey(t) {
  const f = Math.floor(t * FPS + 1e-6), tq = f / FPS;
  for (const m of window.MORPH || []) { const i = f - (m.j - m.n / 2); if (i >= 0 && i < m.n) return { key: `mj_${m.a}_${m.b}/${String(i).padStart(2, '0')}`, pid: null }; }
  let p = VO.pieces[0]; for (let i = 1; i < VO.pieces.length; i++) if (tq >= (VO.pieces[i - 1].s1 + VO.pieces[i].s0) / 2) p = VO.pieces[i];
  const k = clamp(p.pad + Math.round((tq - p.t0) * FPS), 0, p.frames - 1); return { key: `${p.id}_p/${pad4(k)}`, pid: p.id, k };
}
// always-on subtle zoom: 1.02 to 1.06 across a line, easing back at every join (REEL.zoom = [[t, z], ...] overrides it); plus a hand's float
let ZK = null;
function zoomKeys() { if (ZK) return ZK; if (REEL.zoom) return (ZK = REEL.zoom); ZK = [[0, 1.015]]; VO.pieces.forEach((p, i) => { const nx = VO.pieces[i + 1]; ZK.push([p.s1, 1.06]); if (nx) ZK.push([Math.min(nx.s1 - 0.1, mid(p.id, nx.id) + 0.38), 1.02]); }); ZK.push([DUR + 0.5, 1.07]); return ZK; }
function faceZ(t) { const Z = zoomKeys(); let k = 0; while (k + 1 < Z.length && t >= Z[k + 1][0]) k++; return k + 1 >= Z.length ? Z[k][1] : lerp(Z[k][1], Z[k + 1][1], so(seg(t, Z[k][0], Z[k + 1][0]))); }
function faceXf(t) { const z = faceZ(t); return { z, hx: 2.2 * Math.sin(t * 1.7) + 1.3 * Math.sin(t * 2.9 + 1), hy: 2.0 * Math.sin(t * 1.3 + 2) + 1.1 * Math.sin(t * 3.1) }; }
const fx = (x, t) => { const { z, hx } = faceXf(t); return EYE[0] + (x - EYE[0]) * z + hx; };   // a point of the plate (film px at zoom 1) on screen: for UI at his fingertip
const fy = (y, t) => { const { z, hy } = faceXf(t); return EYE[1] + (y - EYE[1]) * z + hy; };
function drawPlate(im, t) { if (!im) return; const { z, hx, hy } = faceXf(t), s = z / K; g.drawImage(im, EYE[0] - EYE[0] * z + hx, EYE[1] - EYE[1] * z + hy, im.naturalWidth * s, im.naturalHeight * s); }
const drawFace = t => drawPlate(got(faceKey(t).key), t);
const hasMatte = pid => !!(pid && REEL.matte && REEL.matte[pid]);
function drawFront(t) { const f = faceKey(t); if (hasMatte(f.pid)) drawPlate(got(`${f.pid}_p_fg/${pad4(f.k)}`), t); }          // him, cut out: covers what REEL.behind drew
function faceWindow(t, x, y, w, h, r, zoom = 1) {                                                                              // him in a small window (collages, avatars)
  const im = got(faceKey(t).key); if (!im) return; const s = Math.max(w / 560, h / 996) / zoom, cw = w / s * K, ch = h / s * K;
  g.save(); rr(x, y, w, h, r); g.clip(); g.drawImage(im, EYE[0] * K - cw / 2, (EYE[1] + 70) * K - ch * 0.46, cw, ch, x, y, w, h); g.restore();
}

// ───────── drawing helpers ─────────
function cover(im, x, y, w, h, r = 0, o = {}) {            // picture cropped to fill; o.z zoom about (o.ox, o.oy); o.sh shadow; never a border
  if (!im || !im.naturalWidth) { g.fillStyle = '#3a3b40'; rr(x, y, w, h, r); g.fill(); return; }
  const { z = 1, ox = 0.5, oy = 0.5, sh = 0, filter = null } = o, iw = im.naturalWidth, ih = im.naturalHeight, s = Math.max(w / iw, h / ih) * z, cw = w / s, ch = h / s, sx = clamp(ox * iw - cw / 2, 0, iw - cw), sy = clamp(oy * ih - ch / 2, 0, ih - ch);
  if (sh) { shadow(sh, sh * 0.35, 0.42); g.fillStyle = '#111'; rr(x, y, w, h, r); g.fill(); noShadow(); }
  g.save(); rr(x, y, w, h, r); g.clip(); if (filter) g.filter = filter; g.drawImage(im, sx, sy, cw, ch, x, y, w, h); g.restore();
}
function at(cx, cy, s, rot, fn, a = 1) { if (a <= 0.003 || s <= 0.002) return; g.save(); g.globalAlpha *= a; g.translate(cx, cy); g.rotate(rot); g.scale(s, s); fn(); g.restore(); }
const HAND = px => `${px}px "AliHand"`, BOLD = px => `700 ${px}px "Helvetica Neue"`, SF = (px, w = 600) => `${w} ${px}px "SFP"`;
function tx(s, x, y, font, color, o = {}) { const { align = 'center', ls = 0, sh = 0, sha = 0.5, stroke = 0 } = o; g.font = font; g.textAlign = align; g.textBaseline = 'alphabetic'; g.letterSpacing = ls + 'px'; g.lineJoin = 'round'; if (sh) shadow(sh, sh * 0.22, sha); if (stroke) { g.strokeStyle = color; g.lineWidth = stroke; g.strokeText(s, x, y); } g.fillStyle = color; g.fillText(s, x, y); noShadow(); g.letterSpacing = '0px'; }
function tw(s, font, ls = 0) { g.font = font; g.letterSpacing = ls + 'px'; const w = g.measureText(s).width; g.letterSpacing = '0px'; return w; }
const ink = (s, x, y, px, color = WHITE, o = {}) => tx(s, x, y, HAND(px), color, { sh: 18, sha: 0.6, stroke: px * 0.035, ...o });             // his hand: small words, labels
const big = (s, x, y, px, color = CREAM, o = {}) => tx(s, x, y, BOLD(px), color, { ls: -px * 0.052, sh: 26, sha: 0.45, ...o });              // the key word: bold, tight, cream
const fitBig = (s, max, px) => Math.min(px, px * max / Math.max(1, tw(s, BOLD(px), -px * 0.052)));
function ring(cx, cy, rx, ry, k, color = ORANGE, lw = 8, rot = -0.08) { if (k <= 0) return; g.save(); g.translate(cx, cy); g.rotate(rot); g.strokeStyle = color; g.lineWidth = lw; g.lineCap = 'round'; g.beginPath(); const n = 60; for (let i = 0; i <= n * 1.10 * k; i++) { const a = -2.2 + i / n * Math.PI * 2, w = 1 + 0.05 * Math.sin(a * 2 + 1) + 0.05 * (i / n - 0.5), x = Math.cos(a) * rx * w, y = Math.sin(a) * ry * w; i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); g.restore(); }
function under(x0, x1, y, k, color = ORANGE, lw = 10) { if (k <= 0) return; g.strokeStyle = color; g.lineWidth = lw; g.lineCap = 'round'; g.beginPath(); for (let i = 0; i <= 30 * k; i++) { const u = i / 30, x = lerp(x0, x1, u), yy = y + 5 * Math.sin(u * 5) - 7 * u; i ? g.lineTo(x, yy) : g.moveTo(x, yy); } g.stroke(); }
function cross(cx, cy, s, k, color = RED, lw = 15) { if (k <= 0) return; g.strokeStyle = color; g.lineWidth = lw; g.lineCap = 'round'; const a = clamp(k * 2), b = clamp(k * 2 - 1); g.beginPath(); g.moveTo(cx - s, cy - s); g.lineTo(cx - s + 2 * s * a, cy - s + 2 * s * a); g.stroke(); if (b > 0) { g.beginPath(); g.moveTo(cx + s, cy - s); g.lineTo(cx + s - 2 * s * b, cy - s + 2 * s * b); g.stroke(); } }
function check(cx, cy, s, k, color = '#fff', lw = 13) { if (k <= 0) return; g.strokeStyle = color; g.lineWidth = lw; g.lineCap = g.lineJoin = 'round'; const p = [[-s, 0], [-s * 0.3, s * 0.65], [s, -s * 0.75]], a = clamp(k * 2.5), b = clamp((k - 0.4) / 0.6); g.beginPath(); g.moveTo(cx + p[0][0], cy + p[0][1]); g.lineTo(cx + lerp(p[0][0], p[1][0], a), cy + lerp(p[0][1], p[1][1], a)); if (b > 0) g.lineTo(cx + lerp(p[1][0], p[2][0], b), cy + lerp(p[1][1], p[2][1], b)); g.stroke(); }
function brackets(x, y, w, h, k, color = '#fff', lw = 6, L = 0.2) { if (k <= 0) return; const l = Math.min(w, h) * L; g.save(); g.strokeStyle = color; g.lineWidth = lw; g.lineCap = 'round'; g.globalAlpha *= k; [[x, y, 1, 1], [x + w, y, -1, 1], [x, y + h, 1, -1], [x + w, y + h, -1, -1]].forEach(([a, b, sx, sy]) => { g.beginPath(); g.moveTo(a + sx * l, b); g.lineTo(a, b); g.lineTo(a, b + sy * l); g.stroke(); }); g.restore(); }
const bg = (name, x = 0, y = 0, w = W, h = H) => STATIC[name] && g.drawImage(STATIC[name], x, y, w, h);
const typed = (s, t, t0, cps = 22) => s.slice(0, clamp(Math.floor((t - t0) * cps), 0, s.length));

// ───────── captions: his own hand, two or three lowercase words, on the chest; names keep their capitals ─────────
const C = [];
function buildCaps() {
  const caps = REEL.caps || null;
  VO.pieces.forEach(p => { const words = WD[p.id] || []; if (!words.length) return;
    if (caps && caps[p.id]) caps[p.id].forEach(([s, word, nth = 0]) => C.push({ id: p.id, s, t0: Math.max(p.s0 - 0.02, wd(p.id, word, nth) - 0.03) }));   // [['two words', 'firstWordSaid', nth]]
    else { let cur = null; words.forEach(([w, a]) => { const bare = w.replace(/[.,!?…]+$/g, ''); if (!bare || !/[a-z0-9$]/i.test(bare)) return; const s = (REEL.keepCase || []).includes(bare) || bare === 'I' || /^I'/.test(bare) ? bare : bare.toLowerCase();
      if (!cur || cur.s.split(' ').length >= 3 || (cur.s + ' ' + s).length > 18 || cur.stop) { cur = { id: p.id, s, t0: Math.max(p.s0 - 0.02, a - 0.03) }; C.push(cur); } else cur.s += ' ' + s; cur.stop = /[.,!?]$/.test(w); }); } });
  C.sort((a, b) => a.t0 - b.t0); C.forEach((c, i) => { const nx = C[i + 1]; c.words = c.s.split(' '); c.t1 = nx ? Math.min(nx.t0, P[c.id].s1 + 0.24) : DUR + 1; });
}
function drawCaps(t) {
  const c = C.find(c => t >= c.t0 && t < c.t1 && c.s); if (!c || (REEL.capOff && REEL.capOff(t))) return; let px = 92, tot = tw(c.s, HAND(px)); if (tot > 820) { px = px * 820 / tot; tot = 820; }
  const dark = REEL.darkInk && REEL.darkInk(t), y = (REEL.capY ? REEL.capY(t) : CAPY) + px * 0.30, gap = tw(' ', HAND(px)); let x = 540 - tot / 2;
  c.words.forEach((w, i) => { const ww = tw(w, HAND(px)), r = co(seg(t, c.t0 + i * 0.05, c.t0 + i * 0.05 + 0.14)); if (r > 0) { g.save(); g.beginPath(); g.rect(x - 26, y - px * 1.3, (ww + 52) * r, px * 2); g.clip(); tx(w, x, y, HAND(px), dark ? INK : WHITE, dark ? { align: 'left', stroke: px * 0.03 } : { align: 'left', sh: 20, sha: 0.75, stroke: px * 0.035 }); g.restore(); } x += ww + gap; });
}

// ───────── frame ─────────
function needs(t) { const ks = []; if (!(REEL.covered && REEL.covered(t))) { const f = faceKey(t); ks.push([f.key, 'jpg']); if (hasMatte(f.pid)) ks.push([`${f.pid}_p_fg/${pad4(f.k)}`, 'webp']); } return ks.concat(REEL.needs ? REEL.needs(t) : []); }
function draw(t) {
  base(); g.globalAlpha = 1; g.filter = 'none'; g.fillStyle = '#000'; g.fillRect(0, 0, W, H);
  if (!(REEL.covered && REEL.covered(t))) { drawFace(t); if (REEL.behind) { REEL.behind(t); drawFront(t); } }
  REEL.front(t); drawCaps(t);
  document.getElementById('hud').textContent = `t=${t.toFixed(2)} ${faceKey(t).key}`;
}
async function seek(t) { USED = []; await Promise.all(needs(t).map(([k, e]) => want(k, e))); draw(t); trimCache(); return true; }
window.__motion = (t0, t1) => { let m = 3; for (const [a, b, k = 1] of REEL.fast || []) if (t1 >= a && t0 <= b) m = Math.max(m, 70 * k); for (const [t, kind] of REEL.events ? REEL.events() : []) if (t1 >= t && t0 <= t + 0.3) m = Math.max(m, 36); return m * (t1 - t0) * FPS * 2; };
window.__events = () => ({ T: DUR, times: REEL.times || {}, events: (REEL.events ? REEL.events() : []).map(([t, kind, note = '']) => ({ t: +t.toFixed(3), kind, note })).sort((a, b) => a.t - b.t) });
window.__seek = async t => { await seek(t); return true; };
function yapStart() {
  window.__ready = Promise.all([document.fonts.load('100px "AliHand"'), document.fonts.load('600 80px "SFP"'), document.fonts.load('700 80px "Helvetica Neue"'), loadStatic(REEL.statics || [])]).then(() => { setupCanvas(); buildCaps(); return seek(0); });
  const qs = new URLSearchParams(location.search);
  if (qs.has('t')) __ready.then(() => seek(parseFloat(qs.get('t')))); if (qs.has('hud')) document.getElementById('hud').style.display = 'block';
  if (qs.has('play')) __ready.then(() => { const t0 = performance.now(); let busy = false; (function loop() { if (!busy) { busy = true; seek(((performance.now() - t0) / 1000) % DUR).then(() => (busy = false)); } requestAnimationFrame(loop); })(); });
}
