// node browser.cjs <pack 输出>。一个离线 Chromium/Edge 实例，按视口串行走 file://。
const assert=require('node:assert/strict')
const fs=require('node:fs')
const path=require('node:path')
const {pathToFileURL}=require('node:url')
const {chromium}=require('playwright')
const root=path.resolve(process.argv[2])
const rel=path.relative(path.resolve(__dirname,'../../../..'),fs.realpathSync(root))
assert(rel.startsWith('..'+path.sep)||path.isAbsolute(rel),'请传入库外副本')
const url=pathToFileURL(path.join(root,'index.html')).href
const result={screens:[]}
const report=root+'-browser'
async function run(ctx,width,height){
  const page=await ctx.newPage()
  try{
    await page.setViewportSize({width,height})
    const errors=[],images=[]
    page.setDefaultTimeout(9500)
    page.on('pageerror',e=>errors.push(e.message))
    page.on('requestfailed',r=>errors.push(r.url()))
    page.on('request',r=>{
      if(!r.url().startsWith('file:')) errors.push(r.url())
      if(r.resourceType()==='image') images.push(path.basename(r.url()))
    })
    await page.addInitScript(()=>{
      window.times=[]
      window.inputs=[]
      for(const ev of ['click','pointerup']) document.addEventListener(ev,e=>{
        const b=e.target.closest('button')
        if(ev==='click' && b) window.inputs.push([b.dataset.kind,b.dataset.value||'',Math.round(performance.now())])
        if(ev==='pointerup' && e.target.id==='stage') window.inputs.push(['stage','',Math.round(performance.now())])
      },true)
      Object.defineProperty(window,'trial',{configurable:true,set(page){
        Object.defineProperty(window,'trial',{value:page})
        const draw=page.draw
        page.draw=function(i){
          draw.call(this,i)
          const t=performance.now()
          window.times.push({key:this.key,lion:this.data.lion,i,t:Math.round(t),wear:this.data.wear})
        }
      }})
    })
    const shot=name=>page.screenshot({path:path.join(report,width+'-'+name+'.jpg'),quality:93,fullPage:true})
    const until=(key,i=0)=>page.waitForFunction(([k,f])=>{
      const p=window.trial
      return p && p.key===k && p.frame>=f && !p.loading && !p.data.error
    },[key,i])
    const button=(kind,value)=>page.locator('[data-kind="'+kind+'"]'+
      (value===undefined?'':'[data-value="'+value+'"]'))
    const press=(kind,value)=>button(kind,value).tap()
    await page.goto(url)
    await until('idle')
    await page.waitForFunction(()=>window.times.length>0)
    const first=await page.evaluate(()=>window.times[0].t)
    assert(images.includes('red-idle.png') && images.includes('bands.png'))
    assert(!images.some(n=>/^(pink|black|gold|jade|white)-|^red-(tap|turn|gift|right)/.test(n)))
    const initial=images.slice()
    const measure=await page.evaluate(()=>{
      const stage=document.querySelector('#stage').getBoundingClientRect()
      return {width:document.documentElement.scrollWidth,height:document.body.scrollHeight,
        ratio:stage.width/stage.height,
        buttons:[...document.querySelectorAll('button')].every(b=>{
          const r=b.getBoundingClientRect()
          return r.left>=-1 && r.right<=innerWidth+1 && r.width>38 && b.scrollWidth<=b.clientWidth+1
        })}
    })
    assert.equal(measure.width,width)
    assert(Math.abs(measure.ratio-16/9)<.002)
    assert(measure.buttons,'按钮越界')
    const touch=async(x,y)=>{
      const c=page.locator('#stage')
      await c.scrollIntoViewIfNeeded()
      const box=await c.boundingBox()
      await page.touchscreen.tap(box.x+x*box.width/320,box.y+y*box.height/180)
    }
    await touch(34,2)
    assert.equal(await page.evaluate(()=>trial.key),'idle')
    const other=await page.evaluate(()=>trial.data.family[1].id)
    await press('lion',other)
    await page.waitForFunction(id=>trial.data.lion===id && !trial.loading,other)
    await shot('home')
    for(let i=0;i<8;i++){
      await press('index',i)
      assert.equal(await page.evaluate(()=>trial.data.dataIndex),i)
    }
    if(width===390){
      await touch(180,86)
      await until('tap')
      // 直接在按钮中心落指，避免自动化工具等待 aria-disabled 解除后才点。
      const blocked=await button('right').boundingBox()
      await page.touchscreen.tap(blocked.x+blocked.width/2,blocked.y+blocked.height/2)
      assert.equal(await page.evaluate(()=>trial.key),'tap')
      await until('idle')
      for(const [slot,index] of [[0,7],[1,1],[2,2]]){
        await press('slot',slot)
        await press('index',index)
        await press('give')
        await until('gift',3)
        assert.equal(await page.evaluate(j=>trial.data.wear[j],slot),index)
        if(slot===0) await shot('ribbon')
        await until('idle')
      }
      for(const key of ['turn','right']){
        await press(key)
        await until(key)
        if(key==='turn') await shot('three')
        await until(key,10)
        await shot(key)
        await until('idle')
      }
      await press('lion','red')
      await page.waitForFunction(()=>trial.data.lion==='red' && !trial.loading)
      assert.deepEqual(await page.evaluate(()=>trial.data.wear),[7,1,2])
      await shot('return')
      await press('remove')
      assert.deepEqual(await page.evaluate(()=>trial.data.wear),[7,1,-1])
      result.frames=await page.evaluate(()=>window.times)
      result.inputs=await page.evaluate(()=>window.inputs)
      const gift=result.frames.filter(f=>f.key==='gift')
      const firstGift=gift.slice(0,gift.findIndex(f=>f.wear[1]===1))
      assert(firstGift.some(f=>f.i<3 && f.wear[0]<0) && firstGift.some(f=>f.i>=3 && f.wear[0]===7))
    }
    assert.deepEqual(errors,[])
    const screen={width,height,first,initial,measure}
    result.screens.push(screen)
    console.log(width, 'first draw',first,'ms, full height',measure.height)
  }finally{await page.close()}
}
async function main(){
  fs.mkdirSync(report,{recursive:true})
  const executablePath=process.env.WX_SAMPLE_SHELL
  const browser=await chromium.launch(executablePath?{executablePath,headless:true,args:[
    '--single-process','--disable-gpu','--disable-dev-shm-usage','--disable-extensions',
    '--disable-breakpad','--disable-gpu-compositing','--renderer-process-limit=1'
  ]}:{channel:'msedge',headless:true})
  try{
    result.version=browser.version()
    result.engine=executablePath?'Chromium headless shell, single-process':'Edge headless'
    const ctx=await browser.newContext({isMobile:true,hasTouch:true,offline:true})
    for(const [w,h] of [[390,844],[320,568],[430,932],[844,390],[1366,768]]) await run(ctx,w,h)
    fs.writeFileSync(path.join(report,'readback.json'),JSON.stringify(result,null,2))
  }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
