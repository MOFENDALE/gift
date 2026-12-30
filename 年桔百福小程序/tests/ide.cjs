// 开发工具专用，需已迎桔。只导航、试写、预览，不提交、不转发、不写相册。
const auto=require('miniprogram-automator')
const assert=require('node:assert/strict')
const wait=n=>new Promise(resolve=>setTimeout(resolve,n))
async function check(){
 const m=await auto.connect({wsEndpoint:'ws://127.0.0.1:19480'})
 const errors=[]
 m.on('exception',e=>errors.push(e))
 const page=()=>m.currentPage()
 const data=async key=>(await page()).data(key)
 const find=async selector=>{
  for(let i=0;i<45;i++){
   const item=await (await page()).$(selector)
   if(item)return item
   await wait(150)
  }
  assert.fail(selector)
 }
 const tap=async selector=>{
  const button=await find(selector)
  await button.tap()
  await wait(540)
 }
 const home=async()=>{await m.reLaunch('/pages/yard');await wait(1100)}
 try{
  assert(await m.evaluate(()=>wx.getAccountInfoSync().miniProgram.appId==='wx422c723aa4f9343b'&&wx.getDeviceInfo().platform==='devtools'))
  await home()
  assert.equal(await data('online'),false)
  assert(await data('home'),'先在开发工具迎桔')
  assert(!await data('night'),'请先回到白天')
  const count=await data('count')
  await tap('.invite')
  await tap('.try')
  await wait(500)
  assert(await data('guest'))
  await tap('.write')
  await wait(600)
  await find('.paper')
  const canvas=await find('#canvas')
  const {top,left}=await canvas.offset()
  const pt=(x,y)=>[{identifier:1,x,y,clientX:left+x,clientY:top+y,pageX:left+x,pageY:top+y}]
  const first=pt(40,40),last=pt(210,160)
  await canvas.touchstart({touches:first,changedTouches:first})
  await canvas.touchmove({touches:last,changedTouches:last})
  await canvas.touchend({touches:[],changedTouches:last})
  assert(await m.evaluate(()=>{const p=getCurrentPages().pop();return p.strokes.length===1&&p.strokes[0].length>=2}))
  await home()
  assert.equal(await data('count'),count)
  if(count){
   await tap('.book')
   assert((await data('rows')).length<=12)
   await home()
   await tap('.art')
   await wait(650)
   await find('.export')
   if(await data('publicOnly'))await (await page()).callMethod('toggle')
   const start=Date.now()
   await tap('.export')
   while(await data('busy')&&Date.now()-start<8000)await wait(60)
   assert(await data('file'))
   await home()
  }
  assert.equal(errors.length,0)
  console.log('Real AppID IDE: native touch, reopen, album and export checks OK. Count:',count)
 }finally{m.disconnect()}
}
check()
