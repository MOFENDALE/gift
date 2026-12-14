const { chromium } = require('playwright'),
  path = require('node:path'),
  fs = require('node:fs'),
  { pathToFileURL } = require('node:url'),
  assert = require('node:assert/strict')
const root = path.resolve(__dirname, '../..')
const dest = path.join(root, 'pixel/reference')
;(async () => {
  const b = await chromium.launch({ channel: 'chrome', args: ['--allow-file-access-from-files'] })
  try {
    let t = await b.newPage({ viewport: { width: 1320, height: 960 } })
    t.on('pageerror', (e) => console.log('ERR', e))
    await t.goto(pathToFileURL(path.join(root, '平安镇画册.html')).href + '#film')
    await t.click('#mute')
    await t.click('#again')
    await t.waitForFunction(() => document.querySelector('#clock').value === '359')
    for (const f of [217, 238, 260, 324]) {
      let data = await t.evaluate((f) => {
        const el = document.querySelector('#clock')
        el.value = f
        el.dispatchEvent(new Event('input'))
        return [document.querySelector('#stamp').textContent, document.querySelector('#screen').toDataURL()]
      }, f)
      console.log(data[0])
      fs.writeFileSync(path.join(dest, `F${f}.png`), Buffer.from(data[1].split(',')[1], 'base64'))
      if (f === 238) await t.screenshot({ path: path.join(require('node:os').tmpdir(), 'pingan-old.png') })
    }
    await t.goto(pathToFileURL(path.join(root, 'hd/index.html')).href + '#film')
    const v = t.locator('#feature video')
    await v.evaluate(async (v) => {
      v.muted = true
      await v.play()
    })
    await t.waitForFunction(() => document.querySelector('#feature video').ended)
    console.log('HD complete')
    await t.click('[data-at="334"]')
    await t.waitForFunction(() => !document.querySelector('#feature video').seeking)
    await t.screenshot({ path: path.join(require('node:os').tmpdir(), 'pingan-hd.png') })
    await t.click('#answer a[href="grandmother/answer.mp4"]')
    await t.locator('video').evaluate(async (v) => {
      v.muted = true
      v.currentTime = 0
      await v.play()
    })
    await t.waitForFunction(() => document.querySelector('video').ended)
    console.log('greeting complete')
  } finally {
    await b.close()
  }
})()
