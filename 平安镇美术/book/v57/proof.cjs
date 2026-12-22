// Render at 2× CSS pixels. Freeze all clips at the same time within a given view.
const {chromium}=require('playwright')
const {resolve}=require('node:path')
const {pathToFileURL}=require('node:url')
const assert=require('node:assert/strict')
const fs=require('node:fs')
const url=pathToFileURL(resolve(__dirname,'experience.html')).href
const out=resolve(__dirname,'proof')
async function sheet(page,style,name,poses){
  const cells=[]
  for(const [view,n] of poses){
    await page.goto(url+'?style='+style+'&count='+n+'&view='+view)
    await page.evaluate(async()=>{
      await document.fonts.ready
      await Promise.all([...document.images].map(el=>el.decode()))
    })
    const target=view==='return'?49:12
    await page.waitForFunction(t=>{
      const v=document.querySelector('video.actor')
      if(!v||!v.videoWidth||Number(document.querySelector('#lion').dataset.frame)<t)return false
      v.pause()
      return true
    },target)
    // V56 paints the ribbon from the presented frame, not the seek requested.
    await page.evaluate(f=>new Promise((done,fail)=>{
      const v=document.querySelector('video.actor')
      const timer=setTimeout(()=>fail(Error('等待停帧超时 F'+f)),5000)
      v.requestVideoFrameCallback(()=>requestAnimationFrame(()=>{clearTimeout(timer);done()}))
      v.currentTime=(f+.12)/30
    }),target)
    const got=await page.evaluate(()=>Number(document.querySelector('#lion').dataset.frame))
    assert.equal(got,target)
    cells.push((await page.screenshot()).toString('base64'))
  }
  const base64=await page.evaluate(async cells=>{
    const canvas=document.createElement('canvas')
    const cols=cells.length===1?1:3
    canvas.width=780*cols
    canvas.height=1688*cells.length/cols
    const ctx=canvas.getContext('2d')
    for(const [i,data] of cells.entries()){
      const img=new Image()
      img.src='data:image/png;base64,'+data
      await img.decode()
      ctx.drawImage(img,i%cols*780,Math.floor(i/cols)*1688)
    }
    return canvas.toDataURL('image/jpeg',.95).split(',')[1]
  },cells)
  fs.writeFileSync(resolve(out,style+'-'+name+'.jpg'),Buffer.from(base64,'base64'))
  console.log(style,name)
}
;(async()=>{
  fs.mkdirSync(out,{recursive:true})
  const browser=await chromium.launch({channel:'msedge'})
  try{
    const p=await browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:2,reducedMotion:'reduce'})
    for(const style of process.argv[2]||'ABC'){
      await sheet(p,style,'pages',['home','write','receive','read','return','album'].map(v=>[v,1]))
      await sheet(p,style,'counts',[0,1,5,10,30,100].map(n=>['home',n]))
      await sheet(p,style,'family',[['family',0]])
    }
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
