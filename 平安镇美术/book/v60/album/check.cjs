// node 平安镇美术/book/v60/album/check.cjs [--partial] [--edge] [--touch] [--quick]
'use strict'
const assert = require('node:assert/strict')
const fs = require('node:fs')
const {resolve} = require('node:path')
const root=resolve(__dirname,'..')
const file = name=>resolve(root,name)
const read = name=>fs.readFileSync(file(name),'utf8')
const partial=process.argv.includes('--partial')
global.window=global
for (const src of ['family.js','../v58/library.js','motion/films.js']) require(file(src))
const ids=Object.keys(Family), keys=Object.keys(Library)
assert.deepEqual(ids,['red','black','gold','white','jade','pink'])
assert.equal(keys.length,46)
const assets=[]
function check(path) {
  if (fs.existsSync(file(path))) {
    assert(fs.statSync(file(path)).size>0,path)
    return true
  }
  assets.push(path)
  return false
}
const html=read('album.html')
const entry=read('../../平安镇画册.html')
for (const path of ['v49/index.html','v57/index.html','v58/album.html','v60/album.html']) {
  assert.equal(entry.split('href="book/'+path+'"').length,2,path)
}
for (const x of html.matchAll(/\b(?:href|src)="([^"#]+)/g)) check(x[1])
for (const src of ['album/compare.js','album/book.js']) new Function(read(src))
const header=Buffer.alloc(24)
const present={}
for (const id of ids) {
  const art=Family[id].art
  check(Family[id].thumb)
  if (check(art)) {
    const f=fs.openSync(file(art),'r')
    try {fs.readSync(f,header,0,24,0)} finally {fs.closeSync(f)}
    assert.equal(header.toString('ascii',1,4),'PNG')
    assert.deepEqual([header.readUInt32BE(16),header.readUInt32BE(20)],[2048,2048],art)
  }
  check('art/'+id+'-turn.jpg')
  present[id]=0
  for (const key of [...keys,'greet']) {
    if (!LionFilms.has(id,key)) continue
    const c=LionFilms.get(id,key)
    assert.equal(c.track.length,c.n)
    if (key!=='greet') assert.equal(c.n,Library[key].n,key)
    if (id!=='red') assert.equal(c.src,'films/'+id+'/'+key+'.webm')
    assert(fs.existsSync(file(c.src)),c.src)
    if (c.poster) assert(fs.existsSync(file(c.poster)),c.poster)
    for (const row of c.track) {
      assert.equal(row[4].length,3)
      assert(row[4].every(t=>t.length===5 && t.every(Number.isFinite)),key)
    }
    present[id]++
  }
}
assert.equal(present.red,47)
assert(LionFilms.has('pink','tap'))
console.log('按 Family 顺序，已登记片段数',Object.values(present).join('/'))
if (assets.length) console.log('待入册',assets.join('，'))
if (!partial) {
  assert.deepEqual(assets,[])
  for (const id of ids) assert.equal(present[id],47,id)
}

async function edge({page,open,snap,touch,quick}) {
  const click = sel=>touch?page.tap(sel):page.click(sel)
  const fits = async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
  const loaded = async()=>page.waitForFunction(()=>[...document.querySelectorAll('#screens video[src]')]
    .every(v=>v.readyState>=2 && !v.seeking && !v.error))
  await open('album.html')
  await page.waitForSelector('#portraits img')
  await page.waitForFunction(()=>[...document.querySelectorAll('#portraits img')].every(img=>img.complete&&img.naturalWidth))
  assert.equal(await page.locator('#portraits a').count(),6)
  assert.deepEqual(await page.locator('#portraits img').evaluateAll(imgs=>imgs.map(i=>i.getAttribute('src'))),
    ids.map(id=>Family[id].thumb))
  assert(await page.locator('.entry a[href="index.html"]').isVisible())
  assert(await page.evaluate(()=>new Set([...document.querySelectorAll('#portraits img')].map(i=>i.clientWidth)).size===1))
  await fits()
  await snap('gallery')
  if (!touch) {
    await click('#phone')
    assert.equal(await page.locator('#book').evaluate(el=>el.offsetWidth),390)
    await snap('compact')
    await click('#phone')
  }
  const examine = quick ? ['pink'] : ids
  for (const id of examine) {
    await click('#portraits a[href="#art/'+id+'"]')
    await page.waitForFunction(file=>document.querySelector('#art').getAttribute('src')===file && !document.querySelector('#art').hidden,Family[id].art)
    assert.equal(await page.getAttribute('#save','href'),Family[id].art)
    await fits()
    await click('[data-detail=eye]')
    assert.equal(await page.locator('#art').evaluate(img=>img.offsetWidth),2048)
    const pos=()=>page.locator('#window').evaluate(el=>[el.scrollLeft,el.scrollTop])
    const at=await pos()
    assert(at[0]>0 && at[1]>0)
    const r=await page.locator('#window').boundingBox()
    if (touch) {
      const session = await page.context().newCDPSession(page)
      const drag = (type,x)=>session.send('Input.dispatchTouchEvent',{type,touchPoints:x?[{x,y:r.y+100}]:[]})
      await drag('touchStart',r.x+130)
      await drag('touchMove',r.x+70)
      await drag('touchEnd')
      await session.detach()
    } else {
      await page.mouse.move(r.x+130,r.y+100)
      await page.mouse.down()
      await page.mouse.move(r.x+70,r.y+100,{steps:5})
      await page.mouse.up()
    }
    assert((await pos())[0]>at[0])
    await click('#fit')
    if (id==='pink') {
      await snap('portrait')
      assert((await page.getAttribute('#save','download')).endsWith('.png'))
    }
    if (fs.existsSync(file('art/'+id+'-turn.jpg'))) {
      await click('[data-kind=turn]')
      await page.waitForFunction(id=>document.querySelector('#art').src.endsWith('/'+id+'-turn.jpg') && !document.querySelector('#art').hidden,id)
      if (id==='pink') await snap('four')
    }
    await click('nav [href="#gallery"]')
  }
  await click('nav [href="#compare"]')
  await page.waitForSelector('#screens video[src]')
  await loaded()
  const srcs=()=>page.locator('#screens video').evaluateAll(v=>v.map(el=>el.getAttribute('src')))
  assert.deepEqual(await srcs(),['red','pink'].map(id=>LionFilms.get(id,'tap').src))
  assert.equal(await page.locator('#action option').count(),keys.length)
  await fits()
  await snap('compare')
  await click('#dress')
  await click('#next')
  await loaded()
  // 实际呈现帧，独立于按钮读数和播放器自己的时钟。
  const step = async (selector,f) => {
    await page.evaluate(()=>{
      window.framesSeen=[null,null]
      document.querySelectorAll('#screens video').forEach((v,i)=>v.requestVideoFrameCallback((_,m)=>{window.framesSeen[i]=Math.round(m.mediaTime*30)}))
    })
    await click(selector)
    await page.waitForFunction(f=>window.framesSeen.every(n=>n===f),f)
  }
  await step('#next',2)
  await step('#prev',1)
  await click('[data-rate=".5"]')
  await click('#play')
  await page.waitForFunction(()=>document.querySelector('#scrub').valueAsNumber>8)
  await click('#play')
  await loaded()
  assert(await page.evaluate(()=>[...document.querySelectorAll('#screens video')].every(v=>v.paused && v.playbackRate===.5)))
  await snap('dressed')
  await click('#solo')
  assert.equal((await srcs()).length,1)
  await click('#pair')
  await page.selectOption('#action','right')
  await loaded()
  if (!quick) {
    for (const id of ids.filter(k=>LionFilms.has(k,'tap'))) {
      await page.selectOption('#action','tap')
      await page.locator('figure select').first().selectOption(id)
      await loaded()
      assert.equal((await srcs())[0],LionFilms.get(id,'tap').src)
    }
  }
  await click('nav [href="#greet"]')
  await page.waitForSelector('#audio')
  await loaded()
  await click('#audio')
  await click('[data-rate="1"]')
  await click('#replay')
  await page.waitForFunction(()=>document.querySelector('#scrub').valueAsNumber>6)
  assert.equal(await page.locator('#screens video').evaluateAll(v=>v.filter(el=>!el.muted).length),1)
  await click('#audio')
  await click('#play')
  await snap('greet')
  await click('#solo')
  for (const id of quick?['red']:ids.filter(k=>LionFilms.has(k,'greet'))) {
    await page.locator('figure select').first().selectOption(id)
    await loaded()
    assert.equal((await srcs())[0],LionFilms.get(id,'greet').src)
    await page.focus('#scrub')
    await page.keyboard.press('End')
    await loaded()
    assert.equal(await page.inputValue('#scrub'),String(LionFilms.get(id,'greet').n-1))
  }
  await click('nav [href="#gallery"]')
  await page.waitForSelector('#gallery')
  assert.equal((await srcs()).length,0)
  if (touch) {
    await page.setViewportSize({width:320,height:568})
    await fits()
    await snap('narrow')
  }
}
if (process.argv.includes('--edge')) require('../player/browser.cjs')('album',edge).catch(e=>{console.error(e);process.exitCode=1})
