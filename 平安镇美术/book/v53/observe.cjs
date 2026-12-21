// Collect transparent print separations and time an uninterrupted idle loop.
// Run after encoding the five interaction clips. Output belongs outside Git.
const {chromium}=require('playwright')
const {writeFileSync}=require('node:fs')
const {resolve}=require('node:path')
const {pathToFileURL}=require('node:url')
const out=resolve(process.argv[2])
;(async()=>{
  const browser=await chromium.launch({channel:'msedge'})
  try {
    const page=await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true})
    await page.addScriptTag({path:resolve(__dirname,'tracks.js')})
    await page.addScriptTag({path:resolve(__dirname,'ribbon.js')})
    const overlays=await page.evaluate(()=>{
      const canvas=document.createElement('canvas')
      canvas.width=1920
      canvas.height=1080
      const g=canvas.getContext('2d')
      g.scale(1.5,1.5)
      const layers={}
      for(const [name,keys] of Object.entries({gift:[23,32,46,75,94,119],idle:[0,425],pet:[36]})){
        for(const f of keys){
          g.clearRect(0,0,1280,720)
          drawRibbon(g,name,f,f/30)
          layers[name+f]=canvas.toDataURL().split(',')[1]
        }
      }
      return layers
    })
    for(const [key,data] of Object.entries(overlays))writeFileSync(resolve(out,key+'.png'),Buffer.from(data,'base64'))
    if(process.argv.includes('--print'))return
    await page.addInitScript(()=>{
      const stats={start:performance.now(),painted:0,maxSkip:0}
      window.loopReport=stats
      addEventListener('DOMContentLoaded',()=>{
        const v=document.querySelector('video[data-name=idle]')
        let last=-1
        v.requestVideoFrameCallback(function step(now,m){
          const f=Math.round(m.mediaTime*30)
          if(last===-1)stats.first=now-stats.start
          if(f<last){
            const q=v.getVideoPlaybackQuality()
            Object.assign(stats,{dropped:q.droppedVideoFrames,total:q.totalVideoFrames,ms:now-stats.start-stats.first})
            return
          }
          stats.maxSkip=Math.max(stats.maxSkip,f-last-1)
          stats.painted++
          last=f
          v.requestVideoFrameCallback(step)
        })
      })
    })
    await page.goto(pathToFileURL(resolve(__dirname,'index.html')).href)
    await page.waitForFunction(()=>window.loopReport.ms>0,null,{timeout:50000})
    console.log('Edge 390',await page.evaluate(()=>loopReport))
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
