const {chromium} = require('playwright')
const {readFileSync} = require('node:fs')
const {pathToFileURL} = require('node:url')
const {resolve} = require('node:path')
const assert = require('node:assert/strict')

async function run(browser, version) {
  const page = await browser.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true})
  // 两版用同一个页面与素材，只替换三处风场入口。
  const wind = readFileSync(resolve(__dirname, version==='71'?'../v71/wind.js':'wind.js'), 'utf8')
  await page.addInitScript({content: wind + '\n;for(const k of ["breeze","veil","tug"])if(window[k])Object.defineProperty(window,k,{writable:false})'})
  const cdp = await page.context().newCDPSession(page)
  await cdp.send('Performance.enable')
  const metrics = async () => Object.fromEntries((await cdp.send('Performance.getMetrics')).metrics.map(m=>[m.name,m.value]))
  const url = pathToFileURL(resolve(__dirname,'../v71/index.html'))
  await page.goto(url.href+'?sample=30'+(version==='lite'?'&lite=1':''))
  await page.waitForFunction(()=>document.querySelectorAll('#tree button').length===30 && document.querySelector('#scene').naturalWidth)
  await page.waitForTimeout(2400)
  for(const mode of ['on','paused','paused','on']){
    const count = await page.evaluate(mode=>{
      const animations=document.querySelector('#view').getAnimations({subtree:true})
      for(const a of animations) mode==='paused'?a.pause():a.play()
      return animations.length
    },mode)
    await page.waitForTimeout(230)
    const before=await metrics()
    const gaps=await page.evaluate(()=>new Promise(resolve=>{
      let start,last
      const gaps=[]
      function tick(t){
        start ??= t
        if(last!=null)gaps.push(t-last)
        last=t
        if(t-start<1600)requestAnimationFrame(tick)
        else resolve(gaps)
      }
      requestAnimationFrame(tick)
    }))
    const after=await metrics()
    gaps.sort((a,b)=>a-b)
    const seconds=after.Timestamp-before.Timestamp
    const ms=k=>+(1000*(after[k]-before[k])/seconds).toFixed(1)
    console.log(version,mode,count,gaps.length,+gaps[Math.ceil(gaps.length*.95)-1].toFixed(1),gaps.filter(x=>x>25).length,ms('TaskDuration'),ms('RecalcStyleDuration'),ms('LayoutDuration'))
  }
  if(version!=='71'){
    const lite=version==='lite'
    const count=await page.evaluate(()=>{
      const view=document.querySelector('#view')
      for(let i=0;i<7;i++)breeze(view,i%3,i%2)
      return view.getAnimations({subtree:true}).length
    })
    assert.equal(count,lite?0:31)
    await page.evaluate(()=>tug(39,33))
    assert.ok(await page.evaluate(()=>document.getAnimations().length)>count)
    await page.evaluate(()=>document.querySelector('dialog').showModal())
    assert.ok(await page.evaluate(()=>document.getAnimations().every(a=>a.playState==='paused')))
    await page.evaluate(()=>{
      Object.defineProperty(document,'hidden',{configurable:true,value:true})
      document.dispatchEvent(new Event('visibilitychange'))
      document.querySelector('dialog').close()
    })
    assert.ok(await page.evaluate(()=>document.getAnimations().every(a=>a.playState==='paused')))
    await page.evaluate(()=>{
      delete document.hidden
      document.dispatchEvent(new Event('visibilitychange'))
    })
    assert.ok(await page.evaluate(()=>document.getAnimations().some(a=>a.playState==='running')))
    await page.emulateMedia({reducedMotion:'reduce'})
    await page.waitForFunction(()=>document.getAnimations().length===0)
    assert.equal(await page.evaluate(()=>{tug(39,33);return document.getAnimations().length}),0)
    console.log(version,'remount, tug, dialog, simulated visibility and reduced motion OK')
  }
  await page.close()
}

;(async()=>{
  const browser=await chromium.launch({channel:'msedge'})
  try {
    console.log(browser.version(),'version state animations intervals p95 >25 task/s style/s layout/s')
    const versions=process.argv.slice(2)
    for(const version of versions.length?versions:['71','72','lite'])await run(browser,version)
  }finally{await browser.close()}
})()
