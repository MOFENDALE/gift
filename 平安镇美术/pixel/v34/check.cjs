const { chromium } = require('playwright'),
  assert = require('node:assert/strict'),
  path = require('node:path')
const open = (name) => require('node:url').pathToFileURL(path.join(__dirname, name)).href
async function main() {
  const browser = await chromium.launch({ channel: 'chrome' })
  try {
    for (const width of [390, 320, 1440]) {
      const context = await browser.newContext({
        viewport: { width, height: width === 320 ? 640 : 844 },
        isMobile: width < 600,
        hasTouch: width < 600,
      })
      const page = await context.newPage()
      page.setDefaultTimeout(6000)
      const errors = []
      page.on('pageerror', (e) => {
        console.error(e)
        errors.push(e.message)
      })
      const click = (name) => page.getByRole('button', { name, exact: true }).click()
      const shot = async (name) => {
        if (process.env.CHECK_DIR)
          await page.screenshot({ path: path.join(process.env.CHECK_DIR, `${width}-${name}.png`) })
        assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
      }
      await page.goto(open('index.html'))
      await page.waitForSelector('#actions button')
      await shot('home')
      await click('选它，写一封拜年笺')
      await shot('write')
      await page.fill('[name=recipient]', '   ')
      await click('预览这份礼物')
      assert(await page.textContent('#error'))
      await page.fill('[name=recipient]', width === 320 ? '给远方家人的一封新春拜帖' : '小满')
      await page.fill('[name=sender]', '阿林')
      await click('换一句祝福')
      const wish = width === 320 ? '福'.repeat(40) : '无论多远，家里的灯总为你亮着。新岁平安，回来吃饭。'
      await page.fill('textarea', wish)
      await click('预览这份礼物')
      await shot('preview')
      await click('试看')
      await click('暂停')
      await click('继续')
      await click('直接读信')
      await click('确认送出')
      await click('以收礼人身份打开')
      await shot('receive')
      await click('拆开看舞狮')
      await click('静音')
      if (width === 390) await page.waitForSelector('#paper:visible', { timeout: 19000 })
      else await click('直接读信')
      assert.equal(await page.textContent('#paper p'), wish)
      await shot('letter')
      let stale
      if (width === 390) {
        stale = await page.context().newPage()
        await stale.goto(open('index.html'))
        for (const name of ['收礼人视角', '直接读信', '免费挂彩带'])
          await stale.getByRole('button', { name, exact: true }).click()
      }
      await click('免费挂彩带')
      await click('平安青　·　挂在狮身上')
      await page.waitForTimeout(1500)
      await shot('tie')
      if (stale) {
        await stale.locator('#colors button').last().click()
        assert.match(await stale.textContent('#note'), /平安青/)
        await stale.close()
      }
      await click('送礼人回访')
      await page.reload()
      await page.waitForSelector('#paper:visible')
      assert.match(await page.textContent('#note'), /平安青/)
      await shot('return')
      await click('收礼人视角')
      await click('直接读信')
      assert(!(await page.getByText('免费挂彩带').count()))
      await click('我的年册')
      await click('再写一份')
      await click('我的年册')
      assert.equal(await page.locator('#list button').count(), 1)
      if (width === 390) {
        await page.goto(open('review.html'))
        await page.waitForFunction(() => ready && run)
        await click('半速')
        await click('暂停')
        await click('前帧')
        await click('后帧')
        await click('转身试验')
        await page.waitForFunction(() => ready && run)
        assert.equal(await page.locator('input').getAttribute('max'), '209')
        await click('除夕正片')
        await page.waitForFunction(() => ready && run)
        await click('¼ 速')
        await click('暂停')
        await page.locator('input').evaluate((e) => {
          e.value = 402
          e.dispatchEvent(new Event('input'))
        })
        assert.match(await page.textContent('output'), /402/)
      }
      assert.deepEqual(errors, [])
      await context.close()
      console.log(width, '双端本地闭环通过')
    }
  } finally {
    await browser.close()
  }
}
main().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
