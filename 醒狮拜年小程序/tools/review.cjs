// 离线审片，不向小程序引入浏览器或编码器。参数是解包后的旧版小程序目录。
const assert = require('node:assert/strict')
const { spawn, execFileSync } = require('node:child_process')
const { once } = require('node:events')
const { mkdtempSync, unlinkSync, rmdirSync } = require('node:fs')
const { tmpdir } = require('node:os')
const path = require('node:path')
const { pathToFileURL } = require('node:url')
const { chromium } = require('playwright')

const root = path.resolve(__dirname, '..')
const dest = path.resolve(root, '../醒狮拜年交接')
const ffmpeg = process.env.FFMPEG || 'ffmpeg'
const codec = ['-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-pix_fmt', 'yuv420p', '-movflags', '+faststart']
const base = ['-hide_banner', '-loglevel', 'error', '-y']

async function open(browser, dir) {
  const page = await browser.newPage()
  // 审片按绝对时刻取样，不让预览页的常驻时钟抢着画下一帧。
  await page.addInitScript(() => { window.requestAnimationFrame = () => 0 })
  await page.goto(pathToFileURL(path.resolve(dir, '本地演出预览.html')).href)
  await page.waitForFunction(() => !!assembled, null, { polling: 50 })
  return page
}

async function render(pages, ranges, output) {
  const encoder = spawn(ffmpeg, [...base, '-f', 'image2pipe', '-framerate', String(30 * pages.length), '-vcodec', 'png', '-i', '-', ...output],
    { stdio: ['pipe', 'ignore', 'inherit'], windowsHide: true })
  const done = once(encoder, 'close')
  const batch = 8
  try {
    for (const [day, start, end] of ranges) {
      for (let first = start; first < end; first += batch) {
        const n = Math.min(batch, end - first)
        const strips = await Promise.all(pages.map(page => page.evaluate(({ day, first, n, scale }) => {
          const c = document.createElement('canvas')
          c.width = 448 * scale
          c.height = 382 * scale
          const g = c.getContext('2d')
          return Array.from({ length: n }, (_, i) => {
            player.render(ctx, assembled, (first + i) * 1000 / 30, { day, playing: day === 0, recipient: '阿梅', count: 0 })
            g.drawImage(previewCanvas, 0, 0, c.width, c.height)
            return c.toDataURL().split(',')[1]
          })
        }, { day, first, n, scale: pages.length === 1 ? 2 : 1 })))
        for (let i = 0; i < n; i++) for (const strip of strips) {
          if (!encoder.stdin.write(Buffer.from(strip[i], 'base64'))) await once(encoder.stdin, 'drain')
        }
      }
    }
  } finally {
    encoder.stdin.end()
    assert.equal((await done)[0], 0, 'FFmpeg 未能完成审片')
  }
}

async function main() {
  assert.ok(process.argv[2] && path.resolve(process.argv[2]) !== root, '请传入基线小程序目录')
  execFileSync(ffmpeg, ['-version'], { windowsHide: true })
  const browser = await chromium.launch({ channel: 'chrome', headless: true })
  try {
    const old = await open(browser, process.argv[2])
    const current = await open(browser, root)
    assert.equal(await current.evaluate(() => player.durationFor(0)), 26000)
    // 两张同帧图片拼为左旧右新。前段原速，后段逐帧加倍持有，不插值。
    const dir = mkdtempSync(path.join(tmpdir(), 'lion-review-'))
    const pair = path.join(dir, 'pair.mkv')
    await render([old, current], [[0, 129, 240], [0, 330, 504], [1, 0, 180]],
      ['-vf', 'tile=2x1', '-c:v', 'libx264rgb', '-crf', '0', '-preset', 'ultrafast', pair])
    execFileSync(ffmpeg, [...base, '-i', pair, '-i', pair, '-filter_complex',
      '[1:v]setpts=2*PTS,fps=30[slow];[0:v][slow]concat=n=2:v=1:a=0,fps=30', ...codec,
      path.join(dest, '动作试片ABC·左旧右新·原速与半速.mp4')], { windowsHide: true })
    const poses = [60, 79, 146, 204, 231, 253, 327, 356, 377, 425]
    execFileSync(ffmpeg, [...base, '-i', pair, '-vf',
      `select='${poses.map(i => `eq(n,${i})`).join('+')}',tile=2x5`, '-frames:v', '1', '-update', '1',
      path.join(dest, '动作试片ABC·关键帧.png')], { windowsHide: true })
    unlinkSync(pair)
    rmdirSync(dir)
    await render([current], [[0, 0, 780]], ['-i', path.join(root, 'miniprogram/assets/eve.mp3'),
      ...codec, '-c:a', 'aac', '-b:a', '128k', path.join(dest, '除夕·给你留一盏灯·原画试片.mp4')])
  } finally {
    await browser.close()
  }
}
main().catch(error => { console.error(error); process.exitCode = 1 })
