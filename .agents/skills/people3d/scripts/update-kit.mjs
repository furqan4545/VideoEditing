// Brings a newer kit from a project into this skill: node update-kit.mjs <project>/kit [<project>/test]
import { cpSync, existsSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { spawnSync } from 'node:child_process'

const skill = join(dirname(fileURLToPath(import.meta.url)), '..'), [from, tests] = process.argv.slice(2)
if (!from || !existsSync(join(from, 'lib/3d.js'))) { console.log('node update-kit.mjs <project>/kit [<project>/test]'); process.exit(1) }
if (spawnSync(process.execPath, ['--check', resolve(from, 'lib/3d.js')]).status) { console.log('That 3d.js does not even parse; nothing was copied.'); process.exit(1) }
for (const f of ['lib/3d.js', 'lib/kit.js', 'styles/3d.md', 'surfaces']) cpSync(join(from, f), join(skill, 'kit', f), { recursive: true })
if (tests) {
  // tests/world.ts stays: it finds three.js, gsap and the kit inside the skill.
  for (const f of ['bodies.test.ts', 'camera.test.ts', 'hands.test.ts']) writeFileSync(join(skill, 'tests', f), readFileSync(join(tests, f), 'utf8'))
}
const r = spawnSync(process.execPath, ['--test', '--disable-warning=ExperimentalWarning', 'tests/bodies.test.ts', 'tests/camera.test.ts', 'tests/hands.test.ts'], { cwd: skill, encoding: 'utf8' })
console.log(r.stdout.split('\n').filter(l => /^ℹ (pass|fail)|^✖|AssertionError/.test(l)).join('\n'))
