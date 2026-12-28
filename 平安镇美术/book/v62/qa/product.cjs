// 让每个宽度用一次独立的本地身份。用头顶原画坐标发出真实触控。
const run=require('../../v61/ui/browser.cjs')
const assert=require('node:assert/strict')
run('../v62/index.html',async(page,{width,check,hit,touch})=>{
  const wait=(key,f)=>page.waitForFunction(([key,f])=>{
    const d=document.getElementById('stage').dataset
    return d.clip===key&&+d.frame>=f
  },[key,f])
  const press=go=>hit(page.locator('[data-go="'+go+'"]').first())
  const head=async()=>{
    const pos=await page.evaluate(()=>{
      const el=document.getElementById('stage'),d=el.dataset
      const r=el.querySelector('video').getBoundingClientRect()
      const [x,y]=LionFilms.get(d.lion,d.clip).track[d.frame]
      return [r.left+(x+88)*r.width/1280,r.top+(y-86)*r.height/720]
    })
    if(touch)await page.touchscreen.tap(...pos)
    else await page.mouse.click(...pos)
  }
  await wait('listen',8)
  await check('welcome',true)
  await press('free')
  await page.locator('#nickname').fill('团团')
  await press('confirmName')
  await wait('intro',2)
  await head()
  await page.waitForFunction(()=>document.getElementById('stage').dataset.look)
  await wait('scent',8)
  await check('hand',true)
  await press('choose')
  await wait('tap',2)
  if(!process.argv.includes('--red')){
    for(const id of ['gold','white','pink','black','jade']){
      await press('try:'+id)
      await wait('tap',5)
      assert.equal(await page.locator('#stage').getAttribute('data-lion'),id)
      await check(id,true)
    }
  }
  await press('audition')
  await wait('greet',3)
  assert.equal(await page.locator('#stage').getAttribute('data-ground'),null)
  await hit(page.locator('#showNext'))
  await press('start')
  await wait('intro',3)
  await press('write')
  const letter='院里的橘子熟了，初二来吃吧。'
  await page.locator('#body').fill(letter)
  for(const go of ['preview','letterCard','send','openAs','read'])await press(go)
  assert.equal(await page.locator('#page .body').textContent(),letter)
  await press('reply')
  await hit(page.locator('.og-designs button').nth(1))
  await page.locator('#message').fill('初二见！')
  await press('tie')
  await wait('gift',25)
  await press('read')
  assert.equal(await page.locator('[data-go=reply]').count(),0)
  assert.equal(await page.evaluate(()=>location.pathname.endsWith('/v62/index.html')),true)
  console.log(width,'进院、命名、看手、换狮、原专场、寄信与回礼通过')
})
