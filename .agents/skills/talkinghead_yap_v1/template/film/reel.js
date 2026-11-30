// THIS reel (demo). Replace the scenes with the real ones; keep the shape. Times come from his words: wd('L1', 'link'), mid('L1', 'L2').
// The demo works with any cut of 4+ lines, so a new project can be looked at before anything is designed.
const IDS = VO.pieces.map(p => p.id), [A, B, CC, D] = IDS, Z = IDS[IDS.length - 1];
const T = { title: P[A].s1 - 0.45, word: P[A].s1 - 0.42, wordEnd: mid(A, B) - 0.02, page: P[B].s0 + 0.15, pageEnd: mid(B, CC) - 0.12, open: P[CC].s0 + 0.35, row: mid(CC, D) - 0.16, q: P[D].s0 + 0.2, right: P[D].s1 - 0.35, rowOut: P[D].s1 + 0.02, com: P[Z].s0, link: Math.max(P[Z].s0 + 0.7, DUR - 1.15) };
// grey stand-ins: real screenshots, posts and ads go here (real things first, never a border)
const CARD = (label, c) => (w, h) => { shadow(34, 12, 0.42); g.fillStyle = c; rr(-w / 2, -h / 2, w, h, 20); g.fill(); noShadow(); ink(label, 0, 14, Math.min(60, w * 0.28), '#fff', { sh: 6 }); };
const COL = ['#7a8794', '#94807a', '#7a947f', '#8a7a94', '#94907a'];
window.REEL = {
  times: T, statics: ['black.jpg', 'paper.jpg'], matte: { [A]: 1 }, keepCase: ['AI', 'Claude', 'Codex', 'Cursor', 'Meta', 'TikTok', 'Google', 'LinkedIn', 'Instagram', 'GitHub'],
  covered: t => t >= T.open + 0.52 && t < T.row + 0.47 && false,                       // true only where nothing of him is on screen (his window still needs his frames)
  capY: t => lerp(CAPY, CAPY + 44, co(seg(t, T.open, T.open + 0.3)) * (1 - co(seg(t, T.row + 0.1, T.row + 0.4)))),
  behind(t) {                                                                          // between the room and him
    if (t < T.title + 0.6) yapPopCards(t, [[230, 800, 'one'], [852, 770, 'two'], [226, 1120, 'three'], [858, 1100, 'four']].map(([x, y, l], k) => ({ x, y, w: 190, h: 338, rot: k % 2 ? 0.06 : -0.06, t0: 0.16 + k * 0.2, draw: CARD(l, COL[k]) })), { t: T.title, x: 540, y: 430 });
    yapTitle(t, { small: 'title from frame 0', lines: ['big cream', 'words'], t1: T.title });
    yapBehindWord(t, 'behind', T.word, T.wordEnd);
  },
  front(t) {
    yapPage(t, STATIC['paper.jpg'], { t0: T.page, t1: T.pageEnd, keys: [[T.page, 540, 900, 1], [T.page + 0.8, 540, 900, 1], [T.page + 1.2, 420, 700, 1.6]], marks: (pos, z) => { const [a, b] = pos(420, 700); ring(a, b, 150 * z, 60 * z, eo(seg(t, T.page + 1.1, T.page + 1.5))); } });
    yapIris(t, T.open, T.row + 0.48); yapGrowBack(t, T.row, YAP_CELL(5));
    if (t >= T.open && t < T.row) { const [x, y, w, h] = YAP_CELL(5), u = eo(seg(t, T.open + 0.22, T.open + 0.75)); if (u > 0) { g.save(); g.globalAlpha *= u; faceWindow(t, x, y, w, h, 26); g.restore(); } }
    if (t >= T.open && t < T.rowOut + 0.5) for (let i = 0; i < 5; i++) { const [x, y, w, h, o] = yapGridRow(t, i, 5, T.open, T.row, T.rowOut); if (o >= 1) continue; at(x + w / 2, y + h / 2, 1, 0, () => CARD(String(i + 1), COL[i])(w, h)); const q = spr(t, T.q + i * 0.14, 0.5, 22), xk = eo(seg(t, T.right + i * 0.035, T.right + 0.26 + i * 0.035)); if (q > 0) { at(x + w / 2, y + h * 0.4, q * (1 - clamp(xk * 2)), 0, () => big('?', 0, 54, 150, WHITE)); cross(x + w / 2, y + h * 0.4, 44, xk); } }
    yapChest(t, '0 of 5', T.right + 0.06, T.rowOut + 0.1, { sub: 'the tool’s own words', px: 190 });
    yapComment(t, { t0: T.com, tType: T.com + 0.2, word: 'KEYWORD', tLink: T.link, link: 'github.com/owner/repo' });
  },
  capOff: t => t >= T.right + 0.02 && t < T.rowOut + 0.2,
  fast: [[T.title, T.title + 0.6], [T.word, T.word + 0.3], [T.page, T.page + 0.45], [T.open, T.open + 0.8, 1.3], [T.row, T.row + 0.6, 1.3], [T.rowOut, T.rowOut + 0.5]],
  // kinds: click = emphasis (his click / enter, alternated) · air = a move · soft = a ring, underline or highlight · type = typing. 'lift' raises the music for a moment.
  events: () => [[0.16, 'air'], [T.title + 0.2, 'air'], [T.word + 0.05, 'click'], [T.page + 0.16, 'air'], [T.page + 1.15, 'soft'], [T.open + 0.1, 'air'], [T.open, 'lift'], [T.row + 0.24, 'air'], [T.q, 'click'], [T.right + 0.06, 'click'], [T.com + 0.05, 'click'], [T.com + 0.2, 'type'], [T.link, 'click']],
};
