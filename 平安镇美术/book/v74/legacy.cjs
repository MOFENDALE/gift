const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const path = require('node:path')
const { pathToFileURL } = require('node:url')
const url = version => pathToFileURL(path.resolve(__dirname, '../v' + version, 'index.html')).href
const widths = [[320,568],[390,844],[430,932]]
const sizes = [0,1,5,10,30,50,100,200]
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
  await page.goto(url(74) + query)
  await page.locator('#scene[src]').evaluate(img => img.decode())
}

async function shot(page, name) {
  if (process.env.V74_SHOTS) await page.screenshot({path:path.join(process.env.V74_SHOTS, name+'.jpg'), quality:92})
}

async function measure(browser) {
  const timings = {73:[],74:[]}
  for (let i=0; i<5; i++) for (const version of i%2 ? [74,73] : [73,74]) {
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
      assert.deepEqual(report,{count:Math.min(50,count),overflow:false,offscreen:0,blocked:0},tag+' '+JSON.stringify(report))
      if (width===390 && theme===0) await shot(page, tag)
    }
    console.log(width,'day/night, 3 yards ×',sizes.length,'densities OK')
  }
}

;(async()=>{
  const browser=await chromium.launch({channel:'msedge'})
  console.log(browser.version())
  try {
    const p=await device(browser)
    if(process.argv.includes('--stress')){await stress(p);return}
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
  await tap('免费迎桔回家');await ready('邀请亲友写福')
  const home=Date.now()-t
  t=Date.now()
  await tap('邀请亲友');const b=await card()
  const invite=Date.now()-t
  await tap('送大吉');await p.locator('button.selected').filter({hasText:'送大吉'}).waitFor()
  const a=await card()
  assert(a!==b)
  await yard(p,'?guest=b')
  t=Date.now()
  await tap('免费挂个福');await tap('挂上树');await ready('已挂好，除夕见')
  const quick=Date.now()-t
  await yard(p,'?guest=a')
  await tap('免费挂个福');await tap('锦鲤')
  await p.fill('input','小春')
  await p.setViewportSize({width,height:height-250})
  await p.fill('textarea',secret)
  await p.setViewportSize({width,height})
  await tap('自己选枝');await p.locator('button.bud').first().tap();await tap('确认挂上')
  await ready('已挂好，除夕见')
  await tap('修改祝福');await p.fill('textarea','不要保存');await close()
  await yard(p)
  await p.locator('#tree button').last().tap()
  assert(!(await p.locator('dialog').innerText()).includes(secret))
  await close()
  await tap('邀请亲友');assert(await card()===b)
  await tap('送大吉');await p.locator('button.selected').filter({hasText:'送大吉'}).waitFor()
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
 await tap('我的小院');await tap('小院署名');await p.fill('dialog input:not([type=checkbox])','阿梓');await tap(/^保存$/)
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
 await tap('看看特别');await tap('双鱼莲佩');await tap(/^试挂/);await tap('返回');await tap('换回免费款')
 assert.equal(await p.locator('.grid .selected').textContent(),'锦鲤')
 assert.equal(await p.locator('textarea').inputValue(),secret)
 await close()
 await tap('免费挂个福');await tap('看看特别');await tap('双鱼莲佩');await tap(/^试挂/)
 await tap('返回');await tap('选枝试挂');await p.locator('button.bud').nth(2).tap();await tap(/^试挂/)
 await tap('看夜景');await ready('看白天')
 const position=()=>p.locator('#tree button').last().getAttribute('style')
 const trial=await position()
 await tap('模拟购买')
 await ready('已挂好，除夕见')
 assert.equal(await position(),trial)
 await yard(p,'?guest=b&sample=49')
 await tap('免费挂个福');await tap('挂上树');await tap('修改祝福')
 await tap('看看特别');await tap('团圆宫灯');await tap(/^试挂/)
 assert.equal(await p.locator('#tree button').count(),50)
 await tap('模拟购买');await ready('已挂好，除夕见')
 assert.equal(await p.locator('#tree button').count(),50)
 assert.equal(await p.locator('#tree img').last().getAttribute('alt'),'团圆宫灯')
 await yard(p,'?guest=b&night=1')
 await p.locator('#tree button').nth(1).tap()
 assert(!(await p.locator('body').innerText()).includes(secret))
 await yard(p,'?night=1')
 await p.locator('#tree button').last().tap()
 await ready('与你相伴，连年有余')
 await yard(p,'?sample=50&night=1')
 await tap(/^祝福册$/);await p.fill('input','50');await p.locator('.item').tap();await tap('找这件')
 console.log('guest, owner, privacy, simulation, search OK')
 await yard(p,'?sample=50&night=1')
 await p.evaluate(()=>window.original=[...tree.children])
 for(let i=0;i<50;i++)await tap(i?'拆下一份':'拆一份祝福')
 await close();await ready('珍藏百福图')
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
 assert.equal(await p.locator('dialog button.selected').textContent(),'送大吉')
 await close();await tap('邀请亲友');await card()
 assert.equal(await p.evaluate(()=>calls),2)
 await tap('修改署名');await p.fill('dialog input:not([type=checkbox])','小满');await p.check('input[type=checkbox]');await tap(/^保存$/)
 await card();assert.equal(await p.evaluate(()=>calls),3)
 await close()
 await p.evaluate(()=>{poster('save');dlg.close()})
 await p.waitForTimeout(600)
 assert(!await p.locator('dialog').isVisible())
 await p.goto(url(73))
 await p.locator('#scene[src]').waitFor()
 await p.evaluate(()=>{
  localStorage.removeItem('pingan74')
  Object.assign(state,{owner:'旧院',gifts:samples(5)})
  save()
 })
 await yard(p)
 assert(await p.evaluate(()=>state.owner==='旧院'&&gifts.length===5&&gifts.every(g=>g.id)))
 await p.evaluate(()=>{state.owner='新院';save()})
 await yard(p)
 assert(await p.evaluate(()=>state.owner==='新院'&&JSON.parse(localStorage.pingan73).owner==='旧院'))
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
 await yard(p,'?guest=b&sample=200')
 await p.evaluate(()=>{
  const click=t=>[...(dlg.open?dlg:foot).querySelectorAll('button')].find(b=>b.textContent.startsWith(t)).click()
  click('免费挂个福');$('textarea').value='留给你'
  click('看看特别');click('珐琅莲灯');click('试挂')
  if(tree.children.length!==50||preview.slot!=null)throw Error('full preview')
  click('模拟购买')
  if(!sent.paid||sent.type!==11||sent.slot!==null||sent.msg!=='留给你'||gifts.length!==201)throw Error('full paid')
  click('修改祝福');$('textarea').value='补一句';click('送入祝福册')
  if(gifts.length!==201||gifts[200].msg!=='补一句')throw Error('archived edit')
 })
 await yard(p,'?guest=b')
 await p.evaluate(()=>localStorage.clear())
 await yard(p,'?guest=b')
 await p.evaluate(async()=>{
  await ornaments()
  for(let i=1;i<=200;i++){
   const next=[...foot.querySelectorAll('button')].find(b=>b.textContent===(i===1?'免费挂个福':'再送一份'))
   next.click()
   $('input').value='阿梅'
   $('textarea').value='私信'+i
   $('dialog .primary').click()
   if(tree.children.length!==Math.min(50,i)||gifts.length!==i)throw Error('delivery '+i)
   if(i===51&&!foot.innerText.includes('祝福册'))throw Error('confirmation')
   if(i%10===0)await new Promise(requestAnimationFrame)
  }
  if(new Set(gifts.map(g=>g.id)).size!==200)throw Error('duplicate')
 })
 await yard(p)
 await p.evaluate(()=>{
  if(gifts.length!==200||gifts[199].msg!=='私信200')throw Error('restore')
  const click=t=>{const b=[...dlg.querySelectorAll('button')].find(b=>b.textContent===t);if(!b)throw Error(t);b.click()}
  read(0);click('置顶');click('祝福册')
  if(snapshot('save').owner||snapshot('b').items.length)throw Error('privacy')
  if($('.item').textContent.indexOf('置顶')<0||dlg.querySelectorAll('.item').length!==12)throw Error('pin')
  read(2);click('换枝');$('.bud').click();$('footer button').click()
  if(gifts[2].slot!==2)throw Error('cancel')
  read(199)
  if(dlg.innerText.includes('私信'))throw Error('leak')
  click('挂到树上')
  $('.bud').click();$('footer .primary').click()
  if(gifts[0].slot!==0||gifts[199].slot===null||displayed().length!==50)throw Error('swap')
  read(199);click('收起')
  if(gifts[199].slot!=null||gifts[199].msg!=='私信200')throw Error('archive')
  click('一键整理');click('保留布置')
  if(gifts[0].slot!==0)throw Error('pin moved')
 })
 await yard(p,'?night=1')
 await p.evaluate(async()=>{
  const original=[...tree.children]
  stopEve()
  for(let i=0;i<200;i++){
   if(!i)read(0)
   else $('dialog .primary').click()
   if($('.letter').textContent!=='私信'+(i+1))throw Error('read '+i)
   if(i%10===0)await new Promise(requestAnimationFrame)
  }
  if(!original.every((b,i)=>tree.children[i]===b)||gifts.some(g=>!g.open))throw Error('rebuild')
  await poster('save')
  if(!$('.card'))throw Error('export')
 })
 await yard(p,'?night=1')
 assert(await p.evaluate(()=>gifts.every(g=>g.open)&&gifts.length===200))
 console.log('200 repeated senders, pin, swap, archive, arrange, 200 reads, reload and export OK')
}
