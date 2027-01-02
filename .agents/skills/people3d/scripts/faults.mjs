// Plays scenes without drawing them and says in words what is wrong with the bodies and the things in the hands.
//   node faults.mjs <film folder> [scene1 scene2 ...]
// Fix what it says first; a picture is only looked at when this says "nothing".
import { existsSync, readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'
import { Script, createContext } from 'node:vm'

const [film, ...some] = process.argv.slice(2)
if (!film) { console.log('node faults.mjs <film folder> [scene1 ...]'); process.exit(1) }
const ids = some.length ? some : readdirSync(join(film, 'compositions')).filter(f => /^scene\d+\.html$/.test(f)).map(f => f.slice(0, -5)).sort((a, b) => a.slice(5) - b.slice(5))
const ctx = new Proxy({}, {
  get: (_, k) => (k === 'measureText' ? () => ({ width: 10 }) : /^create.*Gradient$|^createPattern$/.test(String(k)) ? () => ({ addColorStop() {} }) : k === 'getImageData' ? () => ({ data: new Uint8ClampedArray(4) }) : () => {}),
  set: () => true,
})
const element = () => ({ style: {}, dataset: {}, classList: { add() {}, remove() {} }, getContext: () => ctx, width: 1, height: 1, append() {}, prepend() {}, appendChild() {}, setAttribute() {}, getAttribute: () => null, hasAttribute: () => false, querySelector: () => null, querySelectorAll: () => [], addEventListener() {}, children: [] })
let bad = 0
for (const id of ids) {
  const window = {
    // YAP_TRY: end() only makes the scene ready, without a canvas. YAP_PLAIN: no surface pictures are loaded.
    YAP_TRY: true, YAP_PLAIN: true, __timelines: {}, location: { search: '' }, addEventListener() {}, getComputedStyle: () => ({ getPropertyValue: () => '' }),
    document: { ...element(), createElement: element, createElementNS: element, getElementById: () => null, documentElement: element(), body: { ...element(), insertAdjacentHTML: (_, h) => { throw new Error(h.replace(/<[^>]+>/g, '')) } }, head: element(), fonts: { ready: Promise.resolve(), load: () => Promise.resolve() } },
    console: { log() {}, warn() {}, error() {}, info() {} }, performance, URLSearchParams, TextDecoder, setTimeout: () => 0, clearTimeout() {}, requestAnimationFrame: () => 0, Math, Path2D: class { constructor() { return new Proxy({}, { get: () => () => {} }) } },
  }
  Object.assign(window, { window, self: window, globalThis: window })
  const lib = f => join(film, 'lib', f), t0 = Date.now()
  const code = [...['gsap.min.js', 'words.js', 'kit.js', '3d.js', 'set.js'].map(lib).filter(existsSync).map(f => readFileSync(f, 'utf8')), ...[...readFileSync(join(film, 'compositions', `${id}.html`), 'utf8').matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1])]
  let out
  try {
    const context = createContext(window)
    for (const js of code) new Script(js).runInContext(context, { timeout: 20000 })
    out = [...new Script(`Kit.faults(${JSON.stringify(id)})`).runInContext(context, { timeout: 60000 })].map(String)
  } catch (e) { out = [`- it does not run: ${String(e?.message ?? e).slice(0, 600)}`] }
  bad += out.length
  console.log(`${id}: ${out.length ? `\n${out.join('\n')}` : 'nothing'} (${((Date.now() - t0) / 1000).toFixed(1)} s)`)
}
process.exit(bad ? 1 : 0)
