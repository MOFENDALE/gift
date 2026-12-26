// 只驱动播放器的读片、到帧及销毁回调，不声称浏览器已实际解码。
const assert = require('node:assert/strict')
module.exports = function lifecycle(source,Mind) {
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
    getContext() { return {clearRect(){}} }
    requestVideoFrameCallback(f) { this.tick=f; return 1 }
    cancelVideoFrameCallback() { this.tick=null }
    frame(f) { const callback=this.tick;this.tick=null;callback(0,{mediaTime:f/30}) }
    play() { this.paused=false;return Promise.resolve() }
    pause() { this.paused=true }
    load() { this.readyState=0;this.currentTime=0 }
    ready() { this.readyState=2;this.onloadeddata() }
  }
  const host = new Element()
  const document = new Element()
  document.createElement=()=>new Element()
  class Size { observe() {} disconnect() {} }
  let reduced=false, last, ends=0
  const api={}
  const pen={bands(_,track,wear) { last={track,wear} }}
  new Function('window','document','ResizeObserver','Mind','matchMedia','Ornaments',source)(
    api,document,Size,Mind,()=>({matches:reduced}),pen)
  const wear=[3,1,7]
  function mount(lion,mode) {
    const actor=api.LionPlayer.mount(host,{lion,mode,wear,muted:false,onEnd(){ends++}})
    const videos=host.children.at(-1).children.slice(1,-1)
    return {actor,videos}
  }
  function gone(v) {
    assert(v.paused && v.muted && !v.src && !v.tick && !v.onended && !v.onloadeddata)
  }

  const tested=[]
  for (const lion of Object.keys(Family)) {
    if (!LionFilms.has(lion,'intro')) continue
    const intro=LionFilms.get(lion,'intro')
    assert.equal(intro.n,90)
    assert.deepEqual(intro.track,LionFilms.get(lion,'idle').track.slice(0,90))
    const {actor,videos:[a,b]}=mount(lion,'home')
    assert.equal(a.src,intro.src)
    assert(!b.src)
    a.ready()
    a.frame(63)
    assert(!b.src)
    a.frame(64)
    assert(b.src)
    b.ready()
    a.frame(79)
    assert(!a.paused && b.paused)
    a.frame(80)
    const key=host.dataset.clip
    assert.equal(Library[key].from,'stand')
    assert.equal(b.src,LionFilms.get(lion,key).src)
    assert(a.paused && !b.paused)
    assert.deepEqual(last,{track:Library[key].track[0][4],wear})
    tested.push(lion+'→'+key)
    actor.destroy()
    gone(a)
    gone(b)
    const fallback=mount(lion,'home')
    fallback.videos[0].onerror()
    assert.equal(fallback.videos[0].src,LionFilms.get(lion,'idle').src)
    fallback.actor.destroy()
  }
  const active=mount('red','home')
  const [intro,answer]=active.videos
  intro.ready()
  intro.frame(44)
  active.actor.react('stroke')
  answer.ready()
  assert(!intro.paused && answer.paused)
  intro.frame(79)
  assert.equal(host.dataset.clip,'pet')
  active.actor.pause()
  assert(answer.paused)
  active.actor.play()
  assert(!answer.paused)
  const show=mount('red','greet')
  active.videos.forEach(gone)
  assert.equal(show.videos.length,1)
  const only=show.videos[0]
  only.ready()
  only.frame(48)
  assert(!only.paused && !only.muted)
  show.actor.mute(true)
  assert(only.muted)
  show.actor.mute(false)
  const savedEnd=only.onended
  const loading=mount('pink','home')
  gone(only)
  savedEnd()
  assert.equal(ends,0)
  const late=loading.videos[0].onloadeddata
  const gift=mount('pink','gift')
  late()
  loading.videos.forEach(gone)
  const thanks=gift.videos[0]
  thanks.ready()
  thanks.frame(22)
  assert.deepEqual(last.wear,[-1,1,7])
  thanks.frame(23)
  assert.deepEqual(last.wear,wear)
  thanks.onended()
  thanks.onended()
  assert.equal(ends,1)
  assert.equal(+host.dataset.frame,119)
  assert(thanks.paused)
  reduced=true
  const rest=mount('red','home')
  assert(rest.videos.every(v=>!v.src))
  rest.actor.react('tap')
  rest.videos[0].ready()
  assert.equal(host.dataset.clip,'tap')
  rest.actor.destroy()
  rest.videos.forEach(gone)
  assert.deepEqual(host.dataset,{})
  console.log('短片接续',tested.join('，'),'按需预读、旧回调、换人停音拆片、降动效、挂礼时点通过')
}
