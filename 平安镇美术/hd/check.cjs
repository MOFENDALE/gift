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
  await page.click('[data-at="401"]')
  await checkShot(first, 401)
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
  const playThrough = async (v) => {
    v.loop = false
    for (const rate of [1, 0.5]) {
      v.playbackRate = rate
      const events = new AbortController()
      const { signal } = events
      let timer
      try {
        const done = new Promise((resolve, reject) => {
          v.addEventListener('ended', resolve, { signal })
          v.addEventListener('error', () => reject(Error(v.error.message)), { signal })
          timer = setTimeout(() => reject(Error('preview did not end')), 9000)
        })
        await Promise.all([v.play(), done])
      } finally {
        events.abort()
        clearTimeout(timer)
      }
    }
  }
  const take = page.locator('#listen video')
  const checkFrame = async (fps, frame) => {
    await page.waitForFunction(
      ([fps, frame]) => {
        const v = document.querySelector('#listen video')
        return (
          v.src.endsWith(`listen${fps}.mp4`) &&
          !v.seeking &&
          v.readyState >= 2 &&
          Math.abs(v.currentTime - (frame - 261) / 30) < 0.008
        )
      },
      [fps, frame],
    )
    assert.deepEqual(await take.evaluate((v) => [v.videoWidth, v.videoHeight, v.duration]), [1920, 1080, 1.5])
    assert.equal(await page.textContent('#listen output'), `F${frame}`)
    assert.equal(await page.getAttribute('#separate', 'href'), `reel/listen${fps}.mp4`)
    assert.equal(await page.getAttribute(`#listen [data-take="${fps}"]`, 'aria-pressed'), 'true')
    await fits()
  }
  const pad = page.locator('#listen .controls button')
  await checkFrame('Ink', 261)
  await pad.nth(1).click()
  await checkFrame('Ink', 262)
  await page.click('[data-take="30"]')
  await checkFrame(30, 262)
  await page.click('[data-take="60"]')
  await checkFrame(60, 262)
  await pad.nth(0).click()
  await checkFrame(60, 261.5)
  await take.evaluate((v) => {
    v.src = 'reel/missing.mp4'
  })
  await page.waitForSelector('#listen [role=status]')
  await page.click('[data-take="60"]')
  await checkFrame(60, 261.5)
  assert(await page.locator('#listen [role=status]').isHidden())
  await pad.nth(2).click()
  await page.click('[data-take="30"]')
  await checkFrame(30, 261)
  assert.equal(await take.evaluate((v) => v.playbackRate), 0.5)
  assert.equal(await take.evaluate((v) => v.controls), false)
  await page.click('#watch')
  await page.waitForFunction(() => document.querySelector('#watch').textContent === '暂停')
  await take.click()
  await page.waitForFunction(() => document.querySelector('#watch').textContent === '播放')
  await page.locator('#listen input').evaluate((slider) => {
    slider.value = '261'
    slider.dispatchEvent(new Event('input'))
  })
  for (const fps of ['Ink', 30, 60]) {
    await page.click(`[data-take="${fps}"]`)
    await checkFrame(fps, 261)
    await take.evaluate(playThrough)
    await page.locator('#listen input').evaluate((el) => {
      el.value = '261'
      el.dispatchEvent(new Event('input'))
    })
    await checkFrame(fps, 261)
  }
  const trial = page.locator('#answer video')
  const checkTrial = async (key, suffix, frame) => {
    const file = `threshold/${key}${suffix}.mp4`
    await page.waitForFunction(
      ([file, frame]) => {
        const v = document.querySelector('#answer video')
        return (
          v.src.endsWith(file) &&
          !v.seeking &&
          v.readyState >= 2 &&
          Math.abs(v.currentTime - (frame - 306) / 30) < 0.008
        )
      },
      [file, frame],
    )
    assert.equal(await page.textContent('#answer output'), `F${frame}`)
    assert.equal(await page.getAttribute('#answer .switch a', 'href'), file)
    assert.equal(await page.getAttribute(`[data-cut="${key}"]`, 'aria-pressed'), 'true')
    assert.equal(await page.getAttribute(`[data-aspect="${suffix}"]`, 'aria-pressed'), 'true')
    assert.deepEqual(
      await trial.evaluate((v) => [v.videoWidth, v.videoHeight, v.duration, v.controls]),
      suffix ? [1080, 1920, 1.8, false] : [1920, 1080, 1.8, false],
    )
    await fits()
  }
  const seek = async (f) =>
    page.locator('#answer input').evaluate((el, n) => {
      el.value = n
      el.dispatchEvent(new Event('input'))
    }, f)
  const portrait = width < 600 ? '-v' : ''
  await checkTrial('home', portrait, 306)
  const height = width === 320 ? 568 : 844
  await page.setViewportSize({ width, height })
  await page.locator('#answer').evaluate((el) => el.scrollIntoView())
  const controls = await page.locator('#answer .controls').boundingBox()
  const image = await trial.boundingBox()
  assert(image.y >= 0 && image.y + image.height <= controls.y && controls.y + controls.height <= height)
  await seek(320)
  await page.locator('#answer .controls button').nth(2).click()
  await page.click('[data-cut="light"]')
  await checkTrial('light', portrait, 320)
  assert.equal(await trial.evaluate((v) => v.playbackRate), 0.5)
  await trial.evaluate((v) => {
    v.src = 'threshold/missing.mp4'
  })
  await page.waitForSelector('#answer [role=status]')
  await page.click('[data-cut="light"]')
  await checkTrial('light', portrait, 320)
  assert(await page.locator('#answer [role=status]').isHidden())
  await seek(359)
  await page.locator('#answer .controls button').nth(1).click()
  for (const suffix of [portrait ? '' : '-v', portrait]) {
    await page.click(`[data-aspect="${suffix}"]`)
    for (const cut of ['light', 'home']) {
      await page.click(`[data-cut="${cut}"]`)
      await checkTrial(cut, suffix, 359)
      await seek(306)
      await checkTrial(cut, suffix, 306)
      await trial.evaluate(playThrough)
      await seek(359)
      await checkTrial(cut, suffix, 359)
    }
  }
  if (width === 390) {
    await page.click('#answer a[href="grandmother/answer.mp4"]')
    await page.waitForURL('**/grandmother/answer.mp4')
    const closeup = page.locator('video')
    await closeup.evaluate((v) => {
      v.muted = true
      v.currentTime = 0
    })
    await closeup.evaluate(playThrough)
    assert.deepEqual(
      await closeup.evaluate((v) => [v.videoWidth, v.videoHeight, Math.round(v.duration * 30)]),
      [1080, 1920, 26],
    )
  }
  assert.deepEqual(errors, [])
  await page.close()
  console.log(
    width,
    'px：构图、原图、离线链接、机位、试剪换幅/静音/缺片重试、半速/步进与朱墨、三维 30/60、西院横竖四片双速实播通过',
  )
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
