// 从仓根加载 V44/start.ps1 后运行 node 平安镇美术/book/v55/review.cjs。
// 可选参数为模拟册目录，REVIEW_DIR 可指定已有目录保存实拍。
const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const {resolve}=require('node:path')
const {pathToFileURL}=require('node:url')
const url=pathToFileURL(resolve(process.argv[2]||__dirname,'review.html')).href
const windows=[[368,454],[56,118],[210,265],[100,150],[192,225],[276,305],[303,312],[308,332],[331,366],[485,552]]
const visible='figure:not([hidden]) video'

async function review(browser,width){
  const touch=width===390
  const page=await browser.newPage({viewport:{width,height:touch?844:820},hasTouch:touch,isMobile:touch})
  page.setDefaultTimeout(9000)
  const errors=[]
  page.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
  const at=s=>page.locator(s).first()
  const press=s=>touch?at(s).tap():at(s).click()
  const seek=f=>at('#seek').evaluate((s,n)=>{s.value=n;s.dispatchEvent(new Event('input'))},f)
  const fits=async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),page.url())
  async function shot(name){
    if(process.env.REVIEW_DIR)await page.screenshot({path:resolve(process.env.REVIEW_DIR,width+'-'+name+'.jpg'),fullPage:true,quality:91})
  }
  async function still(...positions){
    await page.waitForFunction(([selector,frames])=>{
      const vs=[...document.querySelectorAll(selector)]
      return vs.length===frames.length&&vs.every((v,i)=>v.paused&&!v.seeking&&v.readyState>=2&&v.seen===frames[i])
    },[visible,positions])
    assert.equal(await at('#seek').inputValue(),String(positions.at(-1)))
    assert(!await at('#error').isVisible())
  }
  async function view(name,frames){
    if(name!=='greet'||page.url().includes('#'))await press('a[href="#'+name+'"]')
    await at('a[href="#'+name+'"][aria-current]').waitFor()
    await still(...frames)
    await fits()
    const media=await page.locator(visible).evaluateAll(vs=>vs.map(v=>[v.src.split('/').slice(-2).join('/'),Math.round(v.duration*30)]))
    const expected=[]
    if(name==='old'||name==='compare')expected.push(['v54/greet.mp4',300])
    if(name!=='old')expected.push([name==='lab'?'v55/lab.mp4':'v55/greet.mp4',600])
    assert.deepEqual(media,expected)
  }
  await page.addInitScript(()=>document.addEventListener('DOMContentLoaded',()=>{
    for(const v of document.querySelectorAll('video')){
      v.log=[]
      v.addEventListener('loadstart',()=>{v.seen=-1})
      function read(_,m){
        v.seen=Math.round(m.mediaTime*30)
        v.log.push(v.seen)
        v.requestVideoFrameCallback(read)
      }
      v.requestVideoFrameCallback(read)
    }
  }))
  try{
    await page.goto(url)
    assert.equal(await at('header a').getAttribute('href'),'index.html')
    await view('greet',[0])
    await shot('greet')
    await press('#play')
    await page.waitForFunction(()=>!current.muted&&current.seen>=8)
    assert(await at('#current').evaluate(v=>v.webkitAudioDecodedByteCount>0&&v.volume>0),'未解出新版声轨')
    await press('#audio')
    assert(await at('#current').evaluate(v=>v.muted))
    await press('#audio')
    await press('#play')
    await still(Number(await at('#seek').inputValue()))
    if(!touch){
      await press('#phone')
      assert.equal((await at('#film').boundingBox()).width,390)
      await shot('narrow')
      await press('#phone')
    }
    for(const [i,f] of [12,36,75,125,151,165,216,243,261,302,312,322,332,346,397,478,522,579].entries()){
      await press('#markers button:nth-child('+(i+1)+')')
      await still(f)
    }
    await seek(599)
    await still(599)
    await press('#back')
    await still(598)
    await press('#next')
    await still(599)
    await press('#again')
    await page.waitForFunction(()=>current.seen>1&&current.seen<100)
    await seek(243)
    await still(243)
    await view('lab',[243])
    assert(!await at('#audio').isVisible())
    await press('#feet')
    const transform=()=>at('#current').evaluate(v=>v.style.transform)
    const initial=await transform()
    await seek(322)
    await still(322)
    assert(initial.includes('scale(2)')&&initial!==await transform())
    await shot('feet')
    await press('[data-zoom="1"]')
    for(const [i,[a,b]] of windows.entries()){
      await page.evaluate(()=>{current.log=[]})
      await press('#segments button:nth-child('+(i+1)+')')
      await page.waitForFunction(([a,b])=>current.log.some((x,i,s)=>x===a&&s[i-1]===b),[a,b])
      const sequence=await at('#current').evaluate(v=>v.log)
      assert(sequence.slice(sequence.indexOf(a)).every(f=>a<=f&&f<=b),sequence.join(','))
      await press('#markers button:last-child')
      await still(b)
      await press('#markers button:first-child')
      await still(a)
      if(a===210){
        await press('#markers button:nth-child(3)')
        await still(243)
      }
      console.log(width,'loop',a,b,'ok')
    }
    await view('greet',[485])
    assert.equal(await at('#segments [aria-pressed=true]').count(),1)
    await press('#whole')
    await seek(322)
    await view('compare',[299,322])
    await shot('compare')
    await view('old',[299])
    await view('compare',[299,322])
    await seek(294)
    await still(294,294)
    await press('#play')
    await page.waitForFunction(()=>current.seen>=305&&prior.paused&&prior.seen===299)
    await press('#play')
    await still(299,Number(await at('#seek').inputValue()))
    await seek(322)
    await press('[data-sync=ratio]')
    await still(161,322)
    await press('#next')
    await still(161,323)
    await press('#next')
    await still(162,324)
    await seek(599)
    await still(299,599)
    for(const rate of ['1','.5','.25']){
      await seek(88)
      await still(44,88)
      await press('[data-rate="'+rate+'"]')
      await press('#play')
      await page.waitForFunction(()=>!current.paused&&!prior.paused&&current.seen>90)
      const [rates,clock,rendered]=await page.evaluate(async()=>{
        const clocks=[],frames=[]
        for(let i=0;i<32;i++){
          await new Promise(requestAnimationFrame)
          if(!current.seeking&&!prior.seeking){
            clocks.push(Math.abs(current.currentTime*.5-prior.currentTime)*30)
            frames.push(Math.abs(Math.floor(current.seen*.5)-prior.seen))
          }
        }
        const median=s=>s.sort((a,b)=>a-b)[s.length>>1]
        return [[prior.playbackRate,current.playbackRate],median(clocks),median(frames)]
      })
      console.log(width,rate,'median clock, rVFC',clock,rendered)
      assert.deepEqual(rates,[rate/2,+rate])
      assert(clock<1&&rendered<=1)
      await press('#play')
      const f=Number(await at('#seek').inputValue())
      await still(Math.floor(f/2),f)
    }
    await press('[data-zoom="4"]')
    const before=await transform()
    const pane=at('.screen')
    await pane.scrollIntoViewIfNeeded()
    const {x,y}=await pane.boundingBox()
    if(touch){
      const cdp=await page.context().newCDPSession(page)
      for(const [type,touchPoints] of [['touchStart',[{x:x+120,y:y+90}]],['touchMove',[{x:x+62,y:y+55}]],['touchEnd',[]]]){
        await cdp.send('Input.dispatchTouchEvent',{type,touchPoints})
      }
    }else{
      await page.mouse.move(x+120,y+90)
      await page.mouse.down()
      await page.mouse.move(x+62,y+55)
      await page.mouse.up()
    }
    const [left,right]=await page.locator(visible).evaluateAll(vs=>vs.map(v=>v.style.transform))
    assert(left===right&&left!==before&&left.includes('scale(4)'))
    await shot('pan')
    await press('[data-zoom="1"]')
    await seek(338)
    await still(169,338)
    await view('old',[169])
    await seek(299)
    await still(299)
    await view('compare',[299,598])
    await press('[data-sync=time]')
    await seek(599)
    await still(299,599)
    await press('a[href="#boards"]')
    await page.waitForFunction(()=>[...document.images].every(i=>i.naturalWidth))
    assert.deepEqual(await page.locator('.prints a').evaluateAll(as=>as.map(a=>a.getAttribute('href'))),['steps.jpg','keys.jpg','detail.jpg'])
    if(!touch)for(const w of [320,375,650,768,1024,1120,1440]){
      await page.setViewportSize({width:w,height:820})
      await fits()
    }
    assert.deepEqual(errors,[])
    console.log(width,'review ok')
  }catch(error){
    console.error(page.url(),await page.locator(visible).evaluateAll(vs=>vs.map(v=>[v.id,v.currentTime,v.seen,v.log.slice(-20)])))
    throw error
  }finally{await page.close()}
}
;(async()=>{
  const browser=await chromium.launch({channel:'msedge'})
  try{for(const width of [1366,390])await review(browser,width)}
  finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
