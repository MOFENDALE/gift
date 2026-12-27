// node 平安镇美术/book/v61/review/check.cjs 390 1366
const assert = require('node:assert/strict')
const run = require('../ui/browser.cjs')
const full = process.argv.includes('--full')
const daily = process.argv.includes('--daily')
const steps = process.argv.includes('--step')
const turn = process.argv.includes('--turn')
const stride = process.argv.includes('--stride')
const flow = process.argv.includes('--flow')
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
  if(flow)return require('./flow.cjs')(p,{check,hit,click,select,exact,partial,shows})
  if(stride)return require('./stride.cjs')(p,{check,hit,click,select,seek,exact,partial,full,shows})
  if(turn)return require('./turn.cjs')(p,{check,hit,click,select,exact,partial,shows})
  if(steps){
    // 核对每次绘屏，不等 seek 完成后才检查。挂点从两版原表反查实际所用的帧。
    await p.evaluate(()=>{
      const indices=[OldFilms,LionFilms].map(lib=>new Map(lib.get('red','greet').track.map((r,f)=>[r[4],f])))
      const bands=Ornaments.bands
      Ornaments.bands=(ctx,t,...rest)=>{
        ctx.canvas.pins=indices[ctx.canvas.closest('figure').id==='previous'?0:1].get(t)
        return bands(ctx,t,...rest)
      }
    })
    const at=async f=>{
      await exact(f)
      const tick=await $('#latest video').evaluate(v=>Math.floor(v.currentTime*30))
      assert.equal(tick,Math.min(f,shows[0].n-1),'新版定格时钟')
    }
    await click('#dress')
    await seek(201)
    await at(201)
    await p.evaluate(()=>{
      const clips=[...document.querySelectorAll('#frames figure')].map(box=>({
        v:box.querySelector('video'),label:box.querySelector('output'),canvas:box.querySelector('canvas')
      }))
      const probe=window.probe={shown:[[],[]],wrong:[],ticks:0}
      function inspect(){
        probe.ticks++
        clips.forEach(({v,label,canvas},i)=>{
          const f=v.decoded
          if(probe.shown[i].at(-1)!==f)probe.shown[i].push(f)
          const read=[+v.dataset.frame,+label.textContent.slice(1),canvas.pins]
          if(!i)read.push(+document.querySelector('#frame').textContent.slice(1))
          if(read.some(k=>k!==f))probe.wrong.push([i,f,...read])
        })
        probe.request=requestAnimationFrame(inspect)
      }
      inspect()
    })
    for(const button of ['next','next','prev','prev'])await click('#'+button)
    for(const d of [1,1,1,1,-1,-1,-1,1])await p.keyboard.press(d===1?'ArrowRight':'ArrowLeft')
    const expected=[201,202,203,202,201,202,203,204,205,204,203,202,203]
    // F203 途中也会经过，等两窗均完整走完再验顺序。
    await p.waitForFunction(n=>probe.shown.every(a=>a.length>=n),expected.length)
    await at(203)
    for(const frames of await p.evaluate(()=>probe.shown))assert.deepEqual(frames,expected)
    for(const rate of ['.25','.5']){
      await click('[data-rate="'+rate+'"]')
      await click('#play')
      await p.waitForFunction(()=>document.querySelector('#previous video').decoded>=213)
      assert.equal(await $('#latest video').evaluate(v=>v.playbackRate),+rate,'新版须保持所选速度')
      await p.evaluate(()=>{
        const clips=[...document.querySelectorAll('#frames figure')].map(box=>({
          video:box.querySelector('video'),layer:box.querySelector('canvas')
        }))
        const read=c=>c.getContext('2d').getImageData(0,0,c.width,c.height).data
        const before=clips.map(({video,layer})=>({f:video.decoded,pixels:read(layer)}))
        document.getElementById('play').click()
        // 若两窗点击时相差一拍，容许落后或超前的一窗改到主窗目标格。
        probe.frozen=()=>clips.every(({video,layer},i)=>video.decoded!==before[i].f||
          read(layer).every((x,j)=>x===before[i].pixels[j]))
      })
      await at(+await $('#scrub').inputValue())
      assert(await p.evaluate(()=>probe.frozen()),'解码暂停后挂饰不得在原帧重置')
      if(rate==='.25')await check('pause',true)
      await seek(201)
      await at(201)
    }
    // 排着的步进不应把拖动到的新位置又带回去。
    await p.evaluate(()=>{
      const next=document.getElementById('next')
      next.click();next.click();next.click()
      const bar=document.getElementById('scrub')
      bar.value=220
      bar.dispatchEvent(new Event('input'))
    })
    await at(220)
    for(const f of [448,449,450,451,449,448]){
      await seek(f)
      await at(f)
    }
    await check('step',true)
    const {ticks,wrong}=await p.evaluate(()=>{
      cancelAnimationFrame(probe.request)
      return {ticks:probe.ticks,wrong:probe.wrong}
    })
    console.log('双窗往返',expected.length,'个帧位，抽查',ticks,'次刷新，错位',wrong.length)
    assert.deepEqual(wrong.slice(0,3),[],'视频帧、帧签和挂饰须同拍')
    await click('#repair')
    for(const [i,{id,n,src}] of shows.entries()){
      if(i)await hit($('#cast button').nth(i))
      const f=[213,101,133,128,236,31][i]
      await p.waitForFunction(({id,n,src})=>{
        const a=document.querySelector('#previous video'), b=document.querySelector('#latest video')
        return a.getAttribute('src')==='audit/before/'+id+'.webm'&&b.getAttribute('src')===src&&
          [a,b].every(v=>v.readyState>=2&&Math.round(v.duration*30)===n)
      },{id,n,src})
      await $('#keys').selectOption(String(f))
      await exact(f)
      await check('repair-'+id,true)
      await click('#next')
      await exact(f+1)
      await click('#prev')
      await exact(f)
    }
    await click('#detail')
    await p.waitForFunction(()=>document.querySelector('#previous video').getAttribute('src').startsWith('../v60/'))
    assert.equal(await $('#previous b').innerText(),'V6.0')
    return
  }
  if(daily){
    await click('#dress')
    for(const [i,shot] of shows.entries()){
      if(i)await hit($('#cast button').nth(i))
      for(const key of ['tap','gift','intro','walk','passby','run','dash','pet','stroke','nuzzle']){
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
    await select('solo')
    for(const [i,shot] of shows.entries()){
      await hit($('#cast button').nth(i))
      for(const [key,f] of [['listen',51],['knead',82],['scent',31],['doze',94]]){
        await $('#film').selectOption(key)
        await p.waitForFunction(src=>document.querySelector('#latest video').getAttribute('src')===src,
          'films/'+shot.id+'/'+key+'.webm')
        await seek(f)
        await exact(f)
        assert.match(await $('#detail').getAttribute('href'),/cat\.html/)
        await check(key+'-'+shot.id,['black','white'].includes(shot.id))
      }
    }
    await select('daily')
    await p.waitForFunction(()=>document.querySelector('#stage').dataset.clip==='tap')
    await click('[data-touch=gift]')
    await p.waitForFunction(()=>{const d=document.querySelector('#stage').dataset;return d.clip==='gift'&&+d.frame>=31})
    await check('daily-pink',true)
    return
  }
  if(full)await p.evaluate(()=>{
    window.finals=[]
    const v=document.querySelector('#latest video')
    v.addEventListener('ended',()=>finals.push([v.getAttribute('src'),Math.round(v.currentTime*30),
      v.getVideoPlaybackQuality().droppedVideoFrames]),{capture:true})
  })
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
  if(full){
    const results=await p.evaluate(()=>finals)
    assert.deepEqual(results.map(r=>r.slice(0,2)),shows.map(s=>[s.src,s.n]),'六场须逐场播到片尾')
    console.log('六场原速连映，浏览器各场掉帧数',results.map(r=>r[2]).join('/'))
  }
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
run('review.html',review,stride||flow?'#compare/gold':steps||turn?'#compare/red':daily?'#compare/red/tap':'').catch(e=>{console.error(e);process.exitCode=1})
