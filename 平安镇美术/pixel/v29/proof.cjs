// node proof.cjs E:/礼临时工作区/V29 [--full]；先跑 verify.py 生成临时无损页。
const fs = require('node:fs'),
  path = require('node:path'),
  assert = require('node:assert/strict'),
  sharp = require('sharp')
const { pathToFileURL, fileURLToPath } = require('node:url'),
  { chromium } = require('playwright')
const local = (file) => path.join(__dirname, file),
  work = path.resolve(process.argv[2]),
  full = process.argv.includes('--full')
const lab = path.join(work, 'lab'),
  out = path.join(work, 'chrome')
assert(path.relative(path.resolve(__dirname, '../../..'), work).startsWith('..' + path.sep))
async function film([key, speed]) {
  const raf = () => new Promise((r) => requestAnimationFrame(r)),
    t = performance.now()
  choose(key)
  $('rate').value = String(speed)
  $('rate').dispatchEvent(new Event('change'))
  while (v.readyState < 2) {
    await raf()
    if (performance.now() - t > 6000) throw Error(key)
  }
  const start = performance.now(),
    dt = []
  let prev = await raf()
  await v.play()
  if (v.playbackRate !== speed) throw Error('speed ' + key)
  while (!v.ended) {
    const now = await raf()
    dt.push(now - prev)
    prev = now
    if (now - start > (v.duration * 1000) / speed + 5000) throw Error(key)
  }
  const q = v.getVideoPlaybackQuality()
  dt.sort((a, b) => a - b)
  return {
    speed,
    loadMs: Math.round(start - t),
    elapsedMs: Math.round(performance.now() - start),
    rafMedianP95Ms: [0.5, 0.95].map((x) => +dt[Math.ceil(dt.length * x) - 1].toFixed(2)),
    total: q.totalVideoFrames,
    dropped: q.droppedVideoFrames,
  }
}
async function run() {
  fs.mkdirSync(out, { recursive: true })
  const browser = await chromium.launch({ channel: 'chrome' }),
    errors = [],
    results = { chrome: browser.version(), viewports: [], timing: {}, pages: {} }
  try {
    const panels = []
    let x = 0
    for (const [width, dpr] of [
      [360, 2],
      [390, 3],
      [430, 3],
      [1360, 1],
    ]) {
      const p = await browser.newPage({ viewport: { width, height: 860 }, deviceScaleFactor: dpr })
      p.on('pageerror', (e) => errors.push(String(e)))
      await p.goto(pathToFileURL(local('../../平安镇画册.html')).href)
      await p.locator('.hero .primary').click()
      assert.equal(p.url(), pathToFileURL(local('index.html')).href)
      const ready = () => p.waitForFunction(() => v.readyState >= 2 && !v.seeking)
      await ready()
      assert.equal(await p.evaluate(() => document.documentElement.scrollWidth), width)
      results.viewports.push([width, dpr, Math.round(await p.evaluate(() => performance.now()))])
      const file = path.join(out, `${width}.png`)
      await p.screenshot({ path: file })
      await p.click('#play')
      await p.waitForFunction(() => frame > 4)
      await p.click('#play')
      assert(await p.evaluate(() => v.paused))
      if (width < 500) {
        panels.push({
          input: await sharp(file)
            .resize(width * 2)
            .png()
            .toBuffer(),
          left: x,
          top: 0,
        })
        x += width * 2 + 14
        await p.close()
        continue
      }
      await sharp({ create: { width: x - 14, height: 1720, channels: 3, background: '#453545' } })
        .composite(panels)
        .png()
        .toFile(local('phone.png'))
      await p.reload()
      await ready()
      await p.evaluate(() =>
        Promise.all(
          [...document.images].map((i) => {
            i.loading = 'eager'
            return i.decode()
          }),
        ),
      )
      for (const href of await p.locator('a').evaluateAll((aa) => aa.map((a) => a.href))) {
        const f = fileURLToPath(href)
        if (full && f === local('proof.json')) continue
        assert(fs.existsSync(f), f)
      }
      await p.click('#swap')
      await ready()
      assert.deepEqual(await p.evaluate(() => [active, frame, Math.floor(v.currentTime * 30)]), ['touchA',220,220])
      await p.click('#both')
      await p.waitForFunction(() => active === 'bridgeA' && !v.paused && frame > 2)
      await p.evaluate(() => { v.currentTime = v.duration - 0.2 })
      await p.waitForFunction(() => active === 'touchA' && !v.paused && frame > 2)
      await p.click('#play')
      const list = await p.evaluate(() => clips)
      for (const [k, c] of Object.entries(list)) {
        await p.click(`[data-key="${k}"]`)
        await ready()
        assert(Math.abs((await p.evaluate(() => v.duration)) - c[1] / 30) < 0.002, k)
        await p.locator('#marks button').nth(1).click()
        await p.click('#forward')
        await p.click('#back')
        await ready()
        const mark = Number(Object.keys(c[3])[1])
        assert.deepEqual(await p.evaluate(() => [frame, Math.floor(v.currentTime * 30)]), [mark, mark])
        if (k === 'bridge' || k === 'touch') {
          for (const id of [k+'A',k]) {
            await p.click('#swap')
            await ready()
            assert.deepEqual(await p.evaluate(() => [active, frame, Math.floor(v.currentTime*30),v.paused]), [id,mark,mark,true])
          }
        }
        await p.locator('#seek').press('End')
        await ready()
        assert.equal(await p.evaluate(() => frame), c[1] - 1)
      }
      await p.selectOption('#zoom', '2')
      assert.equal(await p.evaluate(() => v.clientWidth), 1920)
      await p.selectOption('#zoom', '0')
      await p.click('#full')
      await p.waitForFunction(() => document.fullscreenElement)
      await p.click('#full')
      await p.waitForFunction(() => !document.fullscreenElement)
      await p.selectOption('#rate', '0.25')
      await p.check('#repeat')
      await p.click('#restart')
      await p.waitForFunction(() => !v.paused && frame > 1 && frame < 20)
      assert(await p.evaluate(() => v.loop && v.playbackRate === 0.25))
      await p.evaluate(() => {
        Object.defineProperty(document, 'hidden', { value: true, configurable: true })
        document.dispatchEvent(new Event('visibilitychange'))
        delete document.hidden
      })
      assert(await p.evaluate(() => v.paused))
      await p.uncheck('#repeat')
      await p.selectOption('#rate', '1')
      if (full) {
        for (const key of ['touch','bridge','gate','wave','turn','duet','hands','touchHalf']) {
          const result = await p.evaluate(film, [key.replace('Half',''), key.endsWith('Half') ? 0.5 : 1])
          results.timing[key] = result
          console.log(key, result)
          assert(Math.abs(result.elapsedMs - (list[key.replace('Half','')][1] * 1000) / 30 / result.speed) < 1000)
        }
        await p.goto(pathToFileURL(path.join(lab, 'index.json')).href)
        for (const grade of ['A', 'B']) {
          const result = await p.evaluate(async (grade) => {
            const start = performance.now(),
              images = await Promise.all(
                ['mom', 'kid', 'grip', grade].flatMap((k) =>
                  [0, 1].map(async (i) => {
                    const im = new Image()
                    im.src = `pages/${k}/${i}.webp`
                    await im.decode()
                    return im
                  }),
                ),
              )
            return {
              loadMs: Math.round(performance.now() - start),
              rgbaBytes: images.reduce((s, i) => s + i.width * i.height * 4, 0),
              widest: Math.max(...images.map((i) => i.width)),
            }
          }, grade)
          const layers = require('./review.json').layers
          assert.equal(
            result.rgbaBytes,
            ['mom', 'kid', 'grip', grade]
              .flatMap((k) => layers[k].pageRGBA.slice(0, 2))
              .reduce((a, b) => a + b),
          )
          results.pages[grade] = result
        }
      }
      await p.close()
    }
    assert.deepEqual(errors, [])
    if (full) fs.writeFileSync(local('proof.json'), JSON.stringify(results, null, 2) + '\n')
    console.log(results.viewports, results.pages)
  } finally {
    await browser.close()
  }
}
run().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
