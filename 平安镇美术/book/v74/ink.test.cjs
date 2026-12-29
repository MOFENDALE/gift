const {chromium}=require('playwright')
const {join}=require('node:path')
const assert=require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch({channel:'msedge'})
 try{
  const p=await b.newPage({viewport:{width:320,height:568},isMobile:true,hasTouch:true})
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  const c=await p.context().newCDPSession(p)
  await p.setContent('<!DOCTYPE html><meta name="viewport" content="width=device-width,initial-scale=1"><dialog><button class="close">关闭</button><h2>写一个福</h2><small>字可以不好看，福一定要你写。</small><button class="primary">写好了</button></dialog>')
  for(const file of ['style.css','ink.css'])await p.addStyleTag({path:join(__dirname,file)})
  await p.addScriptTag({path:join(__dirname,'ink.js')})
  await p.evaluate(()=>{
   const dlg=document.querySelector('dialog')
   window.e=Ink.editor()
   dlg.insertBefore(e.element,dlg.lastChild)
   dlg.showModal()
  })
  const value=()=>p.evaluate(()=>e.value())
  const tap=async s=>p.getByRole('button',{name:s,exact:true}).tap()
  assert.equal(await value(),null)
  await tap('描红')
  assert.equal(await value(),null)
  await tap('现成福')
  assert((await value()).preset)
  if(process.env.INK_SHOTS){
   await p.screenshot({path:join(process.env.INK_SHOTS,'pad.png')})
   await p.evaluate(()=>{
    const d=document.querySelector('dialog'),x=document.createElement('canvas')
    x.width=300;x.height=450
    Ink.charm(x,e.value())
    d.prepend(x)
   })
   await p.locator('dialog>canvas').screenshot({path:join(process.env.INK_SHOTS,'charm.png')})
   await p.evaluate(()=>document.querySelector('dialog>canvas').remove())
  }
  await tap('现成福')
  assert.equal(await value(),null)
  await p.evaluate(()=>{
   const pad=document.querySelector('.ink-pad')
   window.timings=[]
   for(const type of ['pointerdown','pointermove','pointerup']){
    const listener=pad['on'+type]
    pad['on'+type]=ev=>{
     const t=performance.now()
     listener(ev)
     timings.push(performance.now()-t)
    }
   }
  })
  for(const [width,height,rate] of [[320,568,1],[390,844,1],[390,844,4],[430,932,1]]){
   await c.send('Emulation.setCPUThrottlingRate',{rate})
   await p.setViewportSize({width,height})
   await p.waitForTimeout(200)
   assert(await p.evaluate(()=>document.querySelector('dialog').scrollWidth<=innerWidth))
   const pad=await p.locator('.ink-pad').boundingBox()
   const touch=(type,x,y)=>c.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x:pad.x+pad.width*x,y:pad.y+pad.height*y}]})
   await p.evaluate(()=>{window.timings=[]})
   for(let j=0;j<3;j++){
    await touch('touchStart',.02,.02)
    for(let i=1;i<=36;i++)await touch('touchMove',i/37,.5+.45*Math.sin(i/3+j))
    await p.waitForTimeout(75)
    await touch('touchEnd')
   }
   await p.waitForTimeout(260)
   const a=await value()
   assert.equal(a.strokes.length,3)
   assert(a.strokes.every(s=>s.length>=36*3))
   console.log(width,rate,a.strokes.map(s=>s.length/3),await p.evaluate(()=>{
    const a=timings.sort((a,b)=>a-b)
    return [.5,.95,1].map(q=>Math.round(a[Math.ceil(a.length*q)-1]*100)/100)
   }))
   const diff=await p.evaluate(()=>{
    const restored=document.createElement('canvas')
    restored.width=restored.height=768
    Ink.draw(restored,JSON.parse(JSON.stringify(e.value())))
    const pixels=c=>c.getContext('2d').getImageData(0,0,768,768).data
    const a=pixels(restored),b=pixels(document.querySelector('.ink-pad'))
    let delta=0,total=0
    for(let i=3;i<a.length;i+=4){delta+=Math.abs(a[i]-b[i]);total+=b[i]}
    for(const stroke of e.value().strokes){
     for(let i=0;i<stroke.length;i+=3){
      const k=4*(Math.floor((40+.92*stroke[i])*768/1000)+768*Math.floor((40+.92*stroke[i+1])*768/1000))+3
      if(a[k]<245||b[k]<245)throw Error('missing centre')
     }
    }
    return delta/total
   })
   console.log('relative alpha difference',diff)
   assert(diff<.01)
   await tap('重写');assert.equal(await value(),null)
   await tap('撤销');assert.deepEqual(await value(),a)
   await tap('现成福');await tap('撤销');assert.deepEqual(await value(),a)
   await tap('撤销');assert.equal((await value()).strokes.length,2)
   await tap('黑墨');assert.equal((await value()).color,'black')
   await tap('重写')
  }
  assert.deepEqual(errors,[])
  console.log('trace, presets, redraw, undo, reset, 12 strokes OK')
 }finally{await b.close()}
})()
