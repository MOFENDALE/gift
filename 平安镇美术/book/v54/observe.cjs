// Isolated local-file cold and repeat loads, without changing the page clock.
const {chromium} = require('playwright')
const {pathToFileURL} = require('node:url')
const {resolve} = require('node:path')
const assert=require('node:assert/strict')
;(async()=>{
 const browser=await chromium.launch({channel:'msedge'})
 try{
 const page=await browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:2,isMobile:true,hasTouch:true})
 const url=pathToFileURL(resolve(__dirname,'index.html')).href
 await page.addInitScript(()=>{
   const video=document.createElement.bind(document)
   const clips=window.clips=[]
   document.createElement=(name,...rest)=>{
     const el=video(name,...rest)
     if(name==='video')clips.push(el)
     return el
   }
   window.stats={times:[],frames:[]}
   new MutationObserver(()=>{
     const d=document.querySelector('canvas')?.dataset
     if(!d?.clip)return
     const n=+d.frame
     const a=stats.frames
     if(a.length===0 || n!==a.at(-1)){
       stats.times.push(performance.now())
       a.push(n)
     }
   }).observe(document,{subtree:true,attributes:true,attributeFilter:['data-frame']})
 })
 console.log('Edge',browser.version())
 for(const load of [0,1]){
   if(load)await page.reload()
   else await page.goto(url)
   await page.waitForFunction(k=>stats.frames.some(n=>n>=k),load?32:899,{timeout:50000})
   const sample=await page.evaluate(()=>{
     const {times,frames}=stats
     const gaps=times.slice(1).map((t,i)=>t-times[i]).sort((a,b)=>a-b)
     return {first:times[0],second:times[1],count:times.length,last:times.at(-1),p95:gaps[Math.floor(gaps.length*.95)],max:gaps.at(-1),
      skips:frames.flatMap((n,i)=>i&&(times[i]-times[i-1]>80||frames[i-1]+1!==n)?[[frames[i-1],n,Math.round(times[i]-times[i-1])]]:[]).slice(0,8),consecutive:frames.every((n,i)=>!i||frames[i-1]+1===n),
      videos:clips.map(v=>{const q=v.getVideoPlaybackQuality();return [v.src.split('/').pop(),q.totalVideoFrames,q.droppedVideoFrames]}),
      heap:performance.memory?.usedJSHeapSize}
   })
   console.log(JSON.stringify(sample))
   assert(!sample.videos.some(([s])=>/greet|tap|gift|pet/.test(s)))
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
