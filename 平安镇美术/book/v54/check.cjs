// From the repo root, load V44/start.ps1 then node 平安镇美术/book/v54/check.cjs
const {chromium} = require('playwright')
const {pathToFileURL} = require('node:url')
const {resolve} = require('node:path')
const assert = require('node:assert/strict')
const version=process.env.EVE_VERSION
const full=['55','56'].includes(version)
const url = pathToFileURL(resolve(__dirname,full?'../v'+version:'','index.html')).href

async function journey(browser,width) {
  const mobile=width<700
  const p=await browser.newPage({viewport:{width,height:mobile?844:850},hasTouch:mobile,isMobile:mobile})
  const issues=[]
  p.on('pageerror',e=>issues.push(e.message))
  p.on('response',r=>{ if(!r.ok())issues.push(r.url()) })
  p.setDefaultTimeout(16000)
  const save=async name=>{
    if(process.env.REVIEW_DIR) await p.screenshot({path:resolve(process.env.REVIEW_DIR,width+'-'+name+'.jpg'),fullPage:true,quality:95})
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
  }
  const act=name=>p.locator('[data-act^="'+name+'"]').first().click()
  const submit=()=>p.locator('form button.main').click()
  const clip=(name,n=0)=>p.waitForFunction(([key,f])=>{
    const {clip,frame}=document.querySelector('canvas').dataset
    return clip===key&&+frame>=f
  },[name,n])
  await p.goto(url)
  await clip('intro')
  await save('owner')
  await p.click('#paper')
  await save('paper')
  await p.click('#paper')
  await clip('idle',91)
  const box=await p.locator('canvas').boundingBox()
  const at=(x,y)=>({x:box.x+box.width*x/1280,y:box.y+box.height*y/720})
  const point=async(x,y)=>{
    const q=at(x,y)
    if(mobile) await p.touchscreen.tap(q.x,q.y)
    else await p.mouse.click(q.x,q.y)
  }
  await point(190,205)
  assert.equal(await p.locator('canvas').getAttribute('data-clip'),'idle')
  await point(700,240)
  await clip('tap',15)
  await save('tap')
  await clip('idle')
  const cdp=await p.context().newCDPSession(p)
  const touch=(type,x)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[at(x,210)]})
  if(mobile){
    await touch('touchStart',690)
    await touch('touchMove',740)
  }else{
    const q=at(690,210)
    await p.mouse.move(q.x,q.y)
    await p.mouse.down()
    await p.mouse.move(q.x+28,q.y)
  }
  await clip('pet',29)
  await p.waitForTimeout(2850)
  const f=await p.locator('canvas').getAttribute('data-frame')
  assert(+f>=24&&+f<=60)
  await save('long')
  if(mobile)await touch('touchEnd')
  else await p.mouse.up()
  await clip('release')
  await clip('idle')
  await act('name')
  await p.fill('#name','小满')
  await submit()
  await p.waitForURL('**#home')
  await p.reload()
  assert.equal(await p.evaluate(()=>Letters.state().name),'小满')
  async function write(to,body){
    await act('new')
    await p.fill('#to',to)
    await p.fill('#from','阿宁')
    const old=await p.inputValue('#body')
    await act('swap')
    assert.notEqual(old,await p.inputValue('#body'))
    await p.fill('#body',body)
    await submit()
    await p.waitForURL('**#preview')
    assert.equal(await p.textContent('.letter'),body)
    await save('preview')
    await act('send')
    await p.waitForURL('**#card-*')
    return p.url()
  }
  const first=await write('阿梅','初三，老地方见。\n<梅花> & 岁岁平安！')
  await save('card')
  assert.equal((await p.evaluate(()=>Letters.state())).letters.length,1)
  await act('play-')
  if(full){
    await clip('greet',5)
    await p.click('#sound')
    assert(await p.locator('video.actor').evaluate(v=>v.muted))
    await p.click('#sound')
    assert(!await p.locator('video.actor').evaluate(v=>v.muted))
  }
  await clip('greet',full?243:158)
  await save('bow')
  await clip('greet',full?322:209)
  await save('bless')
  await p.waitForURL('**#read-*')
  if(full){
    await p.locator('.sign').evaluate(node=>Promise.all(node.getAnimations().map(a=>a.finished)))
    assert.equal(await p.textContent('.letter'),'初三，老地方见。\n<梅花> & 岁岁平安！')
    assert.equal(await p.textContent('.sign'),'阿宁　敬上')
  }
  await save('read')
  await act('give-')
  await p.fill('#message','我坐早班车回来。')
  await save('write-reply')
  await submit()
  await clip('gift',41)
  await save('gift')
  await clip('idle')
  await act('home')
  await clip('return',15)
  await save('return')
  await clip('idle')
  await point(518,409)
  await p.waitForURL('**#ribbons')
  assert.match(await p.textContent('#page'),/我坐早班车回来/)
  await save('reply')
  await p.reload()
  await act('home')
  const second=await write('小夏','年夜饭记得吃鱼。')
  assert.notEqual(first,second)
  await p.reload()
  await clip('greet')
  await save('second')
  const state=await p.evaluate(()=>Letters.state())
  assert(state.letters[0].worn&&!state.letters[1].worn&&state.letters[1].reply.seen)
  await act('play-')
  await clip('greet',37)
  await save('worn')
  if(full){
    for(const n of [74,165,242,320,345,397,477,522]){
      await clip('greet',n)
      assert(await p.locator('canvas').evaluate(c=>{
        const data=c.getContext('2d').getImageData(0,0,c.width,c.height).data
        // No remnants of the previous knot when the head moves.
        const [x,y]=LionTracks.greet[+c.dataset.frame]
        let visible=false
        for(let i=3;i<data.length;i+=4){
          if(data[i]<8)continue
          if(Math.abs((i>>2)%c.width*1280/c.width-x)>185 ||
              Math.abs(Math.floor((i>>2)/c.width)*720/c.height-y-65)>135)return false
          if(data[i]>128)visible=true
        }
        return visible
      }))
      await save('wear-'+n)
    }
  }
  await act('read-')
  await p.waitForURL('**#read-*')
  if(version==='56'){
    // A queued play must never restart after a jump to the letter.
    await act('card-')
    await act('play-')
    await act('read-')
    await p.waitForURL('**#read-*')
    await clip('idle',8)
    assert.equal(await p.locator('video.actor').evaluate(v=>v.src.endsWith('/idle.webm')),true)
  }
  assert.doesNotMatch(await p.textContent('body'),/早班车|老地方|阿梅/)
  await act('home')
  await act('outbox')
  assert.equal(await p.locator('.entry').count(),2)
  await p.goto(first)
  await act('read-')
  await p.waitForURL('**#read-*')
  assert.equal(await p.locator('[data-act^=give]').count(),0)
  assert.equal((await p.evaluate(()=>Letters.state())).letters[0].reply,null)
  assert.deepEqual(issues,[])
  await p.close()
  console.log(width,'主人、点按、连续抚摸、预览、全礼、回礼、回家、二次派信、跳读、隔离与回访通过')
}
;(async()=>{
  const browser=await chromium.launch({channel:'msedge'})
  try{
    for(const w of process.argv.length>2?process.argv.slice(2).map(Number):[390,1366])await journey(browser,w)
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
