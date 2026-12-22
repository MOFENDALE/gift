// . E:/礼临时工作区/V44/start.ps1 后运行 node 平安镇美术/book/v56/review.cjs
// 可传外部模拟册 v56 目录。仅查短窗，REVIEW_DIR 指向已有目录可留图。
const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const {resolve}=require('node:path')
const {pathToFileURL}=require('node:url')
const url=pathToFileURL(resolve(process.argv[2]||__dirname,'review.html')).href
const windows=[[56,118],[224,261],[302,346],[368,454],[485,552]]
const visible='figure:not([hidden]) video'

async function review(browser){
  const page=await browser.newPage({viewport:{width:1366,height:820},hasTouch:true})
  page.setDefaultTimeout(7000)
  const errors=[]
  page.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
  const press=s=>page.locator(s).click()
  const seek=f=>page.locator('#seek').evaluate((s,n)=>{s.value=n;s.dispatchEvent(new Event('input'))},f)
  const fits=async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
  async function shot(name){
    if(process.env.REVIEW_DIR)await page.screenshot({path:resolve(process.env.REVIEW_DIR,name+'.jpg'),fullPage:true,quality:90})
  }
  async function still(f,n=2){
    await page.waitForFunction(([selector,f,n])=>{
      const vs=[...document.querySelectorAll(selector)]
      return vs.length===n&&vs.every(v=>v.paused&&!v.seeking&&v.readyState>=2&&v.seen===f)
    },[visible,f,n])
    assert.equal(await page.inputValue('#seek'),String(f))
    assert(!await page.isVisible('#error'))
  }
  async function sources(name){
    const media=await page.locator(visible).evaluateAll(vs=>vs.map(v=>[v.src.split('/').slice(-2).join('/'),Math.round(v.duration*30)]))
    assert.deepEqual(media,[['v55/'+name+'.mp4',600],['v56/'+name+'.mp4',600]])
  }
  async function transform(){
    const [a,b]=await page.locator(visible).evaluateAll(vs=>vs.map(v=>v.style.transform))
    assert.equal(a,b)
    return a
  }
  await page.addInitScript(()=>document.addEventListener('DOMContentLoaded',()=>{
    for(const v of document.querySelectorAll('video')){
      v.addEventListener('loadstart',()=>v.seen=-1)
      const read=(_,m)=>{
        v.seen=Math.round(m.mediaTime*30)
        v.requestVideoFrameCallback(read)
      }
      v.requestVideoFrameCallback(read)
    }
  }))
  try{
    await page.goto(url)
    await still(0)
    await sources('greet')
    assert.equal(await page.getAttribute('header a','href'),'index.html')
    assert.deepEqual(await page.locator('nav a[target]').evaluateAll(as=>as.map(a=>a.getAttribute('href'))),['index.html#show','performance.md'])
    await press('#audio')
    assert(await page.evaluate(()=>current.muted&&prior.muted))
    await press('#audio')
    for(const view of ['old','new','both']){
      await press('[data-view="'+view+'"]')
      await still(0,view==='both'?2:1)
      assert.deepEqual(await page.evaluate(()=>[prior.muted,current.muted]),[view!=='old',view==='old'])
    }
    for(const speed of ['1','.5','.25']){
      await press('[data-rate="'+speed+'"]')
      await press('#again')
      await page.waitForFunction(()=>current.seen>=3&&prior.seen>=3)
      assert.deepEqual(await page.evaluate(()=>[prior.playbackRate,current.playbackRate]),[+speed,+speed])
      await press('#play')
      await still(Number(await page.inputValue('#seek')))
    }
    await press('[data-rate="1"]')
    await press('#markers button:has-text("转面")')
    await still(110)
    await shot('pair')
    await press('#head')
    const face=await transform()
    assert(face.includes('scale(2)'))
    for(const f of [58,101,103]){
      await press('#markers button:has-text("'+('F'+String(f).padStart(3,'0'))+'")')
      await still(f)
      await press('#next')
      await still(f+1)
      await shot('turn-'+(f+1))
    }
    await press('#markers button:has-text("落信")')
    await still(478)
    assert.notEqual(face,await transform())
    await shot('head')
    await press('#next')
    await still(479)
    await press('#back')
    await still(478)
    await press('a[href="#lab"]')
    await still(478)
    await sources('lab')
    assert(await page.evaluate(()=>prior.muted&&current.muted))
    await press('#feet')
    const paw=await transform()
    await seek(243)
    await still(243)
    assert.notEqual(paw,await transform())
    await shot('feet')
    for(const [i,[a,b]] of windows.entries()){
      await press('#segments button:nth-child('+(i+1)+')')
      await press('#markers button:first-child')
      await still(a)
      await press('#markers button:last-child')
      await still(b)
      await seek(b-4)
      await still(b-4)
      await press('#play')
      await page.waitForFunction(([a,b])=>[prior,current].every(v=>v.seen>=a&&v.seen<b-5),[a,b])
      await press('#play')
      await still(Number(await page.inputValue('#seek')))
      console.log('loop',a,b,'ok')
    }
    await press('#whole')
    await seek(599)
    await still(599)
    await press('a[href="#compare"]')
    await still(599)
    await press('#phone')
    assert.equal((await page.locator('#film').boundingBox()).width,390)
    await press('#phone')
    await page.setViewportSize({width:390,height:844})
    await page.tap('#head')
    await page.tap('[data-zoom="3"]')
    const before=await transform()
    const pane=page.locator('.screen').first()
    await pane.scrollIntoViewIfNeeded()
    const {x,y}=await pane.boundingBox()
    const cdp=await page.context().newCDPSession(page)
    for(const [type,touchPoints] of [['touchStart',[{x:x+120,y:y+90}]],['touchMove',[{x:x+62,y:y+55}]],['touchEnd',[]]]){
      await cdp.send('Input.dispatchTouchEvent',{type,touchPoints})
    }
    assert.notEqual(before,await transform())
    await page.tap('[data-zoom="1"]')
    await fits()
    await shot('mobile')
    await page.tap('a[href="#boards"]')
    await page.waitForFunction(()=>[...document.images].every(i=>i.naturalWidth))
    assert.deepEqual(await page.locator('.prints a').evaluateAll(as=>as.map(a=>a.getAttribute('href'))),['paws.jpg','detail.jpg','turn.jpg'])
    await page.setViewportSize({width:320,height:800})
    await fits()
    assert.deepEqual(errors,[])
    console.log('review ok')
  }catch(error){
    console.error(page.url(),await page.locator(visible).evaluateAll(vs=>vs.map(v=>[v.id,v.currentTime,v.seen])))
    throw error
  }
}
;(async()=>{
  const browser=await chromium.launch({channel:'msedge'})
  try{await review(browser)}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
