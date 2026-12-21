// V5.3 画册。无构建步骤，保留同卷六片、三板、tracks.js、ribbon.js 和 ../v52/chase.mp4。
// 从仓库根运行，使用本机 Edge 和 Playwright。可传外部 v53 样片目录，REVIEW_DIR 可选。
// . E:/礼临时工作区/V44/start.ps1
// $env:PYTHONPATH='E:/礼临时工作区/V50/lib;'+$env:PYTHONPATH
// $env:TEMP=$env:TMP=(New-Item -ItemType Directory -Force E:/礼临时工作区/V53/page).FullName
// node 平安镇美术/book/v53/check.cjs
const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const {resolve}=require('node:path')
const {pathToFileURL}=require('node:url')
const url=pathToFileURL(resolve(process.argv[2]||__dirname,'index.html')).href
const reels='#reels figure:not([hidden]) video'

async function review(browser,width) {
  const touch=width<600
  const page=await browser.newPage({viewport:{width,height:touch?844:820},hasTouch:touch,isMobile:touch})
  page.setDefaultTimeout(12000)
  const errors=[]
  page.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
  page.on('requestfailed',r=>{if (r.failure().errorText!=='net::ERR_ABORTED') errors.push(r.url())})
  const at=s=>page.locator(s).first()
  const press=s=>touch?at(s).tap():at(s).click()
  const wait=(fn,arg)=>page.waitForFunction(fn,arg)
  const fits=async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),page.url())
  async function capture(name) {
    if (!process.env.REVIEW_DIR) return
    await page.screenshot({path:resolve(process.env.REVIEW_DIR,width+'-'+name+'.jpg'),fullPage:true,quality:92})
  }
  const cdp=touch?await page.context().newCDPSession(page):null
  async function down({x,y}) {
    if (touch) return cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]})
    await page.mouse.move(x,y)
    await page.mouse.down()
  }
  const move=({x,y})=>touch?cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x,y}]}):page.mouse.move(x,y,{steps:4})
  const up=()=>touch?cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]}):page.mouse.up()
  const current=(name,frame=0)=>wait(([n,f])=>{
    const stage=document.querySelector('#stage')
    return stage.dataset.scene===n&&stage.querySelector('.front')?.dataset.name===n&&+stage.dataset.frame>=f
  },[name,frame])
  const ink=()=>page.evaluate(()=>{
    const g=document.querySelector('#silk').getContext('2d')
    const data=g.getImageData(0,0,g.canvas.width,g.canvas.height).data
    let n=0
    for(let i=3;i<data.length;i+=4) if (data[i]) n++
    return n
  })
  await page.addInitScript(()=>document.addEventListener('DOMContentLoaded',()=>{
    for(const v of document.querySelectorAll('video')) {
      const read=(_,m)=>{
        v.seen=Math.round(m.mediaTime*30)
        if(v.dataset.name==='bridge'&&window.returned) window.returned.decoded.push(v.seen)
        v.requestVideoFrameCallback(read)
      }
      v.requestVideoFrameCallback(read)
    }
  }))
  await page.goto(url)
  await current('idle',2)
  await fits()
  await capture('home')
  const files=await page.evaluate(()=>Object.entries(window.LionTracks).map(([name,list])=>{
    if(list.some(r=>r.length!==3||!r.every(Number.isFinite)))throw Error('bad track '+name)
    return [name,list.length]
  }))
  assert.deepEqual(Object.fromEntries(files),{idle:900,tap:75,pet:90,gift:120})
  await wait(()=>[...document.querySelectorAll('#stage video')].every(v=>v.readyState>=1))
  const durations=await page.locator('#stage video').evaluateAll(vs=>vs.map(v=>Math.round(v.duration*30)))
  const low=await page.evaluate(()=>{
    const {starts,track}=window.LionBridge
    if (starts.length!==900||track.length%7||starts.some(i=>!Number.isInteger(i)||(i!==-1&&(i<0||i%7||i+6>=track.length)))||
        track.some(r=>r.length!==3||!r.every(Number.isFinite))) throw Error('bad bridge')
    return {first:starts[425],n:track.length}
  })
  assert(low.first>=0)
  assert.deepEqual(durations,[900,75,90,120,low.n])
  async function lower() {
    await current('idle',1)
    await at('#stage .front').evaluate(v=>{v.pause();v.currentTime=425.5/30})
    await wait(()=>document.querySelector('#stage').dataset.frame==='425'&&document.querySelector('#stage .front').seen===425)
    await page.evaluate(()=>{
      const stage=document.querySelector('#stage')
      const strip=stage.querySelector('[data-name="bridge"]')
      window.returned={frames:[],decoded:[],times:[]}
      const trace=()=>{
        const r=window.returned
        if (stage.dataset.scene==='bridge'&&strip.classList.contains('front')) {
          if(!strip.paused)throw Error('bridge played freely')
          r.frames.push(+stage.dataset.frame)
          r.times.push(performance.now())
        } else if(r.frames.length)return
        requestAnimationFrame(trace)
      }
      requestAnimationFrame(trace)
    })
  }
  async function returned(name) {
    await current(name,3)
    const info=await page.evaluate(()=>window.returned)
    const wanted=Array.from({length:7},(_,i)=>low.first+i)
    assert.deepEqual([...new Set(info.frames)],wanted)
    assert(info.decoded.length&&info.decoded.every(f=>wanted.includes(f)))
    const ms=Math.round(info.times.at(-1)-info.times[0])
    assert(ms>=170&&ms<480)
    console.log(width,'F425 →',wanted[0],wanted[6],name,ms,'ms')
  }
  await page.evaluate(()=>{
    window.calls=[]
    const paint=window.drawRibbon
    window.drawRibbon=(g,name,f,t)=>{
      const transform=g.getTransform()
      if(Math.abs(transform.a*1280-g.canvas.width)>.01||Math.abs(transform.d*720-g.canvas.height)>.01) throw Error('ribbon scale')
      window.calls.push({name,f,t})
      paint(g,name,f,t)
    }
  })

  let b=await at('#stage').boundingBox()
  const xy=(x,y)=>({x:b.x+x*b.width/1280,y:b.y+y*b.height/720})
  async function tap(x,y) {await down(xy(x,y));await up()}
  await tap(120,90)
  await tap(1020,390)
  await tap(416,206)
  await tap(626,127)
  await tap(471,618)
  await down(xy(380,160))
  await move(xy(635,169))
  // A single instantaneous CDP move ends in a fling and consumes the following tap.
  if (touch) {
    await page.waitForTimeout(160)
    await move(xy(638,168))
  }
  await up()
  assert.equal(await at('#stage').getAttribute('data-scene'),'idle')
  await press('#quiet')
  const stopped=await at('#stage .front').evaluate(v=>v.paused)
  assert(stopped)
  await press('#quiet')
  await at('#stage .front').evaluate(v=>{v.currentTime=29.73})
  await wait(()=>document.querySelector('#stage .front').currentTime<.5)
  await tap(671,275)
  await current('tap',8)
  await tap(430,430)
  assert(await at('#gift').isDisabled())
  await current('tap',25)
  await capture('tap')
  await lower()
  await down(xy(606,171))
  await move(xy(743,186))
  await up()
  await returned('pet')
  assert.equal(await at('#pet').textContent(),'按住摸头')
  await current('idle',1)
  assert.equal(await ink(),0)
  await lower()
  await down(xy(606,171))
  await move(xy(743,186))
  await returned('pet')
  await current('pet',36)
  await capture('pet')
  for(let i=0;i<2;i++){
    await current('pet',50)
    await wait(()=>{
      const pet=document.querySelector('[data-name="pet"]')
      return !pet.paused&&!pet.seeking&&pet.seen>=24&&pet.seen<38
    })
  }
  await up()
  await current('pet',64)
  await current('idle',1)
  assert.equal(await ink(),0)
  await lower()
  await press('#gift')
  await returned('gift')
  await current('gift',4)
  assert.equal(await ink(),0)
  await tap(650,290)
  await current('gift',45)
  assert(await ink()>200)
  await capture('gift')
  await current('idle',3)
  assert(await ink()>200)
  await capture('worn')
  if(!touch) {
    await press('#phone')
    assert.equal(await at('#phone').getAttribute('aria-pressed'),'true')
    assert.equal((await at('main').boundingBox()).width,390)
    assert((await at('#visit').boundingBox()).width<365)
    assert(await ink()>200)
    b=await at('#stage').boundingBox()
    await capture('compact-home')
  } else assert(!await at('#phone').isVisible())
  await press('#compare')
  const time=await at('#stage .front').evaluate(v=>v.currentTime)
  assert.equal(await ink(),0)
  await press('#compare')
  assert(await ink()>200)
  assert((await at('#stage .front').evaluate(v=>v.currentTime))-time<.4)
  await lower()
  await tap(430,430)
  await returned('tap')
  const group=await page.evaluate(()=>window.calls.filter(c=>c.name==='bridge').map(c=>c.f))
  assert.deepEqual([...new Set(group)],Array.from({length:7},(_,i)=>low.first+i))
  await current('tap',15)
  assert(await ink()>200)
  await current('idle',1)
  const hand=await at('#pet').boundingBox()
  await down({x:hand.x+12,y:hand.y+12})
  await current('pet',30)
  assert(await ink()>200)
  await up()
  await current('idle',2)
  const checked=await page.evaluate(()=>{
    const calls=window.calls
    return calls.every(({name,f,t},i)=>Number.isFinite(t)&&Number.isInteger(f)&&(name==='bridge'?window.LionBridge.track:window.LionTracks[name])[f]&&(!i||t>=calls[i-1].t))
      &&calls[0].name==='gift'&&calls[0].f<23&&new Set(calls.map(c=>c.name)).size===5
  })
  assert(checked)
  console.log(width,'idle, tap, held pet, gift, wear OK')
  await press('nav [href="#chase"]')
  await wait(()=>document.querySelector('#film').hidden===false)
  await fits()
  assert(await page.locator('#stage video').evaluateAll(vs=>vs.every(v=>v.paused)))
  await movie()
  await press('nav [href="#keys"]')
  await at('#boards').waitFor()
  assert(!await at('#phone').isVisible())
  await fits()
  const pictures=await page.locator('.crop img').evaluateAll(ims=>Promise.all(ims.map(async i=>{await i.decode();return i.getAttribute('src')})))
  assert.deepEqual(pictures,['tail.jpg','keys.jpg','life.jpg'])
  await capture('keys')
  await press('.crop')
  await at('dialog[open]').waitFor()
  assert(await at('#big').evaluate(i=>i.width===i.naturalWidth))
  await press('[data-size="2"]')
  assert(await at('#big').evaluate(i=>i.width===2*i.naturalWidth))
  await press('#close')
  await press('nav [href="#home"]')
  await current('idle',2)
  assert(await ink()>200)
  await press('#reset')
  assert.equal(await ink(),0)
  assert(await at('#gift').isVisible())
  if (!touch) {
    await lower()
    await at('[data-name="bridge"]').evaluate(v=>{v.removeAttribute('src');v.load()})
    await press('#tap')
    await current('tap',5)
    assert.equal(await page.evaluate(()=>window.returned.frames.length),0)
    for (const w of [320,390,650,680,768,950,1024,1440]) {
      await page.setViewportSize({width:w,height:820})
      await fits()
    }
  }
  assert.deepEqual(errors,[])
  console.log(width,'file OK')
  await page.close()

  async function movie() {
    const seek=n=>at('#seek').evaluate((s,n)=>{s.value=n;s.dispatchEvent(new Event('input'))},n)
    async function verify(n,count=2) {
      await wait(([sel,n,count])=>{
        const vs=[...document.querySelectorAll(sel)]
        return vs.length===count&&vs.every(v=>v.paused&&!v.seeking&&v.seen===n)
      },[reels,n,count])
      assert.equal(await at('#seek').inputValue(),String(n))
      assert(!await at('#error').isVisible())
    }
    await verify(0)
    assert.deepEqual(await page.locator(reels).evaluateAll(vs=>vs.map(v=>[v.videoWidth,v.videoHeight,Math.round(v.duration*30)])),[[1920,1080,162],[1920,1080,162]])
    for (const f of [31,61,76,96,109,112,161,91]) {await seek(f);await verify(f)}
    if(!touch) {
      const [a,b]=await page.locator('#reels figure').evaluateAll(figs=>figs.map(f=>f.getBoundingClientRect().top))
      assert(b>a+140)
      await capture('compact-chase')
      await press('#phone')
      await verify(91)
      assert((await at('main').boundingBox()).width>1000)
    }
    await capture('chase')
    await press('#step')
    await verify(92)
    await press('#stepBack')
    await verify(91)
    for(const view of ['old','new','both']) {
      await press(`[data-view="${view}"]`)
      await verify(91,view==='both'?2:1)
    }
    await press('[data-zoom="2"]')
    await at('.screen').scrollIntoViewIfNeeded()
    const r=await at('.screen').boundingBox()
    await down({x:r.x+80,y:r.y+70})
    await move({x:r.x+24,y:r.y+49})
    await up()
    const pan=await page.locator(reels).evaluateAll(vs=>vs.map(v=>v.style.transform))
    assert(pan[0]===pan[1]&&pan[0].startsWith('translate(-'))
    await press('[data-zoom="1"]')
    for (const rate of ['1','.5','.25']) {
      await press(`[data-rate="${rate}"]`)
      await press('#again')
      await wait(s=>[...document.querySelectorAll(s)].every(v=>!v.paused&&v.currentTime>.12),reels)
      const result=await page.locator(reels).evaluateAll(async ([a,b])=>{
        const samples=[],drawn=[]
        for(let i=0;i<36;i++) {
          await new Promise(requestAnimationFrame)
          if(!a.seeking&&!b.seeking) {
            samples.push(Math.abs(a.currentTime-b.currentTime)*30)
            drawn.push(Math.abs(a.seen-b.seen))
          }
        }
        const mid=arr=>arr.sort((x,y)=>x-y)[arr.length>>1]
        return [a.playbackRate,b.playbackRate,mid(samples),mid(drawn)]
      })
      console.log(width,rate,'rates, median clock and rVFC frames',result)
      assert(result[0]===+rate&&result[1]===+rate&&result[2]<1&&result[3]<=1)
      await press('#play')
      await verify(Number(await at('#seek').inputValue()))
    }
    await press('[data-rate="1"]')
    await press('#again')
    await verify(161)
  }
}
;(async()=>{
  const browser=await chromium.launch({channel:'msedge'})
  try {for(const width of [1366,390])await review(browser,width)}
  finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
