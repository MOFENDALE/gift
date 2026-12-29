const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const path = require('node:path')
const { pathToFileURL } = require('node:url')
const url = version => pathToFileURL(path.resolve(__dirname, '../v' + version, 'index.html')).href
const widths = [[320,568],[390,844],[430,932]]
const sizes = [0,1,5,10,30,50]
const errors = []

async function device(browser) {
  const page = await browser.newPage({viewport:{width:390,height:844}, isMobile:true, hasTouch:true})
  page.setDefaultTimeout(6000)
  page.on('pageerror', error => errors.push(error.message))
  await page.route(/^https?:/, route => {
    errors.push(route.request().url())
    return route.abort()
  })
  return page
}

async function yard(page, query='') {
  await page.goto(url(72) + query)
  await page.locator('#scene[src]').evaluate(img => img.decode())
}

async function shot(page, name) {
  if (process.env.V72_SHOTS) await page.screenshot({path:path.join(process.env.V72_SHOTS, name+'.jpg'), quality:92})
}

async function measure(browser) {
  const timings = {71:[],72:[]}
  for (let i=0; i<5; i++) for (const version of i%2 ? [72,71] : [71,72]) {
    const p = await device(browser)
    await p.addInitScript(() => {
      requestAnimationFrame(async function check(){
        const img = document.querySelector('#scene[src]')
        if (!img) return requestAnimationFrame(check)
        await img.decode()
        requestAnimationFrame(() => requestAnimationFrame(() => window.sceneReady = performance.now()))
      })
    })
    await p.goto(url(version))
    await p.waitForFunction(() => window.sceneReady)
    timings[version].push(await p.evaluate(() => Math.round(window.sceneReady)))
    await p.close()
  }
  console.log('scene ms', timings)
}

async function density(page) {
  for (const [width,height] of widths) {
    await page.setViewportSize({width,height})
    for (const count of sizes) for (let theme=0;theme<3;theme++) for (const night of [0,1]) {
      const tag = [width,theme,night,count].join('-')
      await yard(page,'?sample='+count+'&theme='+theme+'&night='+night)
      const report = await page.evaluate(async () => {
        const gifts = Array.from(document.querySelectorAll('#tree button'))
        await Promise.all(Array.from(document.querySelectorAll('#tree img'), img=>img.decode()))
        const boxes = gifts.map(b=>b.getBoundingClientRect())
        return {
          count: boxes.length,
          overflow: document.documentElement.scrollWidth>innerWidth,
          offscreen: boxes.filter(b=>!b.width||!b.height||b.left<0||b.top<0||b.right>innerWidth||b.bottom>innerHeight).length,
          blocked: boxes.filter((b,i)=>!gifts[i].contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))).length
        }
      })
      assert.deepEqual(report,{count,overflow:false,offscreen:0,blocked:0},tag+' '+JSON.stringify(report))
      if (width===390 && theme===0) await shot(page, tag)
    }
    console.log(width,'day/night, 3 yards × 6 densities OK')
  }
}

;(async()=>{
  const browser=await chromium.launch({channel:'msedge'})
  console.log(browser.version())
  try {
    const p=await device(browser)
    if(!process.argv.includes('--flow')) {
      await measure(browser)
      await density(p)
    }
    if(!process.argv.includes('--density')){
      await flow(p)
      await stress(p)
    }
    assert.deepEqual(errors,[])
  } finally { await browser.close() }
})()

async function flow(p){
 const tap=s=>p.locator('button:visible').filter({hasText:s}).first().tap()
 const close=()=>tap(/^关闭$/)
 const card=()=>p.locator('a[download]').evaluate(async a=>{
  const blob=await (await fetch(a.href)).blob()
  const bitmap=await createImageBitmap(blob)
  if(bitmap.width!==900||bitmap.height!==1600||blob.type!=='image/jpeg')throw Error('export')
  bitmap.close()
  return new Promise(resolve=>{
   const reader=new FileReader()
   reader.onload=()=>resolve(reader.result)
   reader.readAsDataURL(blob)
  })
 })
 const ready=s=>p.getByText(s,{exact:true}).first().waitFor()
 const secret='春风送信-独家-546'
 for(const [width,height] of widths) {
  await p.setViewportSize({width,height})
  await yard(p)
  await p.evaluate(()=>localStorage.clear())
  await yard(p)
  let t=Date.now()
  await tap('免费迎桔回家');await ready('邀请亲友')
  const home=Date.now()-t
  t=Date.now()
  await tap('邀请亲友');const b=await card()
  const invite=Date.now()-t
  await tap('请来挂福');await p.locator('button.selected').filter({hasText:'请来挂福'}).waitFor()
  const a=await card()
  assert(a!==b)
  await yard(p,'?guest=b')
  t=Date.now()
  await tap('免费挂个福');await tap('挂上树');await ready('挂好啦，除夕见')
  const quick=Date.now()-t
  await yard(p,'?guest=a')
  await tap('免费挂个福');await tap('锦鲤')
  await p.fill('input','小春')
  await p.setViewportSize({width,height:height-250})
  await p.fill('textarea',secret)
  await p.setViewportSize({width,height})
  await tap('自己选枝');await p.locator('button.spot').first().tap()
  await ready('挂好啦，除夕见')
  await tap('修改祝福');await p.fill('textarea','不要保存');await close()
  await yard(p)
  await p.locator('#tree button').last().tap()
  assert(!(await p.locator('dialog').innerText()).includes(secret))
  await close()
  await tap('邀请亲友');assert(await card()===b)
  await tap('请来挂福');await p.locator('button.selected').filter({hasText:'请来挂福'}).waitFor()
  assert(await card()===a)
  await yard(p,'?night=1')
  t=Date.now()
  await tap('拆一份祝福');await ready('阖家团圆')
  const read=Date.now()-t
  await tap('拆下一份');await ready(secret);await close();await tap('保存年画')
  assert((await card()).startsWith('data:image/jpeg'))
  const [download]=await Promise.all([p.waitForEvent('download'),p.locator('a[download]').tap()])
  assert.equal(download.suggestedFilename(),'年桔年画.jpg')
  assert.equal(await download.failure(),null)
  await download.delete()
  console.log(width,{home,invite,quick,read})
 }
 await yard(p)
 await tap('我的小院');await tap('小院署名');await p.fill('input','阿梓');await tap(/^保存$/)
 await tap('我的小院');await tap('写个心愿');await p.fill('textarea','平安过年');await tap('挂上树')
 await tap('我的小院');await tap('换庭院');await tap('试住');await tap('看夜景');await ready('看白天')
 assert(await p.evaluate(()=>!night&&previewNight&&state.theme===0))
 await tap('看卡面');await p.locator('.card').evaluate(img=>img.decode())
 assert.equal(await p.locator('a[download]').count(),0)
 await tap('继续试住')
 await tap('返回')
 await tap('试住');await tap('模拟购买')
 await yard(p,'?guest=b')
 await tap('免费挂个福');await tap('锦鲤');await p.fill('textarea',secret)
 await tap('看看两款');await tap('双鱼莲佩');await tap('试挂');await tap('返回');await tap('换回免费款')
 assert.equal(await p.locator('.grid .selected').textContent(),'锦鲤')
 assert.equal(await p.locator('textarea').inputValue(),secret)
 await close()
 await tap('免费挂个福');await tap('看看两款');await tap('双鱼莲佩');await tap('试挂')
 await tap('返回');await tap('选枝试挂');await p.locator('button.spot').nth(2).tap()
 await tap('看夜景');await ready('看白天')
 const position=()=>p.locator('#tree button').last().getAttribute('style')
 const trial=await position()
 await tap('模拟购买')
 await ready('挂好啦，除夕见')
 assert.equal(await position(),trial)
 await yard(p,'?guest=b&sample=49')
 await tap('免费挂个福');await tap('挂上树');await tap('修改祝福')
 await tap('看看两款');await tap('团圆宫灯');await tap('试挂')
 assert.equal(await p.locator('#tree button').count(),50)
 await tap('模拟购买');await ready('挂好啦，除夕见')
 assert.equal(await p.locator('#tree button').count(),50)
 assert.equal(await p.locator('#tree img').last().getAttribute('alt'),'团圆宫灯')
 await yard(p,'?guest=b&night=1')
 await p.locator('#tree button').nth(1).tap()
 assert(!(await p.locator('body').innerText()).includes(secret))
 await yard(p,'?night=1')
 await p.locator('#tree button').last().tap()
 await ready('与你相伴，连年有余')
 await yard(p,'?sample=50&night=1')
 await tap('找祝福');await p.fill('input','50');await p.locator('.item').tap();await tap('找这件')
 console.log('guest, owner, privacy, simulation, search OK')
 await yard(p,'?sample=50&night=1')
 await p.evaluate(()=>window.original=[...tree.children])
 for(let i=0;i<50;i++)await tap(i?'拆下一份':'拆一份祝福')
 await close();await ready('重读祝福')
 assert(await p.evaluate(()=>original.every((b,i)=>b===tree.children[i]&&!b.classList.contains('unread'))))
 await yard(p,'?sample=0')
 await p.evaluate(()=>{
  const encode=encodeCard
  window.calls=0
  encodeCard=async data=>{
   calls++
   const image=await encode(data)
   await new Promise(r=>setTimeout(r,120))
   return image
  }
  poster('b');poster('b');poster('a')
 })
 await card()
 assert.equal(await p.evaluate(()=>calls),2)
 assert.equal(await p.locator('dialog button.selected').textContent(),'请来挂福')
 await close();await tap('邀请亲友');await card()
 assert.equal(await p.evaluate(()=>calls),2)
 await tap('修改署名');await p.fill('input','小满');await tap(/^保存$/)
 await card();assert.equal(await p.evaluate(()=>calls),3)
 await close()
 await p.evaluate(()=>{poster('save');dlg.close()})
 await p.waitForTimeout(600)
 assert(!await p.locator('dialog').isVisible())
 await p.goto(url(71))
 await p.locator('#scene[src]').waitFor()
 await p.evaluate(()=>{
  localStorage.removeItem('pingan72')
  Object.assign(state,{owner:'旧院',gifts:samples(5)})
  save()
 })
 await yard(p)
 assert(await p.evaluate(()=>state.owner==='旧院'&&gifts.length===5&&localStorage.pingan71===localStorage.pingan72))
 await p.evaluate(()=>{state.owner='新院';save()})
 await yard(p)
 assert(await p.evaluate(()=>state.owner==='新院'&&JSON.parse(localStorage.pingan71).owner==='旧院'))
 await yard(p,'?sample=1')
 await p.evaluate(()=>{
  window.Worker=undefined
  const encode=HTMLCanvasElement.prototype.toBlob
  HTMLCanvasElement.prototype.toBlob=function(cb){HTMLCanvasElement.prototype.toBlob=encode;cb(null)}
 })
 await tap('邀请亲友');await tap('重新生成');await card()
 await close()
 await p.evaluate(async()=>{
  const load=backdrop
  let release
  backdrop=i=>i===1?new Promise(resolve=>release=()=>resolve(load(i))):load(i)
  const original=scene.src
  theme=1;const first=render()
  if(scene.src!==original||!main.inert)throw Error('old frame missing')
  theme=2;await render();release();await first
  if(current!==2||main.inert||scene.src!==sheets[2])throw Error('stale render')
 })
 console.log('50 reads, card races, migration OK')
}

async function stress(p){
 await p.setViewportSize({width:390,height:844})
 for(const count of sizes){
  await yard(p,'?guest=b&sample='+count)
  await p.evaluate(async n=>{
   const click=t=>{
    const b=[...(dlg.open?dlg:foot).querySelectorAll('button')].find(b=>b.textContent===t)
    if(!b)throw Error(t)
    b.click()
   }
   const before=[...tree.children]
   if(n===0)await ornaments()
   if(n===50){
    click('免费挂个福')
    if(!dlg.textContent.includes('枝头已满'))throw Error('capacity')
    dlg.close()
    sent=gifts[49];render()
   }else click('免费挂个福')
   const total=Math.min(50,n+1)
   if(n<50)click('挂上树')
   click('修改祝福');click('锦鲤')
   $('textarea').value='新年快乐';click('挂上树')
   if(gifts.length!==total||gifts.at(-1).msg!=='新年快乐'||before.some((b,i)=>tree.children[i]!==b))throw Error('edit')
   for(let i=total;i<Math.min(50,total+3);i++){
    click('回到小院');click('免费挂个福');click('挂上树')
    if(tree.children.length!==i+1)throw Error('add')
   }
  },count)
  await yard(p,'?night=1&sample='+count)
  await p.evaluate(async n=>{
   if(n){
    list()
    $('input').value=gifts[n-1].name
    $('input').oninput();$('.item').click()
    if(!gifts[n-1].open||$('.letter').textContent!==gifts[n-1].msg)throw Error('search')
    dlg.close()
    if(n>1)tree.firstChild.click()
    dlg.close()
   }
   await poster('save')
   if($('.card')?.naturalWidth!==900)throw Error('save')
  },count)
 }
 console.log('0/1/5/10/30/50 capacity, add/edit, search, read, save OK')
}
