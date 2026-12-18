// Chrome file: 回归，不需要服务器。数据只写到隔离的临时浏览上下文。
const { chromium } = require('playwright'),
  assert = require('node:assert/strict'),
  { pathToFileURL } = require('node:url')
async function check(browser, width) {
  const page = await browser.newPage({
    viewport: { width, height: 844 },
    hasTouch: width < 600,
    isMobile: width < 600,
    reducedMotion: 'reduce',
  })
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('requestfailed', (r) => {
    if (!r.failure().errorText.includes('ABORTED')) errors.push(r.url())
  })
  await page.goto(pathToFileURL(__dirname + '/index.html').href)
  assert.equal(await page.locator('#kin article').count(), 6)
  await page.locator('#prints summary').click()
  await page.evaluate(async () => {
    for (const img of document.images) {
      img.loading = 'eager'
      await img.decode()
    }
  })
  for (const [i, tab] of (await page.locator('#tabs button').all()).entries()) {
    await tab.click()
    const plates = page.locator('#plates canvas')
    assert.equal(await plates.count(), [5, 7, 8, 10][i])
    assert(
      await plates.evaluateAll((cs) =>
        cs.every((c) =>
          c
            .getContext('2d')
            .getImageData(0, 0, c.width, c.height)
            .data.some((x, k) => k % 4 === 3 && x === 255),
        ),
      ),
    )
    await plates.last().click()
    assert.equal(await page.locator('dialog[open] canvas').getAttribute('width'), '2048')
    await page.click('#zoom')
    assert(await page.locator('figure').evaluate((el) => el.scrollLeft > 0))
    await page.click('#exit')
  }
  await page.locator('#motion iframe').scrollIntoViewIfNeeded()
  const act = page.frameLocator('#motion iframe')
  await act.locator('#next').click()
  assert.equal(await act.locator('#frame').inputValue(), '1')
  await act.locator('#rate').selectOption('0.5')
  await act.locator('#list button').nth(10).click()
  await act.locator('#play').click()
  await act.locator('#frame').evaluate((e) => {
    e.value = '57'
    e.dispatchEvent(new Event('input'))
  })
  assert(await act.locator('#error').isHidden())
  assert.match(await act.locator('#time').textContent(), /F057/)
  for (const leaf of await page.locator('#leaves button').all()) {
    await leaf.click()
    assert(await page.locator('#line').textContent())
  }
  const garden = page.frameLocator('#court iframe')
  await page.locator('#court iframe').scrollIntoViewIfNeeded()
  for (const count of [1, 0, 5, 10, 30, 100]) {
    await page.locator('#counts').getByText(String(count), { exact: true }).click()
    await garden.locator('body').waitFor()
    await page.waitForFunction(
      (n) => Array.from(document.querySelectorAll('iframe')).some((i) => i.src.endsWith('count=' + n)),
      count,
    )
    const f = page.frames().find((f) => f.url().includes('garden/'))
    await f.waitForURL('**/garden/index.html?count=' + count)
    await f.waitForLoadState('load')
    assert.equal(await garden.locator('#knots button').count(), count)
    if (!count) {
      assert(await garden.locator('#find').isHidden())
      continue
    }
    await garden.locator('#find').click()
    await garden.locator('#position').selectOption(String(count - 1))
    assert.equal(await garden.locator('#position').inputValue(), String(count - 1))
    await garden.locator('#close').click()
  }
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  assert.deepEqual(errors, [])
  console.log(`${width}：画册、设定、审片、庭院六档通过`)
  await page.close()
}
;(async () => {
  const browser = await chromium.launch({ channel: 'chrome' })
  try {
    for (const w of [390, 320, 1440]) await check(browser, w)
  } finally {
    await browser.close()
  }
})()
