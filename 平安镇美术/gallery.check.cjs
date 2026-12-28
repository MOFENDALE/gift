// Playwright + 本机 Chrome；从本地文件打开，不要求 HTTP 服务、成片或微信登录。
const { chromium } = require('playwright')
const { pathToFileURL } = require('node:url')
const path = require('node:path')
const assert = require('node:assert/strict')
const album = pathToFileURL(path.join(__dirname, '平安镇画册.html')).href
async function check(browser, width) {
  const page = await browser.newPage({
    viewport: { width, height: 844 },
    isMobile: width < 600,
    hasTouch: width < 600,
  })
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  // 刻意延迟大图页，验证读图中点封面能开演。小屏同时模拟丢失音频。
  let release
  const held = new Promise((resolve) => {
    release = resolve
  })
  await page.route('**/actor/lion1.png', async (route) => {
    await held
    await route.continue()
  })
  if (width === 320) await page.route('**/sound/home.mp3', (route) => route.abort())
  await page.goto(album, { waitUntil: 'domcontentloaded' })
  await page.click('#watch')
  release()
  await page.waitForFunction(() => Number(document.querySelector('#clock').value) > 2, null, {
    timeout: 6000,
  })
  await page.click('#play')
  if (width === 320) assert(await page.isDisabled('#mute'))
  for (const id of ['views', 'weather', 'modes']) {
    for (const b of await page.locator('#' + id + ' button').all()) {
      await b.click()
      assert.equal(await b.getAttribute('aria-pressed'), 'true')
      // A lazy image below the fold may never resolve decode() until it is actually scrolled into view.
      if (id === 'views') await page.locator('#towns img').last().scrollIntoViewIfNeeded()
      const ok = await page.evaluate(async (id) => {
        const imgs = [...document.querySelectorAll(id === 'views' ? '#towns img' : '#season')]
        await Promise.all(imgs.map((i) => i.decode()))
        return (
          imgs.length === (id === 'views' ? 6 : 1) &&
          imgs.every((i) => i.naturalWidth === 800 && i.naturalHeight === 450) &&
          document.documentElement.scrollWidth <= innerWidth
        )
      }, id)
      assert.ok(ok, `${width}: ${id}`)
    }
  }
  for (const group of ['towns', 'fish', 'studies']) {
    const photos = page.locator(`#${group} a.image`)
    await photos.first().click()
    const n = await photos.count()
    assert(n === (group === 'fish' ? 3 : 6))
    for (let i = 0; i < n; i++) {
      assert.equal(
        await page.locator('#full').evaluate(async (img) => {
          await img.decode()
          return img.src
        }),
        await photos.nth(i).evaluate((a) => a.href),
      )
      await page.click('#forward')
    }
    await page.keyboard.press('Escape')
  }
  await page.locator('#clock').evaluate((el) => {
    el.value = '238'
    el.dispatchEvent(new Event('input'))
  })
  await page.click('#previous')
  assert.equal(await page.inputValue('#clock'), '237')
  await page.click('#next')
  assert.equal(await page.inputValue('#clock'), '238')
  await page.click('#speed')
  assert.equal(await page.getAttribute('#speed', 'aria-pressed'), 'true')
  await page.click('#again')
  assert.equal(await page.textContent('#play'), '暂停')
  assert.deepEqual(errors, [])
  // 各期共用首映样式，按作品地址验证入口，保留原有历史画册回归。
  for (const href of ['book/v62/index.html','book/v62/review/cat.html#C/red',
    'book/v62/portrait/angles-left.jpg','book/v62/portrait/angles.jpg','book/v62/portrait/turn.jpg',
    'book/v62/review/cat.html#step/red/right/36','book/v62/review/cat.html#proof/gold/turn/36',
    'book/v61/tempo/index.html#gold', 'book/v61/index.html?fps=60#choose',
    'book/v61/index.html', 'book/v61/review/cat.html#C/red', 'book/v61/review.html#flow/jade',
    'book/v61/review.html#daily', 'book/v61/review.html#compare',
    'book/v61/review.html#blind', 'book/v58/album.html', 'book/v57/index.html']) {
    assert(await page.locator(`.hero a[href="${href}"]`).isVisible(), href)
  }
  await page.locator('.hero a[href="book/v62/index.html?quiet=red"]').click()
  await page.waitForFunction(() => +document.querySelector('#stage').dataset.frame > 0)
  assert.equal(await page.locator('#page').isVisible(),false)
  assert.equal(await page.locator('#stage').getAttribute('data-ground'),'0')
  await page.goto(album)
  await page.locator('.hero a[href="book/v61/index.html?fps=60#choose"]').click()
  await page.locator('[data-go="try:gold"]').click()
  await page.locator('[data-go="audition"]').click()
  await page.waitForFunction(() => {
    const s = document.getElementById('stage')
    return s.dataset.clip === 'greet' && +s.dataset.tick >= 3
  })
  assert.equal(await page.locator('#stage video').getAttribute('src'), 'tempo/gold.webm')
  await page.goto(album)
  await page.locator('.hero a[href="book/v61/review.html"]').click()
  await page.locator('#cast button').first().waitFor()
  assert.equal(await page.locator('#cast button').count(), 6)
  assert.equal(await page.locator('nav [aria-current]').getAttribute('href'), '#all')
  await page.locator('#back').click()
  await page.locator('.hero a[href="book/v60/album.html"]').click()
  await page.waitForURL('**/v60/album.html')
  await page.locator('#portraits a').first().waitFor()
  assert.equal(await page.locator('#portraits a').count(), 6)
  await page.locator('#back').click()
  await page.locator('.hero a[href="book/v49/index.html"]').click()
  await page.waitForURL('**/v49/index.html')
  await page.waitForFunction(() => {
    const video = document.querySelector('video[data-key="new"]')
    return video.videoWidth === 1920 && video.currentTime > .1
  })
  await page.click('[data-film="06"]')
  await page.waitForFunction(() => {
    const videos = document.querySelectorAll('#pictures figure:not([hidden]) video')
    return videos.length === 2 && videos[0].duration === 7 && videos[1].duration === 9
  })
  await page.locator('header .back').click()
  await page.locator('.hero a[href="book/v48/index.html"]').click()
  await page.waitForURL('**/v48/index.html')
  await page.waitForFunction(() => {
    const movies = Array.from(document.querySelectorAll('#pictures figure:not([hidden]) video'))
    return movies.length === 2 && movies.every(v => v.videoWidth === 1920 && v.currentTime > .1)
  })
  await page.click('[data-film="roll"]')
  await page.waitForFunction(() => document.querySelectorAll('#pictures figure:not([hidden])').length === 3)
  await page.locator('header .back').click()
  await page.locator('.hero a[href="book/v47/index.html"]').click()
  await page.waitForURL('**/v47/index.html')
  await page.waitForFunction(() => document.querySelector('#rest').currentTime > 0.1)
  assert.equal(await page.locator('#rest').evaluate(v => v.videoWidth), 1920)
  await page.locator('header .back').click()
  await page.locator('.hero a[href="book/v47/index.html#pair"]').click()
  await page.waitForURL('**/v47/index.html#pair')
  await page.waitForFunction(() => ['#polished', '#previous'].every(sel => document.querySelector(sel+' video').currentTime > 0.1))
  await page.locator('header .back').click()
  await page.locator('.hero a[href="book/v46/index.html"]').click()
  await page.waitForURL('**/v46/index.html')
  const left = page.locator('#pair select').first()
  await left.selectOption('45')
  assert.match(await page.locator('#pair img').first().getAttribute('src'), /rest-45.png$/)
  await page.locator('#phone').click()
  assert.equal(await page.locator('.frame').first().evaluate(el => el.clientWidth), Math.min(390, width))
  for (const pose of ['rest','stand','side','up']) {
    await page.locator(`[data-pose="${pose}"]`).click()
    await page.locator('#focus button').nth(1).click()
    for (const key of ['A','B','C','D']) {
      await left.selectOption(key)
      const same = await page.evaluate(async () => {
        const imgs = [...document.querySelectorAll('#pair img')]
        await Promise.all(imgs.map(img => img.decode()))
        return imgs.every(img => img.naturalWidth === 2160 && img.naturalHeight === 1620 &&
          img.style.transform === imgs[0].style.transform && img.style.transform.includes('scale(4)'))
      })
      assert.ok(same)
      assert.match(await page.locator('#pair img').first().getAttribute('src'), new RegExp(pose+'-'+key+'.png$'))
    }
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  }
  assert.equal(await page.locator('#plates img').count(), 16)
  await page.locator('header a').first().click()
  await page.locator('.hero a[href="book/v45/index.html"]').click()
  await page.waitForURL('**/v45/index.html')
  await page.waitForFunction(() => document.querySelector('#rest').currentTime > 0.1)
  assert.deepEqual(await page.locator('#rest').evaluate(v => [v.videoWidth, v.videoHeight, v.duration]), [1920, 1080, 12])
  await page.locator('header .back').click()
  await page.locator('.hero a[href="book/v45/index.html#pair"]').click()
  await page.waitForURL('**/v45/index.html#pair')
  await page.waitForFunction(() => {
    const v = document.querySelector('#polished video')
    return v.getAttribute('src') === 'pair.mp4' && v.duration === 18 && v.currentTime > 0.1
  })
  await page.locator('[data-view=pair]').click()
  await page.waitForFunction(() => [...document.querySelectorAll('#pictures video')].every(v => v.duration === 18 && v.currentTime > 0.1))
  assert.equal(await page.locator('#pictures figure:visible').count(), 2)
  await page.locator('header .back').click()
  await page.locator('.hero a[href="book/v44/index.html"]').click()
  await page.waitForURL('**/v44/index.html')
  await page.waitForFunction(() => document.querySelector('#polished video').duration === 18)
  assert.equal(await page.locator('#polished video').evaluate(v => v.videoWidth), 1920)
  await page.locator('header .back').click()
  await page.locator('.hero a[href="book/v43/index.html"]').click()
  await page.waitForURL('**/v43/index.html')
  await page.waitForFunction(() => document.querySelector('video').currentTime > 0.1, null, { timeout: 6000 })
  await page.click('#play')
  const film = page.locator('video')
  assert.deepEqual(await film.evaluate(v => [v.paused, v.videoWidth, v.videoHeight, v.duration]), [true, 832, 832, 7])
  await page.click('#slow')
  assert.equal(await film.evaluate(v => v.playbackRate), 0.5)
  await page.locator('#time').focus()
  await page.keyboard.press('End')
  await page.click('#next')
  assert.equal(await page.inputValue('#time'), '0')
  await page.click('#prev')
  assert.equal(await page.inputValue('#time'), '209')
  await page.waitForFunction(() => {
    const video = document.querySelector('video')
    return !video.seeking && video.currentTime > 6.96
  })
  if (width < 680) {
    await page.click('#original')
    assert(await page.isVisible('figure img'))
    assert(await film.isHidden())
  }
  await page.click('#again')
  await page.waitForFunction(() => {
    const video = document.querySelector('video')
    return !video.paused && video.currentTime > 0 && video.currentTime < 1
  })
  assert(await film.isVisible())
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  await page.click('header a[href="../v42/index.html"]')
  await page.waitForURL('**/v42/index.html')
  const book = page.locator('main .window')
  assert.equal(await book.first().getAttribute('href'), '../v41/art/C.png')
  const filters = () => book.locator('img').evaluateAll(images => images.map(img => getComputedStyle(img).filter))
  assert.equal((await filters())[0], 'none')
  assert.notEqual((await filters())[1], 'none')
  await page.uncheck('#proof')
  assert.deepEqual(await filters(), ['none', 'none'])
  await page.check('#proof')
  for (const [i, count] of [3, 8, 10, 12].entries()) {
    await page.locator('#groups button').nth(i).click()
    assert.equal(await page.locator('#strip button').count(), count)
    await page.click('#modes button:last-child')
    assert.equal(await book.count(), count)
    await page.evaluate(() => Promise.all([...document.images].map(img => img.decode())))
    await page.click('#strip button:last-child')
    assert.equal(await book.count(), 2)
    assert.equal(await book.last().getAttribute('href'), await page.getAttribute('#strip button:last-child img', 'src'))
    await page.keyboard.press('ArrowRight')
    assert.equal(await page.getAttribute('#strip button', 'aria-pressed'), 'true')
  }
  for (const mode of await page.locator('#modes button').all()) {
    await mode.click()
    if (await mode.textContent() === '手机') {
      assert.equal((await book.last().boundingBox()).width, Math.min(width, 390))
    }
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  }
  await page.click('header a[href="../v41/index.html"]')
  await page.waitForURL('**/v41/index.html')
  const plates = page.locator('section img')
  assert.equal(await plates.count(), 4)
  await page.evaluate(() => Promise.all([...document.images].map(img => img.decode())))
  assert.deepEqual(await plates.evaluateAll(images => images.map(img => img.naturalWidth)), [292, 1280, 1280, 1280])
  for (const [i, code] of ['A', 'B', 'C', 'V4.0'].entries()) {
    await page.getByRole('button', { name: code, exact: true }).click()
    assert.equal(await plates.count(), i === 3 ? 3 : 2)
    assert.equal(await plates.last().getAttribute('src'), i === 3 ? '../v40/art/B.png' : `art/${code}.png`)
    await plates.last().evaluate(img => img.decode())
  }
  for (const b of await page.locator('#details button').all()) {
    await b.click()
    assert.equal(await b.getAttribute('aria-pressed'), 'true')
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  }
  assert.equal((await page.locator('figure a').first().boundingBox()).width, Math.min(width, 390))
  await page.locator('footer a').click()
  await page.waitForURL('**/v40/index.html')
  await page.locator('#eve').click()
  await page.waitForURL('**/v34/index.html')
  await page.waitForSelector('#actions button')
  await page.click('a[href="../v33/index.html"]')
  await page.waitForURL('**/v33/index.html')
  for (const id of ['scene', 'switch']) {
    const controls = page.locator(`#${id} button`)
    assert.equal(await controls.count(), id === 'scene' ? 4 : 3)
    for (const button of await controls.all()) {
      await button.click()
      assert.equal(await button.getAttribute('aria-pressed'), 'true')
      await page.evaluate(() => Promise.all([...document.images].map(img => img.decode())))
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
    }
  }
  assert.deepEqual(errors, [])
  await page.close()
  console.log(width, 'px：V4.9 转面与新旧追尾、V4.8 追尾与三衣、V4.7 穿戴与陪伴入口、V4.6 四姿四稿同步放大、V4.5 陪伴与同帧对照、V4.4 入口与高清片、V4.3 播放与逐帧、V4.2 金绣设定、V4.1 原画与局部、首开、画册原图、时令、路线、步进、重播与 V3.3 昼夜四案通过')
}
async function main() {
  const browser = await chromium.launch({ channel: 'chrome' })
  try {
    for (const w of [320, 390, 1440]) await check(browser, w)
  } finally {
    await browser.close()
  }
}
main().catch((err) => {
  console.error(err)
  process.exitCode = 1
})
