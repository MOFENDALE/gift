// 离线画册回归。加 --play 以墙钟完整播放八片三速；不通过 seek 伪造播放。
const { chromium } = require('playwright'),
  path = require('node:path'),
  fs = require('node:fs'),
  { pathToFileURL, fileURLToPath } = require('node:url'),
  assert = require('node:assert/strict')
const counts = { lion: 240, door: 120, pair: 135, turn: 96, face: 60, wave: 48, grip: 54, point: 48 }
const marks = { lion: 12, door: 91, pair: 61, turn: 81, face: 52, wave: 91, grip: 61, point: 106 }
;(async () => {
  const browser = await chromium.launch({ channel: 'chrome' })
  const shots = fs.mkdtempSync(path.join(require('node:os').tmpdir(), 'pingan-proof-'))
  console.log(shots)
  try {
    const t = await browser.newPage({ viewport: { width: 1320, height: 960 } }),
      errors = []
    t.on('pageerror', (e) => errors.push(e.message))
    t.on('requestfailed', (r) => {
      if (r.failure()?.errorText !== 'net::ERR_ABORTED') errors.push(r.url())
    })
    await t.goto(pathToFileURL(path.join(__dirname, 'index.html')).href + '#player')
    for (const [k, count] of Object.entries(counts)) {
      if (k !== 'lion') await t.click(`#reels [data-key="${k}"]`)
      await t.waitForSelector(`#screen[data-ready="${k}"]`)
      assert.equal(await t.locator('#scrub').getAttribute('max'), String(count - 1))
      await t.click('#next')
      assert.equal(await t.inputValue('#scrub'), '1')
      await t.click('#prev')
      await t.click('#prev')
      assert.equal(await t.inputValue('#scrub'), '0')
      await t.click('#markers button:nth-child(3)')
      assert.ok(+(await t.inputValue('#scrub')) > 0)
      await t.click(`#markers [data-key="${marks[k]}"]`)
      const shot = async () => (await t.locator('#screen').screenshot()).toString('base64')
      const before = await shot(),
        marker = await t.inputValue('#scrub')
      await t.click('#prior')
      assert.ok(before !== (await shot()), `${k} expected a visible change`)
      assert.equal(await t.inputValue('#scrub'), marker)
      await t.click('#new')
      assert.ok(before === (await shot()))
      for (const mode of ['alpha', 'shadow', 'actor', 'scene']) {
        await t.selectOption('#mode', mode)
        await t.waitForSelector(`#screen[data-ready="${k}"]`)
        await t.locator('#screen').screenshot({ path: path.join(shots, `${k}-${mode}.png`) })
      }
      if (k === 'lion') await t.screenshot({ path: path.join(shots, 'desktop.png') })
      const links = await t.locator('#player a').evaluateAll((els) => els.map((e) => e.href))
      for (const url of links) assert(fs.existsSync(fileURLToPath(url)), url)
      await t.click('#markers button:last-child')
      await t.click('#next')
      assert.equal(+(await t.inputValue('#scrub')), count - 1)
      for (const speed of ['1', '0.5', '0.25']) {
        await t.selectOption('#speed', speed)
        await t.click('#go')
        await t.waitForFunction(
          () =>
            +document.getElementById('scrub').value > 0 &&
            document.getElementById('go').textContent === '暂停',
        )
        if (process.argv.includes('--play'))
          await t.waitForFunction(() => document.getElementById('go').textContent === '重播', null, {
            timeout: 42000,
          })
        else {
          await t.click('#go')
          await t.click('#markers button:last-child')
        }
        assert.equal(+(await t.inputValue('#scrub')), count - 1)
      }
      if (['wave', 'grip', 'point'].includes(k)) {
        await t.click(`#focus [data-key="${k}:${marks[k]}"]`)
        await t.waitForSelector(`#screen[data-ready="${k}"]`)
        assert.ok(before === (await shot()))
        await t.click('#return')
        await t.waitForSelector(`#screen[data-ready="${k === 'wave' ? 'door' : 'pair'}"]`)
        assert.equal(+(await t.inputValue('#scrub')), marks[k])
      }
      console.log(k, count)
    }
    await t.setViewportSize({ width: 390, height: 844 })
    for (const k of Object.keys(counts)) {
      await t.click(`#reels [data-key="${k}"]`)
      await t.waitForSelector(`#screen[data-ready="${k}"]`)
      await t.click(`#markers [data-key="${marks[k]}"]`)
      await t.selectOption('#zoom', '480')
      assert.equal(
        (await t.locator('#screen').boundingBox()).width,
        { wave: 160, grip: 96, point: 96 }[k] || 480,
      )
      await t.selectOption('#zoom', '390')
      assert(await t.evaluate(() => document.body.scrollWidth <= innerWidth))
      await t.locator('#screen').screenshot({ path: path.join(shots, `${k}-390.png`) })
    }
    await t.click('#reels [data-key="lion"]')
    await t.waitForSelector('#screen[data-ready="lion"]')
    await t.click('#markers [data-key="84"]')
    for (const z of [390, 480, 960, 1440, 1920, 0]) {
      await t.selectOption('#zoom', String(z))
      assert.equal((await t.locator('#screen').boundingBox()).width, z || 390)
      assert(await t.evaluate(() => document.body.scrollWidth <= innerWidth))
    }
    await t.evaluate(() => scrollTo(0, 0))
    await t.screenshot({ path: path.join(shots, 'mobile.png') })
    for (const num of ['0', '1', '2', '3']) {
      await t.selectOption('#pose', num)
      await t.evaluate(() => Promise.all(['old', 'modern'].map((k) => document.getElementById(k).decode())))
    }
    for (const k of ['A', 'C', 'B']) {
      await t.click(`#density [data-key="${k}"]`)
      await t.evaluate(() => document.getElementById('world').decode())
    }
    const urls = await t.evaluate(() => Array.from(document.links, (e) => e.href))
    for (const url of urls) assert(fs.existsSync(fileURLToPath(url)), url)
    await t.evaluate(() =>
      Promise.all(
        Array.from(document.images, (im) => {
          im.loading = 'eager'
          return im.decode()
        }),
      ),
    )
    assert.deepEqual(errors, [])
    console.log('OK')
  } finally {
    await browser.close()
  }
})()
