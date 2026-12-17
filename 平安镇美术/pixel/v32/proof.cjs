// 实测双击入口。--play 让浏览器跑完整片，不用 seek 代替原速播放。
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
      p.setDefaultTimeout(8500)
      const snap = (name) => p.screenshot({ path: path.join(out, name + width + '.png') })
      const ready = () =>
        p.waitForFunction(() => video.readyState >= 2 && !video.seeking && video.style.visibility === 'visible')
      async function check(f) {
        await ready()
        assert.deepEqual(
          await p.evaluate(() => [
            frame,
            Math.floor(video.currentTime * 30),
            Math.round(video.duration * 30),
            $('error').textContent,
          ]),
          [f, f, +(await p.getAttribute('#seek', 'max')) + 1, ''],
        )
      }
      await p.goto(pathToFileURL(path.resolve(__dirname, '../../平安镇画册.html')).href)
      await snap('book')
      await p.click('.hero .premiere')
      await p.waitForURL('**/v32/index.html')
      await check(0)
      for (const url of await p.locator('a').evaluateAll((links) => links.map((a) => a.href))) {
        assert(fs.existsSync(fileURLToPath(url)), url)
      }
      await p.getByText('F090 初触').click()
      await check(90)
      await p.click('#back')
      await check(89)
      await p.click('#next')
      await check(90)
      await p.keyboard.press('ArrowLeft')
      await check(89)
      await p.keyboard.press('ArrowRight')
      await check(90)
      await p.selectOption('#scene', '-night')
      await check(90)
      await snap('single')
      await p.selectOption('#zoom', '2')
      assert(await p.evaluate(() => $('window').scrollWidth > $('window').clientWidth))
      await p.selectOption('#zoom', '0')
      await p.click('#full')
      await p.waitForFunction(() => !!document.fullscreenElement)
      await p.selectOption('#zoom', '2')
      assert(await p.evaluate(() => video.clientHeight === video.videoHeight * 2))
      await p.selectOption('#zoom', '0')
      await p.click('#full')
      await p.waitForFunction(() => !document.fullscreenElement)
      for (const i of [0, 1, 2]) {
        await p.locator('#shots button').nth(i).click()
        await check(0)
        const f = [101, 49, 117][i]
        await p.evaluate((n) => seek(n), f)
        for (const mode of ['', '-night']) {
          await p.selectOption('#scene', mode)
          await check(f)
          const n = i ? 3 : 2
          assert.equal(await p.locator('#views button:visible').count(), n + 1)
          for (let v = n; v >= 0; v--) {
            await p.locator('#views button').nth(v).click()
            await check(f)
            assert(
              await p.evaluate(
                ({ v, n }) => {
                  const box = $('frame').getBoundingClientRect(),
                    r = video.getBoundingClientRect()
                  return (
                    document.documentElement.scrollWidth <= innerWidth &&
                    Math.abs(r.width / box.width - (v ? n : 1)) < 0.01 &&
                    Math.abs(box.left - r.left - Math.max(v - 1, 0) * box.width) < 1
                  )
                },
                { v, n },
              ),
            )
          }
          await snap('shot' + i + mode)
          if (width === 1360 && process.argv.includes('--play')) {
            const start = Date.now()
            await p.click('#restart')
            await p.waitForFunction(() => video.ended)
            const ms = Date.now() - start
            const duration = i === 1 ? 3000 : 6000
            assert(Math.abs(ms - duration) < 900)
            console.log(
              i,
              mode || 'plain',
              ms,
              await p.evaluate(() => video.getVideoPlaybackQuality().droppedVideoFrames),
            )
            await p.evaluate((n) => seek(n), f)
            await check(f)
          }
        }
      }
      await p.check('#loop')
      await p.evaluate(() => seek(175))
      await check(175)
      await p.click('#play')
      await p.waitForFunction(() => frame < 30 && !video.paused)
      await p.click('#play')
      await p.uncheck('#loop')
      await p.selectOption('#rate', '0.5')
      await p.click('#restart')
      await p.waitForFunction(() => frame > 6)
      await p.locator('#views button').nth(2).click()
      assert(await p.evaluate(() => video.playbackRate === 0.5 && !video.paused))
      await p.click('#play')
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
