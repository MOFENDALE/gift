const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url')
;(async()=>{
 const browser=await chromium.launch({channel:'msedge'})
 try{
 const p=await browser.newPage({viewport:{width:390,height:844}})
 p.setDefaultTimeout(4000);const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 const url=pathToFileURL(path.resolve(__dirname,'index.html')).href
 const click=s=>p.getByText(s,{exact:true}).first().click()
 const snap=name=>p.screenshot({path:path.join(process.env.TEMP,name+'.jpg')})
 await p.goto(url);await p.waitForSelector('#scene[src]');await snap('welcome')
 await click('免费迎桔回家');await click('邀亲友挂福');await snap('invite')
 const card=await p.locator('a[download]').getAttribute('href')
 await click('模拟朋友打开')
 await click('锦鲤');await p.fill('input','阿杏');await p.fill('textarea','明年一起去花市');await click('选个枝头')
 await p.locator('.spot').first().click();await p.reload()
 await click('邀亲友挂福')
 assert.equal(await p.locator('a[download]').getAttribute('href'),card)
 await p.keyboard.press('Escape')
 await p.locator('#tree button').first().click()
 assert(!await p.locator('dialog').innerText().then(s=>s.includes('花市')))
 await p.locator('dialog').getByText('看落款').click();await p.fill('input','阿杏');await p.locator('.item').click()
 await p.keyboard.press('Escape');await click('模拟除夕夜');await p.locator('#tree button').click()
 assert((await p.locator('dialog').innerText()).includes('明年一起去花市'))
 await p.keyboard.press('Escape');await click('存年画');await p.waitForSelector('a[download]');await p.keyboard.press('Escape')
 await click('本地试映');await click('金绣守岁');await click('50 份');await click('看看小院')
 await p.waitForSelector('#lion img[src]');assert.equal(await p.locator('#tree button').count(),50)
 await click('样例对照');await click('回我的树');assert.equal(await p.locator('#tree button').count(),1)
 await click('赏画');await p.mouse.click(80,80);await p.waitForSelector('header')
 for(const w of [320,390,430]){
 await p.setViewportSize({width:w,height:w===320?568:844})
 for(let t=0;t<3;t++)for(const n of [0,1,5,10,30,50]){
 const result=await p.evaluate(async([t,n])=>{
 state={...mine,theme:t,gifts:samples(n)};await render();await scene.decode()
 const boxes=Array.from(tree.children,b=>b.getBoundingClientRect()),r=tree.getBoundingClientRect()
 return boxes.length===n&&boxes.every((b,i)=>b.left>=r.left&&b.right<=r.right&&boxes.every((a,j)=>i===j||a.right<=b.left||b.right<=a.left||a.bottom<=b.top||b.bottom<=a.top))
 },[t,n]);assert(result,[w,t,n].join('/'))
 if(w===390&&t===0&&n===50)await snap('full')
 }}
 await click('拆福 · 看落款');await p.fill('input','50');await p.locator('.item').first().click();await click('找这件')
 assert.deepEqual(errors,[]);console.log('flow, persistence, album, search and 54 layouts OK')
 } finally{await browser.close()}
})()
