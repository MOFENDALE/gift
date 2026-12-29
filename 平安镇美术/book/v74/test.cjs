const {chromium}=require('playwright'),{pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict')
;(async()=>{
const browser=await chromium.launch({channel:'msedge'})
const errors=[]
try{
 const p=await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,acceptDownloads:true})
 p.on('pageerror',e=>{errors.push(e);console.error(e)})
 p.setDefaultTimeout(10000)
 const open=async query=>{await p.goto(pathToFileURL(path.join(__dirname,'index.html')).href+query);await p.locator('footer button').first().waitFor()}
 const tap=t=>p.getByText(t,{exact:true}).filter({visible:true}).last().tap()
 const shot=async name=>{if(process.env.SHOTS)await p.screenshot({path:path.join(process.env.SHOTS,name+'.jpg'),quality:92})}
 const sheet=async()=>{await p.locator('.proof img').evaluate(i=>i.decode());return p.locator('.proof img').evaluate(i=>[i.naturalWidth,i.naturalHeight])}
 await open('?guest=b&write=1')
 await p.locator('.ink-pad').waitFor()
 await tap('描红');await shot('write')
 const r=await p.locator('.ink-pad').boundingBox()
 for(const [x,y] of [[.13,.22],[.36,.3],[.6,.45]]){
  await p.mouse.move(r.x+x*r.width,r.y+y*r.height)
  await p.mouse.down();await p.mouse.move(r.x+(x+.15)*r.width,r.y+(y+.35)*r.height,{steps:8});await p.mouse.up()
 }
 await tap('撤销');await tap('黑墨');await tap('写好了')
 await tap('换福牌 · 海棠金签');await shot('jade')
 await tap('换福牌 · 如意玉璧');await shot('paper')
 await p.fill('input:not([type=checkbox])','私密落款');await p.fill('textarea','一封私信')
 await tap('选枝');await p.locator('.bud').first().tap();await tap('确认挂上')
 await p.getByText('已挂好，除夕见').waitFor()
 assert.equal(await p.evaluate(()=>inkOf(gifts[0]).strokes.length),2)
 assert.equal(await p.evaluate(()=>inkOf(gifts[0]).frame),2)
 await open('?guest=b')
 assert.equal(await p.locator('#tree canvas').count(),0)
 await tap('写一个福');await tap('现成福');await tap('写好了')
 await p.check('input[type=checkbox]');await tap('免费送福')
 await tap('再写一个福');await tap('现成福');await tap('写好了');await tap('免费送福')
 await open('')
 await tap('免费迎桔回家')
 assert.equal(await p.locator('#tree canvas').count(),3)
 await p.locator('#tree button').first().tap()
 assert(!(await p.locator('dialog').innerText()).includes('一封私信'))
 await tap('放大笔迹');await tap('返回');await tap('关闭')
 await tap('百福图')
 assert.deepEqual(await sheet(),[1800,2400])
 await tap('公开分享')
 assert.deepEqual(await sheet(),[1500,1200])
 assert((await p.locator('dialog small').innerText()).includes('1 份'))
 await tap('百福团圆');await tap('装裱');await sheet();await tap('模拟选购 ¥3');await tap('取消');await sheet()
 await tap('模拟选购 ¥3');await tap('确认模拟 ¥3');assert.deepEqual(await sheet(),[3000,4000])
 await tap('壁纸');assert.deepEqual(await sheet(),[1440,2560])
 const [file]=await Promise.all([p.waitForEvent('download'),p.locator('a[download]').tap()])
 assert.equal(await file.failure(),null);await file.delete()
 await open('?night=1');await tap('拆一份祝福')
 assert.equal(await p.locator('.letter').innerText(),'一封私信')
 await open('?night=1');assert(await p.evaluate(()=>gifts[0].open&&inkOf(gifts[0]).color==='black'))
 console.log('real input, consent, persistence, manual & quick delivery, reread and download OK')
 // 用程序稿实际写入独立本机存储。含一个旧挂饰，满树后继续送入册中。
 await open('?second=1&guest=b')
 await p.evaluate(async()=>{
  hang(0,{type:1})
  await render()
  for(let i=0;i<200;i++){
   hang(empty()[0],{type:12,ink:Ink.sample(i),name:'同一名字',shareInk:i%2===0})
   if(i%10===0)await new Promise(requestAnimationFrame)
  }
 })
 await open('?second=1')
 assert.deepEqual(await p.evaluate(()=>[gifts.length,displayed().length,
  new Set(gifts.map(g=>g.inkId).filter(Boolean)).size,
  gifts.slice(1).every((g,i)=>JSON.stringify(inkOf(g))===JSON.stringify(Ink.sample(i)))]),[201,50,200,true])
 await p.evaluate(()=>collection('A','公开分享',3))
 await sheet()
 assert((await p.locator('dialog').innerText()).includes('100 份'))
 assert((await p.locator('dialog').innerText()).includes('第 4 / 4 页'))
 console.log('200 independent saved marks, mixed tree, permissions and exact reload OK')
 for(const n of [1,2,5,10,20,30,50,100,200]){
  await open('?fu&sample='+n)
  for(const d of ['A','B','C']){
   const count=await p.evaluate(async d=>{
    const keys=[]
    for(let i=0;i<Math.ceil(gifts.length/25);i++){
     collection(d,'高清',i)
     const img=await new Promise((resolve,reject)=>{
      const timer=setTimeout(()=>reject(Error('no sheet')),12000)
      const observer=new MutationObserver(()=>{if($('.proof img')){clearTimeout(timer);observer.disconnect();resolve($('.proof img'))}})
      observer.observe($('.proof'),{childList:true})
     })
     await img.decode()
     keys.push(...gifts.slice(i*25,i*25+25).map(g=>g.inkId))
    }
    return new Set(keys).size
   },d)
   assert.equal(count,n)
   if(n===5||n===1||n===200)await shot(d+n)
  }
  console.log(n,'A/B/C full pages')
 }
 assert.deepEqual(errors,[])
}finally{await browser.close()}
})()
