// Optional silent-proof screening copy with the original score, no private card data.
const fs = require('node:fs'),
  path = require('node:path'),
  { once } = require('node:events')
const { spawn } = require('node:child_process'),
  { compileFunction } = require('node:vm')
const { createCanvas, Image } = require('@napi-rs/canvas')
class LocalImage extends Image {
  set src(url) {
    super.src = fs.readFileSync(path.join(__dirname, url))
  }
}
const code = ['reel/track.js', 'actor.js', 'stage.js']
  .map((f) => fs.readFileSync(path.join(__dirname, f), 'utf8'))
  .join('\n')
const { stage, scenery } = compileFunction(code + '\nreturn {stage,scenery}', ['Image'])(LocalImage)
async function render() {
  await scenery
  const output = path.resolve(process.argv[2])
  fs.mkdirSync(output, { recursive: true })
  const g = createCanvas(1080, 1920).getContext('2d')
  g.scale(2, 2)
  const ff = spawn(
    process.env.FFMPEG || 'ffmpeg',
    [
      '-v',
      'error',
      '-y',
      '-f',
      'rawvideo',
      '-pixel_format',
      'rgba',
      '-video_size',
      '1080x1920',
      '-framerate',
      '30',
      '-i',
      'pipe:0',
      '-i',
      path.join(__dirname, 'music/home.mp3'),
      '-c:v',
      'libx264',
      '-threads',
      '4',
      '-preset',
      'fast',
      '-crf',
      '16',
      '-pix_fmt',
      'yuv420p',
      '-c:a',
      'aac',
      '-b:a',
      '192k',
      '-movflags',
      '+faststart',
      path.join(output, 'eve.mp4'),
    ],
    { stdio: ['pipe', 'inherit', 'inherit'] },
  )
  const exit = once(ff, 'close')
  for (let f = 0; f < 480; f++) {
    stage(g, f, '阿梅')
    const pixels = g.getImageData(0, 0, 1080, 1920).data
    if (!ff.stdin.write(Buffer.from(pixels.buffer))) await once(ff.stdin, 'drain')
  }
  ff.stdin.end()
  if ((await exit)[0] !== 0) throw Error('FFmpeg failed')
}
render().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
