const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const path=require('node:path')
const {pathToFileURL}=require('node:url')
;(async()=>{
 const b=await chromium.launch({channel:'msedge'})
 try{
  for(const rate of [1,4]){
   const p=await b.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true})
   const c=await p.context().newCDPSession(p)
   await c.send('Performance.enable')
   await c.send('Emulation.setCPUThrottlingRate',{rate})
   const load=async q=>{
    await p.goto(pathToFileURL(path.join(__dirname,'index.html')).href+q)
    await p.locator('footer .primary').first().waitFor()
   }
   await load('?sample=200&fine=1')
   await p.evaluate(()=>{read(1);place({move:gifts[1].id,type:gifts[1].type})})
   await p.waitForTimeout(2200)
   const pad=await p.locator('.branches').boundingBox()
   const start=await p.locator('.token').boundingBox()
   const touch=(type,x,y)=>c.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x,y}]})
   await p.evaluate(()=>{
    window.gaps=[];window.longs=[]
    new PerformanceObserver(l=>longs.push(...l.getEntries().map(e=>e.duration))).observe({type:'longtask'})
    let prev
    requestAnimationFrame(function tick(t){if(prev)gaps.push(t-prev);prev=t;requestAnimationFrame(tick)})
   })
   await touch('touchStart',start.x+start.width/2,start.y+3)
   for(let i=0;i<60;i++)await touch('touchMove',pad.x+pad.width*(.2+i*.01),pad.y+pad.height*(.3+i*.004))
   await touch('touchEnd')
   console.log(rate,'drag',await p.evaluate(()=>{
    gaps.sort((a,b)=>a-b)
    return [gaps.length,...[.95,.99,1].map(q=>Math.round(gaps[Math.ceil(q*gaps.length)-1])),longs]
   }))
   await p.waitForTimeout(250)
   await p.locator('footer .primary').tap()
   assert(await p.evaluate(()=>gifts[1].slot!==1&&new Set(displayed().map(g=>g.slot)).size===50))
   await load('?night=1&sample=200&fine=1')
   for(let k=0;k<4;k++){
    const times=await p.evaluate(async()=>{
     const frame=()=>new Promise(requestAnimationFrame)
     const times=[]
     for(let i=0;i<5;i++){
      const start=performance.now()
      list()
      if(dlg.querySelectorAll('.item').length>12)throw Error('unbounded')
      await frame();await frame()
      times.push(Math.round(performance.now()-start))
      $('input').value='200';$('input').oninput()
      $('.item').click()
      if(!gifts[199].open)throw Error('lookup')
      dlg.close()
      await frame()
     }
     return times
    })
    await c.send('HeapProfiler.collectGarbage')
    const {metrics}=await c.send('Performance.getMetrics')
    console.log(rate,k,'book',times,...['Nodes','JSEventListeners','JSHeapUsedSize'].map(key=>metrics.find(m=>m.name===key).value))
   }
   await p.close()
  }
 }finally{await b.close()}
})()
