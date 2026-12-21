'use strict'
const $=id=>document.getElementById(id)
const all=s=>[...document.querySelectorAll(s)]
const fps=30
let mode
function mark(attr,value) {
  for(const b of all(`[data-${attr}]`)) b.setAttribute('aria-pressed',b.dataset[attr]===String(value))
}

const stage=$('stage'), cloth=$('silk'), ctx=cloth.getContext('2d')
const counts={idle:900,tap:75,pet:90,gift:120}
const clips=Object.fromEntries(all('#stage video').map(v=>[v.dataset.name,v]))
const prompt={idle:'在你身边，慢慢呼吸。',tap:'听见了，凑近一点。',pet:'舒服得眯起了眼。',gift:'一朵梅花，系一份如意。'}
let scene='idle', wearing=false, before=false, paused=false, holding=false
let motion=0, lastTime=0, seconds=0, contact=null
const bridge=clips.bridge
let back=null
const busy=()=>scene!=='idle'
const here=()=>mode==='home'&&!document.hidden
const show=text=>{$('reply').textContent=text}
function readyForGift() {
  return typeof window.drawRibbon==='function'&&Object.entries(counts).every(([k,n])=>window.LionTracks?.[k]?.length===n)
}
function controls() {
  stage.dataset.scene=scene
  stage.dataset.wearing=String(wearing&&!before)
  $('quiet').disabled=busy()||before
  $('quiet').textContent=paused?'继续':'暂停'
  $('gift').hidden=wearing
  $('worn').hidden=!wearing
  $('offer').textContent=wearing?'已挂上':scene==='gift'?'正在系上':'首条免费'
  $('compare').textContent=before?'看佩戴后':'看佩戴前'
  for(const id of ['tap','gift','reset','compare']) $(id).disabled=busy()||!!contact
  $('pet').disabled=busy()&&!holding
  $('pet').textContent=holding?'松手歇息':'按住摸头'
}

let paintedSilk=false
function overlay(name,f) {
  // Leave the transparent canvas untouched while the lion is bare.
  if (paintedSilk) ctx.clearRect(0,0,cloth.width,cloth.height)
  paintedSilk=name==='gift'||(wearing&&!before)
  if (!paintedSilk) return
  ctx.save()
  ctx.scale(cloth.width/1280,cloth.height/720)
  window.drawRibbon(ctx,name,f,seconds)
  ctx.restore()
}
function stopLive() {
  cancelAnimationFrame(motion)
  clips[scene].pause()
  lastTime=0
}
function present(v,f) {
  if (!v.classList.contains('front')) {
    for(const item of Object.values(clips)) item.classList.toggle('front',item===v)
  }
  if (+stage.dataset.frame!==f) stage.dataset.frame=f
  overlay(scene,f)
}
// Seek the paused strip at frame centres. Even a delayed callback cannot play the next group.
function returning(dt) {
  back.elapsed+=dt
  if (bridge.error||back.elapsed>450) return switchScene(back.next)
  if (bridge.seeking||bridge.readyState<2) return
  const f=back.first+back.i
  if (back.shown!==f) {
    present(bridge,f)
    back.shown=f
    if (!back.i) back.start=back.elapsed
  } else if ((back.elapsed-back.start)*fps>=(back.i+1)*1000) {
    if (back.i===6) return switchScene(back.next)
    bridge.currentTime=(back.first + ++back.i + .5)/fps
  } else if (wearing) overlay('bridge',f)
}
function liveStep(now) {
  const v=clips[scene]
  if (!here()) return
  const dt=lastTime?now-lastTime:0
  if (!v.paused||back) seconds+=dt/1000
  lastTime=now
  if (back) {
    returning(dt)
    if (back) motion=requestAnimationFrame(liveStep)
    return
  }
  // F024 and F060 share a pose. Finish the current stroke before recovering.
  if (scene==='pet'&&holding&&!v.seeking&&v.currentTime>=60/fps) v.currentTime=24/fps
  if (v.readyState>=2&&!v.seeking) {
    const clock=Math.min(counts[scene]-1,Math.floor(v.currentTime*fps))
    present(v,Math.abs(v.presented-clock)<=1?v.presented:clock)
  }
  if ((!paused&&!before)||v.seeking||v.readyState<2) motion=requestAnimationFrame(liveStep)
}
function runLive() {
  cancelAnimationFrame(motion)
  if (!here()) return
  const v=clips[scene]
  if (v.error) { problem(v);return }
  if (!back&&!paused&&!before) {
    v.play().catch(e=>{
      if (v!==clips[scene]||!here()||e.name==='AbortError') return
      if (e.name==='NotAllowedError') {
        paused=true
        controls()
        $('quiet').disabled=false
        show('轻按「继续」，唤醒小狮子。')
      } else problem(v)
    })
  }
  motion=requestAnimationFrame(liveStep)
}
function problem(v) {
  if (v===bridge&&back) return switchScene(back.next)
  stopLive()
  if (busy()) {
    holding=false
    scene='idle'
    runLive()
  } else paused=true
  controls()
  show('请检查本地的 '+v.dataset.name+'.mp4。')
}
function switchScene(next) {
  stopLive()
  before=false
  paused=false
  back=null
  scene=next
  const v=clips[next]
  if (v.currentTime) v.currentTime=0
  show(next==='pet'&&!holding?'轻轻抚过额头。':prompt[next])
  controls()
  runLive()
}
function respond(next,hold=false) {
  if (busy()||!here()||(contact&&!hold)) return
  if (next==='gift'&&!readyForGift()) {show('请检查彩带和挂点文件。');return}
  holding=hold
  const first=window.LionBridge?.starts[+stage.dataset.frame]
  if (!Number.isInteger(first)||first<0||first%7||bridge.error||bridge.readyState<1||
      first+7>Math.round(bridge.duration*fps)||!window.LionBridge.track?.[first+6]) {
    switchScene(next)
    return
  }
  stopLive()
  paused=before=false
  back={first,next,i:0,elapsed:0}
  scene='bridge'
  bridge.currentTime=(first+.5)/fps
  show(prompt[next])
  controls()
  runLive()
}
function openHome() {
  for (const [name,v] of Object.entries(clips)) {
    if (v.src) continue
    if (v===bridge) {
      if (window.LionBridge?.starts?.length===counts.idle) {
        v.preload='auto'
        v.src='bridge.mp4'
      }
      continue
    }
    v.onloadedmetadata=()=>{if (scene===name&&Math.round(v.duration*fps)!==counts[name]) problem(v)}
    v.onerror=()=>{if (scene===name) problem(v)}
    v.onended=()=>{
      if (v!==clips[scene]||!busy()) return
      if (scene==='gift') wearing=true
      holding=false
      switchScene('idle')
    }
    if (v.requestVideoFrameCallback) {
      const painted=(_,info)=>{
        v.presented=Math.round(info.mediaTime*fps)
        v.requestVideoFrameCallback(painted)
      }
      v.requestVideoFrameCallback(painted)
    }
    v.preload='auto'
    v.src=name+'.mp4'
  }
  controls()
  runLive()
}
$('quiet').onclick=()=>{
  paused=!paused
  if (paused) stopLive()
  else runLive()
  controls()
  show(paused?'停在这一刻。':prompt[scene])
}
$('compare').onclick=()=>{
  before=!before
  if (before) stopLive()
  overlay('idle',+stage.dataset.frame||0)
  if (!before) runLive()
  controls()
  show(before?'佩戴前 · 同一帧':'梅开如意，正合身。')
}
$('reset').onclick=()=>{
  wearing=false
  overlay('idle',0)
  switchScene('idle')
}
$('tap').onclick=()=>respond('tap')
$('gift').onclick=()=>respond('gift')

// The attachment gives the moving head's rigid transform. The legs stay planted.
const head=new Path2D('M507 115 Q540 122 577 133 L612 159 L661 141 Q704 83 736 81 L728 131 L774 146 Q814 107 841 88 Q881 116 876 177 Q898 201 860 257 L886 303 Q872 315 894 330 Q908 390 830 383 Q808 462 726 457 Q680 454 650 408 Q542 418 548 350 L512 313 Q502 259 556 258 L544 225 Q497 209 507 115Z')
const body=new Path2D('M366 405 Q402 323 500 333 L566 364 L655 415 L785 475 L780 509 L799 530 Q862 602 727 592 Q731 649 616 634 L578 571 Q551 610 487 592 L478 535 L430 544 Q499 637 370 632 Q314 624 350 559 L342 458Z')
function hit(e) {
  const box=stage.getBoundingClientRect()
  const x=(e.clientX-box.left)*1280/box.width,y=(e.clientY-box.top)*720/box.height
  const [ax,ay,deg]=window.LionTracks?.idle?.[+stage.dataset.frame]||[517,366,9]
  const a=(deg-9)*Math.PI/90, c=Math.cos(a), s=Math.sin(a)
  const u=517+(x-ax)*c+(y-ay)*s, w=366-(x-ax)*s+(y-ay)*c
  if (ctx.isPointInPath(head,u,w)) return 'head'
  if (ctx.isPointInPath(body,x,y)) return 'body'
}
function stroke() {
  respond('pet',true)
}
function release() {
  if (!holding) return
  holding=false
  show('慢慢抬起头。')
  controls()
}
stage.onpointerdown=e=>{
  if (e.button||!e.isPrimary||busy()||contact) return
  const part=hit(e)
  if (!part) return
  stage.setPointerCapture(e.pointerId)
  contact={id:e.pointerId,x:e.clientX,y:e.clientY,part}
  controls()
}
stage.onpointermove=e=>{
  if (!contact) {
    if (e.pointerType==='mouse') stage.style.cursor=!busy()&&hit(e)?'pointer':'default'
    return
  }
  if (contact.id!==e.pointerId||busy()) return
  if (Math.hypot(e.clientX-contact.x,e.clientY-contact.y)<8) return
  contact.moved=true
  if (contact.part==='head'&&hit(e)==='head') stroke()
}
function lift(e) {
  if (contact?.id!==e.pointerId) return
  const tap=e.type==='pointerup'&&!contact.moved&&!busy()&&hit(e)
  contact=null
  release()
  controls()
  if (tap) respond('tap')
}
stage.onpointerup=stage.onpointercancel=stage.onlostpointercapture=lift
const pet=$('pet')
pet.onpointerdown=e=>{
  if (e.button||!e.isPrimary||contact||busy()) return
  pet.setPointerCapture(e.pointerId)
  stroke()
}
pet.onpointerup=pet.onpointercancel=pet.onlostpointercapture=release
pet.onkeydown=e=>{
  if (e.key===' '||e.key==='Enter') {
    e.preventDefault()
    if (!e.repeat) stroke()
  }
}
pet.onkeyup=e=>{if (e.key===' '||e.key==='Enter')release()}
pet.onblur=release
pet.onclick=e=>{if(!e.detail&&!busy())respond('pet')}
function leaveHome() {
  contact=null
  release()
  stopLive()
}

const dialog=$('zoom'),big=$('big'),scrollBox=$('scroll'),gallery=$('plates')
let focusAt=[.5,.5]
function size(ratio) {
  big.classList.toggle('fit',!ratio)
  big.style.width = ratio ? big.naturalWidth*ratio+'px' : ''
  mark('size',ratio)
  scrollBox.scrollTo(focusAt[0]*big.width-scrollBox.clientWidth/2,focusAt[1]*big.height-scrollBox.clientHeight/2)
}
for (const btn of all('[data-size]')) btn.onclick = () => {
  if (!big.classList.contains('fit')) {
    const r=big.getBoundingClientRect(), box=scrollBox.getBoundingClientRect()
    focusAt=[(box.x+scrollBox.clientWidth/2-r.x)/r.width,(box.y+scrollBox.clientHeight/2-r.y)/r.height]
  }
  size(+btn.dataset.size)
}
$('close').onclick=()=>dialog.close()
scrollBox.onpointerdown=e=>{
  if (e.pointerType!=='mouse'||e.button) return
  const x=e.clientX+scrollBox.scrollLeft, y=e.clientY+scrollBox.scrollTop
  scrollBox.setPointerCapture(e.pointerId)
  scrollBox.onpointermove=m=>scrollBox.scrollTo(x-m.clientX,y-m.clientY)
}
scrollBox.onlostpointercapture=()=>scrollBox.onpointermove=null

function plate(src,label) {
  const el=document.createElement('figure')
  el.innerHTML=`<button class="crop" aria-label="放大${label}"><img src="${src}" alt="${label}"></button>
    <figcaption><span>${label}</span><a href="${src}" target="_blank" rel="noopener">原图 ↗</a></figcaption>`
  const img=el.querySelector('img')
  el.querySelector('button').onclick=e=>{
    if (!img.naturalWidth) return
    const r=img.getBoundingClientRect()
    focusAt=e.detail ? [(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height] : [.5,.5]
    $('caption').textContent=big.alt=label
    $('file').href=big.src=src
    dialog.showModal()
    size(1)
  }
  gallery.append(el)
}

const videos=all('#reels video'), [old,latest]=videos, seek=$('seek')
let master=latest, active=[], view='both', speed=1, frame=0, running=false, tick=0
let scale=1, dx=0, dy=0
const label=f=>'F'+String(f).padStart(3,'0')

const position=()=>Math.min(master.count-1,Math.floor(master.currentTime*fps))
function display(f) {
  frame=f
  seek.value=f
  $('frame').textContent=label(f)
  $('time').textContent=`${(f/fps).toFixed(2)} / ${(master.count/fps).toFixed(2)} 秒`
  for (const v of active) {
    const shown=running ? Math.min(v.count-1,Math.floor(v.currentTime*fps)) : f
    v.tag.textContent=label(shown)
  }
  $('stepBack').disabled=!f
  $('step').disabled=f===master.count-1
}
function halt() {
  cancelAnimationFrame(tick)
  running=false
  for (const v of active) v.pause()
  $('play').textContent='播放'
}
function freeze(f) {
  halt()
  display(Math.max(0,Math.min(master.count-1,f)))
  for (const v of active) if (v.readyState) seekTo(v)
}
function seekTo(v) {
  if (frame||v.currentTime) v.currentTime=frame?(frame+.5)/fps:0
}
function fail(v) {
  halt()
  $('error').hidden=false
  $('error').textContent='无法播放 '+v.getAttribute('src')+'，请核对文件与片长。'
}
videos.forEach(v=>{
  v.count=162
  v.tag=v.closest('figure').querySelector('span')
  v.onloadedmetadata=()=>{
    if (!active.includes(v)) return
    if (Math.round(v.duration*fps)!==v.count) fail(v)
    else seekTo(v)
  }
  v.onerror=()=>{if(active.includes(v))fail(v)}
})
function selectView(next) {
  halt()
  const target=next==='old'?old:latest
  const f=frame
  master=target
  view=next
  active=view==='both'?videos:[master]
  mark('view',view)
  $('error').hidden=true
  $('reels').classList.toggle('both',view==='both')
  for (const v of videos) {
    const show=active.includes(v)
    const fig=v.closest('figure')
    fig.hidden=!show
    if (show&&!v.src) {
      v.preload='auto'
      v.src=fig.querySelector('a').href
    }
  }
  seek.max=master.count-1
  freeze(f)
  setRate()
  for (const v of active) if(v.error)fail(v)
  const note=view==='both' ? 'V5.2 与 V5.3 同帧播放，按 ← → 逐帧对照。'
    : '30 帧 / 秒，按 ← → 逐帧，空格播放或暂停。'
  $('sync').textContent=note+'放大后可拖动。'
}
function setRate() {
  for (const v of active) v.playbackRate=speed
}
function follow() {
  if (!master.seeking&&master.ended) { freeze(master.count-1);return }
  if (!master.seeking&&master.readyState>=2) {
    display(position())
    if (active.length===2&&!old.seeking&&!old.ended) {
      const t=master.currentTime
      if (Math.abs(old.currentTime-t)*fps>1.5) old.currentTime=t
    }
  }
  tick=requestAnimationFrame(follow)
}
function start(replay=false) {
  if (!$('error').hidden) return
  if (replay||frame===master.count-1) freeze(0)
  running=true
  $('play').textContent='暂停'
  const until=performance.now()+1500
  function launch() {
    if (performance.now()<until&&active.some(v=>v.seeking||v.readyState<3)) {
      tick=requestAnimationFrame(launch)
      return
    }
    setRate()
    for(const v of active) v.play().catch(e=>{
      if (running&&active.includes(v)&&e.name!=='AbortError') fail(v)
    })
    tick=requestAnimationFrame(follow)
  }
  tick=requestAnimationFrame(launch)
}
$('play').onclick=()=>running?freeze(master.seeking?frame:position()):start()
$('again').onclick=()=>start(true)
$('step').onclick=()=>freeze(frame+1)
$('stepBack').onclick=()=>freeze(frame-1)
seek.oninput=()=>freeze(seek.valueAsNumber)
for (const b of all('[data-view]')) b.onclick=()=>selectView(b.dataset.view)
for (const b of all('[data-rate]')) b.onclick=()=>{
  speed=+b.dataset.rate
  mark('rate',b.dataset.rate)
  setRate()
}
function pan(x,y) {
  const limit=t=>Math.min((scale-1)/2,Math.max((1-scale)/2,t))
  dx=limit(x);dy=limit(y)
  for (const v of videos) {
    v.parentElement.classList.toggle('pan',scale>1)
    v.style.transform=`translate(${100*dx}%,${100*dy}%) scale(${scale})`
  }
}
for (const b of all('[data-zoom]')) b.onclick=()=>{
  scale=+b.dataset.zoom
  mark('zoom',scale)
  pan(0,0)
}
for (const box of all('.screen')) {
  box.onpointerdown=e=>{
    if (scale===1||e.button) return
    box.setPointerCapture(e.pointerId)
    const x=dx, y=dy
    box.onpointermove=m=>pan(x+(m.clientX-e.clientX)/box.clientWidth,y+(m.clientY-e.clientY)/box.clientHeight)
  }
  box.onlostpointercapture=()=>box.onpointermove=null
}

const phone=$('phone')
function fitPage() {
  phone.hidden=mode==='keys'
  $('volume').hidden=!phone.hidden
  document.querySelector('main').classList.toggle('compact',!phone.hidden&&phone.getAttribute('aria-pressed')==='true')
}
phone.onclick=()=>{
  phone.setAttribute('aria-pressed',phone.getAttribute('aria-pressed')!=='true')
  fitPage()
}

function render() {
  if (dialog.open) dialog.close()
  if (mode==='home') leaveHome()
  if (mode==='chase') halt()
  mode=['chase','keys'].includes(location.hash.slice(1))?location.hash.slice(1):'home'
  for (const a of all('nav a')) {
    if (a.hash==='#'+mode) a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  }
  fitPage()
  $('visit').hidden=mode!=='home'
  $('film').hidden=mode!=='chase'
  $('boards').hidden=mode!=='keys'
  if (mode==='home') openHome()
  if (mode==='chase') selectView(view)
  if (mode==='keys'&&!gallery.children.length) {
    plate('tail.jpg','尾巴 · 新旧对照')
    plate('keys.jpg','追尾 · 关键姿')
    plate('life.jpg','陪伴 · 祝福彩带')
  }
  window.scrollTo(0,0)
}
document.onkeydown=e=>{
  if (mode!=='chase'||e.ctrlKey||e.metaKey||e.altKey) return
  if (e.key===' '&&!e.target.matches('button,a')) {
    e.preventDefault()
    $('play').click()
  }
  if (['ArrowLeft','ArrowRight'].includes(e.key)) {
    e.preventDefault()
    freeze(frame+(e.key==='ArrowLeft'?-1:1))
  }
}
document.onvisibilitychange=()=>{
  if (mode==='home') document.hidden?leaveHome():runLive()
  if (mode==='chase'&&document.hidden&&running) freeze(frame)
}
window.onhashchange=render
render()
