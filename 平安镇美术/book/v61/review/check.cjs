// node 平安镇美术/book/v61/review/check.cjs 390 1366
const assert = require('node:assert/strict')
const run = require('../ui/browser.cjs')
const full = process.argv.includes('--full')
const daily = process.argv.includes('--daily')
async function review(p,{check,hit,touch,partial}){
  const $=s=>p.locator(s)
  const click=s=>hit($(s))
  const live=()=>p.waitForFunction(()=>document.querySelector('#latest video').currentTime>0)
  const select=async mode=>{
    await click('nav [href="#'+mode+'"]')
    await $('nav [aria-current][href="#'+mode+'"]').waitFor()
  }
  const seek=f=>$('#scrub').evaluate((s,f)=>{
    s.value=f
    s.dispatchEvent(new Event('input'))
  },f)
  const exact=async f=>{
    await p.waitForFunction(f=>[...document.querySelectorAll('#frames figure:not([hidden]) video')].every(v=>{
      const wanted=Math.min(f,Math.round(v.duration*30)-1)
      return v.paused&&!v.seeking&&v.decoded===wanted&&+v.dataset.frame===wanted
    }),f)
  }
  const shows=await p.evaluate(()=>Object.keys(Family).map(id=>{
    const {src,n,title,track}=LionFilms.get(id,'greet')
    return {id,src,n,title,track:track.length,old:OldFilms.get(id,'greet').src}
  }))
  assert.equal(shows.length,6)
  if(!partial)assert.equal(new Set(shows.map(s=>s.title)).size,6)
  // 不替换片源，在视频合成回调中读取浏览器实际呈现的媒体时间。
  await p.evaluate(()=>{
    const create=document.createElement.bind(document)
    document.createElement=(tag,...args)=>{
      const el=create(tag,...args)
      if(tag==='audio')window.lastVoice=el
      return el
    }
    for(const v of document.querySelectorAll('#frames video')){
      v.addEventListener('emptied',()=>v.decoded=-1)
      function observe(t,m){
        v.decoded=Math.round(m.mediaTime*30)
        v.requestVideoFrameCallback(observe)
      }
      v.requestVideoFrameCallback(observe)
    }
  })
  if(daily){
    await click('#dress')
    for(const [i,shot] of shows.entries()){
      if(i)await hit($('#cast button').nth(i))
      for(const key of ['tap','gift']){
        const info=await p.evaluate(([id,key])=>{
          const clip=LionFilms.get(id,key),old=OldFilms.get(id,key)
          return {n:clip.n,src:clip.src,old:old.src,oldN:old.n}
        },[shot.id,key])
        if(!partial)assert.notEqual(info.src,info.old,shot.id+' '+key)
        await $('#film').selectOption(key)
        await p.waitForFunction(src=>document.querySelector('#latest video').getAttribute('src')===src,info.src)
        await seek(28)
        await exact(28)
        await check(key+'-'+shot.id,key==='tap'&&['black','jade'].includes(shot.id))
        await seek(Math.max(info.n,info.oldN)-1)
        await exact(Math.max(info.n,info.oldN)-1)
      }
    }
    // 桃夭正面额镜。片长和挂点沿用旧稿，两个窗口仍须分别解出新旧影片。
    if(!partial)for(const [key,frames] of Object.entries({turn:[0],square:[62],halt:[69],watch:[32,33,55,85,86]})){
      await $('#film').selectOption(key)
      await p.waitForFunction(key=>
        document.querySelector('#latest video').currentSrc.endsWith('/v61/films/pink/'+key+'.webm') &&
        document.querySelector('#previous video').currentSrc.endsWith('/v60/films/pink/'+key+'.webm'),key)
      for(const f of frames){
        await seek(f)
        await exact(f)
        if(key==='watch'&&f===55)await check('pink-mirror',true)
      }
    }
    await select('daily')
    await p.waitForFunction(()=>document.querySelector('#stage').dataset.clip==='tap')
    await click('[data-touch=gift]')
    await p.waitForFunction(()=>{const d=document.querySelector('#stage').dataset;return d.clip==='gift'&&+d.frame>=31})
    await check('daily-pink',true)
    return
  }
  for(const [i,shot] of shows.entries()){
    if(!partial)assert.notEqual(shot.old,shot.src,'仍沿用旧场 '+shot.id)
    assert.equal(shot.track,shot.n)
    await p.waitForFunction(shot=>{
      const v=document.querySelector('#latest video')
      return v.currentSrc.endsWith('/'+shot.src.split('/').pop()) &&
        v.getAttribute('src')===shot.src&&v.currentTime>.1&&!v.paused&&v.playbackRate===1
    },shot,{timeout:35000})
    assert.equal(+await $('#scrub').getAttribute('max'),shot.n-1)
    assert.equal(await $('#cast [aria-current] strong').innerText(),await p.evaluate(id=>Family[id].name,shot.id))
    if(i===0){
      await check('all',true)
      await click('#audio')
      await p.waitForFunction(()=>{
        const v=document.querySelector('#latest video'), a=window.lastVoice
        return v.muted && a && !a.paused && !a.muted && a.currentTime>0 && a.readyState>=2 &&
          Math.abs(a.currentTime-v.currentTime)<.07
      })
    }else{
      assert(!await $('#latest video').evaluate(v=>v.muted))
      assert(await p.evaluate(()=>lastVoice.paused&&!lastVoice.hasAttribute('src')))
    }
    if(!full){
      await seek(shot.n-10)
      await exact(shot.n-10)
      await click('#play')
    }
  }
  await p.waitForFunction(()=>document.querySelector('#latest video').ended,null,{timeout:35000})
  assert.equal(await $('#scrub').inputValue(),await $('#scrub').getAttribute('max'))
  await click('#audio')
  await select('compare')
  const pink=shows.at(-1)
  await $('#previous video').waitFor()
  await seek(145)
  await exact(145)
  await click('#next')
  await exact(146)
  await click('#prev')
  await exact(145)
  await click('#dress')
  await click('[data-zoom="2"]')
  const area=await $('#latest .stage').boundingBox()
  const x=area.x+area.width/2,y=area.y+area.height/2
  if(touch){
    const session=await p.context().newCDPSession(p)
    try{
      for(const delta of [0,12,30,45]){
        await session.send('Input.dispatchTouchEvent',{type:delta?'touchMove':'touchStart',touchPoints:[{x:x+delta,y}]})
        await p.waitForTimeout(32)
      }
      await p.waitForTimeout(140)
      await session.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})
    }finally{await session.detach()}
  }else{
    await p.mouse.move(x,y)
    await p.mouse.down()
    await p.mouse.move(x+45,y,{steps:4})
    await p.mouse.up()
  }
  const transforms=await $('.lens').evaluateAll(els=>els.map(e=>new DOMMatrix(getComputedStyle(e).transform).e))
  assert(transforms[0]>10&&Math.abs(transforms[0]-transforms[1])<1,'放大联拖')
  await click('[data-zoom="4"]')
  assert.equal(await $('#latest .lens').evaluate(el=>new DOMMatrix(getComputedStyle(el).transform).a),4)
  await check('zoom',true)
  await click('[data-zoom="1"]')
  assert.equal(await $('#latest .lens').evaluate(el=>getComputedStyle(el).transform),'none')
  await seek(pink.n-1)
  await exact(pink.n-1)
  await check('pair',true)
  await seek(+await $('#scrub').getAttribute('max'))
  await exact(+await $('#scrub').getAttribute('max'))
  for(const rate of ['.25','.5','1']){
    await click('[data-rate="'+rate+'"]')
    await click('#replay')
    await p.waitForFunction(()=>[...document.querySelectorAll('#frames video')].every(v=>!v.paused&&v.currentTime>.22&&v.currentTime<2))
    const times=await $('#frames video').evaluateAll(vs=>vs.map(v=>[v.currentTime,v.playbackRate]))
    assert(times.every(t=>t[1]===+rate))
    assert(Math.abs(times[0][0]-times[1][0])<.15)
    await click('#audio')
    await p.waitForFunction(rate=>{
      const v=document.querySelector('#latest video'), a=window.lastVoice
      return v.muted && !a.paused && !a.muted && a.playbackRate===rate &&
        a.readyState>=2 && Math.abs(a.currentTime-v.currentTime)<.075*rate
    },+rate)
    await click('#play')
    await exact(+await $('#scrub').inputValue())
    await p.waitForFunction(()=>lastVoice.paused)
    await click('#audio')
  }
  await $('#film').selectOption('tap')
  await seek(30)
  await exact(30)
  await click('#detail')
  await $('#previous').waitFor({state:'hidden'})
  assert.equal(await $('#film').inputValue(),'tap')
  await $('#film').selectOption('gift')
  await seek(46)
  await exact(46)
  assert(await $('#latest canvas').evaluate(c=>c.getContext('2d').getImageData(0,0,c.width,c.height).data.some(x=>x)))
  await check('three',true)
  await select('blind')
  await live()
  assert.equal(await $('#frames').evaluate(el=>getComputedStyle(el).filter),'grayscale(1)')
  assert.equal(await $('#cast img').count(),0)
  assert(await p.evaluate(()=>{
    const words=[document.body.innerText,document.title,...[...document.querySelectorAll('[aria-label],[title],[alt]')]
      .map(el=>[el.title,el.alt,el.getAttribute('aria-label')].join(''))].join(' ')
    return Object.values(Family).every(l=>![l.name,l.title,LionFilms.get(l.id,'greet').title].some(w=>words.includes(w)))
  }))
  assert(p.url().endsWith('#blind'))
  await check('blind',true)
  await click('#reveal')
  assert(await p.evaluate(()=>Object.values(Family).some(l=>document.querySelector('#headline').innerText.includes(l.name))))
  await click('#advance')
  assert.equal(await $('#reveal').innerText(),'揭晓')
  await select('daily')
  await p.waitForFunction(()=>document.querySelector('#stage').dataset.frame>1)
  assert.equal(await $('[data-touch]').count(),5)
  await click('[data-touch=gift]')
  await p.waitForFunction(()=>{const d=document.querySelector('#stage').dataset;return d.clip==='gift'&&+d.frame>=31})
  await check('daily',true)
  await click('#cast button:last-child')
  await $('#stage[data-lion=pink]').waitFor()
  if(!touch){
    await click('#phone')
    await check('compact',true)
    await click('#phone')
  }
}
run('review.html',review,daily?'#compare/red/tap':'').catch(e=>{console.error(e);process.exitCode=1})
