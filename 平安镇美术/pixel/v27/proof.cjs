// node proof.cjs E:/礼临时工作区/V27/chrome [--full]
const fs = require('node:fs'),
  path = require('node:path'),
  assert = require('node:assert/strict'),
  sharp = require('sharp')
const { fileURLToPath, pathToFileURL } = require('node:url'),
  { chromium } = require('playwright')
const out = path.resolve(process.argv[2]),
  full = process.argv.includes('--full')
fs.mkdirSync(out, { recursive: true })
async function run() {
  const browser = await chromium.launch({ channel: 'chrome' }),
    errors = [],
    results = { chrome: browser.version(), viewports: [], timing: {} }
  try {
    for (const [width, dpr] of [
      [360, 2],
      [390, 3],
      [430, 3],
      [1360, 1],
    ]) {
      const p = await browser.newPage({ viewport: { width, height: 870 }, deviceScaleFactor: dpr })
      p.on('pageerror', (e) => errors.push(String(e)))
      p.on('requestfailed', (r) => {
        if (r.resourceType() !== 'media' && r.failure().errorText !== 'net::ERR_ABORTED') errors.push(r.url())
      })
      const shot = (name) => p.screenshot({ path: path.join(out, name + '.png') })
      await p.goto(pathToFileURL(path.join(__dirname, 'index.html')).href)
      const images = () => p.evaluate(() => Promise.all([...document.images].map((a) => a.decode())))
      await images()
      await p.waitForFunction(() => v.readyState >= 2)
      results.viewports.push([width, dpr, Math.round(await p.evaluate(() => performance.now()))])
      await shot(width)
      assert.equal(await p.evaluate(() => document.documentElement.scrollWidth), width)
      if (width < 500) {
        await p.click(`#widths [data-key="${width}"]`)
        assert.equal((await p.locator('#phone img').boundingBox()).width, width)
        await p.click('[data-film=garden]')
        await p.waitForFunction(() => frame > 4)
        await p.click('#play')
        assert(await p.evaluate(() => !playing))
        await p.close()
        continue
      }
      for (const a of await p.locator('#boards button').all()) {
        await a.click()
        await images()
      }
      for (const a of await p.locator('a').evaluateAll((aa) => aa.map((a) => a.href))) {
        const f = fileURLToPath(a)
        if (!fs.existsSync(f) && ['phone.png', 'proof.json'].includes(path.basename(f))) continue
        assert(fs.existsSync(f), f)
      }
      for (const [k, c] of Object.entries(await p.evaluate(() => clips))) {
        await p.click(`#clips [data-key="${k}"]`)
        await p.waitForFunction(() => v.readyState >= 2)
        assert(Math.abs((await p.evaluate(() => v.duration)) - c[1] / c[2]) < 0.002, k)
        await p.locator('#marks button').nth(1).click()
        await p.click('#next')
        await p.click('#prev')
        assert.equal(await p.evaluate(() => frame), Number(Object.keys(c[5])[1]))
        if (!c[4].length) {
          assert(await p.isDisabled('#mode'))
          continue
        }
        await p.selectOption('#mode', 'alpha')
        await p.waitForFunction(() => stats.last === frame)
        for (const f of k === 'bridge' ? [128, 270, 354, 375] : [c[1] - 1]) {
          await p.locator('#time').fill(String(f))
          await p.waitForFunction((t) => stats.last === t, f)
          await p.locator('#layer').screenshot({ path: path.join(out, k + f + '.png') })
        }
        await p.selectOption('#zoom', '2')
        assert.equal((await p.locator('#layer').boundingBox()).width, c[3][2] * 2)
        await p.selectOption('#zoom', '0')
        await p.selectOption('#mode', 'ink')
        await p.waitForFunction(() => stats.last === frame)
        await p.selectOption('#speed', '0.25')
        await p.check('#loop')
        await p.evaluate(() => {
          seek(n - 2)
          play()
        })
        await p.waitForFunction(() => frame < 5 && stats.last === frame)
        assert(await p.evaluate(() => layers.every((k) => cache.has('pages/' + k + '/0.webp'))))
        await p.evaluate(() => pause())
        await p.uncheck('#loop')
        await p.selectOption('#speed', '1')
        assert.equal(await p.innerText('#notice'), '')
      }
      await p.click('#clips [data-key=bridge]')
      assert.equal(await p.evaluate(() => cache.size), 0)
      await p.selectOption('#mode', 'live')
      await p.selectOption('#actor', 'kid')
      await p.waitForFunction(() => stats.last === frame)
      await p.uncheck('#ripple')
      assert(await p.evaluate(() => canvas.className === 'still' && cache.size === 2))
      await p.check('#ripple')
      await p.selectOption('#actor', '')
      await p.waitForFunction(() => stats.last === frame)
      await p.selectOption('#speed', '0.5')
      await p.click('#play')
      await p.waitForFunction(() => frame >= 5)
      // 测试可见性回调而非冒称操作系统真的冻结了后台页。
      const paused = await p.evaluate(() => {
        Object.defineProperty(document, 'hidden', { configurable: true, value: true })
        document.dispatchEvent(new Event('visibilitychange'))
        return frame
      })
      await p.waitForTimeout(250)
      assert.equal(await p.evaluate(() => frame), paused)
      await p.evaluate(() => {
        delete document.hidden
        document.dispatchEvent(new Event('visibilitychange'))
      })
      await p.waitForFunction((f) => frame > f, paused)
      await p.click('#play')
      await p.selectOption('#speed', '1')
      if (full) {
        for (const [k, layer] of [
          ['old', 'film'],
          ['wave24', 'film'],
          ['wave', 'film'],
          ['gate', 'film'],
          ['walk', 'film'],
          ['bridge', 'film'],
          ['garden', 'film'],
          ['bridge', 'alpha'],
          ['garden', 'alpha'],
        ]) {
          const res = await p.evaluate(
            async ([k, m]) => {
              const now = () => performance.now(),
                begin = now(),
                raf = () => new Promise((r) => requestAnimationFrame(r))
              choose(k)
              Object.assign(stats, { peak: 0, late: 0, shown: 0 })
              if (m !== 'film') {
                mode.value = m
                switchLayer()
              }
              while (m === 'film' ? v.readyState < 2 : stats.last !== 0) {
                await raf()
                if (now() - begin > 5000) throw Error('首载超时 ' + k)
              }
              const start = now()
              let prev = await raf(),
                dt = []
              play()
              while (playing) {
                let at = await raf()
                dt.push(at - prev)
                prev = at
                if (now() - start > (n / fps) * 1000 + 5000) throw Error('片长 ' + k)
              }
              const elapsed = Math.round(now() - start)
              dt.sort((a, b) => a - b)
              const q = v.getVideoPlaybackQuality()
              return {
                loadMs: Math.round(start - begin),
                elapsedMs: elapsed,
                intervalMs: [0.5, 0.95, 1].map((x) => +dt[Math.ceil(dt.length * x) - 1].toFixed(2)),
                over25: dt.filter((x) => x > 25).length,
                callbacks: dt.length,
                ...(m === 'film'
                  ? { decoded: q.totalVideoFrames, dropped: q.droppedVideoFrames }
                  : { ...stats, cachePages: cache.size }),
              }
            },
            [k, layer],
          )
          results.timing[k + '_' + layer] = res
          console.log(k, layer, res)
          assert(Math.abs(res.elapsedMs - 1000 * (await p.evaluate(() => n / fps))) < 1100)
          assert.equal(await p.innerText('#notice'), '')
        }
        await p.evaluate(() => choose('old'))
        assert.equal(await p.evaluate(() => cache.size), 0)
      }
      await p.close()
    }
    assert.deepEqual(errors, [])
    const panels = []
    let x = 0
    for (const w of [360, 390, 430]) {
      panels.push({
        input: await sharp(path.join(out, w + '.png'))
          .resize(w * 2, 1740)
          .png()
          .toBuffer(),
        left: x,
        top: 0,
      })
      x += w * 2 + 16
    }
    await sharp({ create: { width: x - 16, height: 1740, channels: 3, background: '#554251' } })
      .composite(panels)
      .png()
      .toFile('phone.png')
    if (full) {
      fs.writeFileSync('proof.json', JSON.stringify(results, null, 2) + '\n')
      const t = results.timing
      const msg = `桌面 Chrome ${results.chrome} · 本地文件，非微信真机。主片 / 常态视频丢帧 ${t.bridge_film.dropped} / ${t.garden_film.dropped}，主片分层时钟回调中位 ${t.bridge_alpha.intervalMs[0]} ms，P95 ${t.bridge_alpha.intervalMs[1]} ms。分片同时持有的位图估算峰值 ${(Math.max(t.bridge_alpha.peak, t.garden_alpha.peak) / 1048576).toFixed(1)} MiB，不含浏览器和 GPU 缓存。`
      fs.writeFileSync('measure.js', 'const measurement = ' + JSON.stringify(msg) + '\n')
    }
    console.log('checked', results.viewports)
  } finally {
    await browser.close()
  }
}
run().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
