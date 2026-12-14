// 双击画册的环境：无服务、无登录、离线；可选 --shots 输出 390 宽实拍。
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const { pathToFileURL, fileURLToPath } = require('node:url')
const album = pathToFileURL(path.join(__dirname, 'index.html')).href
const shots = process.argv.includes('--shots')
async function check(browser, width) {
  const page = await browser.newPage({
    viewport: { width, height: 844 },
    isMobile: width < 600,
    hasTouch: width < 600,
  })
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('request', (r) => {
    if (/^https?:/.test(r.url())) errors.push(r.url())
  })
  await page.goto(album)
  const pick = page.locator('#work')
  const read = () =>
    pick.evaluate(async (img) => {
      await img.decode()
      return [img.naturalWidth, img.naturalHeight]
    })
  const fits = async () =>
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width)
  assert.deepEqual(await read(), width < 600 ? [1080, 1350] : [3840, 2160])
  await fits()
  if (shots) await page.screenshot({ path: path.join(process.env.TEMP, `album-${width}.jpg`), quality: 93 })
  for (const button of await page.locator('#works button').all()) {
    await button.click()
    const k = await button.getAttribute('data-pic')
    assert.deepEqual(await read(), { card: [1080, 1350], vertical: [1080, 1920] }[k] || [3840, 2160])
    await fits()
    assert.equal(await page.getAttribute('#size', 'href'), `art/${k}.png`)
    if (shots && width === 390 && k === 'vertical')
      await page.screenshot({ path: path.join(__dirname, 'art/mobile.jpg'), quality: 93 })
  }
  const links = await page.locator('a').evaluateAll((as) => as.map((a) => a.href))
  for (const x of links) {
    const u = new URL(x)
    assert(fs.existsSync(fileURLToPath(u)), x)
    if (u.hash && u.pathname === new URL(album).pathname) assert.equal(await page.locator(u.hash).count(), 1)
  }
  assert.equal(await page.locator('#cameras a').count(), 12)
  await page.evaluate(async () => {
    for (const img of document.images) {
      img.loading = 'eager'
      await img.decode()
    }
  })
  await fits()
  await page.waitForFunction(() => document.querySelector('video').readyState >= 1)
  const jump = async (f) => {
    await page.locator('.controls input').evaluate((s, f) => {
      s.value = f
      s.dispatchEvent(new Event('input'))
    }, f)
    await page.waitForFunction(() => !document.querySelector('video').seeking)
  }
  await jump(238)
  await page.click('#prev')
  assert.equal(await page.inputValue('.controls input'), '237')
  await page.click('#next')
  await page.waitForFunction(() => !document.querySelector('video').seeking)
  assert.equal(await page.textContent('.controls output'), 'F238')
  assert(Math.abs((await page.locator('video').evaluate((v) => v.currentTime)) - 148 / 30) < 0.02)
  await page.click('#rate')
  assert.equal(await page.locator('video').evaluate((v) => v.playbackRate), 0.5)
  await page.locator('video').evaluate((v) => v.play())
  await page.waitForFunction(() => document.querySelector('video').currentTime > 5.01)
  await jump(359)
  await page.click('#next')
  assert.equal(await page.inputValue('.controls input'), '359')
  assert.deepEqual(errors, [])
  await page.close()
  console.log(width, 'px：构图、原图、离线链接、机位、灰模播放/半速/步进通过')
}
async function main() {
  const browser = await chromium.launch({ channel: 'chrome' })
  try {
    for (const width of [320, 390, 1440]) await check(browser, width)
  } finally {
    await browser.close()
  }
}
main().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
