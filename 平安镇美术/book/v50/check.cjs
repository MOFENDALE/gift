// NODE_PATH points to Playwright. Run in the checkout after restoring the art files.
const {chromium}=require('playwright')
const {pathToFileURL}=require('node:url')
const {resolve}=require('node:path')
const assert=require('node:assert/strict')

async function check(browser,width){
  const p=await browser.newPage({viewport:{width,height:width<800?844:900},hasTouch:width<800})
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  p.on('response',r=>{if(r.status()>=400)errors.push(r.url())})
  const view=p.locator('#viewer')
  async function loaded(n){
    await p.waitForFunction(n=>document.querySelectorAll('#viewer img').length===n,n)
    await p.evaluate(()=>Promise.all(Array.from(document.querySelectorAll('main img'),img=>img.decode())))
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
  }
  await p.goto(pathToFileURL(resolve(__dirname,'index.html')).href)
  await loaded(1)
  const buttons=p.locator('#groups button')
  assert.equal(await buttons.count(),8)
  for(let i=0;i<8;i++){
    await buttons.nth(i).click()
    await p.waitForFunction(i=>document.querySelectorAll('#groups button')[i].getAttribute('aria-pressed')==='true',i)
    await loaded([3,5,6].includes(i)?2:1)
    const count=await p.locator('#strip img').count()
    if(count>1){
      await p.getByText('整组',{exact:true}).click()
      await loaded(count)
      await p.locator('#next').click()
    }
    if([3,5,6].includes(i)){
      await p.locator('#modes button').nth(1).click()
      for(let j=0;j<count;j++){
        await p.locator('#strip button').nth(j).click()
        await loaded(2)
      }
    }
  }
  await buttons.first().click()
  await p.getByText('竖屏壁纸',{exact:true}).click()
  for(let j=0;j<8;j++){
    await p.locator('#strip button').nth(j).click()
    await loaded(1)
    assert.deepEqual(await view.locator('img').evaluate(e=>[e.naturalWidth,e.naturalHeight]),[1440,3120])
  }
  await p.locator('#next').click()
  await p.getByText('手机宽',{exact:true}).click()
  await loaded(1)
  assert((await view.locator('img').boundingBox()).width<=390)
  await view.locator('button').first().click()
  await p.locator('dialog[open]').waitFor()
  for(const scale of [2,0,1]){
    await p.locator('[data-scale="'+scale+'"]').click()
    if(scale)assert.equal(await p.locator('#full').evaluate(e=>e.width),2048*scale)
  }
  await p.locator('#close').click()
  await p.keyboard.press('ArrowLeft')
  assert.match(p.url(),/#poses-8$/)
  assert.deepEqual(errors,[])
  console.log('file OK',width)
  await p.close()
}
;(async()=>{
  const browser=await chromium.launch({channel:'msedge',headless:true})
  try{for(const width of [1366,390,320])await check(browser,width)}
  finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
