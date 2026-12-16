const fs = require('node:fs'),
  path = require('node:path'),
  assert = require('node:assert/strict'),
  sharp = require('sharp')
const { studio } = require('./studio.cjs'),
  { play } = require('./moves.cjs'),
  { garden } = require('./garden.cjs')
const work = path.resolve(process.argv[2] || '.')
assert(
  process.argv[2] && path.relative(path.resolve(__dirname, '../../../..'), work).startsWith('..' + path.sep),
  '使用仓库外专用工作目录',
)
async function run() {
  const api = await studio()
  for (const key of process.argv.length > 3 ? process.argv.slice(3) : ['bridge', 'gate', 'garden']) {
    const { frames, events, labels } = key === 'garden' ? garden(api) : play(api)[key]()
    const folder = path.join(work, 'lion', key)
    fs.mkdirSync(folder, { recursive: true })
    console.log(key, events)
    const rows = [
      'frame,event,source,root,headX,headY,deg,shoulderX,shoulderY,hipX,hipY,tail,ear,jaw,lid,gaze,nearX,nearLift,nearTilt,farX,farLift,farTilt,hindX,hindLift,hindTilt,backX,backLift,backTilt,ballX,ballY',
    ]
    for (const [i, [id, p, feet, ball]] of frames.entries()) {
      let raw
      try {
        raw = api.draw(frames, i)
      } catch (e) {
        console.error(key, i, p, feet)
        throw e
      }
      const src = id === null ? 'layer' : 'F' + id
      rows.push(
        [
          i,
          labels[i],
          src,
          ...[...p, ...feet.flat(), ...ball].map((v) => Math.round(v * 100) / 100),
          ...(ball.length ? [] : ['', '']),
        ].join(','),
      )
      await sharp(raw, { raw: { width: 192, height: 192, channels: 4 } })
        .png({ compressionLevel: 1 })
        .toFile(path.join(folder, String(i).padStart(3, '0') + '.png'))
    }
    fs.writeFileSync(path.join(folder, 'track.csv'), rows.join('\n') + '\n')
  }
}
run().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
