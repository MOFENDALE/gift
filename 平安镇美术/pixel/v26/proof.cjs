// node proof.cjs E:/礼临时工作区/V26/chrome [--play]
const assert = require('node:assert/strict')
const path = require('node:path')
const fs = require('node:fs')
const { fileURLToPath, pathToFileURL } = require('node:url')
const { chromium } = require('playwright')
const out = process.argv[2]
fs.mkdirSync(out, { recursive: true })
async function main() {
  const browser = await chromium.launch({ channel: 'chrome' }),
    errors = []
  try {
    for (const [width, dpr] of [
      [360, 2],
      [390, 3],
      [430, 3],
      [1360, 1],
    ]) {
      const p = await browser.newPage({ viewport: { width, height: 860 }, deviceScaleFactor: dpr })
      p.on('pageerror', (e) => errors.push(e.message))
      await p.goto(pathToFileURL(path.join(__dirname, 'index.html')).href)
      const images = () => p.evaluate(() => Promise.all(Array.from(document.images, (a) => a.decode())))
      await images()
      await p.screenshot({ path: path.join(out, width + '.png') })
      assert.equal(await p.evaluate(() => document.documentElement.scrollWidth), width)
      await p.click('#reveal')
      assert.ok(await p.isVisible('#answer'))
      await p.click('#reveal')
      assert.equal(await p.locator('.raw').count(), 24)
      for (const item of await p.locator('a').evaluateAll((aa) => aa.map((a) => a.href)))
        assert.ok(fs.existsSync(fileURLToPath(item)), item)
      for (const item of await p.locator('#sheets button').all()) {
        await item.click()
        await images()
        await p.locator('#zoom button').nth(2).click()
        assert.ok(await p.evaluate(() => plate.clientWidth === 2 * plate.naturalWidth))
        await p.locator('#zoom button').first().click()
      }
      if (width < 500) {
        await p.locator('#sizes button').nth([360, 390, 430].indexOf(width)).click()
        assert.equal((await p.locator('.phone').boundingBox()).width, width)
        const rect = await p
          .locator('.phone')
          .evaluate((el) => ({
            x: 0,
            y: Math.round(el.getBoundingClientRect().top + scrollY),
            width: el.clientWidth,
            height: el.clientHeight,
          }))
        await p.screenshot({ fullPage: true, clip: rect, path: path.join(out, `phone-${width}.png`) })
        assert.equal(await p.evaluate(() => document.documentElement.scrollWidth), width)
      }
      const seek = async (n) =>
        p.waitForFunction(
          (n) => !film.seeking && film.readyState >= 2 && Math.floor(film.currentTime * 24) === n,
          n,
        )
      for (const [i, n] of [96, 96, 120, 96].entries()) {
        await p.locator('#clips button').nth(i).click()
        await seek(0)
        assert.equal(await p.evaluate(() => film.duration * 24), n)
        await p.click('#next')
        await seek(1)
        await p.click('#prev')
        await seek(0)
        await p.locator('#marks button').last().click()
        await seek(await p.evaluate(() => +time.value))
        await p.locator('#time').fill('23')
        await seek(23)
        await p.click('#loop')
        await p.locator('#time').fill(String(n - 3))
        await seek(n - 3)
        await p.click('#go')
        await p.waitForFunction(() => film.currentTime < 1)
        await p.click('#go')
        await p.click('#loop')
        assert.ok(await p.evaluate(() => film.paused && !film.loop))
        if (width === 1360 && process.argv.includes('--play')) {
          for (const rate of [1, 0.5]) {
            if (rate === 0.5) await p.click('#half')
            await p.click('#again')
            await p.waitForFunction(() => film.ended)
            assert.equal(await p.evaluate(() => film.playbackRate), rate)
            console.log(
              i,
              rate,
              await p.evaluate(() => {
                const q = film.getVideoPlaybackQuality()
                return [q.totalVideoFrames, q.droppedVideoFrames]
              }),
            )
          }
          await p.click('#half')
        }
      }
      console.log(width, dpr, 'ok')
      await p.close()
    }
    assert.deepEqual(errors, [])
  } finally {
    await browser.close()
  }
}
main().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
