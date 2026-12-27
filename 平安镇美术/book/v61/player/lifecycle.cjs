// 只驱动播放器的读片、到帧及销毁回调，不声称浏览器已实际解码。
const assert = require('node:assert/strict')
module.exports = async function lifecycle(source,Mind) {
  class Element extends EventTarget {
    style = {}
    dataset = {}
    children = []
    paused = true
    readyState = 0
    currentTime = 0
    append(el) { this.children.push(el) }
    remove() { this.removed=true }
    setAttribute() {}
    getAttribute(k) { return this[k] }
    removeAttribute(k) { delete this[k] }
    getBoundingClientRect() { return {width:1280,left:0,right:1280} }
    getContext(...args) { this.contextArgs=args; return {clearRect(){}} }
    requestVideoFrameCallback(f) { this.tick=f; return 1 }
    cancelVideoFrameCallback() { this.tick=null }
    frame(f,fps=30) { const callback=this.tick;this.tick=null;callback(0,{mediaTime:f/fps}) }
    play() { this.paused=false;return Promise.resolve() }
    pause() { this.paused=true }
    load() { this.readyState=0;this.currentTime=0 }
    ready() { this.readyState=2;this.onloadeddata() }
  }
  const host = new Element()
  const document = new Element()
  let audio
  document.createElement=tag=>tag==='audio'?(audio=new Element()):new Element()
  class Size { observe() {} disconnect() {} }
  let reduced=false, last, delta, ends=0
  const api=Object.assign(new EventTarget(),{Mind61,Daily61})
  const pen={bands(_,track,wear,dt) { last={track,wear};delta=dt }}
  const frames=new Map()
  let time=0, id=0
  function paint(gap=16,lag=0) {
    time+=gap
    const pending=[...frames.values()]
    frames.clear()
    for (const fn of pending) fn(time-lag)
  }
  new Function('window','document','ResizeObserver','Mind','matchMedia','Ornaments',
    'requestAnimationFrame','cancelAnimationFrame','performance',source)(
    api,document,Size,Mind,()=>({matches:reduced}),pen,
    fn=>{frames.set(++id,fn);return id},key=>frames.delete(key),{now:()=>time})
  const wear=[3,1,7]
  function mount(lion,mode) {
    const actor=api.LionPlayer.mount(host,{lion,mode,wear,muted:false,onEnd(){ends++}})
    const layers=host.children.at(-1).children
    const canvas=layers.at(-1)
    assert.deepEqual([canvas.width,canvas.height],[1280,720])
    assert.deepEqual(canvas.contextArgs,['2d',{willReadFrequently:true}])
    const videos=layers.slice(1,-1)
    return {actor,videos}
  }
  function gone(v) {
    assert(v.paused && v.muted && !v.src && !v.tick && !v.onended && !v.onloadeddata)
  }

  for (const mode of ['trial','still']) mount('red',mode).actor.destroy()

  // 先模拟没有回正片的设备，验证不会在歪头、闭眼时硬切。
  const films=global.LionFilms
  global.LionFilms={...films,has:(lion,key)=>Object.hasOwn(Library,key) || ['intro','greet'].includes(key)}
  const tested=[]
  const start=v=>{
    v.ready()
    v.readyState=4
    v.frame(0)
    for(let i=0;i<6;i++)paint()
    assert(!v.paused)
  }
  for(const lion of Object.keys(Family)){
    const first=mount(lion,'trial')
    const plan=new Mind61(lion,'A')
    plan.trial()
    assert.equal(first.videos[0].src,LionFilms.get(lion,plan.choose()).src)
    first.actor.destroy()
    const {actor,videos:[a,b]}=mount(lion,'home')
    assert.equal(a.src,LionFilms.get(lion,'intro').src)
    assert(!b.src)
    start(a)
    a.frame(64)
    assert(!b.src)
    a.frame(65)
    assert(b.src)
    b.ready()
    a.frame(84)
    assert(!a.paused && b.paused)
    a.frame(85)
    assert(b.paused,'仅有首帧时仍要等合成')
    paint()
    const key=host.dataset.clip
    const clip=LionFilms.get(lion,key)
    assert.equal(clip.from,'stand')
    assert.equal(b.src,clip.src)
    assert(a.paused && !b.paused)
    assert.deepEqual(last,{track:clip.track[0][4],wear})
    tested.push(lion+'→'+key)
    actor.destroy()
    gone(a)
    gone(b)
    const fallback=mount(lion,'home')
    fallback.videos[0].onerror()
    assert.equal(fallback.videos[0].src,LionFilms.get(lion,'idle').src)
    start(fallback.videos[0])
    fallback.videos[0].frame(106)
    fallback.actor.react('tap')
    fallback.videos[1].ready()
    fallback.videos[0].frame(215)
    assert.equal(host.dataset.clip,'idle')
    fallback.videos[0].frame(229)
    paint()
    assert.equal(host.dataset.clip,'tap')
    fallback.actor.destroy()
    const {actor:perform,videos:[v]}=mount(lion,'greet')
    start(v)
    const show=LionFilms.get(lion,'greet')
    assert.equal(v.src,show.src)
    const endLine=show.endLine??show.catch+25
    for(const f of [show.appear-1,show.appear,show.catch-1,show.catch,show.catch+1,
      endLine-1,endLine,endLine+1,show.drop,show.open].filter(Number.isInteger)){
      v.frame(f)
      assert.deepEqual(last,{track:show.track[f][4],wear})
      assert.equal(host.dataset.line,f>=show.appear&&f<=endLine?'on':undefined)
    }
    v.onended()
    v.onended()
    assert.equal(ends,1)
    ends=0
    assert.equal(+host.dataset.frame,show.n-1)
    perform.destroy()
    if(Number.isInteger(show.appear)){
      const skip=mount(lion,'greet')
      start(skip.videos[0])
      skip.videos[0].frame(show.catch)
      assert.equal(host.dataset.line,'on')
      skip.actor.destroy()
      assert(!('line' in host.dataset))
    }
  }

  // 390 宽小院首次转至侧面时，两侧透明边仍各在裁口外一像素。
  const choose=Mind61.prototype.choose
  Mind61.prototype.choose=function() {return this.steps?'right':'meet'}
  host.parentElement={getBoundingClientRect:()=>({left:0,right:390,width:390})}
  const turn=mount('black','trial')
  const [face,side]=turn.videos
  start(face)
  face.frame(38)
  side.ready()
  side.readyState=4
  face.frame(49)
  assert(!face.paused && side.paused && host.dataset.clip==='meet','预读不得提早交接')
  face.frame(50)
  assert.equal(host.dataset.clip,'right')
  assert(face.paused && side.paused && frames.size===1,'已缓冲也先合成首姿，不能抢播')
  assert.equal(+host.dataset.frame,0)
  assert.deepEqual(last,{track:LionFilms.get('black','right').track[0][4],wear})
  paint()
  assert(!side.paused)
  side.frame(1)
  assert.equal(+host.dataset.frame,1)
  side.frame(36)
  const scale=Number(host.children.at(-1).style.transform.match(/scale\(([^)]+)\)/)[1])
  assert.equal(1280*scale,392)
  turn.actor.destroy()
  delete host.parentElement

  // 固定 choose 的第一段，从真实 idle 播放到 meet，再测试正面歪头时的请求。
  Mind61.prototype.choose=function(...args) {
    if(!this.nextTouch && this.steps<=2) return this.steps===1?'meet':'quiet'
    return choose.apply(this,args)
  }
  const front=mount('red','home')
  const [still,meet]=front.videos
  start(still)
  still.frame(65)
  meet.ready()
  still.frame(85)
  paint()
  meet.frame(38)
  still.ready()
  meet.frame(50)
  paint()
  assert.equal(host.dataset.clip,'quiet')
  still.frame(190)
  front.actor.react('stroke')
  const old=meet.onloadeddata
  front.actor.react('stroke')
  assert.equal(meet.onloadeddata,old)
  meet.ready()
  still.frame(218)
  assert.equal(host.dataset.clip,'quiet')
  still.frame(219)
  assert.equal(host.dataset.clip,'petface')
  front.actor.destroy()

  // 每个出口测试按下、取消预读意图、等待解码、展示到末格，再接最新响应。
  const cuts={idle:[44,112,138,166,194,218],quiet:[190],watch:[55,115,143],chase:[23],
    listen:[46,80,132],knead:[34,82,122],doze:[44,96,144]}
  for(const [key,points] of Object.entries(cuts))for(const cut of points){
    const name=(key==='idle'?'exit':key)+cut
    const pose=films.get('red',key).from
    const route=pose==='stand'?[key]:[pose==='down'?'settle':'meet',key]
    const ready=films.has('red',name)
    global.LionFilms={has:(l,k)=>k===name||films.has(l,k),
      get:(l,k)=>k!==name||ready?films.get(l,k):{
        n:11,src:name+'.webm',from:pose,to:pose,track:Library[key].track.slice(cut,cut+11)
      }}
    Mind61.prototype.choose=function(...args) {
      if(!this.nextTouch && this.steps<=route.length)return route[this.steps-1]
      return choose.apply(this,args)
    }
    const {actor,videos}=mount('red','home')
    let [old,pre]=videos
    start(old)
    old.frame(65)
    pre.ready()
    old.frame(85)
    paint()
    if(pose!=='stand'){
      const end=Library[route[0]].n-1
      pre.frame(end-12)
      old.ready()
      pre.frame(end)
      paint()
      ;[old,pre]=[pre,old]
    }
    assert.equal(host.dataset.clip,key)
    pre.frame(cut-6)
    actor.react('tap')
    assert.equal(old.src,LionFilms.get('red',name).src)
    pre.frame(cut)
    assert(pre.paused)
    actor.react('stroke')
    old.ready()
    paint()
    assert.equal(host.dataset.clip,name)
    pre.ready()
    old.frame(LionFilms.get('red',name).n-1)
    paint()
    assert.equal(host.dataset.clip,pose==='stand'?'pet':pose==='down'?'stroke':'petface')
    actor.destroy()
  }
  Mind61.prototype.choose=choose
  global.LionFilms=films

  // 已准备好回正片，但错过 F044，不能从后面的姿势倒接；坏片则续播至自然出口。
  if(films.has('red','exit44'))for(const missed of [45,89,'ended',null]){
    const {actor,videos:[a,b]}=mount('red','home')
    start(a)
    a.frame(38)
    actor.react('tap')
    assert.equal(b.src,films.get('red','exit44').src)
    if(missed===null){
      a.frame(44)
      assert(a.paused)
      b.onerror()
      assert(!a.paused)
    }else{
      b.ready()
      if(missed==='ended')a.onended()
      else a.frame(missed)
    }
    assert.equal(b.src,films.get('red','tap').src)
    b.ready()
    if(missed===45||missed===null)a.frame(79)
    paint()
    assert.equal(host.dataset.clip,'tap')
    actor.destroy()
  }

  const active=mount('red','home')
  const [intro,answer]=active.videos
  start(intro)
  intro.frame(45)
  active.actor.react('stroke')
  answer.ready()
  assert(!intro.paused && answer.paused)
  intro.frame(79)
  paint()
  assert.equal(host.dataset.clip,'pet')
  answer.frame(60)
  answer.seeking=true
  answer.frame(24)
  assert.equal(host.dataset.frame,24)
  answer.seeking=false
  active.actor.pause()
  assert(answer.paused)
  active.actor.play()
  assert(!answer.paused)
  const show=mount('red','greet')
  active.videos.forEach(gone)
  assert.equal(show.videos.length,1)
  const only=show.videos[0]
  only.ready()
  assert.equal(only.style.visibility,'visible')
  assert.equal(+host.dataset.frame,0)
  assert.deepEqual(last,{track:LionFilms.get('red','greet').track[0][4],wear})
  only.readyState=4
  show.actor.play()
  assert.equal(frames.size,1)
  for (let i=0;i<6;i++) paint()
  assert(only.paused)
  only.frame(0)
  paint();paint();paint()
  paint(80,64)
  assert(only.paused)
  paint(1800)
  assert(only.paused)
  show.actor.pause()
  assert.equal(frames.size,0)
  show.actor.play()
  document.hidden=true
  document.dispatchEvent(new Event('visibilitychange'))
  assert.equal(frames.size,0)
  paint(2000)
  assert(only.paused)
  document.hidden=false
  document.dispatchEvent(new Event('visibilitychange'))
  for (let i=0;i<4;i++) paint()
  assert(only.paused)
  paint()
  only.frame(48)
  assert(!only.paused && !only.muted)
  assert(!audio,'预先选声直接使用视频原声')
  show.actor.mute(true)
  assert(only.muted)
  show.actor.mute(false)
  if (api.LionVoice && only.src==='films/red/greet.webm') {
    assert(only.muted && !audio.muted && !audio.paused)
    assert.equal(audio.src,'films/red/voice.webm')
    show.actor.pause()
    assert(audio.muted && audio.paused)
    only.frame(49)
    assert.equal(+host.dataset.frame,49,'暂停前送去合成的最后一帧也要更新挂饰')
    assert.deepEqual(last.track,LionFilms.get('red','greet').track[49][4])
    assert(only.paused && !only.tick && audio.paused)
    show.actor.play()
    only.dispatchEvent(new Event('playing'))
    assert(!audio.paused)
  }
  const savedEnd=only.onended
  const loading=mount('pink','home')
  gone(only)
  if(audio)gone(audio)
  savedEnd()
  assert.equal(ends,0)
  const late=loading.videos[0].onloadeddata
  const skip=mount('pink','greet')
  skip.videos[0].readyState=3
  skip.videos[0].frame(0)
  assert.equal(skip.videos[0].style.visibility,'visible')
  const stale=[...frames.values()][0]
  skip.actor.destroy()
  assert.equal(frames.size,0)
  stale(time)
  gone(skip.videos[0])
  assert.equal(ends,0)
  // 暂停态无视频回调的设备仍能启动。有声播放被拒只静音重试一次。
  const blocked=mount('pink','greet')
  const v=blocked.videos[0], attempts=[]
  let muted=0
  host.addEventListener('lionmuted',()=>muted++)
  v.play=()=>{
    attempts.push(v.muted)
    if (!v.muted) return Promise.reject(new DOMException('blocked','NotAllowedError'))
    return Element.prototype.play.call(v)
  }
  v.ready()
  v.readyState=4
  for (let i=0;i<24;i++) paint()
  await Promise.resolve()
  assert.deepEqual(attempts,[false,true])
  assert.equal(muted,1)
  assert(!v.paused && v.muted)
  if(api.LionVoice && v.src==='films/pink/greet.webm'){
    api.navigator={userActivation:{isActive:false}}
    blocked.actor.mute(false)
    assert.equal(muted,2)
    assert(v.muted && !v.paused)
    api.navigator.userActivation.isActive=true
    blocked.actor.mute(false)
    audio.onerror()
    gone(audio)
    assert.equal(muted,3)
    assert(v.muted && !v.paused)
  }
  blocked.actor.destroy()
  gone(v)
  assert.equal(frames.size,0)
  const gift=mount('pink','gift')
  late()
  loading.videos.forEach(gone)
  const thanks=gift.videos[0]
  start(thanks)
  thanks.frame(22)
  assert.deepEqual(last.wear,[-1,1,7])
  thanks.frame(23)
  assert.deepEqual(last.wear,wear)
  thanks.onended()
  thanks.onended()
  assert.equal(ends,1)
  assert.equal(+host.dataset.frame,LionFilms.get('pink','gift').n-1)
  assert(thanks.paused)
  // 实际轨迹，模拟到帧。奇数格读新挂点，进度仍显示原片帧号。
  const tempo=__dirname+'/../tempo/tracks.js'
  if(require('node:fs').existsSync(tempo)){
    require(tempo)
    api.Tempo61=global.Tempo61
    let count=0
    for(const id of Object.keys(Family)){
      const film=films.get(id,'greet'), rows=api.Tempo61[id]
      assert.equal(rows.length,film.n*2)
      const {actor,videos:[v]}=mount(id,'greet')
      assert.equal(v.src,'tempo/'+id+'.webm')
      assert.equal(host.children.at(-1).children[0].src,film.poster)
      start(v)
      for(let i=0;i<rows.length;i++){
        if(i)v.frame(i,60)
        const f=Math.floor(i/2)
        assert.equal(+host.dataset.frame,f)
        assert.equal(+host.dataset.tick,i)
        assert.equal(last.track,rows[i][4])
        assert.equal(delta,i?1/60:0)
        assert.equal(host.dataset.line,f>=film.appear && f<=film.endLine?'on':undefined)
        count++
      }
      actor.mute(true)
      actor.mute(false)
      assert(v.muted && !audio.paused && audio.src==='films/'+id+'/voice.webm')
      const prior=ends
      v.onended()
      v.onended()
      assert.equal(ends,prior+1)
      assert.equal(+host.dataset.frame,film.n-1)
      assert.equal(+host.dataset.tick,rows.length-1)
      actor.destroy()
      gone(audio)
    }
    console.log('专场 60 帧挂饰、进度与收线',count,'格')
    api.Tempo61={...api.Tempo61,black:[]}
    for(const [id,key] of [['black','greet'],['red','gift']]){
      const normal=mount(id,key)
      assert.equal(normal.videos[0].src,films.get(id,key).src)
      assert(!('tick' in host.dataset))
      normal.actor.destroy()
    }
    delete api.Tempo61
  }
  reduced=true
  const rest=mount('red','home')
  assert(rest.videos.every(v=>!v.src))
  rest.actor.react('tap')
  rest.videos[0].ready()
  assert.equal(host.dataset.clip,'tap')
  rest.actor.destroy()
  rest.videos.forEach(gone)
  assert.deepEqual(host.dataset,{})
  console.log('短片接续',tested.join('，'),'按需预读、首姿停留、隐藏、快跳、静音重试、换人停音拆片、降动效、挂礼时点通过')
}
