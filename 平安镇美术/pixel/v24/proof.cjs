// node proof.cjs <temporary directory> [--play]   Chrome, no local server or authentication.
const { chromium } = require('playwright'),
  assert = require('node:assert/strict'),
  fs = require('node:fs'),
  path = require('node:path'),
  { pathToFileURL, fileURLToPath } = require('node:url')
const dir = process.argv[2],
  href = pathToFileURL(path.resolve(__dirname, '../index.html')).href
const errors = []
const ready = async (t, clip, take, f) =>
  t.waitForFunction(
    ([k, n]) => {
      const c = document.querySelector('#projection')
      return c.dataset.ready === k && +c.dataset.frame === n
    },
    [clip + ':' + take, f],
  )
const button = (t, id, k) => t.click(`#${id} [data-key="${k}"]`)
const mark = async (t, k, f, ed = 'new') => {
  await button(t, 'moments', f)
  await ready(t, k, ed, f)
}
async function open(b, width, height, dpr) {
  const t = await b.newPage({ viewport: { width, height }, deviceScaleFactor: dpr })
  t.on('pageerror', (e) => errors.push(e.message))
  await t.addInitScript(() => {
    window.seen = []
    new MutationObserver((rs) => {
      for (const r of rs)
        if (r.target.id === 'projection' && r.attributeName === 'data-frame')
          seen.push([+r.target.dataset.frame, performance.now()])
    }).observe(document, { attributes: true, subtree: true, attributeFilter: ['data-frame'] })
  })
  await t.goto(href)
  await ready(t, 'pair', 'new', 254)
  assert(await t.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  console.log(width, dpr, 'first canvas ms', await t.evaluate(() => Math.round(seen[0][1])))
  return t
}
;(async () => {
  fs.mkdirSync(dir, { recursive: true })
  const b = await chromium.launch({ channel: 'chrome' })
  try {
    const t = await open(b, 1320, 960, 1)
    const view = t.locator('#projection')
    await t.screenshot({ path: path.join(dir, 'home.png') })
    for (const [k, n, f] of [
      ['pair', 312, 114],
      ['door', 180, 102],
      ['lion', 240, 146],
      ['turn', 144, 81],
      ['test', 120, 114],
    ]) {
      const test = k === 'test',
        ed = test ? '960' : 'new'
      await button(t, 'program', k)
      await ready(t, k, ed, test ? 114 : 0)
      await mark(t, k, f, ed)
      assert.equal(+(await t.locator('#timeline').getAttribute('max')), n - 1)
      const before = await view.screenshot()
      await button(t, 'takes', test ? '480' : 'old')
      await ready(t, k, test ? '480' : 'old', k === 'pair' ? 106 : f)
      assert(!before.equals(await view.screenshot()))
      await button(t, 'takes', ed)
      await ready(t, k, ed, f)
      assert(before.equals(await view.screenshot()))
      for (const link of await t.locator('#downloads a').evaluateAll((a) => a.map((x) => x.href)))
        assert(fs.existsSync(fileURLToPath(link)), link)
      await t.click('#forward')
      await ready(t, k, ed, f + 1)
      await t.click('#back')
      await ready(t, k, ed, f)
      await t.selectOption('#lens', { index: 1 })
      await t.waitForFunction(() => document.querySelector('#projection').width < 960)
      await t.selectOption('#scale', '2')
      assert(await view.evaluate((e) => e.clientWidth === e.width * 2))
      await t.selectOption('#scale', '0')
      await t.selectOption('#lens', { index: 0 })
      await t.waitForFunction(() => document.querySelector('#projection').width === 960)
      await t.locator('#timeline').evaluate((el) => {
        el.value = +el.max - 1
        el.dispatchEvent(new Event('input'))
      })
      await ready(t, k, ed, n - 2)
      await t.check('#repeat')
      await t.click('#play')
      await t.waitForFunction(
        () => +document.querySelector('#timeline').value <= +document.querySelector('#timeline').min + 10,
      )
      await t.click('#play')
      await t.uncheck('#repeat')
      if (process.argv.includes('--play'))
        for (const rate of [1, 0.5]) {
          await t.selectOption('#pace', String(rate))
          await t.evaluate(() => {
            seen = []
            document.querySelector('#restart').click()
          })
          await t.waitForFunction(
            () => document.querySelector('#play').textContent === '重播' && seen.length > 1,
            null,
            { timeout: 32000 },
          )
          await ready(t, k, ed, n - 1)
          const log = await t.evaluate(() => seen),
            ms = log.at(-1)[1] - log[0][1]
          const unique = new Set(log.map(([f]) => f)).size
          assert(
            log.every(([f], i) => !i || f > log[i - 1][0]),
            `${k} repeats or regresses`,
          )
          console.log(
            k,
            rate,
            unique,
            'frames',
            Math.round(ms),
            'ms',
            'max interval',
            Math.round(Math.max(...log.slice(1).map((e, i) => e[1] - log[i][1]))),
          )
          assert(unique >= (n - (test ? 96 : 0)) * 0.9)
        }
    }
    for (const link of await t.locator('a[href]').evaluateAll((a) => a.map((x) => x.href)))
      assert(fs.existsSync(fileURLToPath(link)), link)
    await t.close()
    for (const [w, h, d] of [
      [360, 800, 2],
      [390, 844, 2],
      [390, 844, 3],
      [430, 932, 3],
      [844, 390, 3],
    ]) {
      const p = await open(b, w, h, d)
      const canvas = p.locator('#projection')
      const snap = async (n) => canvas.screenshot({ path: path.join(dir, `${w}-${d}-${n}.png`) })
      assert((await canvas.boundingBox()).width >= Math.min(680, w) - 1)
      await snap('full')
      await p.screenshot({ path: path.join(dir, `${w}-${d}-screen.png`) })
      await p.selectOption('#scale', 'card')
      assert.equal(
        await canvas.evaluate((el) => el.clientWidth),
        Math.round(Math.min(530, (w * 690) / 750) - (w * 4) / 750),
      )
      await snap('card')
      await p.selectOption('#scale', '0')
      await button(p, 'program', 'test')
      for (const n of [480, 720, 960]) {
        await button(p, 'takes', n)
        await ready(p, 'test', n, 114)
        await snap(n)
      }
      for (const k of ['pair', 'door', 'lion', 'turn']) {
        await button(p, 'program', k)
        await mark(p, k, { pair: 174, door: 102, lion: 146, turn: 81 }[k])
        await snap(k)
      }
      await p.close()
    }
    assert.deepEqual(errors, [])
    console.log('OK')
  } finally {
    await b.close()
  }
})()
