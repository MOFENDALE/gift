// Node 默认只推演接点。--edge 运行离线页面，--touch 触控，--quick 仅看金绣、桃夭小样。
'use strict'
const assert = require('node:assert/strict')
const {readFileSync} = require('node:fs')
const {resolve} = require('node:path')
const root=resolve(__dirname,'..')
const read = name=>readFileSync(resolve(root,name),'utf8')
global.window=global
for (const src of ['family.js','../v58/library.js','../v54/tracks.js','motion/films.js']) require(resolve(root,src))
const Mind = new Function(read('../v58/mind.js')+'\nreturn Mind')()
// 只在测试进程导出闭包里的选择函数。正式脚本对产品只公开 mount。
new Function(read('player.js').replace('Object.freeze({mount})','{choose,routes,back,outfit}'))()
const {choose,routes,back,outfit} = LionPlayer
assert.deepEqual(Object.keys(routes),Object.keys(Family))
assert.deepEqual(outfit([7,0,-1]),[7,0,-1])
for (const bad of [[0,1],['0',1,2],[8,0,-1],[0,,0]]) assert.throws(()=>outfit(bad),RangeError)
const openings=new Set(), reached=new Set()
for (const [id,actions] of Object.entries(routes)) {
  openings.add(actions.stand)
  for (const [start,path] of Object.entries(actions)) {
    let pose=start
    for (const key of path.split(' ')) {
      assert.equal(Library[key].from,pose,id+' '+key)
      pose=Library[key].to
    }
  }
  for (const scene of 'ABC') {
    let seed=412
    const brain=new Mind(scene,()=>((seed=seed*16807%2147483647)/2147483647))
    brain.position='stand'
    for (let j=0;j<700;j++) {
      if (j%23===6) brain.touch(['tap','nose','stroke','surprise','gift'][j%5],j%2?'left':'right')
      const key=choose(brain,id,()=>true)
      assert.equal(Library[key].from,brain.position,id+' '+scene+' '+key)
      reached.add(key)
      brain.done(key,Library[key].n/30)
    }
  }
}
assert.equal(openings.size,6)
for (const [pose,key] of Object.entries(back)) {
  assert.equal(Library[key].from,pose)
  let k=key,depth=0
  while (k) { assert(++depth<9);k=back[Library[k].to] }
}
for (const key of Object.keys(Library)) if (key!=='probe') assert(reached.has(key),key)
console.log('六种试养开场、三景 12600 次接续，触达',reached.size,'个日常动作')

async function edge({page,open,snap,touch,quick}) {
  const click = sel=>touch?page.tap(sel):page.click(sel)
  const loaded=async(id,k)=>page.waitForFunction(([id,k])=>{
    const s=document.getElementById('stage')
    return s.dataset.lion===id && s.dataset.clip===k && Number(s.dataset.frame)>0
  },[id,k])
  async function greet(button,muted) {
    // 先于挂载监听首个实际视频帧。data-frame 在海报阶段也为 0，不能只查它。
    await page.evaluate(()=>{
      const stage=document.getElementById('stage')
      const proof=window.firstPose={}
      const observer=new MutationObserver(()=>{
        const v=stage.querySelector('video')
        if (!v || stage.dataset.clip!=='greet') return
        observer.disconnect()
        v.requestVideoFrameCallback((_,m)=>{
          proof.frame=Math.round(m.mediaTime*30)
          proof.first=performance.now()
          requestAnimationFrame(function paint(){
            if (!v.paused || !v.isConnected) return
            if (getComputedStyle(v).visibility==='visible' &&
              getComputedStyle(stage.querySelector('canvas')).visibility==='visible')
              proof.held=performance.now()
            else requestAnimationFrame(paint)
          })
        })
        v.addEventListener('play',()=>{
          proof.start=performance.now()
          proof.muted=v.muted
        },{once:true})
      })
      observer.observe(stage,{childList:true,subtree:true})
    })
    await click(button)
    await loaded('red','greet')
    const proof=await page.evaluate(()=>window.firstPose)
    assert.equal(proof.frame,0)
    assert(proof.held>=proof.first && proof.start>proof.held,JSON.stringify(proof))
    assert.equal(proof.muted,muted)
    console.log('专场 F000 到起播',Math.round(proof.start-proof.first),'ms',muted?'静音':'预选锣鼓')
  }
  await open('index.html')
  await click('[data-go="choose"]')
  for (const id of quick?['pink','red']:[...Object.keys(Family).reverse()]) {
    if (!LionFilms.has(id,'idle')) continue
    await click('[data-go="try:'+id+'"]')
    const key=routes[id].stand.split(' ')[0]
    if (!LionFilms.has(id,key)) continue
    await loaded(id,key)
    const path=await page.locator('#stage video').evaluateAll(vids=>vids.find(v=>!v.paused)?.getAttribute('src'))
    assert.equal(path,LionFilms.get(id,key).src)
    await snap('try-'+id)
  }
  await greet('[data-go=audition]',true)
  await click('#sound')
  await page.waitForFunction(()=>[...document.querySelectorAll('#stage video')].some(v=>!v.muted && !v.paused))
  await snap('greet')
  await click('#sound')
  await click('[data-go=choose]')
  await loaded('red','meet')
  await click('[data-go=adopt]')
  await click('[data-go=confirmName]')
  await loaded('red','idle')
  const r=await page.locator('#stage').boundingBox()
  const tap = touch ? (x,y)=>page.touchscreen.tap(x,y) : (x,y)=>page.mouse.click(x,y)
  await tap(r.x+r.width*.55,r.y+r.height*.44)
  await loaded('red','tap')
  await snap('tap')
  // 再用产品的真实舞台单独核对生命周期和触控，挂第二次必须清掉旧播放器。
  await page.evaluate(()=>{
    window.ends=0
    window.reactions=[]
    window.mount=(mode,lion='red')=>{
      window.actor=LionPlayer.mount(document.getElementById('stage'),{
        lion,mode,wear:[7,4,1],onEnd(){ends++},onTouch(name){reactions.push(name)}
      })
    }
    mount('home')
  })
  await loaded('red','idle')
  const x=r.x+r.width*.54,y=r.y+r.height*.4
  if(touch) {
    const session=await page.context().newCDPSession(page)
    await session.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]})
    await loaded('red','pet')
    await session.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})
    await session.detach()
  } else {
    await page.mouse.move(x,y)
    await page.mouse.down()
    await loaded('red','pet')
    await page.mouse.up()
  }
  await page.evaluate(()=>actor.pause())
  assert(await page.locator('#stage video').evaluateAll(v=>v.every(el=>el.paused)))
  assert.deepEqual(await page.evaluate(()=>reactions),[Library.pet.title])
  await snap('pet')
  await page.evaluate(()=>{ actor.play();mount('gift','pink') })
  await loaded('pink','gift')
  await page.waitForFunction(()=>Number(document.getElementById('stage').dataset.frame)>26)
  await snap('gift')
  if (quick) await page.evaluate(()=>{ document.querySelector('#stage video').currentTime=3.87 })
  await page.waitForFunction(()=>ends===1)
  assert.equal(await page.getAttribute('#stage','data-frame'),'119')
  if (!quick) {
    await page.evaluate(()=>mount('greet'))
    await page.waitForFunction(()=>ends===2,null,{timeout:30000})
    assert.equal(await page.getAttribute('#stage','data-frame'),'599')
    await page.evaluate(()=>{actor.pause();actor.play()})
    assert.equal(await page.evaluate(()=>ends),2)
    // 从真实私信切入有声专场，跳读后保留旧节点引用，检查已卸载。
    await page.evaluate(()=>{
      const s=TownStore
      s.as('ning')
      const letter=s.send({to:'mei',body:'福到小院'})
      s.as('mei')
      s.choose('pink','single')
      location.hash='receive/'+letter.id
    })
    await click('#phone[data-view=receive] #sound')
    assert.equal(await page.getAttribute('#sound','aria-pressed'),'true')
    await greet('[data-go=perform]',false)
    assert(await page.evaluate(()=>{
      window.oldShow=document.querySelector('#stage video')
      return !oldShow.paused && !oldShow.muted
    }))
    await click('#showNext')
    await page.waitForSelector('#phone[data-view=read]')
    assert(await page.evaluate(()=>oldShow.muted && oldShow.paused && !oldShow.isConnected && !oldShow.hasAttribute('src')))
    await click('#phone [data-go=start]')
    await loaded('pink','idle')
    await page.evaluate(()=>{window.oldHome=Array.from(document.querySelectorAll('#stage video'))})
    await click('[data-go=settings]')
    await click('[data-go="as:ning"]')
    await loaded('red','idle')
    assert(await page.evaluate(()=>oldHome.every(v=>v.paused && !v.isConnected && !v.hasAttribute('src'))))
  }
  await page.evaluate(()=>{
    mount('still')
    actor.dress([2,3,5])
    actor.destroy()
    actor.destroy()
  })
  assert.equal(await page.locator('#stage > *').count(),0)
  assert.equal(await page.getAttribute('#stage','data-lion'),null)
}
async function check() {
  await require('./lifecycle.cjs')(read('player.js'),Mind)
  if (process.argv.includes('--edge')) await require('./browser.cjs')('player',edge)
}
check().catch(e=>{console.error(e);process.exitCode=1})
