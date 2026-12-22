// node observe.cjs B 185 OUT. One visible document, regular browser scheduling, no seeks.
const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const fs=require('fs'),path=require('path'),os=require('os')
const {pathToFileURL}=require('url')
const [scene='B',duration='185',out,story='']=process.argv.slice(2)
assert(['','nap','tour','repeat'].includes(story))
assert(/^[ABC]$/.test(scene)&&Number(duration)>=10&&out)
fs.mkdirSync(out,{recursive:true})
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms))
function report(log){
 const gaps=log.ticks.flatMap(t=>t.intervals).sort((a,b)=>a-b)
 const quantile=q=>gaps[Math.ceil(q*gaps.length)-1]
 const sum=k=>log.ticks.reduce((n,t)=>n+(t[k]||0),0)
 const heap=log.samples.map(s=>s.heap/1048576)
 console.log({
   first:log.ticks[0].initial,actions:log.ticks.length,
   callbacks:sum('frames'),skipped:sum('miss'),drops:sum('dropped'),
   p95:quantile(.95),p99:quantile(.99),max:gaps.at(-1),
   handoff:Math.max(...log.ticks.slice(1).map(t=>t.present||0)),
   heapMiB:[heap[0],Math.min(...heap),Math.max(...heap),heap.at(-1)].map(n=>n.toFixed(2)),
   longestTask:Math.max(0,...log.spikes)
 })
}
async function run(){
 const browser=await chromium.launch({channel:'msedge'})
 try{
  const p=await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true})
  const cdp=await p.context().newCDPSession(p)
  const bad=[]
  p.on('pageerror',e=>bad.push(e.message))
  p.on('requestfailed',r=>{if(!/ABORTED/.test(r.failure().errorText))bad.push(r.url())})
  await p.addInitScript(()=>{
    window.spikes=[]
    new PerformanceObserver(o=>spikes.push(...o.getEntries().map(e=>Math.round(e.duration)))).observe({type:'longtask',buffered:true})
  })
  // In the extra pressure test keep the first elective stand choice a chase.
  if(story==='repeat')await p.addInitScript(()=>{Math.random=()=>.76})
  await p.goto(pathToFileURL(path.join(__dirname,'index.html')).href+'?scene='+scene+'&count=5&'+story+'=1')
  await p.waitForFunction(()=>window.observation?.().ticks.length)
  const start=Date.now()
  const log={scene,duration:+duration,platform:os.cpus()[0].model,edge:browser.version(),bad,samples:[]}
  let next=0
  while(Date.now()-start<+duration*1000){
    const reading=await p.evaluate(()=>{
      const v=document.querySelector('video.live'),q=v.getVideoPlaybackQuality()
      return {t:Math.round(performance.now()),clip:observation().clip,f:observation().f,
        drop:q.droppedVideoFrames,total:q.totalVideoFrames}
    })
    reading.heap=(await cdp.send('Runtime.getHeapUsage')).usedSize
    log.samples.push(reading)
    if(Date.now()-start>=next){
      console.log(Math.round((Date.now()-start)/1000),reading.clip,reading.f)
      next+=30000
    }
    await sleep(1000)
  }
  Object.assign(log,await p.evaluate(()=>({ticks:observation().ticks,spikes})))
  report(log)
  fs.writeFileSync(path.join(out,scene+story+'.json'),JSON.stringify(log))
  console.log(scene,log.ticks.map(x=>x.key).join(' '),Math.max(...log.ticks.map(x=>x.max)),Math.max(0,...log.spikes))
  assert.deepEqual(bad,[])
  for(let i=1;i<log.ticks.length;i++){
    const a=log.ticks[i-1].key,c=log.ticks[i].key
    assert(await p.evaluate(([a,c])=>Library[a].to===Library[c].from,[a,c]),a+'/'+c)
  }
  if(story)assert(log.ticks.some(t=>t.key===(story==='nap'?'stretch':story==='repeat'?'chase':'brake')))
  assert(log.ticks.length>Math.floor(+duration/28))
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
