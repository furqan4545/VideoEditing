// Helpers every scene can use. Everything here is a pure function of timeline time.
(function () {
  const Kit = (window.Kit = window.Kit || {})

  Kit.random = function (seed) {
    let a = (typeof seed === 'string' ? [...seed].reduce((h, c) => (Math.imul(h, 31) + c.charCodeAt(0)) | 0, 7) : seed | 0) || 1
    return function () {
      a = (a + 0x6d2b79f5) | 0
      let t = Math.imul(a ^ (a >>> 15), 1 | a)
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296
    }
  }

  const bare = s => String(s).toLowerCase().replace(/[^\p{L}\p{N}]/gu, '')

  /** Times of the words in a scene, in that scene's own seconds. A word that isn't there gives the nearest sensible time. */
  Kit.said = function (id) {
    const scene = (window.YAP_WORDS || {})[id] || { length: 4, words: [] }
    const at = function (word, n = 1) {
      const want = bare(word)
      const hits = scene.words.filter(w => bare(w.s) === want)
      const near = hits.length ? hits : scene.words.filter(w => bare(w.s).startsWith(want.slice(0, 4)))
      const hit = near[Math.min(n, near.length) - 1]
      return hit ? Math.max(0, hit.t - 0.06) : scene.length * 0.4
    }
    at.length = undefined
    Object.defineProperty(at, 'length', { value: scene.length })
    at.words = scene.words
    return at
  }

  /** Draws strokes one after the other. options: { ease, overlap: 0 to 1, fade } */
  Kit.draw = function (tl, selector, at, duration, options = {}) {
    const all = [...document.querySelectorAll(selector)].flatMap(e =>
      e.matches('path,line,polyline,polygon,circle,ellipse,rect') ? [e] : [...e.querySelectorAll('path,line,polyline,polygon,circle,ellipse,rect')],
    )
    const strokes = all.filter(e => e.getAttribute('data-draw') !== 'no')
    const lengths = strokes.map(e => {
      try {
        return Math.max(1, e.getTotalLength())
      } catch {
        return 100
      }
    })
    const total = lengths.reduce((a, b) => a + b, 0) || 1
    const overlap = options.overlap ?? 0.35
    let t = at
    strokes.forEach((e, k) => {
      const d = Math.max(0.08, (duration * lengths[k]) / total)
      const len = lengths[k]
      e.style.strokeDasharray = `${len + 2} ${len + 2}`
      // Round line ends leave a dot before the stroke begins, so it stays invisible until then.
      tl.fromTo(e, { strokeDashoffset: len + 1, visibility: 'hidden' }, { strokeDashoffset: 0, visibility: 'visible', duration: d / (1 - overlap * 0.5), ease: options.ease || 'power1.inOut' }, t)
      t += d * (1 - overlap * 0.5)
    })
    return at + duration
  }

  /** A camera over a drawing. x, y is the point of the 1080 x 1920 drawing that sits in the middle of the frame. */
  Kit.camera = function (tl, selector, keys) {
    const place = k => ({ scale: k.zoom ?? 1, x: 540 - (k.x ?? 540) * (k.zoom ?? 1), y: 960 - (k.y ?? 960) * (k.zoom ?? 1) })
    const first = keys[0]
    tl.set(selector, { transformOrigin: '0 0', ...place(first) }, 0)
    for (let i = 1; i < keys.length; i++) {
      const a = keys[i - 1]
      const b = keys[i]
      tl.fromTo(selector, { transformOrigin: '0 0', ...place(a) }, { ...place(b), duration: Math.max(0.05, b.at - a.at), ease: b.ease || 'power2.inOut', immediateRender: false }, a.at)
    }
  }
})()
