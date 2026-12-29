const {chromium}=require('playwright'),path=require('node:path'),assert=require('node:assert/strict'),{pathToFileURL}=require('node:url')
;(async()=>{
 const b=await chromium.launch({channel:'msedge'})
 try{
  for(const rate of [1,4]){
   const p=await b.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true})
   const c=await p.context().newCDPSession(p)
   await c.send('Performance.enable')
   await c.send('Emulation.setCPUThrottlingRate',{rate})
   const errors=[]
   p.on('pageerror',e=>errors.push(e.message))
   const go=async query=>{
    await p.goto(pathToFileURL(path.join(__dirname,'index.html')).href+query)
    await p.locator('footer .primary').first().waitFor()
   }
   await go('?sample=0')
   await p.waitForTimeout(1800)
   await go('?sample=200&fu')
   console.log(rate,'initial',await p.evaluate(()=>[Math.round(performance.now()),tree.children.length]))
   await p.waitForTimeout(600)
   await p.waitForFunction(()=>miniatures.size===50&&[...miniatures.values()].every(v=>v.image),null,{timeout:8000})
   await p.evaluate(()=>{
    window.long=[]
    new PerformanceObserver(l=>long.push(...l.getEntries().map(e=>e.duration))).observe({type:'longtask'})
   })
   for(let i=0;i<3;i++){
    const result=await p.evaluate(async i=>{
     const frame=()=>new Promise(requestAnimationFrame)
     const tick=performance.now.bind(performance)
     const out={book:[],draw:[],gap:[]}
     for(let j=0;j<5;j++){
      const t=tick()
      list()
      await frame();await frame()
      out.book.push(Math.round(tick()-t))
      if(dlg.querySelectorAll('.item').length!==12)throw Error('batch')
      const f=$('dialog input');f.value='200';f.oninput()
      $('.item').click()
      dlg.close()
      await frame()
     }
     for(const design of ['A','B','C']){
      const start=tick()
      collection(design,'高清',i)
      let prev=start,max=0
      while(!$('.proof img')?.naturalWidth){
       if(tick()-start>15000)throw Error('export')
       await frame()
       max=Math.max(max,tick()-prev);prev=tick()
      }
      await $('.proof img').decode()
      out.draw.push(Math.round(tick()-start));out.gap.push(Math.round(max))
      dlg.close();await frame()
     }
     return {...out,tasks:long.splice(0)}
    },i)
    await c.send('HeapProfiler.collectGarbage')
    const {metrics}=await c.send('Performance.getMetrics')
    console.log(JSON.stringify({rate,i,...result,...Object.fromEntries(metrics.filter(m=>['JSHeapUsedSize','Nodes','JSEventListeners'].includes(m.name)).map(m=>[m.name,m.value]))}))
   }
   assert.deepEqual(errors,[])
   await p.close()
  }
 }finally{await b.close()}
})()
