const {chromium}=require('playwright')
const {pathToFileURL}=require('node:url')
const path=require('node:path')
const assert=require('node:assert/strict')
const extended=process.argv.includes('--long')
const quick=process.argv.includes('--quick'), soak=extended||process.argv.includes('--soak')
function observe(){
 const now=()=>performance.now(),frame=()=>new Promise(r=>requestAnimationFrame(r))
 const m=window.stats={frames:[],tasks:[],sync:[],async:[],draw:0,added:0}
 new PerformanceObserver(l=>l.getEntries().forEach(e=>{
  if(e.name==='card-worker')(m.worker??=[]).push([e.detail.decode,e.detail.draw,e.detail.encode,e.duration].map(Math.round))
 })).observe({type:'measure'})
 new PerformanceObserver(l=>l.getEntries().forEach(e=>m.tasks.push(Math.round(e.duration)))).observe({type:'longtask',buffered:true})
 new MutationObserver(list=>{for(const rec of list)if(rec.target.id==='tree')m.added+=rec.addedNodes.length}).observe(document,{subtree:true,childList:true})
 const c=HTMLCanvasElement.prototype,d=CanvasRenderingContext2D.prototype
 const url=c.toDataURL,blob=c.toBlob,draw=d.drawImage
 c.toDataURL=function(...a){const t=now(),s=url.apply(this,a);m.sync.push(Math.round(now()-t));return s}
 c.toBlob=function(cb,...a){const t=now();blob.call(this,v=>{m.async.push(Math.round(now()-t));cb(v)},...a)}
 d.drawImage=function(...a){const t=now();draw.apply(this,a);m.draw+=now()-t}
 let last
 requestAnimationFrame(function tick(t){if(last)m.frames.push(t-last);last=t;requestAnimationFrame(tick)})
 const query=s=>document.querySelector(s)
 window.waitForUI=async fn=>{const t=now();while(!fn()){if(now()-t>10000)throw Error(String(fn));await frame()}}
 window.startup=(async()=>{
  await waitForUI(()=>query('#scene[src]'))
  m.source=now()
  await query('#scene').decode()
  m.decoded=now()
  await frame();await frame();m.visible=now()
  await waitForUI(()=>query('footer button:not(:disabled)'));m.ready=now()
 })()
 window.action=async(text,until,card=false)=>{
  const b=[...document.querySelectorAll('dialog[open] button,main button')].find(b=>b.textContent.includes(text)&&!b.hidden&&!b.disabled&&(!query('dialog[open]')||b.closest('dialog')))
  if(!b)throw Error(text)
  const t=now()
  b.click()
  const handler=now()-t
  let feedback
  const feedbackFrame=(async()=>{
   if(card)await waitForUI(()=>query('dialog[open] [role=status],dialog[open] .card'))
   await frame();await frame();feedback=now()-t
  })()
  await waitForUI(()=>typeof until==='function'?until():query(until))
  const dom=now()-t
  if(card)await query('.card').decode()
  const complete=now()-t
  await feedbackFrame
  return [handler,feedback,dom,complete].map(Math.round)
 }
}
async function run(browser,v,width,height,rate,phase){
 const page=await browser.newPage({viewport:{width,height},isMobile:true,hasTouch:true})
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 const c=await page.context().newCDPSession(page)
 await c.send('Emulation.setCPUThrottlingRate',{rate})
 await c.send('Performance.enable')
 await page.addInitScript(observe)
 const url=pathToFileURL(path.resolve(__dirname,'../v'+v+'/index.html')).href
 const load=async q=>{await page.goto(url+q);await page.evaluate(()=>startup)}
 const metrics=async()=>{const {metrics}=await c.send('Performance.getMetrics')
 return Object.fromEntries(metrics.filter(x=>['Nodes','JSHeapUsedSize','JSEventListeners','LayoutCount','RecalcStyleCount','TaskDuration'].includes(x.name)).map(x=>[x.name,x.value]))}
 const finish=async label=>{
  await page.waitForTimeout(120)
  const result=await page.evaluate(()=>{
   const {frames,tasks,...r}=stats
   const a=frames.slice().sort((a,b)=>a-b)
   const q=p=>Math.round(a[Math.ceil(a.length*p)-1]*10)/10
   return {...r,draw:Math.round(r.draw),frames:[a.length,q(.95),q(.99),q(1)],tasks:[tasks.length,tasks.filter(t=>t>100).length,Math.max(0,...tasks)],resources:document.scripts.length,animations:document.getAnimations().length}
  })
  console.log(JSON.stringify({v,width,rate,phase,label,...result,...await metrics()}))
  assert.deepEqual(errors,[])
 }
 if(soak){
  await load('?sample=50')
  if(extended){
   await c.send('Emulation.setFocusEmulationEnabled',{enabled:false})
   await page.evaluate(()=>{
    stats.visibility=[document.visibilityState]
    document.addEventListener('visibilitychange',()=>stats.visibility.push(document.visibilityState))
    for(const event of ['freeze','resume'])document.addEventListener(event,()=>stats.visibility.push(event))
   })
  }
  for(let i=0;i<(extended?12:4);i++){
   if(i===(extended?6:2)){await c.send('Page.setWebLifecycleState',{state:'frozen'});await page.waitForTimeout(3000);await c.send('Page.setWebLifecycleState',{state:'active'})}
   await page.evaluate(async()=>{
    for(let j=0;j<4;j++){
     await action('邀请亲友','dialog[open] .card',true)
     document.querySelector('dialog').close()
    }
   })
   await page.waitForTimeout(15000)
   await c.send('HeapProfiler.collectGarbage')
   await finish('stay'+i)
   if(extended)await page.evaluate(()=>{stats.frames=[];stats.tasks=[]})
  }
 }else{
  await load('?sample=0')
  await page.evaluate(async()=>{
   for(let i=0;i<3;i++){
    stats['invite'+i]=await action('邀请亲友','dialog[open] .card',true)
    document.querySelector('dialog').close()
   }
  })
  await finish('empty')
  await load('?sample=0');await finish('repeat')
  await load('?sample=5&guest=b')
  await page.evaluate(async()=>{
   stats.pick=await action('免费挂个福','dialog[open] .grid')
   stats.added=0
   stats.hang=await action('挂上树','#tree button:nth-child(6)')
  })
  await page.waitForTimeout(1000);await finish('guest')
  await load('?sample=10')
  await page.evaluate(async()=>{
   const has=text=>[...document.querySelectorAll('main button')].some(b=>b.textContent.includes(text))
   stats.switch=[]
   await action('我的小院','dialog[open]')
   await action('换庭院','dialog .item')
   for(const name of ['月门','雪桥','月门']){
    for(const [label,target] of [[name,'看夜景'],['看夜景','看白天'],['看白天','看夜景']]){
     const times=await action(label,()=>has(target))
     await scene.decode()
     stats.switch.push(times)
    }
    await action('返回','dialog[open] .item')
    await waitForUI(()=>has('邀请亲友'))
   }
  })
  await finish('switch')
  await load('?sample=10&guest=b')
  await page.evaluate(async()=>{
   stats.trial=[]
   await action('免费挂个福','dialog[open] .grid')
   for(let i=0;i<3;i++){
    await action('看看两款','dialog .item')
    await action('双鱼莲佩','dialog .large')
    stats.trial.push(await action('试挂 ¥1',()=>document.querySelector('footer').textContent.includes('模拟购买')))
    await action('返回','dialog[open] .large')
    await action('换回免费款','dialog .grid')
   }
  })
  await finish('trial')
  await load('?sample=50&night=1')
  await page.waitForTimeout(1100)
  await page.evaluate(async()=>{
   stats.added=0
   stats.read=[]
   for(let i=0;i<6;i++)stats.read.push(await action(i?'拆下一份':'拆一份祝福','dialog[open] .letter'))
   document.querySelector('dialog').close()
   stats.save=await action('保存年画','dialog[open] .card',true)
  })
  await finish('full')
 }
 await page.close()
}
;(async()=>{
 const t=Date.now(),b=await chromium.launch({channel:'msedge'})
 console.error(b.version(),'launch',Date.now()-t)
 const versions=process.argv.filter(x=>/^7[12]$/.test(x)).map(Number)
 if(!versions.length)versions.push(71,72)
 try{
 if(!quick&&!soak)for(const v of versions)await run(b,v,390,844,1,'first')
 for(const [w,h] of quick||soak?[[390,844]]:[[390,844],[320,568],[430,932]])
 for(const rate of quick||soak?[1]:[1,4])
 for(const v of rate===1?versions:versions.slice().reverse())await run(b,v,w,h,rate,extended?'long':soak?'soak':'run')
 }finally{await b.close()}
})()
