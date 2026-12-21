// V5.2 文件式画册，无构建步骤。与 v41/art/C.png、v49/06.mp4、v50/art、v51/art 保持同级卷目录。
// 在仓库根运行。可传备用 v52 目录作参数，指定 REVIEW_DIR 可保存核图。
// . E:/礼临时工作区/V44/start.ps1
// $u='E:/礼临时工作区/V52'; $z='平安镇美术/book/v52'
// $env:TEMP=$env:TMP=(New-Item -Force -ItemType Directory "$u/page").FullName
// $env:PYTHONPATH="E:/礼临时工作区/V50/lib;$env:PYTHONPATH"
// node "$z/check.cjs"
const {chromium}=require('playwright')
const {pathToFileURL}=require('node:url')
const {resolve}=require('node:path')
const assert=require('node:assert/strict')
const url=pathToFileURL(resolve(process.argv[2]||__dirname,'index.html')).href
const visible='#reels figure:not([hidden]) video'

async function review(browser,width) {
  const mobile=width<600
  const p=await browser.newPage({viewport:{width,height:mobile?844:860},hasTouch:mobile,isMobile:mobile})
  p.setDefaultTimeout(10000)
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  p.on('requestfailed',r=>{if(r.failure().errorText!=='net::ERR_ABORTED') errors.push(r.url())})
  await p.addInitScript(()=>document.addEventListener('DOMContentLoaded',()=>{
    for (const v of document.querySelectorAll('video')) {
      function present(_,m) {
        v.shown=Math.round(m.mediaTime*30)
        v.requestVideoFrameCallback(present)
      }
      v.requestVideoFrameCallback(present)
    }
  }))
  const at=s=>p.locator(s)
  const click=s=>mobile?at(s).first().tap():at(s).first().click()
  const wait=(fn,x)=>p.waitForFunction(fn,x)
  async function capture(name) {
    if (process.env.REVIEW_DIR&&width!==320) await p.screenshot({
      path:resolve(process.env.REVIEW_DIR,width+'-'+name+'.jpg'),fullPage:true,quality:90
    })
  }
  const fits=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),p.url())
  async function checkImages(n) {
    const rows=await at('#plates img').evaluateAll(images=>Promise.all(images.map(async img=>{
      await img.decode()
      return [img.getAttribute('src'),img.naturalWidth,img.naturalHeight]
    })))
    assert.equal(rows.length,n)
    for (const [src,w,h] of rows) {
      if (src.endsWith('.png')) assert.deepEqual([w,h],[2048,2048],src)
      else assert(w>1000&&h>1000,src)
    }
    await fits()
    return rows.map(r=>r[0])
  }
  async function go(tab,n) {
    await click(`nav a[href="#${tab}"]`)
    await at(`nav a[href="#${tab}"][aria-current]`).waitFor()
    return checkImages(n)
  }
  async function select(key) {
    await at('#which').selectOption(key)
    await wait(k=>location.hash.endsWith('-'+k)&&document.querySelector('#plates img')?.getAttribute('src').endsWith('/'+(location.hash.startsWith('#wear')?'off'+Number(k):k)+'.png'),key)
    await at(`#which option[value="${key}"]:checked`).waitFor({state:'attached'})
  }
  await p.goto(url)
  const poses=await checkImages(8)
  assert.deepEqual(poses,Array.from({length:8},(_,i)=>([0,4,6].includes(i)?'../v51/':'')+`art/0${i+1}.png`))
  await capture('poses')
  await click('.crop')
  await at('dialog[open]').waitFor()
  assert.equal(await at('#big').evaluate(i=>i.width),2048)
  await click('[data-size="2"]')
  assert.equal(await at('#big').evaluate(i=>i.width),4096)
  if (!mobile) {
    const start=await at('#scroll').evaluate(s=>s.scrollLeft)
    await p.mouse.move(420,400)
    await p.mouse.down()
    await p.mouse.move(300,400)
    await p.mouse.up()
    assert.notEqual(await at('#scroll').evaluate(s=>s.scrollLeft),start)
    const popup=p.waitForEvent('popup')
    await click('#file')
    const raw=await popup
    await raw.waitForLoadState()
    assert.equal(await raw.locator('img').evaluate(i=>i.naturalWidth),2048)
    await raw.close()
  }
  await click('[data-size="0"]')
  await click('#close')
  await go('turn',8)
  await capture('turn')
  await click('#plates figcaption a:first-child')
  await wait(()=>location.hash==='#print-front'&&document.querySelector('#which').value==='front')
  assert.deepEqual(await checkImages(1),['art/front.png'])
  await go('wear',2)
  for(const k of ['01','02','07','08']) {
    await select(k)
    assert.deepEqual(await checkImages(2),[`art/off${+k}.png`,poses[+k-1]])
  }
  await capture('wear')
  await go('pair',2)
  await at('#ref').selectOption('05')
  assert.deepEqual(await checkImages(3),['../v50/art/08.png','../v51/art/05.png','art/08.png'])
  await capture('pair')
  if (!mobile) {
    const keys=await at('#which option').evaluateAll(opts=>opts.map(o=>o.value))
    assert.equal(keys.length,18)
    for (const k of keys) {
      await select(k)
      const shared=['01','05','07'].includes(k)
      const src=await checkImages(shared?2:3)
      assert.equal(src[0],`../v50/art/${k}.png`)
      assert.equal(src.at(-1),(shared?'../v51/':'')+`art/${k}.png`)
    }
  }
  await select('07')
  await go('phone',1)
  assert((await at('#plates img').boundingBox()).width<=390)
  await go('keys',3)
  await capture('keys')
  await go('chase',0)
  console.log(width,'art OK')
  await movie()
  await p.goto(url+'#pair-07')
  await at('nav a[href="#pair"][aria-current]').waitFor()
  assert.deepEqual(await checkImages(2),['../v50/art/07.png','../v51/art/07.png'])
  await p.goto(url+'#print-05')
  await at('nav a[href="#print"][aria-current]').waitFor()
  assert.deepEqual(await checkImages(1),['../v51/art/05.png'])
  await click('#next')
  await wait(()=>location.hash==='#print-06'&&document.querySelector('#which').value==='06')
  assert.deepEqual(await checkImages(1),['art/06.png'])
  assert.deepEqual(errors,[])
  await p.close()
  console.log(width,'file OK')

  async function movie() {
    async function verify(...frames) {
      try {
        await wait(([sel,want])=>{
          const vs=[...document.querySelectorAll(sel)]
          return vs.length===want.length&&vs.every((v,i)=>v.paused&&!v.seeking&&v.readyState>=2&&v.shown===want[i])
        },[visible,frames])
      } catch(e) {
        console.error('wanted',frames,await at(visible).evaluateAll(vs=>vs.map(v=>[v.src,v.currentTime,v.shown,v.readyState])))
        throw e
      }
      assert.equal(await at('#error').isVisible(),false)
      assert.equal(await at('#seek').inputValue(),String(frames.at(-1)))
    }
    const seek=f=>at('#seek').evaluate((s,n)=>{s.value=n;s.dispatchEvent(new Event('input'))},f)
    const old=f=>Math.floor((f+.5)*270/162)
    await verify(0)
    await seek(161)
    await verify(161)
    await click('[data-view="both"]')
    await verify(269,161)
    await fits()
    for (const n of [0,31,80,124,160]) {
      await seek(n)
      await verify(old(n),n)
    }
    await click('#step')
    await verify(269,161)
    await click('#stepBack')
    await verify(old(160),160)
    await seek(80)
    await verify(old(80),80)
    await capture('chase')
    await click('[data-zoom="2"]')
    const box=await at('#reels figure:not([hidden]) .screen').first().boundingBox()
    const point=(x,y)=>({x:box.x+x,y:box.y+y})
    if (mobile) {
      const c=await p.context().newCDPSession(p)
      const send=(type,touchPoints)=>c.send('Input.dispatchTouchEvent',{type,touchPoints})
      await send('touchStart',[point(50,50)])
      await send('touchMove',[point(120,85)])
      await send('touchEnd',[])
      await c.detach()
    } else {
      await p.mouse.move(box.x+50,box.y+50)
      await p.mouse.down()
      await p.mouse.move(box.x+120,box.y+85)
      await p.mouse.up()
    }
    const transforms=await at(visible).evaluateAll(vs=>vs.map(v=>v.style.transform))
    assert.equal(transforms[0],transforms[1])
    assert(!transforms[0].startsWith('translate(0%'))
    await click('[data-zoom="1"]')
    for(const rate of (width===320?[]:['1','.5','.25'])) {
      await click(`[data-rate="${rate}"]`)
      await click('#again')
      await wait(s=>[...document.querySelectorAll(s)].every(v=>!v.paused&&v.currentTime>.1),visible)
      const [clock,shown,rates]=await at(visible).evaluateAll(async ([a,b])=>{
        const times=[], frames=[]
        for(let i=0;i<36;i++) {
          await new Promise(requestAnimationFrame)
          if(a.seeking||b.seeking)continue
          times.push(30*Math.abs(a.currentTime*.6-b.currentTime))
          frames.push(Math.abs(a.shown*.6-b.shown))
        }
        const median=arr=>arr.sort((x,y)=>x-y)[arr.length>>1]
        return [median(times),median(frames),[a.playbackRate,b.playbackRate]]
      })
      console.log(width,rate,'median drift (new frames)',clock,shown)
      assert(clock<1&&shown<1.5)
      assert(Math.abs(rates[0]*.6-rate)<.0001&&rates[1]===+rate)
      await click('#play')
      const n=Number(await at('#seek').inputValue())
      await verify(old(n),n)
    }
    await click('[data-view="old"]')
    await seek(269)
    await verify(269)
    await click('[data-rate="1"]')
    await click('#again')
    await wait(s=>document.querySelector(s).currentTime>.15,visible)
    assert.equal(await at(visible).evaluate(v=>v.playbackRate),1)
    await go('poses',8)
    assert(await at('video').evaluateAll(vs=>vs.every(v=>v.paused)))
    await go('chase',0)
    await click('[data-view="both"]')
    if (width===320) {
      await seek(151)
      await click('#play')
    } else {
      const sizes=await at(visible).evaluateAll(vs=>vs.map(v=>[v.videoWidth,v.videoHeight,Math.round(v.duration*30)]))
      assert.deepEqual(sizes,[[1920,1080,270],[1920,1080,162]])
      await click('#again')
      await wait(()=>document.querySelector('#seek').valueAsNumber>0)
    }
    await verify(269,161)
  }
}
;(async()=>{
  const browser=await chromium.launch({channel:'msedge',headless:true})
  try {for(const width of [1366,390,320])await review(browser,width)}
  finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
