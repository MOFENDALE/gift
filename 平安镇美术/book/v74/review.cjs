const {chromium}=require('playwright'),path=require('node:path'),assert=require('node:assert/strict'),{pathToFileURL}=require('node:url')
;(async()=>{
 const b=await chromium.launch({channel:'msedge'})
 try{
  const p=await b.newPage({viewport:{width:1080,height:1030}})
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  await p.goto(pathToFileURL(path.resolve(__dirname,'review.html')).href)
  await p.locator('main canvas').first().waitFor({timeout:10000})
  if(process.env.SHOTS)await p.screenshot({path:path.join(process.env.SHOTS,'gallery.jpg'),quality:94,fullPage:true})
  for(const n of [1,2,5,10,20,30,50,100,200]){
   await p.getByText(n+' 份',{exact:true}).click()
   const pages=await p.locator('main a').evaluateAll(links=>links.map(a=>a.href))
   assert.equal(pages.length,3)
   pages.forEach((a,i)=>assert(a.endsWith('sample='+n+'&design='+'ABC'[i])))
  }
  await p.setViewportSize({width:320,height:568})
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
  await p.locator('main a').last().click()
  await p.locator('.proof img').evaluate(img=>img.decode())
  await p.getByText('下一页',{exact:true}).click()
  await p.locator('.proof img').evaluate(img=>img.decode())
  assert((await p.locator('dialog').innerText()).includes('第 2 / 8 页'))
  assert.deepEqual(errors,[])
  console.log('gallery links, 320 width and 8-page sample OK')
 }finally{await b.close()}
})()
