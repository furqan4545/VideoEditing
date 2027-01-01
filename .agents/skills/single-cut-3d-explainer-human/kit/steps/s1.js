// The starter: three steps that open out of each other. Replace them with yours; the finished film in examples/rank-on-google shows the real thing.
LV.push(async Z => { const a = FILM.t0, W = ['your words', 'your numbers', 'your pages', 'your examples', 'your real recordings', 'this one'];
  // step 1 lies on the laptop's screen. Its keys start 0.4 s before the handover
  Z.level({ id: 'start', page: [0, -100, 1600, 1500], bg: '#f6f7fb', focus: [620, 470], keys: [[a + 1.45, 1.06], [a + 1.92, 1.60], [a + 2.70, 1.95]], clicks: [a + 2.72],
    draw(x, t) { x.textBaseline = 'middle'; x.textAlign = 'left'; x.fillStyle = '#15161b'; Z.font(x, 78, 800); x.fillText('Step one', 340, 250); x.fillStyle = '#5b6274'; Z.font(x, 34, 560); x.fillText('a real page or a recording lies here', 342, 330); x.fillStyle = '#1687ff'; Z.rr(x, 400, 425, 440, 90, 45); x.fill(); x.fillStyle = '#fff'; x.textAlign = 'center'; Z.font(x, 42, 740); x.fillText('Open it', 620, 472); Z.bar(x, 1600, 100, 'yourpage.com'); } });
  // step 2 opens out of the button: a wheel that turns through the eye point and stops on the one thing we follow
  Z.level({ id: 'wheel', open: [a + 2.76, a + 3.62], door: { x: 620, y: 470, w: 440, h: 90, r: 45 }, page: [-900, -1300, 900, 1700], bg: '#0b1024', focus: [0, 0], keys: [[a + 3.62, 1.0], [a + 5.40, 1.10]],
    slot: t => ({ big: Math.round(1000 * Z.out((t - a - 3.2) / 1.2)).toLocaleString('en-US'), lines: ['a real number, counted up'], a: Z.win(a + 3.3, a + 5.3, t) }),
    draw(x, t) { Z.wheel(x, Z.io((t - a - 3.1) / 1.9) * 11, i => ({ k: W[((i % 6) + 6) % 6], v: String(i + 1) })); } });
  // step 3 opens out of the row that stopped at the eye point
  Z.level({ id: 'page', open: [a + 5.46, a + 6.36], door: { x: 0, y: 0, w: 1000, h: 162, r: 26 }, page: [-900, -1000, 900, 1600], bg: '#ffffff', focus: [0, 0], keys: [[a + 6.36, 1.0], [a + 8.9, 1.14]], clicks: [a + 5.44],
    slot: t => ({ title: 'A hard word', lines: ['what it means in plain words'], a: Z.win(a + 6.5, a + 8.3, t), arrow: Z.sm(a + 6.8, a + 7.1, t) }),
    draw(x, t) { x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#15161b'; Z.font(x, 92, 820); x.fillText('this one', 0, 0); const k = Z.out((t - a - 7.2) / .4); if (k > 0) { x.save(); x.globalCompositeOperation = 'multiply'; x.fillStyle = '#ffdf2b'; Z.rr(x, -205, -62, 410 * k, 124, 16); x.fill(); x.restore(); } x.fillStyle = '#5b6274'; Z.font(x, 48, 600); x.fillText('opened, and shown bigger', 0, 130); } });
  Z.hud = (x, t) => { const k = Z.sm(a + 8.4, a + 8.7, t); if (k <= 0) return; x.save(); x.globalAlpha = k; x.textAlign = 'center'; x.fillStyle = '#fff'; x.shadowColor = 'rgba(0,2,14,.9)'; x.shadowBlur = 28; Z.font(x, 48, 780); for (let i = 0; i < 2; i++) x.fillText('yourlink.com', 540, 1668); x.restore(); };      // stays to the last frame, also over him
});
