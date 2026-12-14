const assert = require('node:assert/strict')
const { execFileSync } = require('node:child_process')
const fs = require('node:fs')
const path = require('node:path')
const { pathToFileURL } = require('node:url')
const { chromium } = require('playwright')
const sharp = require('sharp')

const address = pathToFileURL(path.join(__dirname, 'index.html')).href
const hasFilm = fs.existsSync(path.join(__dirname, '../reel/portrait.mp4'))
const capture = process.argv.includes('--shots')
const errors = []

async function pageFor(browser, width, height) {
  const page = await browser.newPage({ viewport: { width, height }, isMobile: true, hasTouch: true })
  page.setDefaultTimeout(9000)
  page.on('pageerror', (error) => errors.push(error.message))
  page.on('request', (req) => {
    if (/^https?:/.test(req.url())) errors.push(req.url())
  })
  await page.goto(address)
  return page
}

async function flow(browser, width, height) {
  const page = await pageFor(browser, width, height)
  const tap = (selector) => page.tap(selector)
  const shots = []
  async function layout(name, last) {
    const info = await page.evaluate(async (last) => {
      await document.fonts.ready
      await Promise.all(Array.from(document.images, (img) => (img.offsetWidth ? img.decode() : null)))
      await Promise.all(
        document
          .querySelector('article')
          .getAnimations()
          .map((a) => a.finished),
      )
      const shown = (el) => el.getBoundingClientRect()
      return {
        width: document.documentElement.scrollWidth,
        height: document.documentElement.scrollHeight,
        last: shown(document.querySelector(last)).bottom,
        top: scrollY,
        clipped: Array.from(document.querySelectorAll('button,h1,.paper,header'))
          .filter((el) => el.scrollWidth > el.clientWidth + 1)
          .map((el) => el.innerText),
      }
    }, last)
    assert.equal(info.width, width, `${name}: horizontal overflow`)
    assert.deepEqual(info.clipped, [], `${name}: clipped`)
    assert(
      info.top === 0 && info.last <= height && info.height <= height + 1,
      `${name}: ${JSON.stringify(info)}`,
    )
    return info.last
  }
  async function snap() {
    if (capture) shots.push(await page.screenshot())
  }
  const bottom = await layout('分享卡', '#concept')
  await snap()
  await tap('#edit')
  await page.fill('[name=to]', '   ')
  await tap('#confirm')
  assert((await page.isVisible('dialog')) && (await page.isVisible('input:invalid')))
  await tap('#cancel')
  assert.equal(await page.textContent('h1'), '阿梅，新年好')
  await tap('#edit')
  await page.fill('[name=to]', '外婆')
  await page.fill('[name=from]', '小满')
  const wish = '桥头的包子铺还开着。等我回家，咱们一起去吃头一笼。'
  await page.fill('[name=wish]', wish)
  if (width === 390) await snap()
  await tap('#confirm')
  assert.equal(await page.textContent('h1'), '外婆，新年好')
  assert.match(await page.textContent('#intro'), /小满/)
  assert(!(await page.isVisible('#message')))
  if (hasFilm)
    await page.$eval('video', (el) => {
      el.src = 'missing.mp4'
    })
  await tap('#open')
  await page.waitForFunction(() => document.querySelector('video').error !== null)
  assert.equal(await page.textContent('#message p'), wish)
  assert.match(await page.textContent('.signature'), /小满/)
  const ready = await layout('常驻', '#save')
  assert(
    await page.evaluate(
      () => document.querySelector('#stage').offsetWidth === document.querySelector('.paper').offsetWidth,
    ),
  )
  await snap()
  await tap('#reply')
  await tap('#confirm')
  assert.match(await page.textContent('#sent'), /一位亲友：新春快乐/)
  await tap('#tieArt')
  await page.fill('[name=by]', '外婆')
  await page.fill('[name=reply]', '等你回家！')
  await tap('#confirm')
  assert.match(await page.textContent('#sent'), /外婆：等你回家！/)
  assert.equal(await page.locator('#ribbon:visible').count(), 1)
  const tied = await layout('回礼', '#save')
  await snap()
  await tap('#watch')
  await page.waitForSelector('#boards')
  assert(await page.isDisabled('#prev'))
  for (const [direction, n] of [
    [null, 1],
    ['#next', 2],
    ['#prev', 1],
    ['#next', 2],
    ['#next', 3],
  ]) {
    if (direction) await tap(direction)
    assert.match(await page.textContent('#number'), new RegExp(`静态分镜 +${n} / 3`))
    await layout('分镜' + n, '#boards footer')
    if (shots.length === 3 && width === 320 && n === 2) await snap()
  }
  if (width === 390) await snap()
  await tap('#next')
  assert.match(await page.textContent('#watch'), /重看/)
  await tap('#watch')
  assert.match(await page.textContent('#number'), /1 \/ 3/)
  await tap('#skip')
  await tap('#backCover')
  await tap('#openArt')
  assert(await page.isVisible('#ribbon'))
  const [download] = await Promise.all([page.waitForEvent('download'), tap('#save')])
  assert.equal(download.suggestedFilename(), '平安镇·万家灯火.png')
  const png = fs.readFileSync(await download.path())
  const photo = await sharp(png).metadata()
  assert.deepEqual([photo.format, photo.width, photo.height], ['png', 720, 1280])
  if (capture) {
    const tileWidth = width === 320 ? 232 : 260
    const tileHeight = Math.round((height * tileWidth) / width)
    if (width === 320) shots.push(png)
    const tiles = await Promise.all(
      shots.map(async (pixels, i) => ({
        left: (tileWidth + 4) * i,
        top: 0,
        input: await sharp(pixels)
          .resize(tileWidth, tileHeight, { fit: 'contain', background: '#101930' })
          .png()
          .toBuffer(),
      })),
    )
    await sharp({
      create: {
        width: (tileWidth + 4) * tiles.length - 4,
        height: tileHeight,
        channels: 3,
        background: '#040a14',
      },
    })
      .composite(tiles)
      .webp({ quality: 81 })
      .toFile(path.join(__dirname, `${width}.webp`))
  }
  await tap('#reply')
  await tap('#untie')
  assert(!(await page.isVisible('#ribbon')))
  await tap('#reply')
  await tap('#confirm')
  await tap('#edit')
  await page.fill('[name=to]', '亲'.repeat(12))
  await page.fill('[name=from]', '友'.repeat(12))
  await page.fill('[name=wish]', '福'.repeat(40))
  await tap('#confirm')
  assert(!(await page.isVisible('#ribbon')))
  assert.doesNotMatch(await page.textContent('#watch'), /重看/)
  await layout('最长贺信', '#save')
  await tap('#backCover')
  await layout('最长称呼', '#open')
  await page.$eval('#card', (el) => {
    el.src = 'missing-card.png'
  })
  await page.waitForFunction(() => document.querySelector('#card').naturalWidth === 720)
  await page.close()
  console.log(
    `${width}×${height}: cover/open/ribbon bottoms ${[bottom, ready, tied].map(Math.ceil)}; PNG ${png.length} bytes; static path OK`,
  )
}

async function play(browser) {
  const page = await pageFor(browser, 390, 844)
  if (!hasFilm) {
    // Exercise the video branch without writing a substitute into the production reel directory.
    const clip = execFileSync(process.env.FFMPEG || 'ffmpeg', [
      '-loglevel',
      'error',
      '-f',
      'lavfi',
      '-i',
      'testsrc2=s=144x256:r=15',
      '-t',
      '2',
      '-c:v',
      'libx264',
      '-threads',
      '1',
      '-movflags',
      'frag_keyframe+empty_moov',
      '-f',
      'mp4',
      'pipe:1',
    ])
    await page.$eval(
      'video',
      (el, base64) => {
        el.src = 'data:video/mp4;base64,' + base64
      },
      clip.toString('base64'),
    )
  }
  await page.tap('#open')
  await page.waitForFunction(() => document.querySelector('video').readyState > 0)
  assert(await page.$eval('video', (el) => el.paused))
  await page.tap('#watch')
  await page.waitForFunction(() => document.querySelector('video').currentTime > 0.25)
  assert(await page.isVisible('video'))
  if (hasFilm) {
    assert.deepEqual(
      await page.$eval('video', (v) => [v.videoWidth, v.videoHeight, v.duration]),
      [1080, 1920, 18],
    )
    if (capture) {
      const tiles = []
      for (const f of [102, 209, 334, 425, 463, 522]) {
        await page.$eval(
          'video',
          (v, f) => {
            v.pause()
            v.currentTime = (f + 0.15) / 30
          },
          f,
        )
        await page.waitForFunction(() => {
          const v = document.querySelector('video')
          return !v.seeking && v.readyState >= 2
        })
        tiles.push({
          input: await page.screenshot(),
          left: 394 * (tiles.length % 3),
          top: 848 * Math.floor(tiles.length / 3),
        })
      }
      await sharp({ create: { width: 1178, height: 1692, channels: 3, background: '#030b13' } })
        .composite(tiles)
        .webp({ quality: 90 })
        .toFile(path.join(__dirname, '../reel/mobile.webp'))
    }
  }
  await page.tap('#skip')
  assert(await page.$eval('video', (el) => el.paused))
  await page.tap('#watch')
  await page.waitForSelector('#message', { timeout: 35000 })
  assert(await page.$eval('video', (el) => el.ended))
  assert.match(await page.textContent('#watch'), /重看/)
  console.log(
    hasFilm ? 'portrait.mp4' : '2s in-memory MP4 (portrait.mp4 absent)',
    'play/skip/replay/ended OK',
  )
  await page.close()
}

async function main() {
  const browser = await chromium.launch({ channel: 'chrome' })
  try {
    await flow(browser, 320, 568)
    await flow(browser, 390, 844)
    await play(browser)
    assert.deepEqual(errors, [])
  } finally {
    await browser.close()
  }
}
main().catch((error) => {
  console.error(error)
  process.exitCode = 1
})
