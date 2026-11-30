// talkinghead_yap_v1: ready-made scene pieces (all from reel 50). Each takes the film time first and draws nothing outside its window.

// the title that is there from frame 0, above his head: a small handwritten line, then one or two big cream lines, underlined
function yapTitle(t, { small, lines, t1, y = 320, px = 148, underline = true }) {
  const out = cio(seg(t, t1 - 0.16, t1 + 0.16)); if (out >= 1) return; g.save(); g.globalAlpha *= 1 - out; g.translate(0, -70 * out);
  const s = Math.min(...lines.map(l => fitBig(l, 820, px))); at(540, y, 0.985 + 0.015 * spr(t + 0.5, 0.2, 0.7, 14), 0, () => { ink(small, 0, 0, 86); lines.forEach((l, i) => big(l, 0, s * 0.87 + i * s * 0.81, s)); });
  if (underline) { const w = tw(lines[lines.length - 1], BOLD(s), -s * 0.052); under(540 - w / 2 + 8, 540 + w / 2 - 8, y + s * 0.87 + (lines.length - 1) * s * 0.81 + 24, eo(seg(t, 0.25, 0.75))); } g.restore();
}
// cards that pop in round his head (call from REEL.behind so his shoulders cover them). list: { x, y, w, h, rot, t0, draw(w, h, t) | img }
// suck: { t, x, y } pulls them all into one point
function yapPopCards(t, list, suck = null) {
  list.forEach((c, k) => { const s = spr(t, c.t0); if (s <= 0) return; const u = suck ? cio(seg(t, suck.t + k * 0.07, suck.t + 0.46 + k * 0.07)) : 0; if (u >= 1) return;
    const x = lerp(c.x, suck ? suck.x : c.x, u), y = lerp(c.y + 4 * Math.sin(t * 2 + k), suck ? suck.y : c.y, u) - 120 * Math.sin(Math.PI * u);
    at(x, y, s * lerp(1, 0.05, u * u), (c.rot || 0) + u * (k % 2 ? 0.9 : -0.9), () => { if (c.img) cover(c.img(t), -c.w / 2, -c.h / 2, c.w, c.h, 20, { sh: 34 }); else c.draw(c.w, c.h, t); }); });
}
// one word, huge, behind his hair (REEL.behind, needs the matte of that line)
function yapBehindWord(t, word, t0, t1, { px = 298, y = 606 } = {}) { const s = seg(t, t0, t0 + 0.30); if (s <= 0 || t >= t1 + 0.26) return; const o = cio(seg(t, t1, t1 + 0.26)); g.save(); g.globalAlpha *= eo(s) * (1 - o); g.filter = s < 1 || o > 0 ? `blur(${(14 * (1 - eo(s)) + 12 * o).toFixed(1)}px)` : 'none'; big(word, 540 + 60 * (1 - eo(s)), y, fitBig(word, 820, px), CREAM, { sh: 40, sha: 0.3 }); g.filter = 'none'; g.restore(); }
// a key word over his head, or on his chest in the caption's place (give that caption an empty string)
function yapWord(t, word, t0, t1, { px = 220, x = 540, y = 520, sub = null, line = false } = {}) { const s = spr(t, t0, 0.5, 20); if (s <= 0 || t >= t1 + 0.16) return; const o = seg(t, t1, t1 + 0.14), p = fitBig(word, 820, px); at(x, y, s, -0.012, () => { big(word, 0, 0, p, CREAM, { sh: 40, sha: 0.55 }); if (sub) ink(sub, 0, p * 0.42, 62); }, 1 - o); if (line) { const w = tw(word, BOLD(p), -p * 0.052); g.save(); g.globalAlpha *= 1 - o; under(x - w / 2, x + w / 2, y + 46, eo(seg(t, t0 + 0.2, t0 + 0.6)), ORANGE, 13); g.restore(); } }
const yapChest = (t, word, t0, t1, o = {}) => yapWord(t, word, t0, t1, { y: CAPY + 60, ...o });
// a number that rolls down over his head
function yapCount(t, from, to, t0, t1, tOut, { x = 540, y = 265, px = 120 } = {}) { const s = spr(t, t0, 0.6, 18); if (s <= 0 || t >= tOut + 0.26) return; const r = eio(seg(t, t1 - 0.5, t1)), n = Math.round(Math.exp(lerp(Math.log(Math.max(1, from)), Math.log(Math.max(1, to)), r))); at(x, y, s, 0, () => big(n.toLocaleString('en-US'), 0, 0, px, r >= 1 ? CREAM : WHITE, { sh: 34 }), 1 - cio(seg(t, tOut, tOut + 0.26))); }
// a real page as a card with its own camera. keys: [[t, pageX, pageY (centre), zoom]], marks(pos, z): draw rings and highlights in page px.
// from: { x, y, w, h } it grows out of (a logo, a chip); out: 'up' lifts away
function yapPage(t, im, { x = 130, y = 306, w = 820, h = 910, t0, t1, from = { x: 470, y: 302, w: 140, h: 140 }, keys, marks = null, r = 30 }) {
  const u = eio(seg(t, t0, t0 + 0.40)); if (u <= 0 || t >= t1 + 0.42) return; const o = cio(seg(t, t1, t1 + 0.40)), X = lerp(from.x, x, u), Y = lerp(from.y, y, u) - 1500 * o, Wd = lerp(from.w, w, u), Hd = lerp(from.h, h, u);
  g.save(); g.globalAlpha *= clamp(u * 3); g.translate(X, Y); shadow(60, 22, 0.45); g.fillStyle = '#fff'; rr(0, 0, Wd, Hd, r); g.fill(); noShadow(); rr(0, 0, Wd, Hd, r); g.clip();
  if (im && im.naturalWidth) { let k = 0; while (k + 1 < keys.length && t >= keys[k + 1][0]) k++; const A = keys[k], B = keys[Math.min(k + 1, keys.length - 1)], v = cio(seg(t, A[0], B[0])), z = Wd / im.naturalWidth * Math.exp(lerp(Math.log(A[3]), Math.log(B[3]), v)), cx = lerp(A[1], B[1], v), cy = lerp(A[2], B[2], v), pos = (px, py) => [Wd / 2 + (px - cx) * z, Hd / 2 + (py - cy) * z], [ox, oy] = pos(0, 0); g.drawImage(im, ox, oy, im.naturalWidth * z, im.naturalHeight * z); if (marks) marks(pos, z); }
  g.restore();
}
const yapHighlight = (x, y, w, h, k) => { g.save(); g.globalAlpha *= 0.42; g.fillStyle = '#ffd84a'; g.globalCompositeOperation = 'multiply'; g.fillRect(x, y, w * k, h); g.restore(); };
// black paper that opens as a circle from a point (his hands, a button)
function yapIris(t, t0, t1, x = 540, y = 905, name = 'black.jpg') { const r = eo(seg(t, t0, t0 + 0.50)); if (r <= 0 || t >= t1) return; g.save(); if (r < 1) { g.beginPath(); g.arc(x, y, 1500 * r, 0, 7); g.clip(); } bg(name); g.restore(); }
// his small window grows back to the full frame (the way out of a collage). Keep the black under it until t0 + 0.48
function yapGrowBack(t, t0, rect, r = 26) {
  const u = eio(seg(t, t0, t0 + 0.48)); if (u <= 0 || u >= 1) return; const [x0, y0, w0, h0] = rect, x = lerp(x0, 0, u), y = lerp(y0, 0, u), w = lerp(w0, W, u), h = lerp(h0, H, u), im = got(faceKey(t).key); if (!im) return;
  const s0 = Math.max(w0 / 560, h0 / 996), c0w = w0 / s0 * K, c0h = h0 / s0 * K, sx0 = EYE[0] * K - c0w / 2, sy0 = (EYE[1] + 70) * K - c0h * 0.46, { z, hx, hy } = faceXf(t), c1w = W / z * K, c1h = H / z * K, sx1 = (EYE[0] - (EYE[0] + hx) / z) * K, sy1 = (EYE[1] - (EYE[1] + hy) / z) * K;
  g.save(); rr(x, y, w, h, r * (1 - u)); g.clip(); g.drawImage(im, lerp(sx0, sx1, u), lerp(sy0, sy1, u), lerp(c0w, c1w, u), lerp(c0h, c1h, u), x, y, w, h); g.restore();
}
// n cards: a 3-wide grid on black that shrinks into a row over his head. Returns [x, y, w, h] of card i at t
const YAP_CELL = k => [130 + (k % 3) * 280, 284 + Math.floor(k / 3) * 500, 260, 480];
function yapGridRow(t, i, n, tOpen, tRow, tOut, from = [540, 905]) { const [cx, cy, cw, ch] = YAP_CELL(i), u = eo(seg(t, tOpen + i * 0.035, tOpen + 0.55 + i * 0.035)), v = cio(seg(t, tRow + i * 0.02, tRow + 0.50 + i * 0.02)), rw = Math.min(148, (820 - 20 * (n - 1)) / n), o = cio(seg(t, tOut + i * 0.03, tOut + 0.30 + i * 0.03));
  let x = lerp(from[0] - 30, cx, u), y = lerp(from[1] - 50, cy, u), w = lerp(60, cw, u), h = lerp(105, ch, u); x = lerp(x, 540 - (n * rw + (n - 1) * 20) / 2 + i * (rw + 20), v); y = lerp(y, 266, v) - 640 * o; w = lerp(w, rw, v); h = lerp(h, rw * 1.84, v); return [x, y, w, h, o]; }
// a paper scene that opens out of a card, and can shrink back to a card at the end. draw(t) paints in full-frame coordinates
function yapPaper(t, { t0, t1, from, draw, to = null, name = 'paper.jpg' }) {
  const u = eio(seg(t, t0, t0 + 0.42)); if (u <= 0 || t >= t1 + (to ? 9 : 0.5)) return; const o = eio(seg(t, t1, t1 + 0.46)), f = from || { x: 752, y: 548, w: 372, h: 512 };
  const A = { x: lerp(f.x, 540, u), y: lerp(f.y, 960, u), w: lerp(f.w, W, u), h: lerp(f.h, H, u) }, Bx = to || { x: 540, y: -1200, w: W, h: H }, x = lerp(A.x, Bx.x, o), y = lerp(A.y, Bx.y, o), w = lerp(A.w, Bx.w, o), h = lerp(A.h, Bx.h, o);
  g.save(); g.translate(x, y); if (u < 1 || o > 0) { shadow(50, 18, 0.45); g.fillStyle = '#efece4'; rr(-w / 2, -h / 2, w, h, 26); g.fill(); noShadow(); rr(-w / 2, -h / 2, w, h, 26 * Math.max(1 - u, o)); g.clip(); }
  const sc = Math.max(w / W, h / H * (to ? w / h * H / W : 1)); g.scale(w / W, w / W); g.translate(-540, -(to ? lerp(960, 760, o) : 960)); bg(name, -40, -40, W + 80, H + 80); if (u > 0.6) { g.globalAlpha *= clamp((u - 0.6) * 2.5); draw(t); } g.restore();
}
// app tiles in a row with a + between them (logos: draw on white tiles, names in his hand)
function yapLogos(t, list, tOut, { y = 420, size = 210 } = {}) { const o = cio(seg(t, tOut, tOut + 0.26)); if (o >= 1) return; const n = list.length, step = n > 1 ? Math.min(290, (820 - size) / (n - 1)) : 0, x0 = 540 - step * (n - 1) / 2; list.forEach(({ img, name, t0 }, i) => { const s = spr(t, t0, 0.5, 19), x = x0 + i * step; if (s > 0) at(x, y - 520 * o, s, (i - (n - 1) / 2) * 0.035, () => { shadow(40, 16, 0.4); g.fillStyle = '#fff'; rr(-size / 2, -size / 2, size, size, size * 0.24); g.fill(); noShadow(); const k = size * 0.61; if (STATIC[img]) g.drawImage(STATIC[img], -k / 2, -k / 2, k, k); ink(name, 0, size / 2 + 71, 66); }); if (i < n - 1 && n <= 3) at(x + step / 2, y - 520 * o, spr(t, list[i + 1].t0 - 0.04, 0.6, 20), 0, () => big('+', 0, 28, 96, WHITE)); }); }
// the ending: a comment bar that types the keyword, then the link in plain text for the last second
function yapComment(t, { t0, tType, word, tLink, link, y = 372 }) {
  const s = spr(t, t0, 0.6, 17); if (s <= 0) return; at(540, y, Math.min(s, 1.03), 0, () => { shadow(50, 18, 0.42); g.fillStyle = '#fff'; rr(-390, -80, 780, 160, 80); g.fill(); noShadow(); faceWindow(t, -366, -54, 108, 108, 54, 1.6); const str = typed(word, t, tType, 15), done = str.length >= word.length;
    if (!str) tx('Add a comment…', -232, 17, SF(48, 400), '#9aa0a8', { align: 'left' }); else tx(str, -232, 20, SF(60, 800), '#111', { align: 'left', ls: 1 }); if (!done && (str || Math.floor(t * 4) % 2)) { g.fillStyle = '#111'; g.fillRect(-228 + (str ? tw(str, SF(60, 800), 1) : 0), -32, 4, 62); } tx('Post', 300, 16, SF(46, 700), done ? '#0a7cff' : '#9cc9ff'); });
  const l = eo(seg(t, tLink, tLink + 0.30)); if (l > 0) { const px = Math.min(44, 44 * 800 / tw(link, SF(44, 700))); g.save(); g.globalAlpha *= l; g.translate(0, 26 * (1 - l)); tx(link, 540, y + 184, SF(px, 700), WHITE, { sh: 22, sha: 0.75, ls: -0.6 }); g.restore(); }
}
