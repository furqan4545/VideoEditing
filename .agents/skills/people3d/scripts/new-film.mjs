// Makes a small film folder with one scene (or takes over a scene file you give), ready to draw.
//   node new-film.mjs <folder> [scene.js] [--seconds 6] [--colors ground,ink,accent,second]
// Run it again on the same folder to put the present kit and scene in; other scenes in the folder stay.
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const skill = join(dirname(fileURLToPath(import.meta.url)), '..'), kit = join(skill, 'kit')
const args = process.argv.slice(2), opt = (name, or) => { const i = args.indexOf(`--${name}`); return i < 0 ? or : args.splice(i, 2)[1] }
const seconds = Number(opt('seconds', 6)), [ground, ink, accent, second] = opt('colors', '#17232e,#eef4f5,#ffb347,#4c8391').split(',')
const [folder, file = join(skill, 'starter/scene.js')] = args
if (!folder) { console.log('node new-film.mjs <folder> [scene.js] [--seconds 6]'); process.exit(1) }
const root = resolve(folder)
for (const d of ['compositions', 'lib', 'fonts', 'surfaces', 'assets']) mkdirSync(join(root, d), { recursive: true })

// three.js comes as two modules. Every scene needs it before its own script runs, so it goes in front of the kit as one plain script.
const names = list => list.replace(/(\S+) as (\S+)/g, '$1: $2')
const core = readFileSync(join(kit, 'vendor/three.core.js'), 'utf8').replace(/^export \{([^}]*)\};$/gm, (_, l) => `return {${names(l)}};`)
const main = readFileSync(join(kit, 'vendor/three.module.js'), 'utf8')
  .replace(/^export \{[^}]*\} from .*$/gm, '')
  .replace(/^import \{([^}]*)\} from .*$/gm, (_, l) => `const {${names(l)}} = core;`)
  .replace(/^export \{([^}]*)\};$/gm, (_, l) => `return {${names(l)}};`)
writeFileSync(join(root, 'lib/3d.js'), `window.THREE = (function () {\nconst core = (function () {\n${core}\n})();\nreturn { ...core, ...(function () {\n${main}\n})() };\n})();\n${readFileSync(join(kit, 'lib/3d.js'), 'utf8')}`)
cpSync(join(kit, 'lib/kit.js'), join(root, 'lib/kit.js'))
cpSync(join(kit, 'vendor/gsap.min.js'), join(root, 'lib/gsap.min.js'))
cpSync(join(kit, 'fonts'), join(root, 'fonts'), { recursive: true })
for (const f of readdirSync(join(kit, 'surfaces'))) if (f.endsWith('.jpg')) cpSync(join(kit, 'surfaces', f), join(root, 'surfaces', f))

const code = readFileSync(file, 'utf8')
// A scene file is only the lines from Kit.stage3d(…) on. An error in it is written into the picture in red.
writeFileSync(join(root, 'compositions/scene1.html'), code.includes('<template>') ? code : `<template>
  <style>#root { position: absolute; inset: 0; overflow: hidden; background: var(--ground); }</style>
  <div id="root" data-composition-id="scene1" data-width="1080" data-height="1920"></div>
  <script>
    (function () {
      const oops = e => document.body.insertAdjacentHTML('beforeend', '<pre style="position:fixed;inset:60px;z-index:99;font:34px monospace;color:#fff;background:#a00;white-space:pre-wrap;height:900px">' + (e.stack || e) + '</pre>')
      try {
${code}
        window.__timelines["scene1"] = w.end()
        const seek = w.seek.bind(w)
        w.seek = t => { try { return seek(t) } catch (e) { oops(e); throw e } }
      } catch (e) { oops(e) }
    })()
  </script>
</template>
`)
// When each word is said, in seconds of its scene: { s: word, t: from, e: to }. w.at("word") reads it.
if (!existsSync(join(root, 'lib/words.js'))) writeFileSync(join(root, 'lib/words.js'), `window.YAP_WORDS = ${JSON.stringify({ scene1: { length: seconds, words: [] } })}\n`)
if (!existsSync(join(root, 'lib/set.js'))) writeFileSync(join(root, 'lib/set.js'), 'window.Set_ = window.Set_ || {}\n')
writeFileSync(join(root, 'hyperframes.json'), JSON.stringify({ paths: { blocks: 'compositions', components: 'compositions/components', assets: 'assets' }, media: { autoProxy: false } }, null, 2))
writeFileSync(join(root, 'package.json'), JSON.stringify({ name: 'people3d-film', private: true, type: 'module' }, null, 2))
if (!existsSync(join(root, 'index.html'))) writeFileSync(join(root, 'index.html'), `<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="lib/gsap.min.js"></script>
    <script src="lib/words.js"></script>
    <script src="lib/kit.js"></script>
    <script src="lib/3d.js"></script>
    <script src="lib/set.js"></script>
    <style>
      @font-face { font-family: "Montserrat"; src: url("fonts/Montserrat.ttf"); font-weight: 100 900; }
      :root { --ground: ${ground}; --ink: ${ink}; --accent: ${accent}; --second: ${second}; }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1080px; height: 1920px; overflow: hidden; background: ${ground}; }
      #root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: ${ground}; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="${seconds}" data-width="1080" data-height="1920" data-fps="30">
      <!-- one line per scene; data-start and data-duration in seconds, and the same length in lib/words.js -->
      <div id="scene1" data-composition-id="scene1" data-composition-src="compositions/scene1.html" data-start="0" data-duration="${seconds}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:1"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {}
      window.__timelines["main"] = gsap.timeline({ paused: true })
    </script>
  </body>
</html>
`)
console.log(root)
