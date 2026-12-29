const assert=require('node:assert/strict')
const {chromium}=require('playwright')
const {pathToFileURL}=require('node:url')
const path=require('node:path')
;(async()=>{
 const browser=await chromium.launch({channel:'msedge'})
 try{
  const p=await browser.newPage({viewport:{width:320,height:568},isMobile:true,hasTouch:true})
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  await p.goto(pathToFileURL(path.join(__dirname,'index.html')).href)
  await p.evaluate(()=>Promise.all([...document.querySelectorAll('main img')].map(i=>i.decode())))
  assert.equal(await p.locator('main img').count(),12)
  assert(await p.evaluate(()=>document.documentElement.scrollWidth===innerWidth))
  for(const i of [0,1,8]){
   await p.locator('main button').nth(i).tap()
   assert.equal(await p.locator('dialog img').evaluate(async img=>{await img.decode();return img.naturalHeight}),476)
   await p.locator('dialog button').last().tap()
   await p.locator('dialog button').first().tap()
  }
  if(process.env.ART_SHOTS){
   await p.setViewportSize({width:720,height:1000})
   await p.screenshot({path:path.join(process.env.ART_SHOTS,'gallery.jpg'),fullPage:true})
  }
  await p.goto(pathToFileURL(path.join(__dirname,'../index.html')).href+'?sample=12&fine=1&night=1')
  await p.locator('#tree button').last().waitFor({timeout:7000})
  await p.evaluate(async()=>{
   await Promise.all([...tree.querySelectorAll('img')].map(i=>i.decode()))
   if(!tree.querySelector('img[alt="青花平安瓶"]')||!tree.querySelector('.lit img[alt="珐琅莲灯"]'))throw Error('新增两款须在 fine 样例中可见')
   const data=snapshot('save')
   const sources=[['scene',data.src],[10,pieces[10]],[11,pieces[11]]]
   data.items=data.items.filter(g=>g.type>=10)
   const blob=await offscreen({...data,layout:geometry(theme,data.items)},sources)
   if(blob.type!=='image/jpeg'||!blob.size)throw Error('JPEG')
  })
  assert.deepEqual(errors,[])
  console.log('12 items, zoom, night sample, offscreen JPEG OK')
 }finally{await browser.close()}
})()
