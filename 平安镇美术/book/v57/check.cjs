// . E:/礼临时工作区/V44/start.ps1 后运行 node 平安镇美术/book/v57/check.cjs
// 可选 REVIEW_DIR 保存手机视口截图。整套共用一个 Edge 进程，逐个关闭临时会话。
const assert = require('node:assert/strict')
const { resolve } = require('node:path')
const { pathToFileURL } = require('node:url')
const { chromium } = require('playwright')

const url = pathToFileURL(resolve(__dirname, 'experience.html'))
const to = '住在巷口的阿梅和小团圆家'
const from = '平安桥边的阿宁和小满一家'
const msg = '还记得那盏<梅花>灯吗？\n' + '初三带上围巾，我们还去桥上看醒狮，留一点糖莲子给外婆。\n'.repeat(11)
const letter = msg.slice(0, 290) + '岁岁平安，等你回家。'
const wish = '我坐早班车，记得留一碗粥。'

async function check(browser, style, width, height, count, start) {
  const p = await browser.newPage({ viewport: { width, height }, isMobile: true, hasTouch: true })
  const tag = [style, width, count].join('-')
  const errors = []
  p.on('pageerror', e => errors.push(e.message))
  p.on('response', r => { if (r.status() >= 400) errors.push(r.status() + ' ' + r.url()) })
  p.on('requestfailed', r => {
    const reason = r.failure()?.errorText
    if (reason !== 'net::ERR_ABORTED') errors.push([r.url(), reason])
  })
  p.setDefaultTimeout(10000)
  const at = sel => p.locator(sel)
  const tap = sel => at(sel).tap()
  const act = name => tap('[data-go="' + name + '"]:visible')
  const clip = (name, min = 0) => p.waitForFunction(([key, f]) => {
    const c = document.getElementById('lion').dataset
    return c.clip === key && +c.frame >= f
  }, [name, min])
  const records = at('#tokens [data-record]')
  const rows = at('#drawer [data-id]')
  const drawer = at('#drawer[open]')

  async function screen(view, label = view) {
    await at('#yard[data-view="' + view + '"]').waitFor()
    if (view !== 'play') {
      await p.evaluate(() => document.fonts.ready)
      await at('#page').evaluate(el => Promise.all(el.getAnimations({subtree:true})
        .filter(a => a.effect.getTiming().iterations !== Infinity).map(a => a.finished)))
    }
    const size = await p.evaluate(() => [innerWidth, document.documentElement.scrollWidth])
    assert.equal(size[0], width, tag + ' viewport')
    assert(size[1] <= width, tag + ' ' + label + ' 横溢 ' + size[1])
    if (process.env.REVIEW_DIR) await p.screenshot({
      path: resolve(process.env.REVIEW_DIR, tag + '-' + label + '.jpg'), quality: 94
    })
    assert.deepEqual(errors, [])
  }
  async function go(next) {
    await act(next)
    await screen(next)
  }
  async function touch() {
    await clip('idle')
    const box = await at('#lion').boundingBox()
    const point = (x, y) => ({ x: box.x + box.width*x/1280, y: box.y + box.height*y/720 })
    const blank = point(270, 200), head = point(700, 230)
    const before = Number(await at('#lion').getAttribute('data-frame'))
    await p.touchscreen.tap(blank.x, blank.y)
    await p.waitForFunction(f => {
      const c = document.querySelector('#lion').dataset
      return c.clip !== 'idle' || +c.frame >= f + 4
    }, before)
    assert.equal(await at('#lion').getAttribute('data-clip'), 'idle')
    await p.touchscreen.tap(head.x, head.y)
    await clip('tap', 10)
    await clip('idle')
    const session = await p.context().newCDPSession(p)
    const finger = (type, ...touchPoints) => session.send('Input.dispatchTouchEvent', {type, touchPoints})
    await finger('touchStart', head)
    await finger('touchMove', point(755, 220))
    await clip('pet', 29)
    await p.waitForFunction(() => {
      const {clip, frame} = document.querySelector('#lion').dataset
      return clip === 'pet' && +frame >= 24 && +frame < 29
    })
    await finger('touchEnd')
    await clip('idle')
    await session.detach()
  }
  async function show() {
    await go('play')
    await clip('greet', 3)
    const video = at('#stage video.actor')
    await video.waitFor()
    assert(Math.abs(await video.evaluate(v => v.duration) - 20) < .1)
    for (const muted of [true, false]) {
      await tap('#sound')
      assert.equal(await video.evaluate(v => v.muted), muted)
    }
    // 观测实际演出进度，禁止 seek 或用定时跳读代替自然结束。
    for (const f of [163, 243, 322, 340, 478, 522, 585]) {
      await clip('greet', f)
      await screen('play', 'F' + f)
    }
    await screen('read')
    await go('play')
    await go('read')
    await clip('idle', 10)
    assert(await video.evaluate(v => v.src.endsWith('/idle.webm')))
  }
  async function checkLetter() {
    assert.equal(await at('.words').textContent(), letter)
    assert(await at('.paper').evaluate(el => el.scrollWidth <= el.clientWidth + 1), '信纸横溢')
    assert((await at('.paper h2').innerText()).includes(to))
    assert((await at('.sign').innerText()).includes(from))
    // 长信允许在纸内滚动，最后的署名必须可达。
    await at('.sign').scrollIntoViewIfNeeded()
    assert(await at('.sign').evaluate(el => {
      const r = el.getBoundingClientRect()
      return el.contains(document.elementFromPoint(r.right - 6, r.top + r.height/2))
    }), '落款被裁切或遮挡')
  }
  async function send(full) {
    await go('write')
    for (const [key, value] of Object.entries({to, from, message: letter})) {
      await p.fill('#' + key, value)
      assert.equal(await p.inputValue('#' + key), value)
    }
    await go('preview')
    await checkLetter()
    await go('receive')
    const note = await at('#page').innerText()
    assert(note.includes(to) && note.includes(from), '迎狮页需可辨双方')
    if (full) await show()
    else await go('read')
    await checkLetter()
    await go('reply')
    const pick = style === 'C' ? '2' : '1'
    const ribbon = at('[data-color="' + pick + '"]')
    await ribbon.tap()
    assert.equal(await ribbon.getAttribute('aria-pressed'), 'true')
    const chosen = (await ribbon.innerText()).trim()
    await p.fill('#wish', full ? wish : '')
    await go('gift')
    await clip('gift', 35)
    if (full) {
      await clip('idle')
      assert(await at('#lion').evaluate(c => c.getContext('2d')
        .getImageData(0, 0, c.width, c.height).data.some((v, i) => i % 4 === 3 && v > 128)), '佩带层为空')
    }
    await go('return')
    await clip('return', 8)
    assert.equal(await records.count(), count + 1)
    await act('last')
    assert((await drawer.innerText()).includes(to))
    assert.equal(await at('#drawer blockquote').textContent(), full ? wish : '')
    assert.equal(await at('#drawer h3').innerText(), chosen)
    await act('close')
    await go('album')
    await privacy(count + 1, [to, from, wish, '糖莲子', '阿梅'])
    if (full) {
      await act('home')
      await screen('home', 'worn')
      await clip('idle')
      const box = await at('#lion').boundingBox()
      await p.touchscreen.tap(box.x + box.width*518/1280, box.y + box.height*409/720)
      assert.equal(await at('#drawer blockquote').innerText(), wish)
      await act('close')
    }
  }
  async function privacy(n, privateText) {
    await go('public')
    assert.equal(await records.count(), n)
    const exposed = await p.evaluate(() => [document.body.innerText, location.href,
      ...Array.from(document.querySelectorAll('[aria-label],[alt]'), e => e.ariaLabel || e.alt)
    ].join('\n'))
    for (const text of privateText) assert(!exposed.includes(text), '公开预览泄露了 ' + text)
    assert.equal(await at('[data-group]:enabled, [data-go="list"], [data-go="last"]').count(), 0)
    await p.touchscreen.tap(width/2, height/2)
    await at('#yard.hiddenUI').waitFor()
    assert(!await at('.cleanback').isVisible())
    await p.touchscreen.tap(width/2, height/2)
    await go('album')
  }
  async function hundred() {
    await act('list')
    await drawer.waitFor()
    assert.equal(await rows.count(), 100)
    await tap('#drawer [data-id="1"]')
    assert.match(await drawer.innerText(), /阿梅/)
    await tap('#drawer [data-go="list"]')
    await p.fill('#query', '不存在的名字')
    assert.equal(await rows.count(), 0)
    await p.fill('#query', '阿梅')
    assert.equal(await rows.count(), 10)
    await p.fill('#query', '100')
    assert.equal(await rows.count(), 1)
    await tap('#drawer [data-id="100"]')
    assert.match(await drawer.innerText(), /100/)
    await tap('#drawer [data-go="list"]')
    await p.fill('#query', '009')
    await tap('#drawer [data-id="9"]')
    assert.equal(await at('#drawer blockquote').textContent(), '')
    await tap('#drawer [data-go="list"]')
    // 触屏抽查首尾和空笺，整册在同一页面核对编号、署名和个别原话。
    const entries = await drawer.evaluate(el => {
      const data = []
      for (let i = 1; i <= 100; i++) {
        const row = el.querySelector('[data-id="' + i + '"]')
        const name = row.querySelector('b').textContent
        const color = row.querySelector('small').textContent.split(' · ')[0]
        row.click()
        if (!el.querySelector('h2').textContent.includes(name) ||
            el.querySelector('h3').textContent !== color ||
            !el.querySelector('.inscribe').textContent.endsWith(String(i).padStart(3, '0'))) {
          throw Error('错笺 ' + i)
        }
        data.push([name, el.querySelector('blockquote').textContent])
        el.querySelector('[data-go="list"]').click()
      }
      return data
    })
    assert.equal(new Set(entries.map(r => r[0])).size, 100)
    assert.equal(entries[0][1], '初三的早班车，记得带上围巾。')
    assert.equal(entries.filter(r => !r[1]).length, 1)
    await act('close')
    await privacy(100, entries.flat().filter(Boolean))
    // 百份之后再送给同名亲友。检查两个阿梅的编号和留言没有混同。
    await go('home')
    await go('write')
    await p.fill('#to', '阿梅')
    await go('preview')
    await go('receive')
    await go('read')
    await go('reply')
    await p.fill('#wish', '')
    await go('gift')
    await go('return')
    assert.equal(await records.count(), 101)
    await tap('[data-record="101"]')
    await tap('#drawer [data-id="101"]')
    assert.equal(await at('#drawer blockquote').textContent(), '')
    await tap('#drawer [data-go="list"]')
    await tap('#drawer [data-id="1"]')
    assert.equal(await at('#drawer blockquote').textContent(), entries[0][1])
    await act('close')
    await go('album')
    await privacy(101, ['阿梅',entries[0][1]])
  }
  try {
    const params = new URLSearchParams({style, view: start, count})
    await p.goto(url.href + '?' + params)
    await at('#scene').evaluate(img => img.decode())
    assert(await at('body').evaluate((e,s) => e.classList.contains(s), style))
    await screen(start)
    assert.equal(await records.count(), count)
    if (count === 0) {
      await act('list')
      assert.equal(await rows.count(), 0)
      await act('close')
      await touch()
      await send(true)
    } else if (count === 1) {
      await send(false)
    } else if (count === 100) {
      await hundred()
    } else {
      await act('list')
      await drawer.waitFor()
      assert.equal(await rows.count(), count)
      await tap('#drawer [data-id="1"]')
      assert.match(await drawer.innerText(), /阿梅/)
      await act('close')
    }
    if (count === 5) await send(false)
    if (count === 10) {
      await go('family')
      const replies = new Set()
      for (const i of [0,1,2]) {
        await tap('[data-member="' + i + '"]')
        const text = await at('#drawer blockquote').innerText()
        assert(text.trim())
        replies.add(text)
        await act('close')
      }
      assert.equal(replies.size, 3)
    }
    assert.deepEqual(errors, [])
    console.log(tag, start, '通过')
  } catch (e) {
    console.error(tag, await p.evaluate(() => document.querySelector('#yard')?.dataset.view), errors)
    throw e
  } finally {
    await p.close()
  }
}

;(async () => {
  const browser = await chromium.launch({channel: 'msedge'})
  try {
    await check(browser, 'A', 390, 844, 0, 'home')
    await check(browser, 'B', 320, 568, 1, 'home')
    await check(browser, 'C', 375, 812, 5, 'home')
    await check(browser, 'A', 430, 932, 10, 'album')
    await check(browser, 'B', 375, 667, 30, 'home')
    await check(browser, 'C', 390, 844, 100, 'album')
  } finally {
    await browser.close()
  }
})().catch(e => { console.error(e); process.exitCode = 1 })
