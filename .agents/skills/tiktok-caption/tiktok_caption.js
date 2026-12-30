// "TikTok caption": Ali's caption look from reel 59 (avoid AI detection), approved 9 Dec 2026.
// Montserrat 800, UPPERCASE, white with a soft shadow, no box. A chunk is 1-3 stacked lines and EVERY line is scaled
// to the same width (650 px), so a short line comes out huge. Lines are left-aligned at x 215, the block is centred on
// y 1440. Words are hidden until said, then go from 36% to full white over 0.2 s.
//
//   <script src="tiktok_caption.js"></script>
//   TikTokCaption.mount(overlayElement, { font: 'fonts/MontserratVF.ttf' });   // once: style, @font-face, caption layer
//   await TikTokCaption.ready;                                                    // the font must be loaded before build
//   TikTokCaption.build(TIMING.chunks);      // [{ t0, t1, lines: [[{ s, t0 }, ...], ...] }, ...] (timing.py writes it)
//   TikTokCaption.draw(t);                    // every frame; pure function of t (safe to call twice, any order)
//
// Frame: 1080 x 1920. The numbers below are reel 59's; change cy / width only when the layout forces it:
// TikTokCaption.build(chunks, { cy: 1380 }).
(function () {
  const D = {
    cy: 1440,                 // block centre y (measured on the TikTok reference)
    width: 650,               // every line is sized to this width (reference 630-650)
    cx: 540,                  // lines are left-aligned at cx - width / 2 = 215
    minSize: 30, maxSize: 92, // font size = width / (line width at 100 px) * 100, clamped
    capH: 0.70,               // Montserrat cap height (em)
    ascent: 0.968,            // Montserrat ascent (em): line top = baseline - size * ascent
    gap: 24,                  // px from one baseline to the next line's cap top
    lead: 0.04,               // a word (and its chunk) appears 0.04 s before it is spoken ...
    fade: 0.2,                // ... and goes from `dim` to full over 0.2 s, cubicOut
    dim: 0.36,
    hold: 0.6,                // the last chunk stays 0.6 s after its last word (when the chunks carry no t1)
    font: 'fonts/MontserratVF.ttf',   // URL of the font file (relative to the page); null = the page already declares `family`
    family: 'TikTokCaptionMON', weight: 800, color: '#fff',
    shadow: '0 3px 7px rgba(0,0,0,.55), 0 0 2px rgba(0,0,0,.35)',
    z: 9,
  };
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const seg = (t, t0, t1) => (t1 === t0 ? (t >= t1 ? 1 : 0) : clamp((t - t0) / (t1 - t0), 0, 1));
  const cubicOut = u => 1 - Math.pow(1 - u, 3);
  const px = v => Math.round(v * 100) / 100 + 'px';
  const r6 = v => Math.round(v * 1e6) / 1e6;
  const fontSpec = p => `${p.weight} 100px "${p.family}"`;

  const TC = window.TikTokCaption = {
    defaults: D, opts: Object.assign({}, D), chunks: [], caps: [], el: null, ready: Promise.resolve(), _laidWithFont: true,

    // add the style, the @font-face and the caption layer to a positioned element that covers the 1080 x 1920 frame
    mount(parent, o) {
      const p = TC.opts = Object.assign({}, TC.opts, o || {});
      let st = document.getElementById('tkcap-style');
      if (!st) { st = document.createElement('style'); st.id = 'tkcap-style'; document.head.appendChild(st); }
      const face = p.font ? `@font-face{font-family:"${p.family}";src:url("${p.font}");font-weight:100 900;}` : '';
      const txt = `font-family:"${p.family}";font-weight:${p.weight};text-transform:uppercase;letter-spacing:0;word-spacing:normal;font-style:normal;font-stretch:normal;line-height:1;white-space:nowrap;`;
      st.textContent = face +
        `.tkcap{position:absolute;left:0;top:0;width:1080px;height:1920px;pointer-events:none;z-index:${p.z}}` +
        `.tkcap-ln{position:absolute;${txt}color:${p.color};text-shadow:${p.shadow}}` +
        `.tkcap-w{opacity:0}` +
        `.tkcap-measure{position:absolute;left:-9999px;top:0;visibility:hidden;${txt}font-size:100px}`;
      const el = TC.el = document.createElement('div'); el.className = 'tkcap'; (parent || document.body).appendChild(el);
      // the measuring span sits on <body>, outside any scaled stage, so its width is in frame px
      if (!TC._ms) { TC._ms = document.createElement('span'); TC._ms.className = 'tkcap-measure'; (document.body || document.documentElement).appendChild(TC._ms); }
      TC.ready = document.fonts.load(fontSpec(p)).then(() => document.fonts.ready).then(() => { if (TC.chunks.length && !TC._laidWithFont) TC._layout(); });
      if (TC.chunks.length) TC._layout();
      return el;
    },

    // lay every chunk out once: font size per line = width / its width at 100 px * 100
    build(chunks, o) {
      if (chunks && !Array.isArray(chunks)) chunks = chunks.chunks;
      const p = TC.opts = Object.assign({}, TC.opts, o || {});
      const C = (chunks || []).map(c => ({ t0: c.t0, t1: c.t1, lines: (c.lines || []).map(row => row.map(w => ({ s: w.s != null ? w.s : (w.w || ''), t0: w.t0, t1: w.t1 }))) }));
      C.forEach((c, i) => {
        const ws = c.lines.flat();
        if (c.t0 == null) c.t0 = ws.length ? ws[0].t0 : 0;
        if (c.t1 == null) { const last = ws[ws.length - 1]; c.t1 = C[i + 1] ? (C[i + 1].t0 != null ? C[i + 1].t0 : C[i + 1].lines.flat()[0].t0) : (last ? (last.t1 != null ? last.t1 : last.t0) : c.t0) + p.hold; }
      });
      TC.chunks = C;
      if (!TC.el) TC.mount(document.body);
      TC._layout();
      return TC.caps;
    },

    _layout() {
      const p = TC.opts, host = TC.el, ms = TC._ms; host.innerHTML = ''; TC.caps = [];
      TC._laidWithFont = document.fonts.check(fontSpec(p));
      for (const ch of TC.chunks) {
        const lines = ch.lines.map(row => {
          ms.textContent = row.map(w => w.s).filter(Boolean).join(' ');
          const w100 = ms.getBoundingClientRect().width;
          return { row, size: clamp(p.width / w100 * 100, p.minSize, p.maxSize) };
        });
        // line boxes: cap height .70 em, 24 px between a baseline and the next line's cap top
        const capH = l => l.size * p.capH, GAP = p.gap;
        const H = lines.reduce((a, l) => a + capH(l), 0) + GAP * (lines.length - 1);
        let y = p.cy - H / 2;
        const el = document.createElement('div'); el.style.display = 'none'; host.appendChild(el);
        const words = [], boxes = [];
        for (const l of lines) {
          const d = document.createElement('div'); d.className = 'tkcap-ln'; d.style.fontSize = px(l.size);
          // place the line by its cap top: Montserrat ascent .968 em above the baseline, cap .70 em
          const base = y + capH(l);
          d.style.left = px(p.cx - p.width / 2); d.style.top = px(base - l.size * p.ascent);
          l.row.forEach((w, i) => { if (!w.s) return; const s = document.createElement('span'); s.className = 'tkcap-w'; s.textContent = w.s;
            d.appendChild(s); if (i < l.row.length - 1) d.appendChild(document.createTextNode(' ')); words.push({ el: s, t0: w.t0 }); });
          el.appendChild(d); boxes.push({ base, size: l.size }); y = base + GAP;
        }
        TC.caps.push({ t0: ch.t0, t1: ch.t1, el, words, boxes });
      }
    },

    // which chunk is up at t and every word's opacity: { i, op: [...] } or null. Pure.
    state(t) {
      const p = TC.opts, C = TC.caps, a = p.lead, b = r6(p.fade - p.lead), k1 = r6(1 - p.dim); let i = -1;
      for (let j = 0; j < C.length; j++) if (t >= C[j].t0 - a && t < C[j].t1) i = j;      // the later chunk wins an overlap
      if (i < 0) return null;
      return { i, op: C[i].words.map(w => { const on = t >= w.t0 - a, k = cubicOut(seg(t, w.t0 - a, w.t0 + b)); return on ? p.dim + k1 * k : 0; }) };
    },
    // a string that changes exactly when the picture changes (burn.py renders one image per key)
    key(t, o) { if (o && o.hidden) return ''; const s = TC.state(t); return s ? s.i + ':' + s.op.join(',') + (o && o.opacity != null ? '@' + o.opacity : '') : ''; },

    // every frame; o = { hidden: true } to hide, { opacity } to fade the whole caption
    draw(t, o) {
      if (!TC.el) return;
      if (!TC._laidWithFont && TC.chunks.length && document.fonts.check(fontSpec(TC.opts))) TC._layout();   // font arrived after build
      const s = o && o.hidden ? null : TC.state(t);
      TC.caps.forEach((c, j) => {
        if (!s || j !== s.i) { c.el.style.display = 'none'; return; }
        c.el.style.display = 'block';
        c.words.forEach((w, n) => { w.el.style.opacity = s.op[n]; });
      });
      TC.el.style.opacity = o && o.opacity != null ? o.opacity : '';
    },

    // the y range (frame px) any caption can paint, shadow and accents included: { y0, y1 }
    bounds() {
      let y0 = 1920, y1 = 0;
      for (const c of TC.caps) for (const b of c.boxes) { y0 = Math.min(y0, b.base - 1.11 * b.size - 12); y1 = Math.max(y1, b.base + 0.46 * b.size + 14); }
      return y1 > y0 ? { y0: Math.max(0, Math.floor(y0)), y1: Math.min(1920, Math.ceil(y1)) } : null;
    },
  };
})();
