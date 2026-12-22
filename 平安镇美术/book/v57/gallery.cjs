// 在同一 Edge 进程逐个打开评审入口，不修改真实用户资料。
const {chromium}=require('playwright')
const {resolve}=require('node:path')
const {pathToFileURL}=require('node:url')
const assert=require('node:assert/strict')

async function visit(browser,width,height){
  const page=await browser.newPage({viewport:{width,height}})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.setDefaultTimeout(12000)
  await page.goto(pathToFileURL(resolve(__dirname,'../../平安镇画册.html')).href)
  await page.click('a.premiere[href="book/v57/index.html"]')
  await page.waitForSelector('#frames iframe')
  assert.equal(await page.locator('#frames iframe').count(),width>800?3:1)
  await page.selectOption('#width','430')
  await page.selectOption('#number','100')
  await page.click('[value="all"]')
  await page.waitForFunction(()=>document.querySelectorAll('iframe').length===3)
  for (let i=0;i<3;i++){
    const frame=page.frameLocator('iframe').nth(i)
    await frame.locator('#tokens [data-record="100"]').waitFor()
    assert.equal(await frame.locator('[data-record]').count(),100)
  }
  await page.click('[value="receive"]')
  await page.click('[value="B"]')
  await page.frameLocator('iframe').locator('body.B #yard[data-view=receive]').waitFor()
  await page.click('.full')
  await page.waitForFunction(()=>document.fullscreenElement!==null)
  await page.evaluate(()=>document.exitFullscreen())
  await page.waitForFunction(()=>!document.fullscreenElement)
  await page.click('a[href="#guide"]')
  assert.equal(await page.locator('.swatch img').count(),3)
  await page.click('a[href="#editions"]')
  for (const k of ['A','B','C']){
    await page.click('[data-large="proof/'+k+'-pages.jpg"]')
    assert.equal(await page.locator('dialog img').evaluate(async el=>{await el.decode();return el.naturalWidth}),2340)
    await page.click('dialog button')
  }
  assert.deepEqual(errors,[])
  await page.close()
  console.log('总画册 → 三案百份 → 全屏收信 → 品牌与大图',width)
}
;(async()=>{
  const browser=await chromium.launch({channel:'msedge'})
  try{
    await visit(browser,1366,768)
    await visit(browser,390,844)
    await visit(browser,320,568)
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
