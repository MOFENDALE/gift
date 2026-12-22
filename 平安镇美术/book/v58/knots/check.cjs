// Offline regression using isolated Edge storage and the current catalog.
const assert=require('node:assert/strict')
const fs=require('node:fs')
const os=require('node:os')
const path=require('node:path')
const {pathToFileURL}=require('node:url')
const {chromium}=require('playwright')

function art() {
  const c=document.createElement('canvas')
  c.width=350;c.height=350
  const g=c.getContext('2d',{willReadFrequently:true})
  const pixels=()=>g.getImageData(0,0,350,350).data
  const check=(test,name)=>{if(!test)throw Error(name)}
  function box() {
    const data=pixels()
    let left=350,right=0,top=350,bottom=0,count=0
    for(let i=3;i<data.length;i+=4)if(data[i]>24){
      count++
      const x=(i>>2)%350,y=Math.floor((i>>2)/350)
      left=Math.min(left,x);right=Math.max(right,x);top=Math.min(top,y);bottom=Math.max(bottom,y)
    }
    return {left,right,top,bottom,count}
  }
  const clear=()=>g.clearRect(0,0,350,350)
  const sizes=[]
  for(let i=0;i<3;i++) {
    clear();swatch(g,i)
    const r=box()
    check(r.left>0&&r.right<119&&r.top>0&&r.bottom<199&&r.count>3500,'swatch '+i)
    sizes.push(r.count)
    clear();bands(g,[null,null,[175,175,0,1,1]],[-1,-1,i],0)
    const stud=box()
    check(stud.top>140&&stud.bottom<210&&stud.count>600,'stud '+i)
  }
  check(new Set(sizes).size===3,'three different silhouettes')
  const draw=(x,y,a,t,visible=1)=>{
    clear()
    bands(g,[[x,y,a,1,visible]],[1,-1,-1],t)
  }
  draw(175,175,0,0)
  const rest=pixels()
  draw(175,175,0,1/30,0)
  check(!box().count,'hidden')
  draw(175,175,0,1/30,.3)
  const narrow=box()
  check(narrow.count>0&&narrow.right-narrow.left<24,'foreshortening')
  draw(175,175,0,0)
  for(let f=0;f<=40;f++){
    draw(175+Math.sin(f*.28)*14,175-16*Math.sin(f*Math.PI/40),f*9,1/30)
    const b=box()
    check(b.count>3200&&b.left>0&&b.right<349&&b.top>0&&b.bottom<349,'roll '+f)
  }
  const delta=()=>pixels().reduce((n,v,i)=>n+(Math.abs(v-rest[i])>30),0)
  draw(175,175,0,1/30)
  const swing=delta()
  for(let f=0;f<60;f++)draw(175,175,0,1/30)
  check(swing>1200&&delta()<swing*.1,'inertia and settling')
  draw(196,175,0,1/30)
  draw(175,175,0,0)
  check(delta()===0,'reset')
  clear();bands(g,[[100,20,0,1,1]],[-1,-1,-1],0)
  check(!box().count,'empty slot')
  check(g.globalAlpha===1&&g.getTransform().isIdentity,'context')
  return sizes
}

function catalog() {
  let total=0
  for(const [name,{track,n}] of Object.entries(window.Library)) {
    if(!n||track.length!==n)throw Error(name+' track length')
    let last=0
    for(const [i,row] of track.entries()) {
      const slots=row[4]
      if(slots.length!==3||slots.some(t=>t.length!==5||!t.every(Number.isFinite)||
        t[3]<0||t[4]<0||t[4]>1))throw Error(name+' invalid slots F'+i)
      // A head crossing frontal must not swap the only visible ribbon in one tick.
      const side=slots[0][4]-slots[1][4]
      if(Math.abs(side-last)>1.8)throw Error(name+' sudden side swap F'+i)
      last=side
      total++
    }
  }
  return [Object.keys(window.Library).length,total]
}

async function run(url) {
  const browser=await chromium.launch({channel:'msedge',headless:true})
  try{
    const page=await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,reducedMotion:'reduce'})
    const errors=[]
    page.on('pageerror',e=>errors.push(String(e)))
    page.setDefaultTimeout(5000)
    const visit=n=>page.goto(url+(n==null?'':'?count='+n))
    const tap=q=>page.locator(q).tap()
    const act=a=>tap('[data-act="'+a+'"]')
    const slot=i=>tap('[data-slot="'+i+'"]')
    const open=id=>page.evaluate(id=>Wardrobe.open(id),id)
    const outfit=()=>page.evaluate(()=>Wardrobe.wear())
    const list=page.locator('.wd-row')
    const disabled=i=>page.locator('[data-slot="'+i+'"]').isDisabled()
    const search=q=>page.locator('input').fill(q)
    const name=()=>page.locator('.wd-note h3').textContent()
    await visit()
    await page.addScriptTag({url:root+'library.js'})
    console.log('clips and slot frames',await page.evaluate(catalog))
    console.log('swatch area',await page.evaluate(art))
    await open()
    assert.deepEqual(await outfit(),[0,-1,-1])
    await slot(0);await act('lock');await act('back')
    await page.evaluate(()=>{
      window.events=[]
      for(const e of ['dress','newgift'])window.addEventListener(e,()=>events.push(e))
    })
    await act('receive')
    assert.deepEqual(await page.evaluate(()=>events),['dress','newgift'])
    assert.equal(await name(),'外婆的心意')
    assert.ok(await disabled(0))
    await act('apply')
    assert.deepEqual(await outfit(),[0,1,-1])
    await page.reload()
    assert.equal(await page.evaluate(()=>Wardrobe.count()),2)
    await open(1)
    assert.ok(await disabled(0))
    assert.equal(await page.locator('[data-act=off]').count(),0)
    await act('lock');await slot(1);await act('apply')
    assert.deepEqual(await outfit(),[1,0,-1])
    await slot(0);await act('off')
    await slot(2);await tap('[data-id="2"]');await act('apply')
    assert.deepEqual(await outfit(),[-1,0,1])
    await visit(0);await open()
    assert.deepEqual(await outfit(),[-1,-1,-1])
    await act('receive');await act('apply')
    assert.deepEqual(await outfit(),[0,-1,-1])
    await visit(100)
    for(const arg of [101,-1,'2',2.4,0]) {
      await open(arg)
      assert.equal(await list.count(),100)
    }
    await open(100)
    assert.equal(await name(),'江小禾的心意')
    await act('back')
    for(const term of ['001','100','江小禾','早班车','纳福','不存在']){
      await search(term)
      const n=await list.count()
      if(term==='不存在')assert.equal(n,0)
      else if(['早班车','纳福'].includes(term))assert.ok(n>1)
      else assert.equal(n,1)
    }
    await search('100');await list.tap();await act('apply')
    assert.equal(await list.count(),1)
    await page.reload();await open()
    await slot(0)
    assert.equal(await name(),'江小禾的心意')
    await act('back')
    for(const i of [0,1,2]){await slot(i);await act('lock');await act('back')}
    await act('receive')
    assert.equal(await page.locator('[data-act=apply]').count(),0)
    assert.equal(await page.evaluate(()=>Wardrobe.count()),101)
    await act('close')
    for(const [width,height] of [[320,568],[390,844],[844,390],[1366,768]]) {
      await page.setViewportSize({width,height})
      for(const id of [0,100,101]){
        await open(id)
        assert.ok(await page.evaluate(()=>{
          const d=document.querySelector('#wardrobe')
          const r=d.getBoundingClientRect()
          return r.top>=-1&&r.bottom<=innerHeight+1&&r.width<=innerWidth&&
            [...d.querySelectorAll('.wd-body,.wd-list,.wd-actions')].every(e=>e.scrollWidth<=e.clientWidth+1)
        }),width+' layout')
        await act('close')
      }
    }
    await page.addInitScript(()=>Object.defineProperty(window,'localStorage',{get(){throw new Error('disabled')}}))
    await visit(5);await open()
    await act('receive')
    assert.equal(await page.evaluate(()=>Wardrobe.count()),6)
    assert.equal(await page.locator('.wd-tip').count(),1)
    assert.deepEqual(errors,[])
    console.log('events, IDs, locks, swap, remove, new gifts, search, storage and viewports OK')
  } finally {await browser.close()}
}

const file=path.join(os.tmpdir(),'wardrobe-'+process.pid+'.html')
const root=pathToFileURL(path.resolve(__dirname,'..')).href+'/'
fs.writeFileSync(file,`<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><base href="${root}"><link rel="stylesheet" href="wardrobe.css"><dialog id="wardrobe"></dialog><script src="ribbons.js"></script><script src="wardrobe.js"></script>`,{flag:'wx'})
run(pathToFileURL(file).href).finally(()=>fs.unlinkSync(file)).catch(e=>{console.error(e);process.exitCode=1})
