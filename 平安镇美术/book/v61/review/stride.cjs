// node 平安镇美术/book/v61/review/check.cjs 390 --stride
const assert=require('node:assert/strict')
const {readFileSync}=require('node:fs')
const {join}=require('node:path')
const {createHash}=require('node:crypto')
const sha=data=>createHash('sha256').update(data).digest('hex')
const original={
  red:'eca2be09decce18f6aef08355aeb97442f997a52724dca7f06b7dc9b166dd37b',
  black:'bb09fdb632ffe4013605bd0e7a0e2facc6bdc5c8a03688c40461341caf3aecd2',
  gold:'1c1e546fadca05c55e52274514fdf0837bda9e0eb17629bb1d330bc34a101d30',
  white:'7cc8a629c721741e2b4d1ab5ecca737bac033f5a893676e1b4cb9c72fca94a30',
  jade:'ef33ff969f87e76c48a884f32338de1d4718e9a6260e58d7662cd17a769087b6',
  pink:'6c6953c2cc1a42fa005035bc131b605efeae7b198595aef68ff7e31d99f551dd'
}
module.exports=async(p,{check,hit,click,select,seek,exact,partial,full,shows})=>{
  const $=s=>p.locator(s)
  const file=path=>readFileSync(join(__dirname,path))
  const frozen=file('stride/tracks.js').toString().replaceAll('\r\n','\n')
  assert.equal(sha(frozen),'08e9f7b118ce6a3b5fe01b9d797f95fdaf3306bc4722e51683991c340ffeaa3d')
  const old=JSON.parse(frozen.slice('window.Shows61='.length))
  const screen=await p.evaluate(()=>JSON.stringify(BeforeStride61))
  assert.equal(sha(screen),sha(JSON.stringify(old)),'旧窗须读取 f36ede4')
  for(const {id,n} of shows){
    assert.equal(sha(file('stride/'+id+'.webm')),original[id],id+' 原片不符 f36ede4')
    if(!partial)assert.notEqual(sha(file('../films/'+id+'/greet.webm')),original[id],id+' 新片尚未替换')
    const meta=await p.evaluate(id=>{
      const c=LionFilms.get(id,'greet')
      return [c.catch,c.drop,c.track.length,c.track!==BeforeStride61[id].track]
    },id)
    assert.deepEqual(meta,[old[id].catch,old[id].drop,n,true])
    assert.equal(n,old[id].n)
  }
  // 两稿数值相同时也要能抓出误用，按传给画笔的挂点数组引用逐帧反查。
  await p.evaluate(()=>{
    const slots=new Map()
    for(const id of Object.keys(BeforeStride61)){
      for(const [i,clip] of [BeforeStride61[id],LionFilms.get(id,'greet')].entries()){
        clip.track.forEach((row,f)=>slots.set(row[4],[i,id,f]))
      }
    }
    const bands=Ornaments.bands
    window.pinErrors=[]
    window.oldAudible=false
    window.flash=[]
    window.liveSeeks=[]
    window.steady=[]
    const previous=document.querySelector('#previous video')
    const scrub=document.querySelector('#scrub')
    for(const event of ['volumechange','playing']){
      previous.addEventListener(event,()=>{if(!previous.muted)window.oldAudible=true})
    }
    Ornaments.bands=(ctx,t,wear,dt)=>{
      const panel=ctx.canvas.closest('figure')
      const i=panel.id==='previous'?0:1
      const v=panel.querySelector('video')
      const key=[i,location.hash.split('/')[1],+v.dataset.frame]
      const pin=slots.get(t)
      if(!pin||pin.some((x,j)=>x!==key[j]))pinErrors.push({key,pin})
      ctx.canvas.pin=pin
      return bands(ctx,t,wear,dt)
    }
    for(const v of document.querySelectorAll('#frames video')){
      v.shown=[]
      v.addEventListener('seeking',()=>{
        if(!v.paused)liveSeeks.push([location.hash,v.closest('figure').id,+v.dataset.frame])
      })
      const watch=(t,m)=>{
        v.shown.push(Math.round(m.mediaTime*30))
        if(v!==previous&&!v.paused&&!previous.paused&&!v.seeking&&!previous.seeking&&
           v.shown.at(-1)>+scrub.min+15&&v.shown.at(-1)<+scrub.max-5){
          steady.push(Math.abs(v.currentTime-previous.currentTime)*30)
        }
        if(!m.mediaTime&&+document.querySelector('#scrub').min&&getComputedStyle(v.parentElement).opacity!=='0'){
          flash.push(location.hash)
        }
        v.requestVideoFrameCallback(watch)
      }
      v.requestVideoFrameCallback(watch)
    }
  })
  await select('stride')
  await exact(old.gold.catch-5)
  await click('#dress')
  const order=['gold','white','jade','pink','red','black']
  const range=()=>$('#scrub').evaluate(el=>[+el.min,+el.max])
  const pause=async()=>{
    await click('#play')
    await exact(+await $('#scrub').inputValue())
  }
  // 中途开声只读新步的独立音轨，预开声只用新步影片自带的音轨。
  await click('#play')
  await p.waitForFunction(f=>document.querySelector('#latest video').decoded>f,old.gold.catch)
  await click('#audio')
  await p.waitForFunction(()=>{
    const a=window.lastVoice,v=document.querySelector('#latest video')
    return v.muted&&a?.getAttribute('src')==='films/gold/voice.webm'&&!a.paused&&!a.muted&&
      a.readyState>=2&&Math.abs(a.currentTime-v.currentTime)<.1
  })
  await p.waitForFunction(()=>steady.length>=30)
  await pause()
  await p.waitForFunction(()=>lastVoice.paused)
  await click('#audio')
  await seek(old.gold.catch-5)
  for(const [i,id] of order.entries()){
    const clip=old[id], a=clip.catch-5, b=clip.drop+14, mid=Math.round((clip.catch+clip.drop)/2)
    if(i)await hit($('#cast button').nth(shows.findIndex(s=>s.id===id)))
    await exact(a)
    assert(p.url().endsWith('#stride/'+id))
    assert.deepEqual(await $('.lens').evaluateAll(ls=>ls.map(l=>getComputedStyle(l).opacity)),['1','1'])
    assert.deepEqual(await range(),[a,b])
    const urls=await $('#frames video').evaluateAll(vs=>vs.map(v=>[v.currentSrc,Math.round(v.duration*30)]))
    assert.deepEqual(urls,['review/stride/'+id+'.webm','films/'+id+'/greet.webm'].map(s=>[new URL(s,p.url()).href,clip.n]))
    await $('#keys').selectOption(String(mid))
    await exact(mid)
    assert.deepEqual(await $('#frames canvas').evaluateAll(cs=>cs.map(c=>c.pin)),[[0,id,mid],[1,id,mid]])
    await check('stride-'+id,true)
    await click('[data-zoom="2"]')
    await click('#next')
    await exact(mid+1)
    await click('[data-zoom="4"]')
    await click('#prev')
    await exact(mid)
    const lens=await $('.lens').evaluateAll(ls=>ls.map(l=>getComputedStyle(l).transform))
    assert.equal(lens[0],lens[1])
    assert.match(lens[0],/^matrix\(4,/)
    if(i<2)await check('paws-'+id,true)
    await click('[data-zoom="1"]')
    const rate=['1','.5','.25'][i%3]
    await click('[data-rate="'+rate+'"]')
    await seek(b-8)
    await exact(b-8)
    await $('#frames video').evaluateAll(vs=>vs.forEach(v=>v.shown=[]))
    await click('#play')
    await p.waitForFunction(([a,b,rate])=>[...document.querySelectorAll('#frames video')].every(v=>
      v.playbackRate===+rate&&v.shown.includes(b)&&v.shown.at(-1)>=a+2&&v.shown.at(-1)<b-10),[a,b,rate])
    await pause()
    for(const frames of await $('#frames video').evaluateAll(vs=>vs.map(v=>v.shown))){
      assert.equal(Math.max(...frames),b,id+' 末格')
      assert.equal(Math.min(...frames),a,id+' 起格')
    }
  }
  await $('#scope').selectOption('bow')
  await exact(old.black.catch-5)
  assert.deepEqual(await range(),[old.black.catch-5,old.black.open])
  await $('#keys').selectOption(String(old.black.drop))
  await exact(old.black.drop)
  await $('#scope').selectOption('full')
  assert.deepEqual(await range(),[0,old.black.n-1])
  await seek(346)
  await exact(346)
  await hit($('#cast button').nth(2))
  await click('[data-rate="1"]')
  await click('#audio')
  await $('#scope').selectOption('six')
  for(const id of order){
    const c=old[id]
    await p.waitForFunction(([id,f])=>location.hash==='#stride/'+id&&
      [...document.querySelectorAll('#frames video')].every(v=>!v.paused&&v.decoded>f&&v.decoded<f+60),
      [id,c.catch-5],{timeout:20000})
    assert.deepEqual(await range(),[c.catch-5,c.open])
    assert.deepEqual(await $('#frames video').evaluateAll(vs=>vs.map(v=>v.muted)),[true,false])
    assert(await p.evaluate(()=>lastVoice.paused&&!lastVoice.hasAttribute('src')))
    const marks=await p.evaluate(id=>LionFilms.get(id,'greet').keys, id)
    const available=await $('#keys option').evaluateAll(options=>options.map(o=>+o.value))
    for(const f of marks)if(f>=c.catch-5&&f<=c.open)assert(available.includes(f),id+' 漏关键帧 '+f)
    if(!full){
      await seek(c.open-6)
      await exact(c.open-6)
      await click('#play')
    }
  }
  await p.waitForFunction(()=>!ReviewFilms.playing,null,{timeout:20000})
  await exact(old.black.open)
  assert.deepEqual(await p.evaluate(()=>liveSeeks.slice(0,5)),[],'双窗顺播中不可跳帧追赶')
  const gaps=await p.evaluate(()=>steady.sort((a,b)=>a-b))
  const quantile=q=>gaps[Math.ceil(q*gaps.length)-1]
  console.log('双窗稳态时钟差，样本',gaps.length,'中位 / P95 格',quantile(.5).toFixed(2),quantile(.95).toFixed(2))
  assert(quantile(.5)<=1.25,'双窗稳态时钟差中位数超过校正起点')
  assert.equal(await p.evaluate(()=>oldAudible),false,'原步窗不可开声')
  assert.deepEqual(await p.evaluate(()=>flash),[],'切入选段时不得闪现 F000')
  await click('#audio')
  await select('turn')
  await exact(40)
  await click('#repair')
  await seek(101)
  await exact(101)
  assert.deepEqual(await p.evaluate(()=>pinErrors.slice(0,3)),[])
  await click('#detail')
  await p.waitForFunction(()=>document.querySelector('#previous video').getAttribute('src').startsWith('../v60/'))
  assert.deepEqual(await range(),[0,599])
  console.log(partial?'迎面界面预验':'迎面正式片','六场双轨、分段循环、步进、慢放、三挂、承接拜礼通过')
}
