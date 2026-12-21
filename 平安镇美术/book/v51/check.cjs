// Run with Playwright on NODE_PATH and Edge installed. Set REVIEW_DIR for optional review captures.
const {chromium} = require('playwright')
const {pathToFileURL} = require('node:url')
const {resolve} = require('node:path')
const assert = require('node:assert/strict')
async function review(browser,width){
  const page=await browser.newPage({viewport:{width,height:width>800?900:844},hasTouch:width<800})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('requestfailed',r=>errors.push(r.url()))
  async function go(mode,count){
    await page.locator('nav a[href="#'+mode+'"]').click()
    await page.locator('nav a[aria-current][href="#'+mode+'"]').waitFor()
    assert.equal(await page.locator('#plates img:visible').count(),count)
    await page.evaluate(()=>Promise.all([...document.querySelectorAll('main img')].map(i=>i.decode())))
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
  }
  async function shot(name){
    if(process.env.REVIEW_DIR && width!==320)
      await page.screenshot({path:resolve(process.env.REVIEW_DIR,width+name+'.jpg'),fullPage:true,quality:91})
  }
  await page.goto(pathToFileURL(resolve(__dirname,'../../平安镇画册.html')).href)
  await page.locator('.premiere[href="book/v51/index.html"]').click()
  errors.length=0
  await go('print',1)
  await shot('print')
  for(let [i,n] of ['05','01','07'].entries()){
    await page.locator('#thumbs button').nth(i).click()
    if(width===1366){
      const event=page.waitForEvent('popup')
      await page.locator('#png').click()
      const popup=await event
      await popup.waitForLoadState()
      assert.equal(popup.url(),pathToFileURL(resolve(__dirname,'art',n+'.png')).href)
      assert.equal(await popup.locator('img').evaluate(i=>i.naturalWidth),2048)
      await popup.close()
    }
    await go('pair',2)
    const files=await page.locator('#plates img').evaluateAll(images=>images.map(i=>[i.getAttribute('src'),i.naturalWidth,i.naturalHeight]))
    assert.deepEqual(files,[['../v50/art/'+n+'.png',2048,2048],['art/'+n+'.png',2048,2048]])
    await go('detail',2)
    for(let j=0;j<6;j++){
      await page.locator('#parts button').nth(j).click()
      const styles=await page.locator('#plates img').evaluateAll(images=>images.map(i=>i.style.cssText))
      assert.equal(styles[0],styles[1])
      const compare=await page.locator('#plates img').evaluateAll(images=>images.map(i=>{
        const r=i.getBoundingClientRect(),b=i.parentNode.getBoundingClientRect()
        return r.left<=b.left+.1&&r.top<=b.top+.1&&r.right>=b.right-.1&&r.bottom>=b.bottom-.1
      }))
      assert(compare.every(Boolean))
      if(n==='07'&&j===3)await shot('detail')
    }
    const zoom=page.locator('.crop').last()
    if(width===390)await zoom.tap()
    else await zoom.click()
    await page.locator('dialog[open]').waitFor()
    assert.equal(await page.locator('#big').evaluate(i=>i.width),2048)
    await page.click('#twice')
    assert.equal(await page.locator('#big').evaluate(i=>i.width),4096)
    if(width===1366){
      const sc=page.locator('#scroll')
      const start=await sc.evaluate(el=>el.scrollTop)
      await page.mouse.move(500,420)
      await page.mouse.down()
      await page.mouse.move(500,start>0?540:300)
      await page.mouse.up()
      assert.notEqual(await sc.evaluate(el=>el.scrollTop),start)
    }
    await page.click('#fit')
    await page.click('#close')
    await go('phone',2)
    assert.deepEqual(await page.locator('.lock img').evaluate(i=>[i.naturalWidth,i.naturalHeight]),[1440,3120])
    if(n==='05')await shot('phone')
    await go('print',1)
    assert.equal(await page.locator('#png').getAttribute('href'),'art/'+n+'.png')
  }
  await go('three',3)
  await shot('three')
  await go('palette',0)
  assert.equal(await page.locator('#swatches span').count(),30)
  await shot('palette')
  assert.deepEqual(errors,[])
  await page.close()
  console.log(width,'file OK')
}
;(async()=>{
  const browser=await chromium.launch({channel:'msedge',headless:true})
  try{for(const width of [1366,390,320])await review(browser,width)}
  finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
