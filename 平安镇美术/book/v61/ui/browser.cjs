// 从 file:// 打开。每个宽度用独立本地样例，关闭后不留身份、年信或佩戴。
const { chromium } = require('playwright')
const { resolve } = require('node:path')
const { pathToFileURL } = require('node:url')
const assert = require('node:assert/strict')

module.exports = async (file, verify, hash='') => {
  const widths = process.argv.slice(2).map(Number).filter(Boolean)
  const heights = { 320:568, 375:667, 390:844, 430:932, 1366:768 }
  const shots = process.env.V61_SHOTS
  const partial = process.argv.includes('--partial')
  const browser = await chromium.launch({ channel:'msedge' })
  try {
    for (const width of widths.length ? widths : [390,320,1366]) {
      const touch = width < 700
      const page = await browser.newPage({ viewport:{ width, height:heights[width] || 844 }, hasTouch:touch, isMobile:touch })
      page.setDefaultTimeout(13000)
      const errors = []
      page.on('pageerror', e => errors.push(e.message))
      page.on('requestfailed', request => {
        const url = request.url()
        if (url.endsWith('.webm') && request.failure().errorText === 'net::ERR_ABORTED') return
        if (partial && /\/(cuts|seams\/data)\.js$/.test(url)) return
        errors.push(decodeURI(url)+' '+request.failure().errorText)
      })
      await page.route(/^https?:/, route => route.abort())
      const hit = loc => touch ? loc.tap() : loc.click()
      const check = async (tag, save=false) => {
        assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), tag+' 横向越界')
        if (shots && save) {
          await page.evaluate(() => Promise.all([document.fonts.ready,...document.getAnimations()
            .filter(a=>a.effect.getTiming().iterations===1).map(a=>a.finished.catch(()=>{}))]))
          await page.screenshot({ path:resolve(shots,width+'-'+tag+'.jpg'), fullPage:true, quality:91 })
        }
      }
      try {
        await page.goto(pathToFileURL(resolve(__dirname,'..',file)).href+hash)
        await verify(page, { check, hit, width, touch, partial })
        assert.deepEqual(errors,[])
        console.log(width, file, '通过')
      } catch (error) {
        console.error(width, page.url(), errors.slice(-3))
        throw error
      } finally {
        await page.context().close()
      }
    }
  } finally { await browser.close() }
}
