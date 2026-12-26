// PowerShell bootstrap and scope in README.md. One isolated browser, no product account.
const assert=require('node:assert/strict')
const {join}=require('node:path')
const {pathToFileURL}=require('node:url')
const {chromium}=require('playwright')

function paintCheck() {
  const check=(ok,err)=>{if(!ok)throw Error(err)}
  const art=document.createElement('canvas')
  art.width=art.height=356
  const c=art.getContext('2d',{willReadFrequently:true})
  const clear=()=>c.clearRect(0,0,356,356)
  const rgba=()=>c.getImageData(0,0,356,356).data
  function box() {
    let l=356,t=356,r=0,b=0,n=0
    const data=rgba()
    for(let j=3;j<data.length;j+=4) if(data[j]>20) {
      const x=(j>>2)%356, y=Math.floor((j>>2)/356)
      l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y);n++
    }
    return {l,r,t,b,n}
  }
  const counts=[new Set(),new Set()]
  check(Ornaments.names.length===8&&Ornaments.wishes.length===8,'catalog')
  for(let i=0;i<8;i++) {
    for(let stud=0;stud<2;stud++){
      clear()
      Ornaments.swatch(c,i,!!stud)
      const {l,r,t,b,n}=box()
      check(l>0&&r<119&&t>0&&b<199&&n>1600,'swatch '+i+' '+stud)
      counts[stud].add(n)
    }
    const draw=(x,y,a,dt,visible=1)=>{
      clear()
      Ornaments.bands(c,[[x,y,a,1,visible]],[i,-1,-1],dt)
      const {l,r,t,b,n}=box()
      check(!visible?!n:l>0&&t>0&&r<355&&b<355&&n>120,'arm '+i+' '+a)
    }
    draw(178,178,0,0)
    const rest=rgba()
    const full=box()
    const diff=()=>rgba().reduce((sum,v,j)=>sum+(Math.abs(rest[j]-v)>22),0)
    draw(178,178,0,1/30,0)
    draw(178,178,0,1/30,.3)
    check(box().r-box().l<(full.r-full.l)*.65,'edge-on '+i)
    for(let j=0;j<24;j++) draw(178,178,15*j,1/30)
    draw(178,178,0,0)
    check(diff()===0,'reset')
    draw(209,178,0,1/30)
    draw(178,178,0,1/30)
    draw(178,178,0,1/30)
    const initial=diff()
    for(let j=0;j<60;j++) Ornaments.bands(c,[[178,178,0,1,1]],[i,-1,-1],1/30)
    draw(178,178,0,1/30)
    check(initial>100&&diff()<initial*.12,'damping '+i)
    check(c.getTransform().isIdentity&&c.globalAlpha===1,'context')
  }
  check(counts.every(s=>s.size===8),'eight profiles')
  let frames=0
  for(const key of Object.keys(Library)){
    const clip=Library[key]
    check(clip.n===clip.track.length,key)
    for(const [, , , , items] of clip.track) {
      check(items.length===3&&items.every(t=>t.length===5&&t.every(Number.isFinite)&&t[3]>=0&&t[4]>=0&&t[4]<=1),key+' tracks')
      frames++
    }
    // Hidden slots must stay blank even after a clip switch.
    for(const row of [clip.track[0],clip.track[Math.floor(clip.n/2)],clip.track.at(-1)]) {
      clear()
      const items=row[4]
      c.save()
      c.scale(.25,.25)
      Ornaments.bands(c,items,[3,6,7])
      c.restore()
      if(!items.some(t=>t[4]>.05))check(!box().n,key+' invisible')
    }
  }
  return frames
}

async function covers() {
  const check=(ok,err)=>{if(!ok)throw Error(err)}
  const c=document.createElement('canvas')
  c.getContext('2d',{willReadFrequently:true})
  async function render(settings) {
    const {title,canvas}=await Ornaments.paintCard(c,settings)
    check(canvas.width===1000&&canvas.height===800,'card size')
    const data=canvas.getContext('2d').getImageData(0,0,1000,800).data
    let hash=17
    for(let k=0;k<data.length;k+=4){
      check(data[k+3]===255,'transparent ground')
      hash=Math.imul(hash^data[k]^data[k+1]<<8^data[k+2]<<16,31)
    }
    return {title,hash}
  }
  for(const type of ['invite','letter']){
    const base={type,lion:'red',name:'阿绣',from:'阿宁',to:'阿梅',wear:[0,1,2]}
    const ref=await render(base)
    check(c.toDataURL().startsWith('data:image/png'),'file export')
    const altered=await render({...base,get body(){throw Error('body requested')},get gifts(){throw Error('gift data requested')},msg:'私人原话'})
    check(ref.hash===altered.hash && ref.title===altered.title,'card private fields')
    check(ref.title.includes(base.name)&&ref.title.includes(base.from)&&ref.title.includes(base.to)===(type==='letter'),'title')
    const target=await render({...base,to:'小夏'})
    check((target.hash!==ref.hash)===(type==='letter'),'recipient')
    const long='东南西北春夏秋冬平安镇'
    const a=await render({...base,name:long+'甲'})
    const b=await render({...base,name:long+'乙'})
    check(a.hash!==b.hash&&a.title.includes(long+'甲'),'full name')
    for(const change of [{from:'阿爷'},{name:'糯米'}, {wear:[-1,1,2]},{wear:[0,-1,2]},{wear:[0,1,-1]}]) {
      check((await render({...base,...change})).hash!==ref.hash,'unchanged '+JSON.stringify(change))
    }
    const hashes=new Set()
    for(const lion of Object.keys(Family))hashes.add((await render({...base,lion})).hash)
    check(hashes.size===6,'lion image repeated')
  }
}

async function check() {
  const executablePath=process.env.GIFTS_BROWSER
  const browser=await chromium.launch(executablePath?{
    headless:true,executablePath,
    args:['--single-process','--disable-gpu','--disable-dev-shm-usage','--disable-extensions',
      '--disable-breakpad','--disable-gpu-compositing','--renderer-process-limit=1']
  }:{headless:true,channel:'msedge',args:['--renderer-process-limit=1']})
  try{
    const page=await browser.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true,reducedMotion:'reduce'})
    page.setDefaultTimeout(5000)
    const errors=[]
    page.on('pageerror',e=>errors.push(e.message))
    page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())})
    const load=async()=>{
      await page.goto(pathToFileURL(join(__dirname,'index.html')).href)
      await page.waitForFunction(()=>document.querySelector('#letter .og-line')?.textContent)
      for(const file of ['../../v58/library.js','../store.js','gifts.js']) {
        await page.addScriptTag({url:pathToFileURL(join(__dirname,file)).href})
      }
      await page.evaluate(()=>{
        const d=document.createElement('dialog')
        d.id='wardrobe'
        document.body.append(d)
        window.receipts=[]
        window.onDress=[]
        addEventListener('dress',e=>onDress.push(e.detail.wear))
        addEventListener('giftread',e=>receipts.push(e.detail.id))
      })
    }
    const fits=()=>page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1&&
      [...document.querySelectorAll('#wardrobe[open],.og-body,.og-rack,.og-actions,.og-designs,.og-card')].every(e=>
        e.scrollWidth<=e.clientWidth+1&&e.getBoundingClientRect().left>=-1&&e.getBoundingClientRect().right<=innerWidth+1))
    const tap=s=>page.locator(s).tap()
    const open=(id,year)=>page.evaluate(([g,y])=>Ornaments.open(g,y??undefined),[id,year])
    const state=()=>page.evaluate(()=>TownStore.state())
    const text=s=>page.locator(s).innerText()
    const slot=i=>page.locator('.og-slot').nth(i).tap()
    const close=()=>tap('.og-close')
    const shot=async(name,selector)=>{
      const dir=process.env.GIFTS_PROOF
      if(!dir)return
      await page.evaluate(()=>document.fonts.ready)
      const target=selector?page.locator(selector):page
      await target.screenshot({path:join(dir,name+'.png'),animations:'disabled'})
    }
    await load()
    await shot('items390')
    await shot('invite390','#invite')
    await shot('letter390','#letter')
    if(process.env.GIFTS_PROOF){
      for(const id of ['black','white','gold','jade','pink']){
        await page.selectOption('#lion',id)
        await page.waitForFunction(()=>document.querySelector('#letter .og-line')?.textContent)
        await shot('card-'+id,'#letter')
      }
      await shot('invite-pink','#invite')
      for(const name of ['to','from','nick'])await page.fill('#'+name,'东南西北春夏秋冬平安镇甲')
      await page.waitForFunction(()=>document.querySelector('#letter .og-line')?.textContent)
      await shot('card-long','#letter')
      await shot('invite-long','#invite')
    }
    const frames=await page.evaluate(paintCheck)
    assert.equal(frames,4761)
    await page.evaluate(covers)
    console.log('Three slots, '+frames+' track frames, pendants, studs, gravity, card privacy and six lions OK')
    for(const [width,height] of [[320,568],[390,844],[430,932],[844,390],[1366,768]]){
      await page.setViewportSize({width,height})
      assert.ok(await fits(),width+' proof book')
      await tap('[data-open=invite]')
      assert.ok(await page.locator('#download').evaluate(e=>e.href.startsWith('data:image/png')))
      await tap('#close')
    }
    await page.setViewportSize({width:390,height:844})
    await page.evaluate(()=>{
      const el=document.createElement('div')
      el.style.width='245px'
      document.body.append(el)
      Ornaments.picker(el,-1,i=>window.picked=i)
    })
    for(let i=0;i<8;i++){
      await page.locator('.og-designs button').nth(i).tap()
      assert.equal(await page.evaluate(()=>window.picked),i)
      assert.equal(await page.locator('.og-designs [aria-pressed=true]').count(),1)
    }
    assert.equal((await state()).gifts.length,0)
    await page.evaluate(()=>TownStore.choose('red'))
    await open()
    assert.match(await text('.og-empty'),/收到/)
    await close()
    const [one,two,three]=await page.evaluate(()=>{
      const s=TownStore, invite=s.invite()
      s.as('mei')
      const a=s.give(invite.id,{index:7,from:'花花',msg:'',sealed:true})
      s.as('xia')
      const b=s.give(invite.id,{index:7,from:'花花',msg:'早班车',sealed:true})
      const c=s.give(invite.id,{index:2,from:'<img>',msg:'一只小狮'})
      s.as('ning')
      return [a.id,b.id,c.id]
    })
    await open()
    assert.equal(await page.locator('.og-row').count(),3)
    assert.equal(await page.locator('.og-row img').count(),3)
    await page.locator('.og-search input').fill('早班车')
    assert.equal(await page.locator('.og-row').count(),0)
    await close()
    await open(two)
    await shot('locked390')
    assert.match(await text('.og-secret'),/除夕/)
    assert.ok(!(await text('#wardrobe')).includes('早班车'))
    assert.deepEqual(await page.evaluate(()=>receipts),[])
    await tap('.og-main')
    await slot(0)
    await tap('.og-actions button:first-child')
    await close()
    await open(one)
    assert.match(await text('.og-blank'),/未留/)
    assert.ok(await page.locator('.og-slot').first().isDisabled())
    await tap('.og-main')
    await close()
    assert.deepEqual((await state()).slots,[two,one,null])
    assert.deepEqual((await state()).locks,[true,false,false])
    assert.deepEqual(await page.evaluate(()=>receipts),[one])
    await open(three)
    await tap('.og-main')
    assert.deepEqual(await page.evaluate(()=>onDress.at(-1)),[7,7,2])
    await close()
    await page.evaluate(()=>TownStore.choose('pink','single'))
    await load()
    assert.deepEqual((await state()).slots,[two,one,three])
    await open(one)
    await tap('.og-main')
    await close()
    assert.deepEqual((await state()).slots,[two,null,three])
    await open(three)
    await slot(1)
    await tap('.og-main')
    await close()
    assert.deepEqual((await state()).slots,[two,three,null])
    await open(one)
    await page.evaluate(()=>TownStore.lock(1,true))
    await tap('.og-main')
    assert.match(await text('.og-error'),/最新/)
    await close()
    assert.deepEqual((await state()).slots,[two,three,null])
    await page.evaluate(()=>{
      const s=TownStore, id=s.invite().id
      s.as('mei')
      for(let i=4;i<=100;i++)s.give(id,{from:'亲友'+i,index:i%8,msg:i===100?'春'.repeat(100):'第'+i+'条'})
      s.as('ning')
    })
    await open()
    const rows=page.locator('.og-row')
    assert.equal(await rows.count(),100)
    await shot('hundred390')
    assert.equal(await rows.locator('img').evaluateAll(a=>new Set(a.map(x=>x.src)).size),8)
    const labels=await rows.allInnerTexts()
    labels.forEach((t,i)=>assert.ok(t.includes(String(100-i).padStart(3,'0'))))
    await page.locator('.og-search input').fill('#100')
    assert.equal(await rows.count(),1)
    await rows.tap()
    assert.equal((await text('.og-gift p')).length,100)
    assert.ok(await page.locator('.og-slot').nth(1).isDisabled())
    for(const [width,height] of [[320,568],[390,844],[844,390],[1366,768]]) {
      await page.setViewportSize({width,height})
      assert.ok(await fits(),width+' 100 gifts')
      if(width<=390){
        await shot('wear'+width)
        await page.locator('.og-body').evaluate(e=>e.scrollTop=e.scrollHeight)
        assert.ok(await page.locator('.og-main').evaluate(el=>{
          const r=el.getBoundingClientRect()
          return el.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))
        }))
        if(width===320)await shot('scroll320')
      }
    }
    await tap('.og-back')
    assert.equal(await rows.count(),1)
    await close()
    await page.evaluate(()=>TownStore.calendar('next'))
    assert.equal((await state()).gifts.length,0)
    await open(two,2027)
    assert.equal(await text('.og-gift p'),'早班车')
    assert.equal(await page.locator('.og-actions').count(),0)
    await close()
    const id=await page.evaluate(()=>{
      const s=TownStore
      s.choose('red')
      const card=s.invite()
      s.as('xia')
      const gift=s.give(card.id,{index:5,from:'小夏',msg:'下一届',sealed:true})
      s.as('ning')
      return gift.id
    })
    await open(id)
    assert.match(await text('.og-secret'),/除夕/)
    await close()
    await page.evaluate(()=>TownStore.calendar('nextEve'))
    await open(id)
    assert.equal(await text('.og-gift p'),'下一届')
    await close()
    await page.evaluate(()=>TownStore.as('mei'))
    await open(two,2027)
    assert.equal(await rows.count(),0)
    await close()
    assert.deepEqual(errors,[])
    console.log('Picker, same-style IDs, locks, change of lion, stale actions, 100 receipts, sealed and empty notes, archive and five viewports OK')
  } finally {await browser.close()}
}
check().catch(e=>{console.error(e);process.exitCode=1})
