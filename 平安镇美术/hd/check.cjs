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
  const main = page.locator('#feature video')
  const checkShot = async (name, f) => {
    await page.waitForFunction(
      ([name, f]) => {
        const v = document.querySelector('#feature video')
        return (
          v.readyState >= 2 &&
          !v.seeking &&
          v.src.endsWith(`/${name}.mp4`) &&
          Math.abs(v.currentTime - f / 30) < 0.01
        )
      },
      [name, f],
    )
    assert.deepEqual(
      await main.evaluate((v) => [v.videoWidth, v.videoHeight, v.duration]),
      name === 'landscape' ? [1920, 1080, 18] : [1080, 1920, 18],
    )
    assert.equal(await page.inputValue('#feature input'), String(f))
    assert.equal(await page.getAttribute('#full', 'href'), `reel/${name}.mp4`)
    await fits()
  }
  const [first, second] = width < 600 ? ['portrait', 'landscape'] : ['landscape', 'portrait']
  await checkShot(first, 0)
  await page.click('#quiet')
  await main.evaluate((v) => v.play())
  await page.waitForFunction(() => document.querySelector('#feature video').currentTime > 0.12)
  await page.click('[data-at="334"]')
  await checkShot(first, 334)
  await page.locator('#feature .controls button').nth(2).click()
  await page.click(`[data-shot="${second}"]`)
  await checkShot(second, 334)
  assert.deepEqual(await main.evaluate((v) => [v.playbackRate, v.muted, v.paused]), [0.5, true, true])
  const step = page.locator('#feature .controls button')
  await step.nth(0).click()
  await checkShot(second, 333)
  await step.nth(1).click()
  await checkShot(second, 334)
  await page.click(`[data-shot="${first}"]`)
  await checkShot(first, 334)
  await main.evaluate((v) => v.play())
  await page.waitForFunction(() => document.querySelector('#feature video').currentTime > 11.23)
  await page.click('[data-at="463"]')
  await checkShot(first, 463)
  await main.evaluate((v) => {
    v.src = 'reel/missing.mp4'
  })
  await page.waitForSelector('#feature [role=status]')
  await page.click(`[data-shot="${first}"]`)
  await checkShot(first, 463)
  await page.waitForFunction(() => document.querySelector('#study video').readyState >= 1)
  const jump = async (f) => {
    await page.locator('#study .controls input').evaluate((s, f) => {
      s.value = f
      s.dispatchEvent(new Event('input'))
    }, f)
    await page.waitForFunction(() => !document.querySelector('#study video').seeking)
  }
  await jump(238)
  await page.click('#prev')
  assert.equal(await page.inputValue('#study .controls input'), '237')
  await page.click('#next')
  await page.waitForFunction(() => !document.querySelector('#study video').seeking)
  assert.equal(await page.textContent('#study .controls output'), 'F238')
  assert(Math.abs((await page.locator('#study video').evaluate((v) => v.currentTime)) - 148 / 30) < 0.02)
  await page.click('#rate')
  assert.equal(await page.locator('#study video').evaluate((v) => v.playbackRate), 0.5)
  await page.locator('#study video').evaluate((v) => v.play())
  await page.waitForFunction(() => document.querySelector('#study video').currentTime > 5.01)
  await jump(359)
  await page.click('#next')
  assert.equal(await page.inputValue('#study .controls input'), '359')
  assert.deepEqual(errors, [])
  await page.close()
  console.log(width, 'px：构图、原图、离线链接、机位、试剪换幅/静音/缺片重试、双播放器半速/步进通过')
}
// Run one player at a time. Screenshots or competing playback skew browser presentation counters.
async function screen(browser, width) {
  const page = await browser.newPage({ viewport: { width, height: 844 }, isMobile: width === 390 })
  await page.goto(album + '#film')
  await page.waitForFunction(() => document.querySelector('#feature video').readyState >= 2)
  const film = page.locator('#feature video')
  for (const rate of [1, 0.5]) {
    if (rate === 0.5) {
      await page.click('#quiet')
      await page.locator('#feature .controls button').nth(2).click()
    }
    const measured = await film.evaluate(async (v) => {
      const before = v.getVideoPlaybackQuality(),
        start = performance.now()
      const end = new Promise((resolve, reject) => {
        v.onended = resolve
        v.onerror = reject
        setTimeout(() => reject(Error('play timeout')), 48000)
      })
      await v.play()
      await end
      const after = v.getVideoPlaybackQuality()
      return {
        ms: Math.round(performance.now() - start),
        width: v.videoWidth,
        total: after.totalVideoFrames - before.totalVideoFrames,
        dropped: after.droppedVideoFrames - before.droppedVideoFrames,
        rate: v.playbackRate,
        muted: v.muted,
      }
    })
    assert.equal(measured.rate, rate)
    assert.equal(measured.muted, rate === 0.5)
    assert(Math.abs(measured.ms - 18000 / rate) < 2500)
    console.log(width, measured)
  }
  await page.close()
}
async function main() {
  const browser = await chromium.launch({ channel: 'chrome' })
  try {
    if (process.argv.includes('--screen')) {
      for (const width of [390, 1440]) await screen(browser, width)
    } else for (const width of [320, 390, 1440]) await check(browser, width)
  } finally {
    await browser.close()
  }
}
main().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
