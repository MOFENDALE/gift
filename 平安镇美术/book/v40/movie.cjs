// 无损逐格喂给编码器，不在仓库留下 PNG 序列。绘本页本身并不依赖视频。
const { spawn } = require('node:child_process')
const { pipeline } = require('node:stream/promises')
const { once } = require('node:events')
const { createCanvas } = require('@napi-rs/canvas')
globalThis.drawLion = require('./draw.cjs').draw
require('./acting/score.js')
require('./acting/stage.js')
const output = process.argv[2]
if (!output) throw Error('请指定未占用的输出 MP4 路径')
async function* frames() {
  const c = createCanvas(1280, 800),
    g = c.getContext('2d')
  for (let i = 0; i < LionActs.total; i++) {
    LionStage.render(g, LionActs.at(i))
    g.save()
    g.globalCompositeOperation = 'destination-over'
    g.fillStyle = '#fbf0d9'
    g.fillRect(0, 0, c.width, c.height)
    g.restore()
    yield Buffer.from(c.data())
  }
}
const ff = spawn(
  process.env.FFMPEG || 'ffmpeg',
  [
    '-nostdin',
    '-loglevel',
    'error',
    '-n',
    '-f',
    'rawvideo',
    '-pix_fmt',
    'rgba',
    '-s',
    '1280x800',
    '-r',
    String(LionActs.fps),
    '-i',
    'pipe:0',
    '-c:v',
    'libx264',
    '-pix_fmt',
    'yuv420p',
    '-preset',
    'fast',
    '-crf',
    '15',
    '-movflags',
    '+faststart',
    output,
  ],
  { stdio: ['pipe', 'ignore', 'inherit'] },
)
Promise.all([once(ff, 'close'), pipeline(frames(), ff.stdin)])
  .then(([[code]]) => {
    if (code) throw Error(`FFmpeg ${code}`)
    console.log(`${LionActs.total} 帧 → ${output}`)
  })
  .catch((e) => {
    console.error(e)
    process.exitCode = 1
  })
