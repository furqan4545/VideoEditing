// One take: his face -> fingertip -> Maya's kitchen -> empty label = Google's search box -> Shopify's real page -> a desk of real
// articles -> the question -> two calculators -> back into his fingertip. Every value is a function of t.
const { ease, clamp, lerp } = OM;
const T = window.TIMING, FC = T.face, TK = window.TRACK, BX = window.BOXT;
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const seg = (t, a, b) => clamp((t - a) / (b - a), 0, 1), E = (t, a, b, f = ease.cubicInOut) => f(seg(t, a, b));
const px = v => (Math.round(v * 100) / 100) + 'px';
const spring = (tau, kind = 'snappy', d = .5) => tau <= 0 ? 0 : OM.swiftSpring(tau, kind, { duration: d });
const nrm = s => s.toLowerCase().replace(/[^a-z0-9]/g, '');
function W(li, w, n = 0) { const h = T.words.filter(x => x.li === li && nrm(x.w) === nrm(w)); if (!h.length) throw new Error('no word ' + li + ' ' + w); return h[Math.min(n, h.length - 1)].t0; }
const EV = []; const ev = (k, t, x = {}) => EV.push({ k, t: +t.toFixed(3), ...x });
const FY = 880;
const hand = t => ({ x: 4.5 * Math.sin(t * .93 + .3) + 2.4 * Math.sin(t * 2.17 + 1.7), y: 4 * Math.sin(t * .71 + 2.2) + 2 * Math.sin(t * 1.83), r: .16 * Math.sin(t * .61 + .5) + .06 * Math.sin(t * 1.4 + 2) });

/* ---------- camera: init + moves {t0,t1,to:[cx,cy,z,r]}; zoom in log space, always a little push while it holds ---------- */
function cam(def, t) {
  const push = (c, tt) => [c.v[0], c.v[1], c.v[2] * Math.exp((c.p ?? .012) * Math.max(0, tt - c.t)), c.v[3] || 0];
  let cur = { v: def.init, t: def.t, p: def.p };
  for (const m of def.moves) {
    if (t < m.t0) break;
    const a = push(cur, m.t0), b = m.to.length > 3 ? m.to : [...m.to, 0];
    if (t < m.t1) {
      const u = seg(t, m.t0, m.t1), k = (m.e || ease.smoother)(u), z = Math.exp(lerp(Math.log(a[2]), Math.log(b[2]), k)) * (1 - (m.dip || 0) * Math.sin(Math.PI * k));
      const lr = Math.abs(Math.log(b[2] / a[2])); let w = k;
      if (lr > .12 && !m.dip) w = lerp(k, clamp((1 / a[2] - 1 / z) / (1 / a[2] - 1 / b[2])), m.foc ?? .8);
      return { cx: lerp(a[0], b[0], w), cy: lerp(a[1], b[1], w), z, r: lerp(a[3], b[3], k) };
    }
    cur = { v: b, t: m.t1, p: m.p };
  }
  const v = push(cur, t); return { cx: v[0], cy: v[1], z: v[2], r: v[3] };
}
function applyCam(el, c, t, h = 1) {
  const q = hand(t), r = c.r + q.r * h, hx = q.x * h, hy = q.y * h;
  el.style.transform = `translate(${540 + hx}px,${FY + hy}px) rotate(${r}deg) scale(${c.z}) translate(${-c.cx}px,${-c.cy}px)`;
  const R = r * Math.PI / 180, C = Math.cos(R), S = Math.sin(R);
  return { p: (x, y) => { const X = (x - c.cx) * c.z, Y = (y - c.cy) * c.z; return [540 + hx + X * C - Y * S, FY + hy + X * S + Y * C]; }, z: c.z, r };
}
/* ---------- a layer seen through a window that opens (or closes): r = {x,y,w,h} in frame px ---------- */
const FULL = { x: 0, y: 0, w: 1080, h: 1920 };
const mix = (a, b, k) => { const w = lerp(a.w, b.w, k), h = lerp(a.h, b.h, k), cx = lerp(a.x + a.w / 2, b.x + b.w / 2, k), cy = lerp(a.y + a.h / 2, b.y + b.h / 2, k); return { x: cx - w / 2, y: cy - h / 2, w, h }; };
function setWin(el, sh, r, rad, al = 1) {
  el.style.display = 'block'; el.style.opacity = al;
  if (r === FULL) { el.style.transform = 'none'; el.style.clipPath = 'none'; if (sh) sh.style.display = 'none'; return; }
  const s = Math.max(r.w / 1080, r.h / 1920), tx = r.x + r.w / 2 - 540 * s, ty = r.y + r.h / 2 - 960 * s;
  el.style.transform = `translate(${tx}px,${ty}px) scale(${s})`;
  el.style.clipPath = `inset(${px((r.y - ty) / s)} ${px(1080 - (r.x + r.w - tx) / s)} ${px(1920 - (r.y + r.h - ty) / s)} ${px((r.x - tx) / s)} round ${px(rad / s)})`;
  if (sh) { sh.style.display = 'block'; sh.style.opacity = al; Object.assign(sh.style, { left: px(r.x), top: px(r.y), width: px(r.w), height: px(r.h), borderRadius: px(rad) }); }
}
const frameSrc = (im, src, jobs) => { if (im.getAttribute('src') !== src) im.src = src; jobs.push(im.decode().catch(() => {})); };
const f4 = n => String(n).padStart(4, '0');

/* ================= times ================= */
const J1 = FC.h2.t - .03, J2 = FC.c2.t - .03, J3 = FC.c3.t - .03;
const M0 = W(2, 'clever') + .02, M1 = W(2, 'too') - .06, M2 = M1 + .78;                 // Maya's window pops, opens, is full
const tSoon = W(4, 'online') - .28, tBut = W(4, 'first') - .12;
const G0 = W(4, 'name') + .22, G1 = G0 + .42;                                           // empty label becomes Google's box
const ty0 = W(5, 'business') - .1, ty1 = W(5, 'generator') + .5, tEnter = W(5, 'into') + .22;
const W0 = W(6, 'free') + .10, W1 = W0 + .72;                                           // click on the result, the page opens
const tc0 = W(6, 'homemade') - .05, tc1 = W(6, 'cookies') + .42, tGen = W(6, 'gets') - .02;
const tPick = W(7, 'Cookies') - .05, tScroll = W(7, 'right') - .15, tReady = W(7, 'Ready');
const tSee = W(8, 'See'), tAl = W(8, 'was'), tMore = W(9, 'tool') - .55;
const tPpl = W(10, 'share') - .1, tLink = W(10, 'link'), tGo = W(10, 'Google') + .1, tDoc = tGo + 1.0;
const tOne = W(11, 'study'), tBars = W(11, 'this') + .1, tHalf = W(11, 'half'), tWhole = W(11, 'Shopifys');
const tQ = W(12, 'So') - .15, tAsk = W(12, 'what');
const tWed = W(13, 'wedding') - .12, tBud = W(13, 'budget') - .1, tWc = W(13, 'So') - .12;
const tMov = W(14, 'moving') - .12, tBox = W(14, 'boxes') - .1, tMc = W(14, 'So') - .12;
const Z0 = W(14, 'calculator') - .1, Z1 = FC.c1.t - .02, Z2 = Z1 + .72, tOut = W(15, 'early') + .30;

/* ================= his face ================= */
const NF = { h1: 124, h2: 108, c1: 115, c2: 116, c3: 50 };   // c3 stops before he blinks
const fi = (n, t) => clamp(Math.floor((t - FC[n].t + FC[n].inFrames) * 30) + 1, 1, NF[n]);
function fBase(n, t) {
  const u = t - FC[n].t, s = (n[0] === 'h' ? 1.035 : 1.045) + .012 * u + .012 * Math.sin(t * .9);
  return { s, tx: 540 - 540 * s, ty: 1000 - 1000 * s };
}
const fEyes = (n, t) => { const e = TK[n].eyes[fi(n, t) - 1], b = fBase(n, t); return { x: (e[0] + e[2]) / 2 * b.s + b.tx, y: (e[1] + e[3]) / 2 * b.s + b.ty, d: Math.hypot(e[2] - e[0], e[3] - e[1]) * b.s }; };
function fX(n, t, o, k) {                                       // o = the other take, k = 0 mine .. 1 its framing
  const b = fBase(n, t); if (!o || k <= 0) return b;
  const a = fEyes(n, t), c = fEyes(o, t), s = lerp(a.d, c.d, k) / a.d, X = lerp(a.x, c.x, k), Y = lerp(a.y, c.y, k);
  let S = Math.max(1, b.s * s); const e = TK[n].eyes[fi(n, t) - 1], ex = (e[0] + e[2]) / 2, ey = (e[1] + e[3]) / 2;
  return { s: S, tx: clamp(X - ex * S, 1080 - 1080 * S, 0), ty: clamp(Y - ey * S, 1920 - 1920 * S, 0) };
}
const SLOT = { h1: 'A', h2: 'B', c1: 'A', c2: 'B', c3: 'A' };
function seekFace(t, jobs) {
  const L = $('#F'), on = t < M2 + .05 || t > Z1 - .1; L.style.display = on ? 'block' : 'none'; $('#over').style.display = 'none'; $('#addr').style.display = 'none'; if (!on) return;
  const JS = [['h1', 'h2', J1], ['c1', 'c2', J2], ['c2', 'c3', J3]]; let cur = t < 20 ? (t < J1 ? 'h1' : 'h2') : (t < J2 ? 'c1' : t < J3 ? 'c2' : 'c3');
  const show = []; let J = JS.find(j => Math.abs(t - j[2]) < .34 && (t < 20) === (j[2] < 20));
  if (J) { const [a, b, tj] = J, k = E(t, tj - .34, tj + .34, ease.sineInOut), al = E(t, tj - .1, tj + .1, ease.smooth); show.push([a, 1, b, k]); show.push([b, al, a, 1 - k]); } else show.push([cur, 1, null, 0]);
  $('#fA').style.display = $('#fB').style.display = 'none';
  show.forEach(([n, al, o, k], i) => {
    const el = $('#f' + SLOT[n]), x = fX(n, t, o, k), idx = f4(fi(n, t)); el.style.display = al > 0 ? 'block' : 'none'; el.style.opacity = al; el.style.zIndex = i + 1;
    el.style.transform = `translate(${x.tx}px,${x.ty}px) scale(${x.s})`; frameSrc(el.querySelector('.b'), `face/${n}/${idx}.jpg`, jobs);
    const c = el.querySelector('.c'); if (SLOT[n] === 'A') $('#shopcard').style.display = n === 'h1' ? 'block' : 'none';
    if (n === 'h1') { c.style.display = 'block'; frameSrc(c, `face/h1_cut/${idx}.webp`, jobs); } else c.style.display = 'none';
    if (n === 'c2') { const ov = $('#ovc'); $('#over').style.display = 'block'; $('#over').style.opacity = al; ov.style.transform = el.style.transform; frameSrc(ov, `face/c2_cut/${idx}.webp`, jobs); }
  });
  // the real Shopify list keeps scrolling behind his head
  const sc = $('#shopcard'), kp = spring(t + .22, 'snappy', .6); sc.style.transform = `translateY(${px(60 * (1 - kp))}) scale(${.96 + .04 * kp}) rotate(${.5 * Math.sin(t * .8)}deg)`;
  const P = 85, off = 36 + 150 * t + 90 * (1 - Math.exp(-t * 3)); ROWS.forEach((r, i) => { const n = ROWS.length, y = ((i * P - off) % (n * P) + n * P) % (n * P) - P; r.style.transform = `translateY(${px(y)})`; });
  // closing line two: people arrive at your website
  if (t > J2 && t < T.dur + 1) {
    const ad = $('#addr'), a0 = W(15, 'they') + .02, k = spring(t - a0, 'bouncy', .5), m = E(t, J3 - .05, J3 + .33), done = E(t, tFol, tFol + .16, ease.cubicOut), pr = t > tFol ? Math.exp(-(t - tFol) * 9) * Math.cos((t - tFol) * 26) : 0;
    ad.style.display = t >= a0 ? 'block' : 'none'; const w = lerp(620, 400, m);
    ad.style.width = px(w); ad.style.transform = `translate(${px(-w / 2)},${px(-30 * (1 - k))}) scale(${(.9 + .1 * k) * (1 - .07 * pr)})`; ad.style.opacity = clamp((t - a0) / .1);
    const mc = (a, b, k) => `rgb(${a.map((v, i) => Math.round(lerp(v, b[i], k))).join(',')})`, m2 = E(t, J3, J3 + .16); ad.style.background = done > 0 ? mc([24, 119, 242], [238, 240, 242], done) : mc([255, 255, 255], [24, 119, 242], m2); ad.style.color = done > .5 || m2 < .5 ? '#111' : '#fff';
    const o = [1 - E(t, J3 - .04, J3 + .06), E(t, J3 + .07, J3 + .17) * (1 - done), done]; $$('#addr div').forEach((d, i) => d.style.opacity = o[i]);
  }
}
const tFol = W(16, 'SEO') - .02;
let ROWS = [];

/* ================= Maya's column ================= */
const MC = {
  t: M0, init: [-55, 835, 1.07], p: .03, moves: [
    { t0: W(3, 'She') - .1, t1: W(3, 'cookies') + .35, to: [10, 2250, 1.16], p: .02 },
    { t0: W(3, 'and') - .05, t1: W(3, 'sell') + .2, to: [-90, 3800, 1.13], p: .012 },
  ],
};
const F0 = [1120, 1508], FA = 10.8;                                      // the empty label on the box front (clip px, frame 1)
const boxN = t => clamp(Math.floor((t - 7.7) * 30) + 1, 1, 228);
function boxAt(t, x, y) { const m = BX[boxN(t) - 1], g = BX[Math.min(227, boxN(t))], u = clamp((t - 7.7) * 30 - Math.floor((t - 7.7) * 30)); const f = q => [q[0] * x + q[1] * y + q[2], q[3] * x + q[4] * y + q[5]]; const a = f(m), b = f(g); return [lerp(a[0], b[0], 0) - 1170, lerp(a[1], b[1], 0) + 2840]; }
let VM = null, VL = null;
function seekMaya(t, jobs) {
  const el = $('#M'), on = t >= M0 && t < G1 + .02; if (!on) { el.style.display = 'none'; $('#shM').style.display = 'none'; return; }
  // window: pops out at his fingertip, then opens
  if (t < M2) {
    const tip = TK.h2.tip[fi('h2', t) - 1], b = fBase('h2', t), X = tip[0] * b.s + b.tx, Y = tip[1] * b.s + b.ty, k = spring(t - M0, 'bouncy', .55), w = 236 * (.3 + .7 * k), h = 372 * (.3 + .7 * k);
    const r0 = { x: clamp(X + 8, 236, 400) - w / 2, y: Y - 26 - h, w, h }, o = E(t, M1, M2, ease.cubicInOut); setWin(el, $('#shM'), o >= 1 ? FULL : mix(r0, FULL, o), lerp(30, 0, o * o), clamp((t - M0) / .08));
  } else setWin(el, $('#shM'), FULL, 0);
  let c = cam(MC, t); const L = boxAt(t, ...F0), a0 = tBut + .15, a1 = G0 + .30;
  if (t > a0) { const k1 = E(t, a0, a0 + 1.0, ease.smoother), k2 = E(t, G0 - .55, a1, ease.smoother), z = Math.exp(lerp(Math.log(c.z), Math.log(.98), k1)); const z2 = Math.exp(lerp(Math.log(z), Math.log(1.125), k2));
    c = { cx: lerp(c.cx, L[0] - 20 * (1 - k2), k1), cy: lerp(c.cy, L[1] + lerp(-40, 60 / 1.125, k2), k1), z: z2, r: -FA * (.35 * k1 + .65 * k2) * 1 }; }
  VM = applyCam($('#Mc'), c, t, 1 - E(t, G0 - .4, G0 - .1));
  frameSrc($('#v1'), `clips/face/${f4(clamp(Math.floor((t - M0) * 30) + 1, 1, 192))}.jpg`, jobs); frameSrc($('#v2'), `clips/sift/${f4(clamp(Math.floor((t - 5.6) * 30) + 1, 1, 192))}.jpg`, jobs); frameSrc($('#v3'), `clips/box/${f4(boxN(t))}.jpg`, jobs);
  $('#v1').style.display = c.cy < 2600 ? 'block' : 'none';
  // the store she will need one day: it floats up, then drops away
  const g = $('#ghost'), gk = spring(t - tSoon, 'bouncy', .6), gd = Math.max(0, t - tBut), gx = -290, gy = 3150;
  g.style.display = t > tSoon && gd < 1 ? 'block' : 'none'; g.style.opacity = clamp((t - tSoon) / .12); g.style.left = px(gx); g.style.top = px(gy);
  g.style.transform = `translateY(${px(120 * (1 - gk) + 8 * Math.sin(t * 2.2) + 2600 * gd * gd - 260 * gd * Math.exp(-gd * 5))}) rotate(${-3 + 38 * gd * gd}deg) scale(${.86 + .14 * gk})`;
  // the empty label
  const f = $('#fld'), fk = spring(t - tBut - .6, 'snappy', .5); f.style.display = t > tBut + .6 ? 'block' : 'none'; f.style.left = px(L[0]); f.style.top = px(L[1]); f.style.opacity = clamp((t - tBut - .6) / .12);
  f.style.transform = `rotate(${FA}deg) scale(${.9 + .1 * fk})`; f.querySelector('i').style.opacity = (t * 1.9 % 1) < .55 ? 1 : 0; f.querySelector('span').style.opacity = 1 - E(t, G0 - .1, G0 + .1);
  const pc = VM.p(L[0], L[1]); VL = { x: pc[0], y: pc[1], z: 800 * c.z / 500, r: VM.r + FA };
}

/* ================= Google ================= */
const Q = 'business name generator'; let QX = [];
function seekGoogle(t, jobs) {
  const el = $('#G'), on = t >= G0 && t < W1 + .02; el.style.display = on ? 'block' : 'none'; if (!on) return;
  el.style.opacity = E(t, G0, G1, ease.smooth);
  const up = E(t, tEnter, tEnter + 1.35, ease.smoother), hd = E(t, tEnter, tEnter + .62, ease.cubicInOut);
  const own = { x: 540, y: lerp(820, 236, hd), z: 1.8 * (1 + .02 * E(t, G1, tEnter, ease.linear)), r: 0 }, kb = E(t, G0 + .1, G0 + .55, ease.smooth), q = VL && kb < 1 ? { x: lerp(VL.x, own.x, kb), y: lerp(VL.y, own.y, kb), z: lerp(VL.z, own.z, kb), r: lerp(VL.r, own.r, kb) } : own;
  const hm = $('#home'), hh = hand(t), hk = E(t, G1, G1 + .5); hm.style.transform = `translate(${q.x + hh.x * hk * .6}px,${q.y + hh.y * hk * .6}px) rotate(${q.r}deg) scale(${q.z}) translate(-270px,-402px)`;
  const n = clamp(Math.floor(lerp(0, Q.length + .99, seg(t, ty0, ty1))), 0, Q.length), x = QX[n];
  $('#gstrip').style.width = px(x - 62); $('#gcover').style.display = 'block'; const car = $('#gcar'); car.style.left = px(x + 1); car.style.opacity = t < tEnter && ((t > ty0 && t < ty1) || (t * 1.9 % 1) < .55) ? 1 : 0;
  const dd = E(t, ty0 + .42, ty0 + .62, ease.cubicOut) * (1 - E(t, tEnter - .02, tEnter + .14, ease.cubicOut)), g1 = $('#g1'); g1.style.display = dd > 0 ? 'block' : 'none'; g1.style.clipPath = `inset(370px 8px ${px(960 - lerp(429, 822, dd))} 8px round 24px)`; g1.style.opacity = clamp(dd * 4);
  const sy = lerp(1920, -166, up), hb = clamp(lerp(1920, 332, E(t, tEnter, tEnter + .62, ease.cubicInOut)), 332, 1920);
  $('#serp').style.transform = `translateY(${px(sy)})`; $('#serp').style.display = t > tEnter ? 'block' : 'none'; $('#homeC').style.clipPath = `inset(0 0 ${px(1920 - hb)} 0)`; $('#hline').style.top = px(hb - 2); $('#hline').style.opacity = hd;
  const zz = 1 + .035 * E(t, W0 - .2, W1); el.style.transform = `scale(${zz})`; el.style.transformOrigin = '540px 800px';
  const m = $('#smk'); m.style.left = '98px'; m.style.top = px(20 + 2262 * .425 - 34); m.style.width = '726px'; m.style.height = '52px'; m.style.transform = `scaleX(${E(t, W(6, 'Shopifys') - .05, W(6, 'Shopifys') + .4, ease.cubicOut)})`;
}

/* ================= the desk ================= */
const CARD = { tuts: [-735, 60, -2.2, 625], themeisle: [735, 20, 2, 513], wpshout: [-725, 800, 1.6, 728], flink: [745, 680, -1.8, 810], gdocs: [0, -1560, .8, 737], found: [720, -1600, -.8, 895] };
const LINK = { tuts: [37, 134, 374, 27], themeisle: [91, 33, 349, 34], wpshout: [38, 37, 300, 24], flink: [97, 324, 187, 23] };
const stopX = [2570, 3060], rowY = [-2180, -1400, -620];
const zc = 1080 / 370 * 1.045, cY = r => rowY[r] + 329 - 80 / zc;
const WC = {
  t: W0, init: [270, 330, 1.74], p: .01, moves: [
    { t0: tGen + .05, t1: tGen + 1.0, to: [270, 640, 1.72], p: .02 },
    { t0: W(7, 'She') - .1, t1: W(7, 'Sunday') + .35, to: [268, 772, 1.86], p: .012 },
    { t0: tScroll, t1: tReady - .55, to: [268, 1432, 1.86], p: .02 },
    { t0: tSee - .05, t1: tSee + 1.25, to: [352, 1112, 1.2], p: .006 },
    { t0: tMore, t1: tMore + 1.45, to: [278, 925, .73], p: .015 },
    { t0: tPpl + .35, t1: tLink - .02, to: [-465, 420, 1.66, 2], p: .02 },
    { t0: tLink + .62, t1: tLink + 1.55, to: [275, 860, .5], p: .012 },
    { t0: tGo + .5, t1: tGo + 1.5, to: [268, -1160, 1.66, -.8], p: .015 },
    { t0: tOne - .62, t1: tOne + .3, to: [990, -1145, 1.7, .8], p: .015, dip: .16 },
    { t0: tBars - .1, t1: tBars + .85, to: [1800, -1080, 1], p: .012, dip: .06 },
    { t0: tQ - .35, t1: tQ + .7, to: [3000, -1080, 1], p: .012, dip: .12 },
    { t0: tBud, t1: tBud + .9, to: [2985, -1072, 1.045, -.5], p: .03 },
    { t0: tWc, t1: tWc + .95, to: [stopX[0] + 185, cY(1), zc], p: .006 },
    { t0: tMov - .95, t1: tMov + .25, to: [3000, -345, 1], p: .012, foc: .55 },
    { t0: tBox, t1: tBox + .9, to: [2982, -330, 1.045, .5], p: .03 },
    { t0: tMc, t1: tMc + .95, to: [stopX[0] + 185, cY(2), zc], p: .006 },
    { t0: Z0, t1: Z1 + .1, to: [3000, -1179, .74], p: .01 },
  ],
};
let VW = null;
const pageB = (bg, name, blank) => `<div class="pg"><div style="position:absolute;left:0;top:0;width:540px;height:78px;text-align:center;font:700 27px/78px 'SF Pro Display','Helvetica Neue',sans-serif;letter-spacing:-.5px">${blank ? '<span style="display:inline-block;width:210px;height:26px;border-radius:13px;background:#e3e5e8;vertical-align:middle"></span>' : name}</div>
  <img src="img/ck1.jpg" style="position:absolute;left:0;top:78px;width:540px;height:440px;object-fit:cover">
  <div style="position:absolute;left:34px;top:542px;font:700 34px/1.1 'SF Pro Display','Helvetica Neue',sans-serif;letter-spacing:-.9px">Fresh every Sunday</div>
  <img src="img/ck2.jpg" style="position:absolute;left:34px;top:604px;width:226px;height:206px;object-fit:cover;border-radius:14px"><img src="img/ck3.jpg" style="position:absolute;left:280px;top:604px;width:226px;height:206px;object-fit:cover;border-radius:14px">
  <div style="position:absolute;left:34px;top:842px;width:472px;height:66px;border-radius:14px;background:#111;color:#fff;text-align:center;font:600 24px/66px 'SF Pro Display','Helvetica Neue',sans-serif">Add to cart</div></div>`;
const WED = [['Venue', 8000], ['Food', 5600], ['Photos', 2400], ['Dress and suit', 2000], ['Flowers', 2000]], BXS = [['Small', [10, 18, 27]], ['Medium', [7, 12, 18]], ['Large', [3, 6, 9]]];
function build() {
  // rows for the hook and for the tool's own list: the real rows of the capture
  const ls = $('#shopcard .ls'), k = 820 / 540; for (let i = 0; i < 12; i++) { const d = document.createElement('div'); d.className = 'rw'; d.style.backgroundPosition = `0 ${px(-(423.5 + 56 * i) * k)}`; d.style.height = '82px'; ls.appendChild(d); ROWS.push(d); }
  const cv = document.createElement('canvas').getContext('2d'); cv.font = '16px Arial'; QX = [...Array(Q.length + 1)].map((_, i) => 68 + cv.measureText(Q.slice(0, i)).width * 181 / cv.measureText(Q).width);
  $('#ghost').innerHTML = pageB('', '', true);
  // cards
  for (const n in CARD) { const [x, y, r] = CARD[n], e = $('#c_' + n); Object.assign(e.style, { left: px(x), top: px(y), width: '540px', height: CARD[n][3] + 'px' });
    const add = (rc, id) => { const m = document.createElement('div'); m.className = 'mk'; Object.assign(m.style, { left: px(rc[0] - 4), top: px(rc[1] - 2), width: px(rc[2] + 8), height: px(rc[3] + 4) }); e.appendChild(m); e['mk' + id] = m; };
    if (LINK[n]) add(LINK[n], 0); if (n === 'gdocs') add([16, 359, 500, 21], 0); if (n === 'found') add([30, 410, 467, 23], 0); }
  // Shopify's page
  const S = $('#S'), X = 280;
  S.innerHTML = `<div id="Sb" style="position:absolute;left:${-X}px;top:-420px;width:${540 + 2 * X}px;height:2700px;overflow:hidden;box-shadow:0 26px 60px rgba(40,30,20,.26),0 4px 12px rgba(40,30,20,.16)">
    <div style="position:absolute;left:0;top:0;width:100%;height:421px;background:#fff"></div>
    <img src="img/shop_l.png" style="position:absolute;left:0;top:420px;width:${X + 1}px;height:1760px"><img src="img/shop_r.png" style="position:absolute;left:${X + 539}px;top:420px;width:${X + 1}px;height:1760px">
    <div style="position:absolute;left:0;top:2179px;width:100%;height:560px;background:#000"></div>
    <img src="img/shop.jpg" style="position:absolute;left:${X}px;top:420px;width:540px;height:1760px">
    <div id="Scov" style="position:absolute;left:0;top:${420 + 421}px;width:100%;height:700px;background:#fff"></div><div id="Srows" style="position:absolute;left:${X}px;top:420px"></div>
    <div id="Spre" style="position:absolute;left:0;top:0;width:100%;height:2700px"><div style="position:absolute;left:0;top:0;width:100%;height:2700px;background:#fff"></div>
      <img id="pre0" src="img/shop_pre0.jpg" style="position:absolute;left:${X}px;top:${420 - 59}px;width:540px;height:960px"><img id="pre1" src="img/shop_pre1.jpg" style="position:absolute;left:${X}px;top:${420 - 59}px;width:540px;height:960px">
      <div id="ptc" style="position:absolute;top:${420 - 59 + 371}px;height:21px;background:#fff"></div><div class="caret" id="pcar" style="top:${420 - 59 + 373}px;height:18px"></div></div>
    <div class="mk" id="nmk" style="left:${X + 28}px;top:${420 + 774}px;width:162px;height:25px"></div>
    <div id="rul" style="position:absolute;left:${X + 16}px;top:${420 + 1472}px;width:338px;height:7px;border-radius:4px;background:#ffd60a;transform-origin:0 50%"></div></div>`;
  for (let i = 0; i < 12; i++) { const d = document.createElement('div'); d.className = 'row'; d.style.top = px(422 + 56 * i); d.style.backgroundPosition = `0 ${px(-(422 + 56 * i))}`; $('#Srows').appendChild(d); }
  // link lines: from every highlighted link into the top of Shopify's page
  const NS = 'http://www.w3.org/2000/svg', sv = $('#lk');
  Object.keys(LINK).forEach((n, i) => { const [cx, cy] = CARD[n], l = LINK[n], left = cx < 0, x0 = cx + (left ? l[0] + l[2] + 6 : l[0] - 8), y0 = cy + l[1] + 14, x1 = left ? -8 : 548, y1 = 300 + i * 130, p = document.createElementNS(NS, 'path');
    p.setAttribute('d', `M${x0} ${y0} C${lerp(x0, x1, .55)} ${y0 - 40} ${lerp(x0, x1, .5)} ${y1} ${x1} ${y1}`); p.setAttribute('fill', 'none'); p.setAttribute('stroke', '#1f6bff'); p.setAttribute('stroke-width', 11); p.setAttribute('stroke-linecap', 'round'); sv.appendChild(p); p.L = p.getTotalLength(); p.n = n; const d = document.createElementNS(NS, 'circle'); d.setAttribute('r', 17); d.setAttribute('fill', '#1f6bff'); d.setAttribute('cx', x1); d.setAttribute('cy', y1); sv.appendChild(d); p.dot = d; });
  // bars: 765K visits a month for the blog, 400K for the tool
  $('#bars').innerHTML = `<div style="position:absolute;left:-470px;top:0;width:940px;height:8px;border-radius:4px;background:#1b1b1b"></div>
    <div id="b2o" style="position:absolute;left:55px;top:-760px;width:310px;height:760px;box-sizing:border-box;border:6px dashed rgba(20,20,20,.28);border-bottom:0;border-radius:18px 18px 0 0"></div>
    <div class="bar" id="b1" style="left:-365px;top:-397px;width:310px;height:397px;background:#7ab55c"><div style="position:absolute;left:0;right:0;bottom:26px;text-align:center;font:900 64px/1 TTS;color:#fff;letter-spacing:-1px">FREE</div></div><div class="bar" id="b2" style="left:55px;top:-760px;width:310px;height:760px;background:#000"><img src="img/bag.png" style="position:absolute;left:103px;bottom:26px;width:104px"></div>
    <div class="num" id="n1" style="left:-420px;width:420px;color:#3f7d22"></div><div class="num" id="n2" style="left:0;width:420px;color:#1b1b1b"></div>
    <div class="lab" style="left:-410px;width:400px;top:24px">the free name tool</div><div class="lab" style="left:10px;width:400px;top:24px">Shopify’s whole blog</div>
    <div class="lab" id="vm" style="left:-470px;width:940px;top:-985px;font-size:44px;font-weight:800">visits a month</div>`;
  // the question
  $('#q').innerHTML = [['What', 'does', 'my', 'customer'], ['need', '*right', '*before'], ['they', 'need', 'me?']].map(l => `<div style="margin-bottom:8px">${l.map(w => `<span class="w${w[0] === '*' ? ' hl' : ''}">${w.replace('*', '')}</span>`).join(' ')}</div>`).join('');
  // stops
  const st = (r, s, front, back, tag) => `<div class="stop" id="st${r}${s}" style="left:${stopX[s]}px;top:${rowY[r]}px"><div class="in"><div class="fc fr">${front}</div><div class="fc bk">${back}</div></div><div class="tag" style="left:50%;top:-50px;transform:translateX(-50%)">${tag}</div></div>`;
  const qm = '<div class="big" style="position:absolute;inset:0;background:#fff;color:#111;box-shadow:inset 0 0 0 5px #111;border-radius:30px">?</div>', you = '<div class="big" style="position:absolute;inset:0;background:#111;color:#fff;font-size:112px;letter-spacing:-3px">YOU</div>', ph = s => `<img src="img/${s}.jpg" style="width:370px;height:658px;object-fit:cover">`;
  const wed = `<div class="pg" id="pw"><img src="img/tie.jpg" style="position:absolute;left:0;top:0;width:540px;height:186px;object-fit:cover;object-position:50% 40%"><h1 style="top:206px">Wedding budget calculator</h1><div class="n" id="wn" style="top:252px"></div>
     <div style="position:absolute;left:50px;top:346px;width:440px;height:8px;border-radius:4px;background:#dfe5e1"></div><div id="wf" style="position:absolute;left:50px;top:346px;height:8px;border-radius:4px;background:#1c5b41"></div><div id="wk" style="position:absolute;top:328px;width:44px;height:44px;margin-left:-22px;border-radius:50%;background:#fff;box-shadow:0 2px 10px rgba(0,0,0,.3)"></div>
     ${WED.map((w, i) => `<div class="r" style="top:${386 + i * 40}px">${w[0]}<b id="wb${i}"></b><u style="background:#e9eeeb"></u><u id="wu${i}" style="background:${i === 2 ? '#1c5b41' : '#9dbcab'}"></u></div>`).join('')}
     <div class="cta" style="background:#1c5b41;color:#fff"><h2>Need a photographer?</h2><img src="img/bride.jpg" style="position:absolute;right:50px;top:150px;width:120px;height:150px;object-fit:cover;object-position:50% 22%;border-radius:14px"><div class="btn" id="wbtn" style="background:#fff;color:#1c5b41">See my photos</div></div></div>`;
  const mov = `<div class="pg" id="pm"><img src="img/moveh.jpg" style="position:absolute;left:0;top:0;width:540px;height:186px;object-fit:cover"><h1 style="top:206px">How many boxes do you need?</h1>
     <div style="position:absolute;left:50px;top:256px;width:440px;height:54px;border-radius:14px;background:#eceef0"></div><div id="mth" style="position:absolute;top:261px;width:140px;height:44px;border-radius:10px;background:#111"></div>${[1, 2, 3].map((b, i) => `<div class="mb" style="position:absolute;left:${50 + i * 146.7}px;top:256px;width:146.7px;text-align:center;font:600 19px/54px 'SF Pro Display','Helvetica Neue',sans-serif">${b} bedroom${i ? 's' : ''}</div>`).join('')}
     <div class="n" id="mn" style="top:334px;font-size:84px"></div><div style="position:absolute;left:${50 + 106}px;top:373px;font:600 30px/1 'SF Pro Display','Helvetica Neue',sans-serif;letter-spacing:-.6px">boxes</div>
     ${BXS.map((w, i) => `<div class="r" style="top:${442 + i * 46}px;height:38px">${w[0]}<b id="mbn${i}"></b><u style="background:#f3efe4"></u><u id="mu${i}" style="background:#f0b400"></u></div>`).join('')}
     <div class="cta" style="background:#f7c514;color:#14181b"><h2>Need movers?</h2><img src="img/movep.jpg" style="position:absolute;right:50px;top:150px;width:120px;height:150px;object-fit:cover;object-position:50% 80%;border-radius:14px"><div class="btn" id="mbtn" style="background:#14181b;color:#fff">Get a price</div></div></div>`;
  const shopC = `<img src="img/shop.jpg" style="position:absolute;left:0;top:0;width:370px">`;
  $('#stops').innerHTML = st(0, 0, '', shopC, 'first, a name') + st(0, 1, '', pageB('', 'Sunday Oven Cookies'), 'then, a store') + st(1, 0, qm, wed, 'first') + st(1, 1, you, ph('bride'), 'then') + st(2, 0, qm, mov, 'first') + st(2, 1, you, ph('movep'), 'then')
    + [0, 1, 2].map(r => `<svg class="arw" id="aw${r}" style="position:absolute;left:2948px;top:${rowY[r] + 290}px;overflow:visible" width="104" height="80"><path d="M6 40 H92 M62 10 L94 40 L62 70" fill="none" stroke="#111" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/></svg>`).join('');
  $('#fan').innerHTML = [['w1', 2580, -1700], ['bride', 2862, -1745], ['w2', 3138, -1700]].map((a, i) => `<div class="ph" id="ph${i}" style="left:${a[1]}px;top:${a[2]}px"><img src="img/${a[0]}.jpg" style="object-position:50% 25%"></div>`).join('');
  $('#mini').innerHTML = `<div class="mc" id="mc0" style="left:2690px;top:-1758px"><img src="img/shop.jpg" style="position:absolute;left:0;top:0;width:190px"></div><div class="mc" id="mc1" style="left:3120px;top:-1758px"><div style="position:absolute;left:0;top:0;transform-origin:0 0;transform:scale(.5135)">${pageB('', 'Sunday Oven Cookies')}</div></div>
    <svg id="mca" style="position:absolute;left:2948px;top:-1648px;overflow:visible" width="104" height="80"><path d="M6 40 H92 M62 10 L94 40 L62 70" fill="none" stroke="#111" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  // cursors
  const mkc = (id, col, img, nm) => { const d = document.createElement('div'); d.className = 'cur'; d.id = id; d.innerHTML = `<svg width="46" height="56" viewBox="0 0 23 28"><path d="M2 2 L2 21.5 L7.2 16.8 L10.6 24.6 L14.4 23 L11 15.3 L18 15.3 Z" fill="${col}" stroke="#fff" stroke-width="2" stroke-linejoin="round"/></svg><div class="nm" style="background:${col}"><img src="img/${img}.jpg">${nm}</div>`; $('#stage').appendChild(d); return d; };
  CUR.maya = mkc('kMaya', '#ff3d7f', 'maya', 'Maya');
  [['#1f6bff', 'av2', 'clothing brand'], ['#0f9d58', 'av1', 'coffee shop'], ['#7a4b2a', 'av4', 'home decor'], ['#e8590c', 'av3', 'gift shop'], ['#0b7285', 'av5', 'hair care'], ['#c2255c', 'av6', 'vintage clothes']].forEach((a, i) => CUR['p' + i] = mkc('kp' + i, ...a));
  const rg = document.createElement('div'); rg.className = 'ring'; rg.id = 'ring'; $('#stage').appendChild(rg);
}
const CUR = {};

function seekDesk(t, jobs) {
  const el = $('#W'), on = t >= W0 && t < tOut + .3; if (!on) { el.style.display = 'none'; $('#shW').style.display = 'none'; return; }
  if (t < W1) { const o = E(t, W0, W1, ease.cubicInOut); setWin(el, $('#shW'), mix({ x: 76, y: 728, w: 928, h: 184 }, FULL, o), lerp(26, 0, o * o), clamp((t - W0) / .1)); }
  else if (t >= Z1) { const tip = TK.c1.tip[fi('c1', t) - 1], b = fBase('c1', t), X = tip[0] * b.s + b.tx, Y = tip[1] * b.s + b.ty, w = 268, h = 420, r0 = { x: clamp(X - 20, 760, 846) - w / 2, y: Math.min(Y - 30, 1190) - h, w, h }, o = E(t, Z1, Z2, ease.cubicInOut), q = spring(t - tOut, 'snappy', .3);
    const r = mix(FULL, r0, o), s = 1 - .7 * q; setWin(el, $('#shW'), { x: r.x + r.w * (1 - s) / 2, y: r.y + r.h * (1 - s), w: r.w * s, h: r.h * s }, lerp(0, 34, Math.min(1, o * 1.6)), 1 - clamp((t - tOut) / .16)); if (t > tOut + .2) { el.style.display = 'none'; $('#shW').style.display = 'none'; } }
  else setWin(el, $('#shW'), FULL, 0);
  VW = applyCam($('#Wc'), cam(WC, t), t, clamp(1.2 - E(t, tWc, tWc + .9) * .7));
  const near = t < tQ + 1.2; $('#stops').style.display = t > tQ - .6 ? 'block' : 'none'; for (const id of ['#S', '#lk', '#bars']) $(id).style.display = near ? 'block' : 'none'; for (const n in CARD) $('#c_' + n).style.display = near && t > tMore ? 'block' : 'none';
  if (near) seekShop(t);
  if (t > tMore && near) seekWeb(t);
  if (t > tQ - .6) seekStops(t);
}
function seekShop(t) {
  const post = E(t, tGen + .06, tGen + .32, ease.smooth), pre = $('#Spre'); pre.style.display = post < 1 ? 'block' : 'none'; pre.style.opacity = 1 - post;
  if (post < 1) {
    $('#pre1').style.opacity = t >= tc0 - .12 ? 1 : 0; const n = clamp(Math.floor(lerp(0, 16.99, seg(t, tc0, tc1))), 0, 16), x = 280 + 32 + n * 145.5 / 16, c = $('#ptc'); c.style.display = t >= tc0 - .12 ? 'block' : 'none'; c.style.left = px(x); c.style.width = px(280 + 182 - x);
    const k = $('#pcar'); k.style.left = px(x + 1); k.style.opacity = t > W1 && t < tGen && ((t > tc0 && t < tc1) || (t * 1.9 % 1) < .55) ? 1 : 0;
  }
  const r0 = tGen + .26, all = t > r0 + 1.5; $('#Scov').style.display = all ? 'none' : 'block'; $('#Srows').style.display = all ? 'none' : 'block';
  if (!all) [...$('#Srows').children].forEach((r, i) => { const k = spring(t - r0 - i * .075, 'snappy', .42); r.style.opacity = clamp((t - r0 - i * .075) / .1); r.style.transform = `translateY(${px(26 * (1 - k))}) scale(${.96 + .04 * k})`; });
  $('#nmk').style.transform = `scaleX(${E(t, W(7, 'Sunday') - .02, W(7, 'Cookies') + .15, ease.sineInOut)})`; $('#rul').style.transform = `scaleX(${E(t, tReady, tReady + .85, ease.sineInOut)})`;
  // the page becomes a sheet on the desk when the camera pulls out
  const b = E(t, tMore + .1, tMore + 1.05, ease.cubicInOut), i = 280 * b; $('#Sb').style.clipPath = b > 0 ? `inset(${px(420 * b)} ${px(i)} ${px((2700 - 2180) * b)} ${px(i)} round ${px(24 * b)})` : 'none';
}
function seekWeb(t) {
  let i = 0; for (const n in LINK) { const e = $('#c_' + n), [x, y, r] = CARD[n], k = spring(t - tPpl - i * .13, 'smooth', .75), dx = (x < 0 ? -1 : 1) * 900 * (1 - k); e.style.transform = `translate(${px(dx)},${px(120 * (1 - k))}) rotate(${r + (x < 0 ? -9 : 9) * (1 - k)}deg)`; e.style.opacity = clamp((t - tPpl - i * .13) / .1);
    const m0 = n === 'tuts' ? tLink - .02 : tLink + .85 + i * .1; e.mk0.style.transform = `scaleX(${E(t, m0, m0 + .4, ease.cubicOut)})`; i++; }
  $('#c_gdocs').style.transform = `rotate(${CARD.gdocs[2]}deg)`; $('#c_found').style.transform = `rotate(${CARD.found[2]}deg)`;
  $('#c_gdocs').mk0.style.transform = `scaleX(${E(t, W(10, 'when') + .1, W(10, 'show') + .25, ease.sineInOut)})`; $('#c_found').mk0.style.transform = `scaleX(${E(t, tOne + .12, tBars + .1, ease.sineInOut)})`;
  $$('#lk path').forEach((p, j) => { const a = tLink + (j ? .95 + j * .14 : .45), k = E(t, a, a + .6, ease.cubicInOut); p.style.strokeDasharray = `${p.L} ${p.L + 50}`; p.style.strokeDashoffset = p.L * (1 - k); p.style.opacity = k > 0 ? 1 : 0; const q = spring(t - a - .52, 'bouncy', .4); p.dot.setAttribute('r', Math.max(0, 17 * q)); });
  // bars
  const k1 = E(t, tBars + .45, tHalf + .15, ease.cubicOut), k2 = E(t, tWhole - .15, tWhole + 1.0, ease.cubicOut), bo = E(t, tBars + .2, tBars + .6), h1 = 397 * k1, h2 = 760 * k2;
  $('#b1').style.transform = `scaleY(${Math.max(.001, k1)})`; $('#b2').style.transform = `scaleY(${Math.max(.001, k2)})`; $('#b2o').style.opacity = bo * (1 - .0 * k2);
  const n1 = $('#n1'), n2 = $('#n2'); n1.textContent = Math.round(400 * k1) + 'K'; n2.textContent = Math.round(765 * k2) + 'K'; n1.style.top = px(-h1 - 112); n2.style.top = px(-h2 - 112); n1.style.opacity = clamp(k1 * 6); n2.style.opacity = clamp(k2 * 6);
  $('#vm').style.opacity = bo;
}
function seekStops(t) {
  // Shopify's own pair as the reminder, then three wedding photos fan out
  const mo = E(t, tAsk - .3, tAsk - .02, ease.cubicOut); ['#mc0', '#mca', '#mc1'].forEach((id, i) => { const a = W(12, 'how') + .32 + i * .16, k = spring(t - a, 'bouncy', .5), e = $(id); e.style.display = t > a && mo < 1 ? 'block' : 'none'; e.style.opacity = clamp((t - a) / .08) * (1 - mo); e.style.transform = `translateY(${px(60 * (1 - k) - 60 * mo + 5 * Math.sin(t * 2.4 + i))}) rotate(${[-3, 0, 3][i] * k}deg) scale(${.9 + .1 * k})`; });
  [0, 1, 2].forEach(i => { const a = tWed + .28 + i * .13, k = spring(t - a, 'bouncy', .6), o = E(t, tWc + .1, tWc + .5), e = $('#ph' + i), X = 3120 + 60 - [2580, 2862, 3138][i], Y = 420; e.style.display = t > a && o < 1 ? 'block' : 'none'; e.style.opacity = clamp((t - a) / .07) * (1 - o); e.style.transform = `translate(${px(X * (1 - k))},${px(Y * (1 - k) + 7 * Math.sin(t * 2 + i * 1.7))}) rotate(${[-7, 2, 7][i] * k + 1.2 * Math.sin(t * 1.7 + i)}deg) scale(${.5 + .5 * k})`; });
  const ws = $$('#q span'), wt = [[12, 'what'], [12, 'does'], [12, 'my'], [12, 'customer'], [12, 'need'], [12, 'right'], [12, 'before'], [12, 'they'], [12, 'need', 1], [12, 'me']], out = E(t, tWed - .1, tWed + .2);
  $('#q').style.display = out < 1 ? 'block' : 'none'; $('#q').style.opacity = 1 - out;
  ws.forEach((w, i) => { const a = W(...wt[i]) - .05, k = spring(t - a, 'bouncy', .42); w.style.opacity = clamp((t - a) / .07); w.style.transform = `translateY(${px(26 * (1 - k))}) scale(${.9 + .1 * k})`; if (w.classList.contains('hl')) w.style.setProperty('--m', E(t, a + .05, a + .3, ease.cubicOut)); });
  const pop = (id, a) => { const e = $(id), k = spring(t - a, 'bouncy', .55); e.style.opacity = clamp((t - a) / .08); e.style.transform = `translateY(${px(90 * (1 - k))}) scale(${.9 + .1 * k})`; return e; };
  const flip = (id, a) => { const k = spring(t - a, 'snappy', .62); $(id + ' .in').style.transform = `rotateY(${180 * k}deg) scale(${1 + .06 * Math.sin(Math.PI * clamp(k))})`; };
  const back = t > Z0 - .05; for (const s of [0, 1]) { const e = $('#st0' + s); e.style.display = back ? 'block' : 'none'; $('#st0' + s + ' .in').style.transform = 'rotateY(180deg)'; } $('#aw0').style.display = back ? 'block' : 'none';
  pop('#st11', W(12, 'do') - .1); pop('#st10', W(12, 'your') - .15); const r2 = tMov - 1.0; for (const s of ['#st20', '#st21', '#aw2']) { $(s).style.display = t > r2 ? 'block' : 'none'; } if (t > r2) { pop('#st21', r2 + .25); pop('#st20', r2 + .4); } const w = $('#aw1'); w.style.opacity = E(t, W(12, 'your') + .1, W(12, 'your') + .3); w.style.transform = `translateX(${px(6 * Math.sin(t * 5))})`; $('#aw2').style.transform = w.style.transform; $('#aw0').style.transform = w.style.transform;
  flip('#st11', tWed); flip('#st10', tBud); flip('#st21', tMov); flip('#st20', tBox);
  // first / then chips only once the pair is clear
  for (const [id, a] of [['#st10', tBud], ['#st11', tWed], ['#st20', tBox], ['#st21', tMov], ['#st00', 0], ['#st01', 0]]) { const e = $(id + ' .tag'), k = E(t, a + .15, a + .4); e.style.opacity = k * (1 - (id === '#st10' ? E(t, tWc + .1, tWc + .5) - E(t, tMov - .6, tMov - .2) : id === '#st20' ? E(t, tMc + .1, tMc + .5) - E(t, Z0 + .2, Z0 + .6) : 0)); }
  // wedding budget: the slider moves, every number follows
  const v = lerp(9000, 13000, E(t, tBud + .45, tWc + .2, ease.sineInOut)) + 7000 * E(t, tWc + .7, tWc + 2.3, ease.sineInOut), u = (v - 5000) / 25000; $('#wn').textContent = '$' + (Math.round(v / 100) * 100).toLocaleString('en-US'); $('#wf').style.width = px(440 * u); $('#wk').style.left = px(50 + 440 * u);
  WED.forEach((q, i) => { $('#wb' + i).textContent = '$' + (Math.round(q[1] * v / 20000 / 10) * 10).toLocaleString('en-US'); $('#wu' + i).style.transform = `scaleX(${q[1] / 8000 * v / 20000})`; });
  const pr = (id, a) => { const q = t > a ? Math.exp(-(t - a) * 8) * Math.sin(Math.min(1, (t - a) / .14) * Math.PI / 2) : 0; $(id).style.transform = `scale(${1 - .06 * q})`; };
  pr('#wbtn', tWb); pr('#mbtn', tMb);
  // boxes: one, two, three bedrooms
  const s1 = tBox + .75, s2 = tMc + 1.25, p = E(t, s1, s1 + .28) + E(t, s2, s2 + .28); $('#mth').style.left = px(53.3 + 146.7 * p); $$('.mb').forEach((b, i) => b.style.color = Math.abs(p - i) < .5 ? '#fff' : '#14181b');
  const at = a => p <= 1 ? lerp(a[0], a[1], p) : lerp(a[1], a[2], p - 1); $('#mn').textContent = Math.round(at([20, 36, 54])); BXS.forEach((q, i) => { $('#mbn' + i).textContent = Math.round(at(q[1])); $('#mu' + i).style.transform = `scaleX(${at(q[1]) / 27})`; });
}
const tWb = W(13, 'website') + .02, tMb = W(14, 'calculator') - .22;

/* ================= cursors, token, arrows ================= */
let WAY = [];
function curveTo(list, t) { let i = 0; while (i < list.length - 1 && t >= list[i + 1].t) i++; const a = list[i], b = list[i + 1], pa = a.p(t); if (!b) return pa; const d = Math.min(b.d || .55, b.t - a.t), k = E(t, b.t - d, b.t, ease.cubicInOut), pb = b.p(t), arc = Math.sin(Math.PI * k) * (b.arc ?? 26); const L = Math.hypot(pb[0] - pa[0], pb[1] - pa[1]) || 1; return [lerp(pa[0], pb[0], k) + (pb[1] - pa[1]) / L * arc, lerp(pa[1], pb[1], k) - (pb[0] - pa[0]) / L * arc]; }
const CLK = [];
function placeCur(e, x, y, t, al = 1, s = 1) { const nm = e.querySelector('.nm'); if (al > 0 && !e.nw) { e.style.display = 'block'; e.nw = nm.offsetWidth; } if (e.nw) nm.style.transform = `translateX(${px(-(e.nw + 40) * E(x, 990 - (e.nw + 34) * s - 40, 990 - (e.nw + 34) * s + 40, ease.smooth))})`; e.style.display = al > 0 ? 'block' : 'none'; e.style.opacity = al; const pr = CLK.reduce((q, c) => t >= c && t < c + .3 ? Math.exp(-(t - c) * 12) : q, 0); e.style.transform = `translate(${px(x)},${px(y)}) scale(${s * (e === CUR.maya ? 1 - .14 * pr : 1)})`; }
function seekCursors(t) {
  for (const k in CUR) CUR[k].style.display = 'none'; $('#ring').style.display = 'none'; $('#tok').style.display = 'none';
  const a0 = W(3, 'Maya') - .12, a1 = tSee + .15;
  if (t > a0 && t < a1) { const [x, y] = curveTo(WAY, t), k = spring(t - a0, 'bouncy', .5); placeCur(CUR.maya, x, y + 40 * (1 - k), t, clamp((t - a0) / .1) * (1 - E(t, a1 - .3, a1)), .8 + .2 * k);
    const c = CLK.find(c => t >= c && t < c + .42); if (c != null) { const u = ease.cubicOut((t - c) / .42), r = 16 + 46 * u, g = $('#ring'); g.style.display = 'block'; Object.assign(g.style, { left: px(x - r + 4), top: px(y - r + 4), width: px(2 * r - 10), height: px(2 * r - 10), borderColor: '#ff3d7f', opacity: 1 - u }); } }
  // Maya walks from the name to the store
  if (t > tSee + .5 && t < tMore + .9 && VW) { const k = E(t, tAl - .05, W(8, 'when') + .25, ease.cubicInOut), q = pathAt(k), p = VW.p(q[0], q[1]), s = spring(t - tSee - .5, 'bouncy', .5) * (1 - E(t, tMore + .3, tMore + .85)); const e = $('#tok'); e.style.display = 'block'; e.style.left = px(p[0]); e.style.top = px(p[1]); e.style.transform = `scale(${s * (1 + .05 * Math.sin(k * 40))})`; }
  // more people like Maya
  const PP = [[60, 260, -300, 300], [455, 150, 1300, 100], [-160, 720, -420, 1100], [430, 640, 1420, 900], [40, 1090, -300, 1700], [380, 1010, 1380, 1500]];
  if (t > tMore + .2 && t < tPpl + .75 && VW) PP.forEach((q, i) => { const a = tMore + .45 + i * .17, k = E(t, a, a + .85, ease.cubicOut), p = VW.p(q[0], q[1]), out = E(t, tPpl + .1 + i * .03, tPpl + .5 + i * .03); if (k > 0) placeCur(CUR['p' + i], lerp(q[2], p[0] + 5 * Math.sin(t * 3 + i), k), lerp(q[3], p[1] + 5 * Math.cos(t * 2.6 + i * 2), k), t, clamp(k * 5) * (1 - out), .92); });
  // people arrive at your website, behind his head
  const b0 = W(15, 'already') - .15; if (t > b0 && t < T.dur + 1) { const C = [[230, 300, -260, 700, 0], [700, 330, 1300, 500, 1], [150, 470, -300, 1200, 3], [715, 480, 1400, 1100, 2]]; C.forEach((q, i) => { const a = b0 + i * .09, k = E(t, a, a + .55, ease.cubicOut), o = E(t, J3 - .05, J3 + .2); if (k > 0 && o < 1) placeCur(CUR['p' + q[4]], lerp(q[2], q[0], k) + 5 * Math.sin(t * 3 + i), lerp(q[3], q[1], k) + 5 * Math.cos(t * 2.7 + i), t, clamp(k * 5) * (1 - o), .86); });
    if (t > J3) { const k = E(t, J3 + .02, tFol - .02, ease.cubicInOut), e = CUR.maya; placeCur(e, lerp(1250, 600, k), lerp(760, 316, k), t, clamp(k * 6)); if (t >= tFol && t < tFol + .42) { const u = ease.cubicOut((t - tFol) / .42), r = 16 + 46 * u, g = $('#ring'); g.style.display = 'block'; Object.assign(g.style, { left: px(604 - r), top: px(320 - r), width: px(2 * r - 10), height: px(2 * r - 10), borderColor: '#ff3d7f', opacity: 1 - u }); } } }
}
// the path beside the page: from the name row round to the store heading (page units)
const PTH = [[528, 786], [690, 800], [716, 1120], [640, 1440], [372, 1450]];
function pathAt(u) { const n = 4, B = (a, b, c, d, e) => { const v = 1 - u; return v ** 4 * a + 4 * v ** 3 * u * b + 6 * v * v * u * u * c + 4 * v * u ** 3 * d + u ** 4 * e; }; return [B(...PTH.map(p => p[0])), B(...PTH.map(p => p[1]))]; }
const NS2 = 'http://www.w3.org/2000/svg'; const AR = [];
function buildArrows() {
  const sv = $('#ar'); const g = () => { const x = document.createElementNS(NS2, 'g'); x.style.filter = 'drop-shadow(0 3px 5px rgba(0,0,0,.3))'; sv.appendChild(x); return x; }, pt = (p, c, w) => { const e = document.createElementNS(NS2, 'path'); for (const [k, v] of [['fill', 'none'], ['stroke', c], ['stroke-width', w], ['stroke-linecap', 'round'], ['stroke-linejoin', 'round']]) e.setAttribute(k, v); p.appendChild(e); return e; };
  for (const a of ARW) { const q = g(); a.g = q; a.el = [pt(q, '#fff', 21), pt(q, '#fff', 21), pt(q, a.c || '#ff3b30', 11), pt(q, a.c || '#ff3b30', 11)]; }
  const q = g(); q.id = 'pthg'; PG = { g: q, el: [pt(q, '#fff', 20), pt(q, '#ff3d7f', 11)] };
}
let PG = null;
const ARW = [
  { t0: tReady + .12, t1: tSee - .05, to: () => VW.p(250, 1486), from: [250, 190], bend: .25 },
  { t0: tHalf - .25, t1: tWhole - .1, to: () => VW.p(1800 - 50, -730 - 410), from: [150, -170], bend: -.25 },
];
function seekArrows(t) {
  for (const a of ARW) { const on = t >= a.t0 && t < a.t1 + .15 && VW; a.g.style.display = on ? '' : 'none'; if (!on) continue;
    let [ex, ey] = a.to(), sx = ex + a.from[0], sy = ey + a.from[1]; const L = Math.hypot(ex - sx, ey - sy), nx = (ex - sx) / L, ny = (ey - sy) / L, b = a.bend * L; let cx = (sx + ex) / 2 - ny * b, cy = (sy + ey) / 2 + nx * b, dx = ex - cx, dy = ey - cy; const dl = Math.hypot(dx, dy); dx /= dl; dy /= dl;
    const u = t - a.t0 - .4, o = u > 0 ? 10 * Math.sin(u * 2 * Math.PI * 1.6) * Math.exp(-u * 2.2) : 0; ex += dx * o; ey += dy * o; sx += dx * o; sy += dy * o;
    const H = 38, A = .58, hp = s => [ex - H * (dx * Math.cos(s * A) - dy * Math.sin(s * A)), ey - H * (dx * Math.sin(s * A) + dy * Math.cos(s * A))], [h1, h2] = [hp(1), hp(-1)], shaft = `M${sx} ${sy} Q${cx} ${cy} ${ex} ${ey}`, head = `M${h1} L${ex} ${ey} L${h2}`, p1 = E(t, a.t0, a.t0 + .3, ease.cubicOut), p2 = E(t, a.t0 + .24, a.t0 + .38, ease.cubicOut);
    for (const [e, d, p] of [[a.el[0], shaft, p1], [a.el[1], head, p2], [a.el[2], shaft, p1], [a.el[3], head, p2]]) { e.setAttribute('d', d); const l = e.getTotalLength(); e.style.strokeDasharray = `${l} ${l + 60}`; e.style.strokeDashoffset = l * (1 - p); e.style.opacity = p > 0 ? 1 : 0; } a.g.style.opacity = 1 - seg(t, a.t1, a.t1 + .15); }
  const on = t > W(8, 'helped') - .1 && t < tMore + .8 && VW; PG.g.style.display = on ? '' : 'none'; if (on) { const k = E(t, W(8, 'helped') - .1, tAl + .1, ease.cubicInOut), n = 60; let d = ''; for (let i = 0; i <= n; i++) { const p = VW.p(...pathAt(k * i / n)); d += (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1); } PG.el.forEach(e => e.setAttribute('d', d)); PG.g.style.opacity = 1 - E(t, tMore + .3, tMore + .75); }
}
/* chips on the page: the name, the store */
function buildChips() { for (const [id, tx, bg] of [['ch1', 'the name', '#ffd60a'], ['ch2', 'the store', '#3ee070']]) { const d = document.createElement('div'); d.className = 'tag'; d.id = id; d.style.background = bg; d.style.zIndex = 58; d.style.fontSize = '44px'; d.textContent = tx; $('#stage').appendChild(d); } }
function seekChips(t) { for (const [id, a, q] of [['#ch1', W(8, 'the') - .08, [470, 716]], ['#ch2', W(8, 'store') - .15, [500, 1378]]]) { const e = $(id), on = t > a && t < tMore + .6 && VW; e.style.display = on ? 'block' : 'none'; if (!on) continue; const p = VW.p(...q), k = spring(t - a, 'bouncy', .45); e.style.left = px(p[0]); e.style.top = px(p[1]); e.style.opacity = clamp((t - a) / .08) * (1 - E(t, tMore + .2, tMore + .55)); e.style.transform = `translate(-50%,-50%) scale(${.85 + .15 * k}) rotate(-3deg)`; } }

/* ================= captions, title ================= */
const RING = (() => { const s = []; for (const r of [2.8, 5.6]) for (let a = 0; a < 24; a++) s.push(`${(r * Math.cos(a * Math.PI / 12)).toFixed(2)}px ${(r * Math.sin(a * Math.PI / 12)).toFixed(2)}px 0 #000`); s.push('0 5px 16px rgba(0,0,0,.6)'); return s.join(','); })();
const CAPS = [], CAP_SIZE = 66, CAP_MAX = 860;
function layoutCaptions() {
  const ms = $('#measure'), host = $('#cap');
  for (const ch of T.chunks) { const el = document.createElement('div'); el.style.display = 'none'; host.appendChild(el); const words = ch.lines.flat().map(w => w.s).filter(Boolean), plain = words.map(w => w.replace(/^[rgy]:/, '')).join(' '); ms.textContent = plain; const w = ms.getBoundingClientRect().width * CAP_SIZE / 100, size = w > CAP_MAX ? CAP_SIZE * CAP_MAX / w : CAP_SIZE;
    const d = document.createElement('div'); d.className = 'ln'; d.style.fontSize = px(size); d.style.top = px(ch.li <= 2 ? 1400 : ch.li >= 15 ? 540 : 1352); d.style.textShadow = RING; d.innerHTML = words.map(w => { const m = w.match(/^([rgy]):(.*)$/); return m ? `<span class="${m[1]}">${m[2]}</span>` : w; }).join(' '); el.appendChild(d); CAPS.push({ t0: ch.t0, t1: ch.t1, el }); }
}
function seekText(t) {
  for (const c of CAPS) c.el.style.display = t >= c.t0 - .05 && t < c.t1 - .05 ? 'block' : 'none';
  const a = $('#title'), o = 1 - E(t, J1 - .2, J1 + .1); a.style.display = o > 0 ? 'block' : 'none'; a.style.opacity = o; const k = spring(t + .16, 'snappy', .45); a.style.transform = `translateX(-50%) scale(${.92 + .08 * k})`;
}

/* ================= contract ================= */
async function seek(t) { const jobs = []; VL = null; seekFace(t, jobs); seekMaya(t, jobs); seekGoogle(t, jobs); seekDesk(t, jobs); seekCursors(t); seekArrows(t); seekChips(t); seekText(t); await Promise.all(jobs); return true; }
window.__meta = { dur: T.dur, fps: 30 }; window.__seek = seek; window.__events = () => EV;
window.__ready = document.fonts.load('800 60px TTS').then(() => document.fonts.ready).then(async () => {
  build(); buildArrows(); buildChips(); layoutCaptions();
  const G = (x, y) => () => { const hh = { x: 0, y: 0 }; return [540 + (x - 270) * 1.82, 820 + (y - 402) * 1.82]; };
  const mp = (x, y) => () => VM ? VM.p(x, y) : [760, 1000], wp = (x, y) => () => VW ? VW.p(x, y) : [540, 900], fr = (x, y) => () => [x, y];
  WAY = [{ t: 0, p: fr(700, 1010) }, { t: W(3, 'cookies') + .2, p: fr(700, 1060), d: .6 }, { t: W(3, 'sell') + .25, p: fr(650, 1010), d: .7 }, { t: G0 - .05, p: t => VL ? [VL.x + 180, VL.y + 24] : [720, 850], d: .8 }, { t: ty0 + .5, p: fr(830, 1010) }, { t: tEnter - .06, p: fr(640, 905), d: .42 },
    { t: W0 - .08, p: fr(560, 812), d: .8 }, { t: tc0 - .28, p: wp(300, 322), d: .5 }, { t: tGen - .04, p: wp(345, 376), d: .45 }, { t: tGen + 1.0, p: wp(330, 610), d: .7 }, { t: tPick - .06, p: wp(474, 808), d: .6 }, { t: tReady - .1, p: wp(462, 1392), d: 1.1 }, { t: tSee + 2, p: wp(462, 1396) }];
  CLK.push(tEnter - .02, W0 - .02, tc0 - .2, tGen, tPick);
  // sound cues
  ev('air', M0); ev('air', M1 + .2); ev('air', W(3, 'cookies') - .1); ev('air', W(3, 'she', 1) + .1); ev('enter', tSoon); ev('air', tBut + .1); ev('air', G0 - .15); ev('type', ty0, { d: ty1 - ty0 }); ev('click', tEnter - .02); ev('air', tEnter + .3); ev('click', W0 - .02); ev('air', W0 + .3); ev('click', tc0 - .2); ev('type', tc0, { d: tc1 - tc0 }); ev('click', tGen); ev('click', tPick); ev('air', tScroll + .4); ev('air', tSee + .5); ev('enter', W(8, 'the') - .08); ev('enter', W(8, 'store') - .15); ev('air', tMore + .7); ev('air', tPpl + .2); ev('air', tLink + 1.1); ev('air', tGo + .8); ev('air', tOne - .1); ev('air', tBars + .3); ev('air', tQ + .2); ev('enter', W(12, 'do') - .05); ev('enter', W(12, 'right') - .05); ev('air', tWed + .1); ev('air', tBud + .1); ev('air', tWc + .4); ev('click', tWb); ev('air', tMov - .2); ev('air', tBox + .1); ev('air', tMc + .4); ev('click', tBox + .75); ev('click', tMc + 1.25); ev('air', tWed + .5); ev('air', Z1 + .2); ev('air', tOut); ev('air', W(15, 'already')); ev('click', tFol);
  EV.sort((a, b) => a.t - b.t);
  await Promise.all($$('img').filter(i => i.getAttribute('src')).map(i => i.decode().catch(() => {}))); await Promise.all(['img/desk.jpg', 'img/shop.jpg', 'img/g1.jpg'].map(s => { const i = new Image(); i.src = s; return i.decode().catch(() => {}); }));
  return seek(0);
});
const qs = new URLSearchParams(location.search); if (qs.has('t')) window.__ready.then(() => seek(parseFloat(qs.get('t'))));
if (qs.has('play')) window.__ready.then(() => { const t0 = performance.now(); const f = async () => { await seek((performance.now() - t0) / 1000 % T.dur); requestAnimationFrame(f); }; f(); });
