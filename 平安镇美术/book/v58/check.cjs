// Node + Playwright, from v58. Real-time checks, isolated storage.
const {chromium}=require('playwright')
const fs=require('fs'), path=require('path')
const {pathToFileURL}=require('url')
const assert=require('node:assert/strict')
const origin=pathToFileURL(path.join(__dirname,'index.html')).href
global.window=global
require('./library.js')
const Mind=new Function(fs.readFileSync(path.join(__dirname,'mind.js'),'utf8')+'\nreturn Mind')()
for(const scene of 'ABC'){
 let seed=125
 const m=new Mind(scene,()=>((seed=seed*16807%2147483647)/2147483647))
 let last=-10
 const set=new Set()
 for(let i=0;i<2400;i++){
  if(i%47===0)m.touch(['stroke','gift','nose','tap'][i%4],'right')
  const key=m.choose(),clip=Library[key]
  assert.equal(clip.from,m.position,key+' from '+m.position)
  if(['chase','hop','dash','run'].includes(key)){
    assert(i-last>=5);last=i
  }
  set.add(key)
  m.done(key,clip.n/30)
 }
 console.log(scene,[...set].join(' '))
 if(scene==='A')for(const k of ['away','approach','dash','run','passby','walk'])assert(set.has(k),k)
 if(scene==='B')assert(!set.has('run'))
 if(scene==='C')for(const k of ['bellyup','siderub','wash','chase','snuggle'])assert(set.has(k),k)
}
for(const [state,kind,expected] of [['down','stroke','stroke'],['side','stroke','siderub'],['belly','stroke','bellyrub'],['west','tap','halt'],['east','tap','brake']]){
 const m=new Mind('A')
 m.position=state
 m.touch(kind,state==='west'?'right':'left')
 assert.equal(m.choose(),expected)
 if(state==='west'||state==='east'){
   m.done(expected,2)
   assert.equal(m.choose(),'petface')
 }
}
for(const [scene,state,expected] of [['A','west','halt'],['C','belly','curlback']]){
 const m=new Mind(scene)
 m.position=state
 m.returning=true
 assert.equal(m.choose(),expected)
 m.returning=false
 m.tour=[expected]
 assert.equal(m.choose(),expected)
 assert.equal(m.tour.length,0)
}
async function run(){
 const b=await chromium.launch({channel:'msedge'})
 const errors=[]
 try{
  for(const [w,h,scene,count] of [[390,844,'B',100],[320,568,'C',5],[430,932,'A',0],[375,812,'C',1]]){
    const p=await b.newPage({viewport:{width:w,height:h},isMobile:true,hasTouch:true})
    p.on('pageerror',e=>errors.push(e.message))
    const clip=k=>p.waitForFunction(k=>observation().clip===k&&observation().f>=1,k,{timeout:17000})
    await p.goto(origin+'?scene='+scene+'&count='+count+'&observe=1')
    await clip(scene==='C'?'intro':'watch')
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    const screen=label=>process.env.HOME_DIR?p.screenshot({path:path.join(process.env.HOME_DIR,label+'.jpg')}):null
    await screen(scene+w)
    assert.equal(await p.locator('#tokens button').count(),Math.min(count,10))
    if(count){
      await p.locator('#tokens button').last().tap()
      assert(await p.locator('dialog').isVisible())
      await p.keyboard.press('Escape')
    }
    const target=()=>p.evaluate(()=>{
      const {clip,f}=observation(),[x,y]=Library[clip].track[f],r=document.getElementById('stage').getBoundingClientRect()
      return [r.left+x*r.width/1280,r.top+(y+15)*r.width/1280]
    })
    if(scene==='B'||w===320){
      const pos=await target()
      const start=Date.now()
      await p.touchscreen.tap(...pos)
      await clip(scene==='B'?'nose':'tap')
      console.log('tap',scene,Date.now()-start)
      await p.locator('#receive').tap()
      assert.equal(await p.evaluate(()=>Wardrobe.count()),count+1)
      await p.keyboard.press('Escape')
      await clip('gift')
      await screen(scene+'gift')
    }else if(scene==='A'){
      const [x,y]=await target()
      await p.mouse.move(x,y-35)
      await p.mouse.down()
      await p.mouse.move(x+35,y-35,{steps:4})
      await p.mouse.up()
      await clip('petface')
      await p.locator('[data-scene=C]').tap()
      assert.equal(await p.evaluate(()=>observation().scene),'C')
    }
    await p.close()
  }
  assert.deepEqual(errors,[])
 }finally{await b.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
