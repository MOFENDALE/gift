// 在仓库根加载 V44/start.ps1 后运行 node 平安镇美术/book/v54/review.cjs。
// 可指定样片目录。设置 REVIEW_DIR 可另存桌面和触控模拟截图。
const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const {resolve}=require('node:path')
const {pathToFileURL}=require('node:url')
const url=pathToFileURL(resolve(process.argv[2]||__dirname,'review.html')).href
const films={idle:900,tap:75,pet:90,gift:120,chase:162,bridge:203,eyes:null,greet:300,return:75,release:77}
const visible='#reels figure:not([hidden]) video'

async function review(browser,width) {
  const touch=width===390
  const page=await browser.newPage({viewport:{width,height:touch?844:820},hasTouch:touch,isMobile:touch})
  page.setDefaultTimeout(10000)
  const errors=[]
  page.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
  const at=s=>page.locator(s).first()
  const press=s=>touch?at(s).tap():at(s).click()
  async function shot(name) {
    if(process.env.REVIEW_DIR)await page.screenshot({path:resolve(process.env.REVIEW_DIR,`${width}-${name}.jpg`),fullPage:true,quality:92})
  }
  const fits=async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),page.url())
  const seek=n=>at('#seek').evaluate((s,n)=>{s.value=n;s.dispatchEvent(new Event('input'))},n)
  async function still(f,count=2) {
    await page.waitForFunction(([selector,f,n])=>{
      const vs=[...document.querySelectorAll(selector)]
      return vs.length===n&&vs.every(v=>v.paused&&!v.seeking&&v.readyState>=2&&v.seen===f)
    },[visible,f,count])
    assert.equal(await at('#seek').inputValue(),String(f))
    assert(!await at('#error').isVisible())
  }
  await page.addInitScript(()=>document.addEventListener('DOMContentLoaded',()=>{
    for(const v of document.querySelectorAll('video')) {
      v.addEventListener('loadstart',()=>v.seen=-1)
      const read=(_,m)=>{
        v.seen=Math.round(m.mediaTime*30)
        v.requestVideoFrameCallback(read)
      }
      v.requestVideoFrameCallback(read)
    }
  }))
  await page.goto(url)
  assert.equal(await at('header a').getAttribute('href'),'index.html')
  for (const [name,n] of Object.entries(films)) {
    const count=['eyes','greet','return','release'].includes(name)?1:2
    if(name!=='idle')await press(`[href="#${name}"]`)
    await at(`[href="#${name}"][aria-current]`).waitFor()
    await still(0,count)
    const media=await page.locator(visible).evaluateAll(vs=>vs.map(v=>[v.getAttribute('src'),Math.round(v.duration*30),v.videoWidth,v.videoHeight]))
    const total=n||media[0][1]
    assert(total>1)
    assert.equal(await at('#screens').isVisible(),count===2)
    assert.deepEqual(media.map(m=>m[0]),count===2?[`../v53/${name}.mp4`,`${name}.mp4`]:[`${name}.mp4`])
    for(const [,frames,w,h] of media){
      assert.equal(frames,total)
      if(count===2)assert.deepEqual([w,h],[1920,1080])
    }
    await fits()
    await seek(total-1)
    await still(total-1,count)
    await press('#stepBack')
    await still(total-2,count)
    await press('#step')
    await still(total-1,count)
    if(count===2){
      const key=at('#stops button')
      await press('#stops button')
      await still(+((await key.innerText()).slice(1)))
    }
    if(name==='return'||name==='release'){
      const points=name==='return'?[15,36,49,60]:[0,7,14,21,28,35,42,49,56,63,70]
      for(const [i,f] of points.entries()){
        await press(`#stops button:nth-child(${i+1})`)
        await still(f,1)
        if(name==='release'){
          assert((await at('#hint').innerText()).includes(`摸头 F0${20+i*4} 松手，接回 F069`))
          await seek(f+6)
          await still(f+6,1)
          assert((await at('#hint').innerText()).includes('第 7 / 7 帧'))
        }
      }
    }
    const check={idle:44,tap:54,pet:36,gift:92,bridge:19,chase:115,eyes:Math.floor(total/2),greet:150,return:49,release:38}[name]
    await seek(check)
    await still(check,count)
    if(name==='eyes'&&total===340) {
      await press('#stops button:nth-child(4)')
      await still(240,1)
      await seek(check)
      await still(check,1)
    }
    if(name==='idle'){
      await shot(name)
      for(const view of ['old','new','both']) {
        await press(`[data-view="${view}"]`)
        await still(check,view==='both'?2:1)
      }
      if(!touch) {
        await press('#phone')
        assert.equal((await at('#film').boundingBox()).width,390)
        await shot('compact')
        await press('#phone')
      }
      await press('[data-zoom="3"]')
      await fits()
      assert(await at('.screen video').evaluate(v=>v.style.transform.includes('scale(3)')))
      await shot('eyes3')
      await press('[data-zoom="4"]')
      await shot('eyes4')
      const initial=await at('.screen video').evaluate(v=>v.style.transform)
      await at('.screen').scrollIntoViewIfNeeded()
      const {x,y}=await at('.screen').boundingBox()
      if(touch) {
        const cdp=await page.context().newCDPSession(page)
        for(const [type,touchPoints] of [['touchStart',[{x:x+100,y:y+88}]],['touchMove',[{x:x+40,y:y+70}]],['touchEnd',[]]]){
          await cdp.send('Input.dispatchTouchEvent',{type,touchPoints})
        }
      } else {
        await page.mouse.move(x+100,y+88)
        await page.mouse.down()
        await page.mouse.move(x+40,y+70)
        await page.mouse.up()
      }
      const [a,b]=await page.locator(visible).evaluateAll(vs=>vs.map(v=>v.style.transform))
      assert(a===b&&a!==initial&&a.includes('scale(4)'))
      await shot('zoom')
      await press('[data-zoom="1"]')
    }
    if(['eyes','greet','chase','return','release'].includes(name))await shot(name)
    if(name==='chase'){
      await press('[data-zoom="4"]')
      await shot('chase4')
      await press('[data-zoom="1"]')
    }
    if(name==='tap') {
      for(const rate of ['1','.5','.25']){
        await press(`[data-rate="${rate}"]`)
        await press('#again')
        await page.waitForFunction(s=>[...document.querySelectorAll(s)].every(v=>!v.paused&&v.currentTime>.08),visible)
        const [speed,clock,drawn]=await page.locator(visible).evaluateAll(async ([a,b])=>{
          const pairs=[],seen=[]
          for(let i=0;i<34;i++){
            await new Promise(requestAnimationFrame)
            if(!a.seeking&&!b.seeking){
              pairs.push(Math.abs(a.currentTime-b.currentTime)*30)
              seen.push(Math.abs(a.seen-b.seen))
            }
          }
          const mid=a=>a.sort((x,y)=>x-y)[a.length>>1]
          return [[a.playbackRate,b.playbackRate],mid(pairs),mid(seen)]
        })
        console.log(width,rate,'median clock, rVFC',clock,drawn)
        assert.deepEqual(speed,[+rate,+rate])
        assert(clock<1&&drawn<=1)
        await press('#play')
        await still(Number(await at('#seek').inputValue()))
      }
      await press('[data-rate="1"]')
      await press('#again')
      await still(total-1)
    } else {
      await press('#play')
      await page.waitForFunction(([s,f])=>[...document.querySelectorAll(s)].every(v=>v.seen>f),[visible,check])
      await press('#play')
      await still(Number(await at('#seek').inputValue()),count)
    }
    console.log(width,name,total,'ok')
  }
  if(!touch)for(const w of [320,375,650,768,1024,1440]){
    await page.setViewportSize({width:w,height:820})
    await fits()
  }
  assert.deepEqual(errors,[])
  await page.close()
}
;(async()=>{
  const browser=await chromium.launch({channel:'msedge'})
  try{for(const w of [1366,390]) await review(browser,w)}
  finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
