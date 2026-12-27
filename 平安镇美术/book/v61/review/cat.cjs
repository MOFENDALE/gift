// node 平安镇美术/book/v61/review/cat.cjs --static  或指定 320 390 1366 实开
const assert=require('node:assert/strict')
const {readFileSync,existsSync}=require('node:fs')
const {resolve}=require('node:path')
const {createHash}=require('node:crypto')
const vm=require('node:vm')
const path=file=>resolve(__dirname,'..',file)
const read=file=>readFileSync(path(file))
const sha=data=>createHash('sha256').update(data).digest('hex')
const partial=process.argv.includes('--partial')
const fresh=['listen','knead','doze','scent']
const optional=[...fresh,'listen_cuts','knead_cuts','doze_cuts'].map(key=>'daily/'+key+'.js')
const moved=['intro','tap','gift','run','dash','walk','passby']
const ids=['red','black','gold','white','jade','pink']

function media(){
  // 直接按 HTML 顺序运行片表和两个播放器的定义，不挂载 DOM。
  const ctx=vm.createContext({})
  ctx.window=ctx
  for(const [,src] of read('review/cat.html').toString().matchAll(/<script src="([^"]+)"/g)){
    if(src==='review/cat.js')break
    if(partial&&optional.includes(src)&&!existsSync(path(src)))continue
    vm.runInContext(read(src).toString(),ctx,{filename:src})
  }
  const old=ctx.BeforeCat, live=ctx.LionFilms
  assert.deepEqual(Object.keys(ctx.Family),ids)
  assert.notEqual(old.Mind61,ctx.Mind61)
  assert.notEqual(old.LionPlayer,ctx.LionPlayer)
  assert.equal(sha(read('review/cat/mind61.js').toString().replaceAll('\r\n','\n')),
    'fee5cf5d9e00da76050eab7f99f5539d1b657fc6099258d8da0b38ec96005c80','旧窗须使用 3b6c3b9 的选路')
  const frozen=[],shared=[]
  for(const id of ids){
    const get=key=>old.LionFilms.get(id,key)
    for(const key of moved){
      const a=get(key),b=live.get(id,key)
      assert.equal(a.src,'review/cat/'+id+'/'+key+'.webm')
      assert.equal(b.src,'films/'+id+'/'+key+'.webm')
      assert.equal(a.n,b.n)
      assert.deepEqual(a.track,b.track)
      const hash=sha(read(a.src))
      frozen.push(hash)
      if(!partial)assert.notEqual(sha(read(b.src)),hash,b.src+' 尚未换新')
    }
    if(id!=='red')for(const key of ['turn','square','halt','watch',...id==='black'?['chase']:[]]){
      shared.push(sha(read(get(key).src)))
    }
    for(const key of ['pet','stroke','nuzzle']){
      assert.equal(get(key).src,ctx.OldFilms.get(id,key).src)
      assert(existsSync(path(get(key).src)),get(key).src)
      if(!partial){
        const {src}=live.get(id,key)
        assert.notEqual(src,get(key).src)
        assert(existsSync(path(src)),src)
      }
    }
    for(const key of fresh){
      assert(!old.LionFilms.has(id,key))
      if(!partial){
        assert(live.has(id,key),id+' 缺 '+key)
        const clip=live.get(id,key)
        assert(clip.title?.trim()&&existsSync(path(clip.src)),id+' 缺动作题签或影片 '+key)
      }
    }
    const trial=new ctx.Mind61(id,'A',()=>.2)
    trial.trial()
    assert.equal(trial.choose(k=>live.has(id,k)),'tap',id+' 试养先招呼')
    for(const scene of ['A','C']){
      const mind=new old.Mind61(id,scene,()=>.2)
      if(scene==='A')mind.trial()
      else mind.done('idle',86/30)
      const keys=[]
      for(let i=0;i<18;i++){
        const key=mind.choose(k=>old.LionFilms.has(id,k)),clip=get(key)
        assert.equal(clip.from,mind.position)
        assert(existsSync(path(clip.src)),clip.src)
        keys.push(key)
        mind.done(key,clip.n/30)
      }
      // 旧版曜阳与霜雪在首次入院后先走到一端，再从另一侧折回。试养还会走远再迎面过来。
      if(scene==='C'&&id==='gold')assert.equal(keys.slice(1,8).join(' '),'meet turn passby halt right walk brake')
      if(scene==='C'&&id==='white')assert.equal(keys.slice(1,8).join(' '),'meet right walk brake turn passby halt')
      assert(keys.some(k=>['walk','run','dash','passby','approach'].includes(k)),id+scene)
    }
  }
  assert.equal(sha(frozen.join('\n')),'771cb4835bb5520e8cda89e9ee0f760e5bb69bec50634c54f85e6473b4e83c3c','42 条独立旧片有变')
  assert.equal(sha(shared.join('\n')),'cc052d38ad2fc156385d9dcb4f9a07e01ae083fa6e024949bc2911999822d28d','21 条沿用片有变')
  console.log(partial?'预验':'正式','旧片 42 + 21、六款旧路及片表通过')
}

async function compare(page,{hit,check,touch}){
  const $=s=>page.locator(s)
  const click=s=>hit($(s))
  const ready=(scene,lion)=>page.waitForFunction(([s,id])=>
    document.querySelector('#book').dataset.scene===s&&
    [...document.querySelectorAll('figure:not([hidden]) .lion')].every(stage=>
      stage.dataset.lion===id&&stage.dataset.clip!=='still'&&stage.dataset.frame>0&&
      stage.closest('figure').querySelector('output').textContent.trim()),[scene,lion])
  await ready('C','red')
  await check('cat-home',true)
  await page.evaluate(()=>{
    // 记录两边真正收到的意图，不更换播放器或播放顺序。
    window.touches=[]
    for(const [i,C] of [BeforeCat.Mind61,Mind61].entries()){
      const original=C.prototype.touch
      C.prototype.touch=function(...args){touches.push([i,args[0]]);return original.apply(this,args)}
    }
  })
  await click('#restart')
  await ready('C','red')
  const stage=$('#new .lion')
  await stage.scrollIntoViewIfNeeded()
  const [x,y]=await stage.evaluate(el=>{
    const {clip,frame}=el.dataset,box=el.firstElementChild.getBoundingClientRect()
    const [x,y]=LionFilms.get('red',clip).track[+frame]
    return [box.left+x*box.width/1280,box.top+(y-70)*box.height/720]
  })
  if(touch)await page.touchscreen.tap(x,y)
  else{
    await page.mouse.move(x,y)
    await page.mouse.down()
    await page.waitForTimeout(420)
    await page.mouse.up()
  }
  await page.waitForFunction(()=>touches.length>0)
  assert.deepEqual(await page.evaluate(()=>touches),[[1,touch?'tap':'stroke']])
  await click('[data-view="new"]')
  await page.waitForFunction(()=>[...document.querySelectorAll('#old video')].every(v=>v.paused))
  await check('cat-only',true)
  await click('[data-view="old"]')
  assert(await $('#new').isHidden())
  await click('[data-view="both"]')
  await click('button[data-scene="A"]')
  for(const id of ids){
    if(id!=='red')await click('button[data-lion="'+id+'"]')
    await ready('A',id)
    assert(page.url().endsWith('#A/'+id))
    const src=await $('#old video').evaluateAll(vs=>vs.find(v=>v.style.visibility==='visible').getAttribute('src'))
    assert.equal(src,'review/cat/'+id+'/tap.webm')
    await check('cat-'+id,id==='jade')
  }
  await page.waitForFunction(()=>document.querySelector('#old .lion').dataset.clip==='meet')
  await check('cat-visit',true)
  await click('button[data-scene="C"]')
  await ready('C','pink')
  assert.equal(await $('#daily').getAttribute('href'),'review.html#daily/pink')
}

media()
if(!process.argv.includes('--static')){
  require('../ui/browser.cjs')('review/cat.html',compare).catch(e=>{console.error(e);process.exitCode=1})
}
