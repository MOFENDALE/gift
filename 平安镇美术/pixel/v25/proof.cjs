// Run from anywhere. Verify file:// interaction and retain actual Chrome pixels in the supplied temp folder.
const { chromium } = require('playwright'),
  assert = require('node:assert/strict'),
  fs = require('node:fs'),
  path = require('node:path'),
  { pathToFileURL, fileURLToPath } = require('node:url')
const out = process.argv[2],
  errors = []
async function run() {
  fs.mkdirSync(out, { recursive: true })
  const b = await chromium.launch({ channel: 'chrome' })
  try {
    for (const [width, dpr] of [
      [1360, 1],
      [360, 2],
      [390, 3],
      [430, 3],
    ]) {
      const p = await b.newPage({ viewport: { width, height: 860 }, deviceScaleFactor: dpr })
      p.on('pageerror', (e) => errors.push(e.message))
      p.on('requestfailed', (r) => {
        if (r.failure().errorText !== 'net::ERR_ABORTED') errors.push(r.url())
      })
      await p.goto(pathToFileURL(path.join(__dirname, 'index.html')).href)
      if (width === 1360) {
        const gallery = p.url()
        for (const link of ['header a', 'footer a']) {
          await p.click(link)
          await p.click('a[href$="v25/index.html"]')
          assert.equal(p.url(), gallery)
        }
      }
      const check = () => p.evaluate(() => Promise.all([...document.images].map((im) => im.decode())))
      await check()
      assert.equal(await p.locator('#raw').getAttribute('href'), 'O/stand.png')
      assert.equal(await p.locator('.pick').count(), 4)
      assert.equal(
        await p
          .locator('.pick em')
          .allTextContents()
          .then((a) => a.join('')),
        '',
      )
      assert.equal(await p.locator('.pick[aria-pressed=true]').count(), 0)
      await p.screenshot({ path: path.join(out, width + '.png') })
      await p.click('#reveal')
      assert.deepEqual(
        await p
          .locator('.pick em')
          .allTextContents()
          .then((a) => a.map((x) => x[0])),
        ['B', 'O', 'C', 'A'],
      )
      await p.click('#reveal')
      for (const key of ['stand', 'tilt', 'ball', 'joy', 'up']) {
        await p.click(`#poses [data-key=${key}]`)
        await check()
        for (let i = 0; i < 4; i++) {
          await p.locator('.pick').nth(i).click()
          await check()
          assert.equal(await p.locator('#raw').getAttribute('href'), `${'BOCA'[i]}/${key}.png`)
          assert.equal(await p.evaluate(() => document.documentElement.scrollWidth), width)
          if (key === 'ball') {
            for (const z of width === 1360 ? ['n1', 'n2', 'n3', 'p360', 'p390', 'p430'] : [`p${width}`]) {
              await p.click(`#sizes [data-key=${z}]`)
              await check()
              const expected = +z.slice(1) * (z.startsWith('n') ? (i === 2 ? 384 : 192) : 1)
              assert.equal((await p.locator('#sample a img').boundingBox()).width, expected)
            }
            if (width < 500)
              await p
                .locator('#scene .frame')
                .nth(1)
                .screenshot({ path: path.join(out, `${width}-${i}.png`) })
          }
        }
        if (key === 'tilt') await p.locator('#line').screenshot({ path: path.join(out, `tilt${width}.png`) })
      }
      await p.locator('#scene').screenshot({ path: path.join(out, `scene${width}.png`) })
      assert.equal(await p.locator('#pages button').count(), 9)
      for (const el of await p.locator('#pages button').all()) {
        if (process.argv.includes('--capture') && (await el.getAttribute('data-key')) === 'phone') continue
        await el.click()
        await check()
        assert.equal(
          await p.locator('#sheet img').getAttribute('src'),
          (await el.getAttribute('data-key')) + '.png',
        )
      }
      for (const url of await p.locator('a').evaluateAll((a) => a.map((el) => el.href)))
        assert.ok(fs.existsSync(fileURLToPath(url)), url)
      console.log(width, 'DPR', dpr, 'ok')
      await p.close()
    }
    assert.deepEqual(errors, [])
  } finally {
    await b.close()
  }
}
run().catch((e) => {
  console.error(e, errors)
  process.exitCode = 1
})
