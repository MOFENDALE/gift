const {chromium}=require('playwright')
const {pathToFileURL}=require('node:url')
const path=require('node:path')
const assert=require('node:assert/strict')
;(async()=>{
 const browser=await chromium.launch({channel:'msedge'})
 try{
  const p=await browser.newPage({viewport:{width:1100,height:960}})
  const errors=[]
  p.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
  await p.goto(pathToFileURL(path.join(__dirname,'review.html')).href)
  await p.waitForFunction(()=>document.querySelector('figcaption span').textContent==='原速')
  const both=fn=>p.locator('iframe').evaluateAll(fn)
  const loaded=()=>both(fs=>fs.map(f=>f.contentDocument.querySelectorAll('#tree button').length))
  assert.deepEqual(await loaded(),[30,30])
  await p.click('#half')
  await p.waitForFunction(()=>document.querySelector('figcaption span').textContent==='半速')
  assert.deepEqual(await both(fs=>fs.map(f=>f.contentDocument.getAnimations().some(a=>a.playbackRate===.5))),[true,true])
  for(const i of [0,2,3,4,6,5]){
   await p.locator('nav button').nth(i).click()
   await p.waitForFunction(()=>document.querySelector('figcaption span').textContent==='示范结束',null,{timeout:i===5?85000:23000})
   assert.deepEqual(await loaded(),Array(2).fill([0,5,6,5,5,50,10][i]))
   if(i===5)assert.deepEqual(await both(fs=>fs.map(f=>f.contentDocument.querySelectorAll('.unread').length)),[0,0])
   console.log(i,'OK')
  }
  await p.setViewportSize({width:360,height:800})
  await p.click('#manual')
  await p.waitForFunction(()=>document.querySelector('figcaption span').textContent==='自主操作')
  const [a,b]=await both(fs=>fs.map(f=>[f.offsetWidth,f.offsetHeight]))
  assert.deepEqual(a,b)
  assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true)
  assert.deepEqual(errors,[])
 }finally{await browser.close()}
})()
