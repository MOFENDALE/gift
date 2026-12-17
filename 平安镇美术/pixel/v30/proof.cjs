// 在本地 Chrome 文件模式下核中文路径、盲场取景、逐帧和实际解码。
const fs = require('node:fs'),
  path = require('node:path'),
  assert = require('node:assert/strict')
const { pathToFileURL, fileURLToPath } = require('node:url'),
  { chromium } = require('playwright')
const work = path.resolve(process.argv[2]),
  full = process.argv.includes('--full'),
  preview = process.argv.includes('--preview')
const file = (x) => path.join(__dirname, x),
  out = path.join(work, 'screen')
assert(path.relative(file('../../..'), work).startsWith('..' + path.sep))
async function playClip([key, speed]) {
  const tick = () => new Promise((r) => requestAnimationFrame(r)),
    t = performance.now()
  active = null
  choose(key)
  $('rate').value = String(speed)
  $('rate').dispatchEvent(new Event('change'))
  while (v.readyState < 2) {
    await tick()
    if (v.error || performance.now() - t > 8000) throw Error(key)
  }
  if (Math.abs(v.duration - clips[key][1] / 30) > 0.012) throw Error('duration ' + v.duration)
  const start = performance.now()
  await v.play()
  if (v.playbackRate !== speed) throw Error('rate')
  let callbacks = 0
  const shots = document.createElement('canvas')
  shots.width = 1080
  shots.height = 3 * 156
  let next = 0
  const context = shots.getContext('2d')
  while (!v.ended) {
    await tick()
    if (performance.now() - start > (v.duration * 1000) / speed + 6000) throw Error(key)
    callbacks++
    if (next < 9 && v.currentTime >= ((next + 0.5) * v.duration) / 9) {
      const w = Math.min(360, (v.videoWidth / v.videoHeight) * 156)
      context.drawImage(v, 360 * (next % 3), 156 * Math.floor(next / 3), w, (w * v.videoHeight) / v.videoWidth)
      next++
    }
  }
  if (performance.now() - start < (v.duration * 980) / speed) throw Error('short playback ' + key)
  if (next !== 9) throw Error('missed samples ' + key)
  const q = v.getVideoPlaybackQuality()
  shots.id = 'samples'
  document.body.append(shots)
  return {
    key,
    speed,
    load: Math.round(start - t),
    ms: Math.round(performance.now() - start),
    total: q.totalVideoFrames,
    dropped: q.droppedVideoFrames,
    callbacks,
  }
}
async function run() {
  fs.mkdirSync(out, { recursive: true })
  const browser = await chromium.launch({ channel: 'chrome' }),
    results = { chrome: browser.version(), viewports: [], timing: [], pages: {} },
    errors = []
  try {
    for (const width of preview ? [1360] : [390, 360, 430, 1360]) {
      const page = await browser.newPage({ viewport: { width, height: 860 } })
      page.setDefaultTimeout(8000)
      page.on('pageerror', (e) => errors.push(String(e)))
      await page.goto(pathToFileURL(file(preview ? 'index.html' : '../../平安镇画册.html')).href)
      if (!preview) {
        await page.screenshot({ path: path.join(out, `book${width}.png`) })
        await page.locator('.hero a[href="pixel/v30/index.html"]').first().click()
        await page.waitForURL('**/v30/index.html')
        await page.waitForFunction(() => v.readyState >= 2)
        const urls = await page.locator('img,a[href]').evaluateAll((list) => list.map((e) => e.src || e.href))
        for (const url of urls) assert(fs.existsSync(fileURLToPath(url)), url)
        await page.screenshot({ path: path.join(out, `home${width}.png`) })
      }
      await page.click('[data-key=tests]')
      await page.waitForFunction(() => v.readyState >= 2)
      await page.click('#play')
      await page.waitForFunction(() => frame >= 9)
      await page.click('#play')
      await page.waitForFunction(() => v.paused)
      await page.evaluate(() => stop(91))
      await page.waitForFunction(() => !v.seeking)
      await page.click('#forward')
      await page.waitForFunction(() => frame === 92 && !v.seeking)
      await page.click('#back')
      await page.waitForFunction(() => frame === 91 && !v.seeking)
      assert.equal(await page.evaluate(() => blind && $('one').textContent === '壹'), true)
      for (const id of ['one', 'two', 'three', 'all']) {
        await page.click('#' + id)
        assert(await page.evaluate(() => frame === 91 && document.documentElement.scrollWidth <= innerWidth))
        await page.screenshot({ path: path.join(out, `${id}${width}.png`) })
      }
      await page.click('#reveal')
      assert((await page.innerText('#two')).includes('骨骼'))
      await page.click('#reveal')
      await page.click('[data-key=plain]')
      await page.waitForFunction(() => frame === 91 && v.readyState >= 2 && !v.seeking)
      await page.selectOption('#zoom', '4')
      assert(await page.evaluate(() => win.scrollWidth > win.clientWidth))
      await page.click('#two')
      await page.selectOption('#zoom', '1')
      assert.equal(await page.evaluate(() => $('screen').clientWidth), 240)
      await page.click('#full')
      await page.waitForFunction(() => !!document.fullscreenElement)
      await page.click('#full')
      await page.waitForFunction(() => !document.fullscreenElement)
      await page.check('#loop')
      assert(await page.evaluate(() => v.loop))
      await page.uncheck('#loop')
      await page.click('#restart')
      await page.waitForFunction(() => !v.paused && v.currentTime < 1)
      await page.evaluate(() => v.pause())
      results.viewports.push(width)
      if (width === 1360) {
        for (const key of ['rig', 'keys', 'cels']) {
          const files = Array.from(
            { length: 11 },
            (_, i) => pathToFileURL(path.join(work, `${key}-${String(i * 15).padStart(3, '0')}.png`)).href,
          )
          const slots = JSON.parse(fs.readFileSync(path.join(work, key + '-pages.json'), 'utf8'))
          assert.equal(slots.length, 165)
          results.pages[key] = await page.evaluate(
            async ({ files, slots, measure }) => {
              async function load(i) {
                const im = new Image()
                im.src = files[i]
                await im.decode()
                return im
              }
              const t = performance.now(),
                pair = await Promise.all([load(0), load(1)])
              const data = {
                ms: Math.round(performance.now() - t),
                rgba: pair.reduce((s, p) => s + p.width * p.height * 4, 0),
              }
              if (!measure) return data
              const canvas = document.createElement('canvas')
              canvas.width = 240
              canvas.height = 256
              document.body.prepend(canvas)
              const ctx = canvas.getContext('2d')
              canvas.scrollIntoView()
              const start = performance.now()
              let late = 0,
                worst = 0
              for (let f = 0; f < 165; f++) {
                const i = Math.floor(f / 15),
                  slot = slots[f]
                if (f % 15 === 0 && i > 0) {
                  pair.shift()
                  if (i < 10) pair.push(await load(i + 1))
                }
                const p = pair[0],
                  row = Math.floor(slot / 5)
                if (p.width !== 1200 || row * 256 >= p.height) throw Error('page mapping')
                const due = start + (1000 * f) / 30
                while (performance.now() < due) await new Promise(requestAnimationFrame)
                ctx.clearRect(0, 0, 240, 256)
                ctx.drawImage(p, 240 * (slot % 5), 256 * row, 240, 256, 0, 0, 240, 256)
                const lapse = performance.now() - due
                worst = Math.max(worst, lapse)
                if (lapse > 1000 / 30) late++
              }
              canvas.remove()
              return { ...data, draws: 165, late, worstMs: Math.round(worst) }
            },
            { files, slots, measure: full },
          )
        }
        if (full || preview)
          for (const speed of [1, 0.5, 0.25])
            for (const key of preview ? ['tests', 'plain'] : ['tests', 'plain', 'mother', 'delta', 'fixed', 'play']) {
              const r = await page.evaluate(playClip, [key, speed])
              await page.locator('#samples').screenshot({ path: path.join(out, key + '-' + speed + '.png') })
              await page.evaluate(() => document.getElementById('samples').remove())
              results.timing.push(r)
              console.log(key, speed, r.ms, r.dropped, r.total)
            }
      }
      await page.close()
    }
    assert.deepEqual(errors, [])
    fs.writeFileSync(full ? file('proof.json') : path.join(out, 'smoke.json'), JSON.stringify(results, null, 2) + '\n')
  } finally {
    await browser.close()
  }
}
run().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
