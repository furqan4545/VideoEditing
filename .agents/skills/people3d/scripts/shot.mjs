// Pictures of a film at given seconds, side by side in one file.
//   node shot.mjs <film folder> <out.jpg> <seconds> <seconds> ... [--wide 1080]
// --wide is the width of one moment. 1080 is full size: judge hands, seats and faces only there.
import { spawnSync } from 'node:child_process'
import { mkdtempSync, readdirSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'

const args = process.argv.slice(2), i = args.indexOf('--wide'), wide = i < 0 ? 1080 : Number(args.splice(i, 2)[1])
const [film, out, ...at] = args
if (!film || !out || !at.length) { console.log('node shot.mjs <film folder> <out.jpg> <seconds>... [--wide 1080]'); process.exit(1) }
const env = { ...process.env, DO_NOT_TRACK: '1', HYPERFRAMES_SKIP_SKILLS: '1', HYPERFRAMES_NO_UPDATE_CHECK: '1', PRODUCER_RESTRICT_PAGE_NETWORK: 'true', PRODUCER_NON_PUBLIC_CIDRS: '0.0.0.0/0,::/0' }
const dir = mkdtempSync(join(tmpdir(), 'people3d-'))
try {
  const r = spawnSync('hyperframes', ['snapshot', resolve(film), '--at', at.map(t => Number(t).toFixed(3)).join(','), '--no-end', '--output', dir], { env, encoding: 'utf8' })
  const shots = readdirSync(dir).filter(f => /^frame-.*\.png$/.test(f)).sort()
  if (!shots.length) throw new Error(`Nothing was drawn.\n${(r.stderr || r.stdout || '').slice(-900)}`)
  const scale = shots.map((_, k) => `[${k}]scale=${wide}:-2[s${k}]`).join(';')
  const join_ = shots.length > 1 ? `;${shots.map((_, k) => `[s${k}]`).join('')}hstack=inputs=${shots.length}[o]` : ';[s0]null[o]'
  const f = spawnSync('ffmpeg', ['-v', 'error', '-y', ...shots.flatMap(s => ['-i', join(dir, s)]), '-filter_complex', scale + join_, '-map', '[o]', '-frames:v', '1', '-q:v', '3', resolve(out)], { encoding: 'utf8' })
  if (f.status) throw new Error(f.stderr)
  console.log(resolve(out))
} finally { rmSync(dir, { recursive: true, force: true }) }
