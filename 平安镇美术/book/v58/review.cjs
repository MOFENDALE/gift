// Run with the project NODE_PATH. --partial permits missing assets during production.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const {pathToFileURL} = require('node:url')
const {chromium} = require('playwright')
const url = pathToFileURL(path.join(__dirname,'review.html')).href
const partial = process.argv.includes('--partial')
const output = process.env.REVIEW_DIR
const exists = file => fs.existsSync(path.join(__dirname,file))
async function check(browser, mobile) {
  const width = mobile ? 390 : 1366
  const page = await browser.newPage({viewport:{width,height:mobile?844:840},isMobile:mobile,hasTouch:mobile})
  const errors = []
  page.on('pageerror',e=>errors.push(e.message))
  page.setDefaultTimeout(6500)
  const click = s=>mobile?page.tap(s):page.click(s)
  const shot = name=>output && page.screenshot({path:path.join(output,name+width+'.jpg'),quality:92})
  const status = ()=>page.evaluate(()=>[document.querySelector('#error').textContent,
    ...Array.from(document.querySelectorAll('figure:not([hidden]) video'),v=>[v.currentSrc,v.currentTime,v.seeking,v.decoded])])
  async function at(f,dual=false) {
    try {
      await page.waitForFunction(([f,both])=>{
        const ok=(id,i)=>{
          const v=document.getElementById(id)
          return v.readyState>=2 && !v.seeking && v.decoded===i && v.paused &&
            v.tag.textContent==='F'+String(i).padStart(3,'0')
        }
        return !document.querySelector('#error').hidden || (ok('movie',f)&&(!both||ok('old',f+224)))
      },[f,dual])
      assert(await page.isHidden('#error'))
    } catch(e) {
      console.error(await status(),errors)
      throw e
    }
  }
  async function seek(f,both=false) {
    await page.locator('#seek').evaluate((e,i)=>{e.value=i;e.dispatchEvent(new Event('input'))},f)
    await at(f,both)
  }
  async function fits() {
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'横向溢出 '+page.viewportSize().width)
  }
  await page.addInitScript(()=>{
    document.addEventListener('DOMContentLoaded',()=>{
      for(const v of document.querySelectorAll('video')){
        function record(_,info) {
          v.decoded=Math.round(info.mediaTime*30)
          v.requestVideoFrameCallback(record)
        }
        v.addEventListener('emptied',()=>{v.decoded=null})
        v.requestVideoFrameCallback(record)
      }
    })
  })
  await page.goto(url+'#watch')
  await at(0)
  const items=await page.evaluate(()=>Object.entries(Library).map(([key,c])=>{
    if(c.track.length!==c.n || c.track.some(t=>t.length!==5 || !t.slice(0,4).every(Number.isFinite) ||
       t[4].length!==3 || t[4].some(p=>p.length!==5 || !p.every(Number.isFinite)))) throw Error('轨迹 '+key)
    return {key,src:c.src,lab:c.lab,hd:c.hd,n:c.n}
  }))
  assert.equal(items.length,await page.locator('#key option').count())
  const missing=[]
  if(!mobile) {
    for(const {key,src,lab,hd,n} of items) {
      for(const file of [src,hd&&'hd/'+key+'.mp4',lab&&'lab/'+key+'.mp4'].filter(Boolean))
        if(!exists(file))missing.push(file)
      if(!exists(src)) continue
      await page.selectOption('#key',key)
      await at(0)
      await seek(n-1)
      for (const [mode,enabled] of [['hd',hd],['lab',lab]]) {
        if(!enabled||!exists(mode+'/'+key+'.mp4')) continue
        await click('[data-mode="'+mode+'"]')
        await at(n-1)
      }
      if(await page.isHidden('#wear')) {
        await click('[data-mode=mobile]')
        await at(n-1)
      }
    }
    for (const file of ['directions.jpg','steps.jpg']) if(!exists(file))missing.push(file)
    console.log(items.length,'clips; missing',missing)
    assert(partial||!missing.length)
  }
  await page.selectOption('#key','turn')
  await at(0)
  const variants=new Set()
  for(const n of [0,1,2,3]) {
    await click('[data-wear="'+n+'"]')
    variants.add(await page.evaluate(()=>{
      const c=document.querySelector('canvas')
      return c.getContext('2d').getImageData(0,0,c.width,c.height).data.reduce((n,v)=>n+v,0)
    }))
  }
  assert.equal(variants.size,4)
  await fits()
  await shot('turn')
  await click('#step');await at(1)
  await click('#back');await at(0)
  for(const rate of [0.25,0.5,1]){
    await click('[data-rate="'+rate+'"]')
    await click('#again')
    await page.waitForFunction(()=>+document.querySelector('#seek').value>=3)
    await click('#play')
    const f=+await page.inputValue('#seek')
    await at(f)
    assert.equal(await page.locator('#movie').evaluate(v=>v.playbackRate),rate)
  }
  await click('[data-focus=head]')
  await seek(46)
  await shot('face')
  const transform=()=>page.locator('#movie').evaluate(v=>v.parentElement.style.transform)
  const before=await transform()
  await click('[data-focus=feet]')
  assert.notEqual(before,await transform())
  await click('[data-size="1"]')
  await click('#compare')
  await at(0,true)
  await fits()
  await seek(19,true)
  await shot('probe')
  await click('[data-mode=lab]')
  await at(19,true)
  await click('#step');await at(20,true)
  await click('[data-size="2"]')
  const initial=await transform()
  const {x,y,width:w,height:h}=await page.locator('.screen').first().boundingBox()
  if(mobile) {
    const client=await page.context().newCDPSession(page)
    // Simulate a deliberate inspection drag, with the finger resting before release.
    for(let i=0;i<=5;i++){
      await client.send('Input.dispatchTouchEvent',{type:i?'touchMove':'touchStart',
        touchPoints:[{x:x+w*(.45+.04*i),y:y+h*.5}]})
      await page.waitForTimeout(i===5?150:42)
    }
    await client.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})
    await client.detach()
  } else {
    await page.mouse.move(x+w*.45,y+h*.5)
    await page.mouse.down()
    await page.mouse.move(x+w*.65,y+h*.5,{steps:4})
    await page.mouse.up()
  }
  assert.notEqual(initial,await transform())
  assert.equal(await transform(),await page.locator('#old').evaluate(v=>v.parentElement.style.transform))
  await shot('lab')
  await click('#again')
  await at(37,true)
  await click('[data-mode=hd]')
  await at(37,true)
  await click('#again')
  await at(37,true)
  await click('#compare')
  await at(37)
  if(mobile)for(const n of [320,375,430]){
    await page.setViewportSize({width:n,height:810});await fits()
    if(n===320)await shot('narrow')
  }
  if(!partial || (exists('directions.jpg')&&exists('steps.jpg'))){
    await page.click('a[href="#boards"]')
    assert.equal(await page.locator('.prints img').count(),2)
    await page.locator('.prints img').evaluateAll(imgs=>Promise.all(imgs.map(img=>img.decode())))
  }
  assert.deepEqual(errors,[])
  console.log('passed',width)
  await page.context().close()
}
async function main(){
  const browser=await chromium.launch({channel:'msedge'})
  try {
    await check(browser,false)
    await check(browser,true)
  } finally { await browser.close() }
}
main().catch(e=>{console.error(e);process.exitCode=1})
