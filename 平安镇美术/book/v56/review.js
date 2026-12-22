'use strict'
const $=id=>document.getElementById(id)
const all=s=>[...document.querySelectorAll(s)]
const fps=30, label=f=>'F'+String(f).padStart(3,'0')
const old=$('prior'), film=$('current'), seek=$('seek')
const tests=[
  ['轻快小跑',56,118,[57,58,59,63,74,76,93,97,101,102,103,104,107]],
  ['单掌试探',224,261,[231,243,251]],
  ['腾跃落地',302,346,[312,315,322,330,332,335,339,342]],
  ['自然走近',368,454,[379,393,410,426,441]],
  ['沉身拜年',485,552,[497,505,515,522,531,542]]
]
const keys=[
  [56,'起跑'],[58,'入侧'],[98,'侧身'],[101,'回眸'],[103,'远眉'],[110,'转面'],[125,'回正'],[165,'亮相'],[202,'右转'],
  [216,'见信'],[243,'探掌'],[261,'落掌'],[302,'伏身'],[312,'蹬地'],[322,'衔信'],
  [332,'触地'],[346,'缓冲'],[397,'送来'],[464,'低头'],[478,'落信'],[483,'松口'],
  [522,'拜年'],[579,'展福']
]
let mode, master, active=[], segment=null, frame=0, running=false, tick
let restart=0, speed=1, sound=true, scale=1, track='', dx=0, dy=0
const last=599
const pos=v=>Math.min(last,Math.floor(v.currentTime*fps))
function mark(attr,value){
  for(const b of all('[data-'+attr+']')) b.setAttribute('aria-pressed',b.dataset[attr]===String(value))
}
function rates(){
  for(const v of active)v.playbackRate=speed
}
function audio(){
  const lab=mode==='lab'
  for(const v of [old,film])v.muted=!sound||lab||v!==master
  $('audio').hidden=lab
  $('mapping').textContent=lab?'绿线着地，橙线离地 · 上远下近':
    sound?(master===old?'V5.5':'V5.6')+' 原声':'静音审片'
  $('audio').setAttribute('aria-pressed',sound)
  $('audio').textContent=sound?'有声':'静音'
  $('audio').title=sound?'点击静音':'点击开声'
}
function display(f){
  frame=f
  seek.value=f
  $('frame').textContent=label(f)
  $('time').textContent=(f/fps).toFixed(2)+' / '+(last+1)/fps+' 秒'
  for(const v of active)v.tag.textContent=label(running?pos(v):f)
  $('back').disabled=!f
  $('next').disabled=f===last
  if(track) pan(0,0)
}
function halt(){
  cancelAnimationFrame(tick)
  running=false
  restart=0
  for(const v of active)v.pause()
  $('play').textContent='播放'
}
function locate(v,f){
  const inset=segment&&f===segment[1] ? .03 : .5
  if(v.readyState>0&&(f||v.currentTime))v.currentTime=f?(f+inset)/fps:0
}
function freeze(f){
  halt()
  f=Math.max(0,Math.min(last,f))
  if(segment&&(f<segment[1]||f>segment[2])) range(null)
  display(f)
  for(const v of active)locate(v,f)
}
function fail(v){
  halt()
  $('error').hidden=false
  $('error').textContent='无法播放 '+v.getAttribute('src')+'，请核对文件与片长。'
}
for(const v of [old,film]){
  v.tag=v.closest('figure').querySelector('span')
  v.onloadedmetadata=()=>{
    if(!active.includes(v)||!v.readyState)return
    if(Math.round(v.duration*fps)!==600)return fail(v)
    if(!running||frame)locate(v,frame)
    rates()
  }
  v.onerror=()=>{if(active.includes(v))fail(v)}
}
function run(v){
  v.play().catch(e=>{if(running&&active.includes(v)&&e.name!=='AbortError')fail(v)})
}
// The compositor can present the next frame before currentTime crosses the cut.
// Pause on the last submitted frame and let it keep its own exposure.
function lastFrame(now){
  if(restart)return
  for(const v of active)v.pause()
  display(segment[2])
  restart=now+1000/(fps*speed)
}
for(const v of [old,film]){
  function submitted(_,meta){
    if(v===master&&running&&segment&&!v.seeking&&Math.round(meta.mediaTime*fps)===segment[2]){
      lastFrame(meta.expectedDisplayTime)
    }
    v.requestVideoFrameCallback(submitted)
  }
  v.requestVideoFrameCallback?.(submitted)
}
function follow(now){
  if(restart){
    if(now>=restart)start(true)
    else tick=requestAnimationFrame(follow)
    return
  }
  if(!master.seeking&&master.readyState>=2){
    const f=pos(master)
    if(segment&&master.currentTime*fps>=segment[2]+.15){
      lastFrame(now)
    }else if(master.ended){
      freeze(last)
      return
    }else{
      if(active.length===2&&!old.seeking&&Math.abs(old.currentTime-master.currentTime)*fps>.85){
        old.currentTime=master.currentTime
      }
      display(f)
    }
  }
  tick=requestAnimationFrame(follow)
}
function start(replay=false){
  if(!$('error').hidden)return
  if(replay||frame===(segment?.[2]??last))freeze(segment?.[1]??0)
  else halt()
  running=true
  $('play').textContent='暂停'
  rates()
  // Seek while paused so long GOPs do not consume the first frame of a short loop.
  const deadline=performance.now()+1500
  function launch(){
    if(performance.now()<deadline&&active.some(v=>v.cold||v.seeking||v.readyState<3)){
      tick=requestAnimationFrame(launch)
      return
    }
    for(const v of active)run(v)
    tick=requestAnimationFrame(follow)
  }
  launch()
}
function range(part){
  segment=part
  $('whole').setAttribute('aria-pressed',!part)
  for(const [i,b] of all('#segments button').entries())b.setAttribute('aria-pressed',part===tests[i])
  $('hint').textContent=part?part[0]+' · 循环 '+label(part[1])+'–'+label(part[2]):'点选一段循环审看'
  const list=part?[part[1],...part[3],part[2]].map(f=>[f,keys.find(k=>k[0]===f)?.[1]]):keys
  $('markers').replaceChildren(...list.map(([f,name])=>{
    const b=document.createElement('button')
    b.textContent=(name?name+' ':'')+label(f)
    b.onclick=()=>freeze(f)
    return b
  }))
}
for(const part of tests){
  const button=document.createElement('button')
  button.textContent=part[0]
  const stamp=document.createElement('small')
  stamp.textContent=label(part[1])+'–'+label(part[2]).slice(1)
  button.append(stamp)
  button.onclick=()=>{
    range(part)
    start(true)
    if($('reels').getBoundingClientRect().top<0)$('reels').scrollIntoView({block:'start'})
  }
  $('segments').append(button)
}
function choose(view){
  halt()
  active=view==='both'?[old,film]:[view==='old'?old:film]
  master=active.at(-1)
  mark('view',view)
  $('desk').className=view
  $('error').hidden=true
  $('head').hidden=mode==='lab'
  if(mode==='lab'&&track==='head')zoom(1,'')
  audio()
  for(const v of [old,film]){
    const fig=v.closest('figure')
    fig.hidden=!active.includes(v)
    if(fig.hidden)continue
    const link=fig.querySelector('a')
    link.href=(v===old?'../v55/':'')+(mode==='lab'?'lab':'greet')+'.mp4'
    const title=(v===old?'V5.5':'V5.6')+' · '+(mode==='lab'?'去头步法':'衔福入门')
    link.textContent=title+' ↗'
    v.setAttribute('aria-label',title)
    if(v.src!==link.href){
      // Wait for the compositor, not just the decoder, on a cold file switch.
      if(v.requestVideoFrameCallback){
        v.cold=true
        v.requestVideoFrameCallback(()=>requestAnimationFrame(()=>{v.cold=false}))
      }
      v.src=link.href
    }
    if(v.error)fail(v)
  }
  range(segment)
  rates()
  freeze(frame)
  if(!track)pan(dx,dy)
}
$('whole').onclick=()=>{range(null);freeze(frame)}
$('play').onclick=()=>running?freeze(frame):start()
$('again').onclick=()=>start(true)
$('next').onclick=()=>freeze(frame+1)
$('back').onclick=()=>freeze(frame-1)
$('audio').onclick=()=>{sound=!sound;audio()}
seek.oninput=()=>freeze(seek.valueAsNumber)
for(const b of all('[data-rate]'))b.onclick=()=>{
  speed=+b.dataset.rate
  mark('rate',b.dataset.rate)
  rates()
}
for(const b of all('[data-view]'))b.onclick=()=>choose(b.dataset.view)
function route(){
  const key=location.hash.slice(1)
  if(mode&&['boards','film'].includes(key))return
  mode=key==='lab'?'lab':'compare'
  for(const a of all('nav a')){
    if(a.hash==='#'+mode)a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  }
  choose(key==='old'?'old':key==='greet'?'new':'both')
}

// Both versions share one camera. Keep the same crop to reveal shifts in contact.
const focus=[
  [0,498,500],[56,484,495],[98,642,488],[118,685,494],[148,653,502],
  [225,653,505],[243,713,477],[261,651,505],[305,685,507],[315,670,445],[322,712,395],
  [329,759,427],[335,771,490],[364,771,504],[394,700,507],[424,617,538],
  [454,583,590],[599,575,600]
]
const headPath=[
  [0,576,337],[26,557,299],[50,578,353],[66,648,321],[87,731,319],
  [98,758,309],[110,775,337],[120,740,348],[130,691,325],[150,653,369],
  [165,642,272],[190,641,321],[202,699,321],[212,743,326],[225,748,295],
  [243,751,260],[262,779,327],[302,741,369],[312,779,238],[322,831,199],
  [335,846,330],[346,824,341],[365,790,309],[394,688,313],[410,643,305],
  [425,646,294],[445,690,297],[454,704,318],[478,777,399],[495,696,293],
  [522,719,410],[553,696,270],[599,698,301]
]
function centre(){
  const pts=track==='head'?headPath:focus, f=frame
  const i=Math.max(1,pts.findIndex(p=>p[0]>=f))
  const [a,x,y]=pts[i-1], [b,u,w]=pts[i], t=(f-a)/(b-a)
  // In the 2× lab view keep both rows of contact marks until the leap takes priority.
  const floor=mode==='lab'&&scale===2 ? 520-130*Math.max(0,1-Math.abs(f-322)/12) : 0
  const cy=Math.max(floor,y+t*(w-y))
  return [(.5-(x+t*(u-x))/1280)*scale,(.5-cy/720)*scale]
}
function pan(x,y){
  const limit=t=>Math.min((scale-1)/2,Math.max((1-scale)/2,t))
  dx=limit(x);dy=limit(y)
  const [a,b]=track?centre():[0,0]
  for(const v of active){
    v.parentElement.classList.toggle('pan',scale>1)
    v.style.transform='translate('+100*limit(a+x)+'%,'+100*limit(b+y)+'%) scale('+scale+')'
  }
}
function zoom(n,key){
  const factor=n/scale
  scale=n
  track=key
  mark('zoom',scale)
  for(const id of ['feet','head'])$(id).setAttribute('aria-pressed',track===id)
  if(scale===1||factor===1||track)pan(0,0)
  else pan(dx*factor,dy*factor)
}
for(const id of ['feet','head'])$(id).onclick=()=>{
  if(track===id)zoom(1,'')
  else zoom(Math.max(2,scale),id)
}
for(const b of all('[data-zoom]'))b.onclick=()=>zoom(+b.dataset.zoom,+b.dataset.zoom>1?track:'')
for(const v of [old,film]){
  const box=v.parentElement
  box.onpointerdown=e=>{
    if(scale===1||e.button||!e.isPrimary)return
    box.setPointerCapture(e.pointerId)
    const {e:x,f:y}=new DOMMatrix(getComputedStyle(v).transform)
    box.onpointermove=m=>{
      if(m.pointerId!==e.pointerId)return
      if(track){
        $(track).setAttribute('aria-pressed',false)
        track=''
      }
      pan((x+m.clientX-e.clientX)/box.clientWidth,(y+m.clientY-e.clientY)/box.clientHeight)
    }
  }
  box.onlostpointercapture=()=>box.onpointermove=null
}
document.onkeydown=e=>{
  if(e.ctrlKey||e.metaKey||e.altKey)return
  if(e.key===' '&&!e.target.matches('button,a')){
    e.preventDefault()
    $('play').click()
  }
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
    e.preventDefault()
    freeze(frame+(e.key==='ArrowLeft'?-1:1))
  }
}
document.onvisibilitychange=()=>{if(document.hidden&&running)freeze(frame)}
$('phone').onclick=()=>{
  const compact=$('film').classList.toggle('compact')
  $('phone').setAttribute('aria-pressed',compact)
}
window.onhashchange=route
route()
