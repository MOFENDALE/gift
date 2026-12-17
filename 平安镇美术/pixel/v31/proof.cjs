// 双击画册的 file: 路径。--play 额外按实时时钟跑完三段及变速对照。
const fs = require('node:fs'),
  path = require('node:path')
const { pathToFileURL, fileURLToPath } = require('node:url')
const assert = require('node:assert/strict')
const { chromium } = require('playwright')
const out = path.resolve(process.argv[2], 'screen')
assert(path.relative(path.resolve(__dirname, '../../..'), out).startsWith('..' + path.sep))
fs.mkdirSync(out, { recursive: true })
async function run() {
  const browser = await chromium.launch({ channel: 'chrome' })
  const errors = []
  try {
    for (const width of [390, 1360]) {
      const p = await browser.newPage({ viewport: { width, height: 870 } })
      p.on('pageerror', (e) => errors.push(String(e)))
      p.setDefaultTimeout(8000)
      const snap = (name) => p.screenshot({ path: path.join(out, name + width + '.png') })
      const ready = () =>
        p.waitForFunction(() => video.readyState >= 2 && !video.seeking && video.style.visibility === 'visible')
      const check = async (n) => {
        await ready()
        const data = await p.evaluate(() => [
          frame,
          Math.floor(video.currentTime * 30) - first,
          video.videoWidth,
          $('error').textContent,
        ])
        assert.deepEqual(data.slice(0, 2), [n, n])
        assert(data[2] > 0)
        assert.equal(data[3], '')
      }
      const shot = async (i) => {
        await p.locator('#shots button').nth(i).click()
        await check(0)
      }
      const mode = async (key) => {
        await p.click(`[data-mode="${key}"]`)
        await ready()
      }
      await p.goto(pathToFileURL(path.resolve(__dirname, '../../平安镇画册.html')).href)
      await snap('book')
      await p.click('.hero a[href="pixel/v31/index.html"]')
      await p.waitForURL('**/v31/index.html')
      await check(0)
      for (const url of await p.locator('a').evaluateAll((a) => a.map((el) => el.href)))
        assert(fs.existsSync(fileURLToPath(url)), url)
      await p.getByText('F090 初触').click()
      await check(90)
      await p.click('#back')
      await check(89)
      await p.click('#next')
      await check(90)
      await mode('night')
      await check(90)
      await snap('night')
      await p.selectOption('#zoom', '2')
      assert(await p.evaluate(() => $('window').scrollWidth > $('window').clientWidth))
      await p.selectOption('#zoom', '0')
      await p.click('#full')
      await p.waitForFunction(() => !!document.fullscreenElement)
      await p.click('#full')
      await p.waitForFunction(() => !document.fullscreenElement)
      for (const [i, keys] of [['routes', 'body'], ['lion'], ['nuzzle', 'close', 'before', 'plain']].entries()) {
        await shot(i)
        for (const key of keys) {
          await mode(key)
          await check(0)
          await p.evaluate(() => seek(120))
          await check(120)
          await snap(key)
          assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
          await p.evaluate(() => seek(0))
        }
      }
      await p.click('#restart')
      await p.waitForFunction(() => frame >= 6)
      await p.click('#play')
      assert(await p.evaluate(() => video.paused))
      await shot(0)
      await p.check('#loop')
      await p.evaluate(() => seek(175))
      await check(175)
      await p.click('#play')
      await p.waitForFunction(() => frame < 30 && !video.paused)
      await p.click('#play')
      await p.uncheck('#loop')
      if (width === 1360 && process.argv.includes('--play')) {
        for (const [i, key, rate] of [
          [0, 'plain', 1],
          [1, 'plain', 1],
          [2, 'plain', 1],
          [2, 'close', 0.5],
          [0, 'routes', 0.5],
          [1, 'night', 1],
          [2, 'night', 1],
          [2, 'before', 1],
          [2, 'close', 0.25],
        ]) {
          await shot(i)
          await mode(key)
          await p.selectOption('#rate', String(rate))
          const t = Date.now()
          await p.click('#restart')
          await p.waitForFunction(() => frame === 179 && video.paused, null, { timeout: 30000 })
          await check(179)
          const ms = Date.now() - t
          assert(ms > 5750 / rate && ms < 6100 / rate + 1000)
          console.log(i, key, rate, ms, await p.evaluate(() => video.getVideoPlaybackQuality().droppedVideoFrames))
        }
      }
      await p.close()
    }
    assert.deepEqual(errors, [])
    console.log(browser.version(), 'file: OK')
  } finally {
    await browser.close()
  }
}
run().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
