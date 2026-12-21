'use strict'
const $=id=>document.getElementById(id)
const all=s=>[...document.querySelectorAll(s)]
const fps=30, label=f=>'F'+String(f).padStart(3,'0')
const old=$('prior'), film=$('current'), seek=$('seek')
const tests=[
  ['自然走近',368,454,[379,393,410,426,441]],
  ['轻快小跑',56,118,[63,74,76,93,97,107]],
  ['单掌试探',210,265,[224,243,251,261]],
  ['转向正面',100,150,[110,125,142]],
  ['转向右侧',192,225,[202,212,216]],
  ['压低蓄势',276,305,[280,294,302]],
  ['后腿扬身',303,312,[305,309,311]],
  ['腾跃取福',308,332,[312,315,322,330,331]],
  ['落地缓冲',331,366,[332,335,339,342,346]],
  ['沉身拜年',485,552,[497,505,515,522,531,542]]
]
const keys=[
  [12,'循声'],[36,'认人'],[75,'出狮'],[125,'回正'],[151,'沉肩'],[165,'亮相'],
  [216,'见信'],[243,'探掌'],[261,'落掌'],[302,'伏身'],[312,'蹬地'],[322,'衔信'],
  [332,'触地'],[346,'缓冲'],[397,'送来'],[478,'放信'],[522,'拜年'],[579,'展福']
]
const oldKeys=[[18,'抬头'],[45,'迈步'],[112,'站定'],[134,'亮首'],[169,'低拜'],[198,'仰头'],[217,'闭笑'],[299,'静候']]
let mode, master, active=[], segment=null, frame=0, running=false, tick, savedFrame=0
let restart=0
let ratio=false, speed=1, sound=true, scale=1, feet=false, dx=0, dy=0
const paired=()=>mode==='compare'
const end=()=>master===old?299:599
const oldFrame=f=>Math.min(299,ratio?Math.floor(f/2):f)
const target=(v,f)=>v===old&&paired()?oldFrame(f):f
const pos=v=>Math.min(v===old?299:599,Math.floor(v.currentTime*fps))
function mark(attr,value){
  for(const b of all('[data-'+attr+']')) b.setAttribute('aria-pressed',b.dataset[attr]===String(value))
}
function rates(){
  film.playbackRate=speed
  old.playbackRate=paired()&&ratio?speed/2:speed
  $('mapping').textContent=ratio?'旧片按一半速度播放，同时结束。':'旧片播到 F299 后停住，新片继续。'
}
function audio(){
  film.muted=!sound||mode==='lab'
  $('audio').hidden=master===old||mode==='lab'
  $('audio').setAttribute('aria-pressed',sound)
  $('audio').textContent=sound?'有声':'静音'
  $('audio').title=sound?'点击静音':'点击开声'
}
function display(f){
  frame=f
  seek.value=f
  $('frame').textContent=label(f)
  $('time').textContent=(f/fps).toFixed(2)+' / '+(end()+1)/fps+' 秒'
  for(const v of active)v.tag.textContent=label(running?pos(v):target(v,f))
  $('back').disabled=!f
  $('next').disabled=f===end()
  if(feet) pan(0,0)
}
function halt(){
  cancelAnimationFrame(tick)
  running=false
  restart=0
  for(const v of active)v.pause()
  $('play').textContent='播放'
}
function locate(v,f){
  const inset=segment&&f===target(v,segment[1]) ? .03 : .5
  if(v.readyState>0&&(f||v.currentTime))v.currentTime=f?(f+inset)/fps:0
}
function freeze(f){
  halt()
  f=Math.max(0,Math.min(end(),f))
  if(segment&&(f<segment[1]||f>segment[2])) range(null)
  display(f)
  for(const v of active)locate(v,target(v,f))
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
    if(Math.round(v.duration*fps)!==(v===old?300:600))return fail(v)
    if(!running||frame)locate(v,target(v,frame))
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
function submitted(now,meta){
  if(running&&segment&&!film.seeking&&Math.round(meta.mediaTime*fps)===segment[2]){
    lastFrame(meta.expectedDisplayTime)
  }
  film.requestVideoFrameCallback(submitted)
}
film.requestVideoFrameCallback?.(submitted)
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
      freeze(end())
      return
    }else{
      if(paired()&&!old.seeking){
        if(oldFrame(f)===299){
          old.pause()
          if(pos(old)!==299)locate(old,299)
        }else{
          const t=master.currentTime*(ratio ? .5 : 1)
          if(Math.abs(old.currentTime-t)*fps>.85)old.currentTime=t
          if(old.paused)run(old)
        }
      }
      display(f)
    }
  }
  tick=requestAnimationFrame(follow)
}
function start(replay=false){
  if(!$('error').hidden)return
  if(replay||frame===(segment?.[2]??end()))freeze(segment?.[1]??0)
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
    for(const v of active)if(!(paired()&&v===old&&oldFrame(frame)===299))run(v)
    tick=requestAnimationFrame(follow)
  }
  launch()
}
function range(part){
  segment=part
  $('whole').setAttribute('aria-pressed',!part)
  for(const [i,b] of all('#segments button').entries())b.setAttribute('aria-pressed',part===tests[i])
  $('hint').textContent=part?part[0]+' · 循环 '+label(part[1])+'–'+label(part[2]):'点选一段循环审看'
  const list=part?[part[1],...part[3],part[2]].map(f=>[f,keys.find(k=>k[0]===f)?.[1]]):master===old?oldKeys:keys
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
function choose(){
  const key=location.hash.slice(1)
  if(mode&&['boards','film'].includes(key))return
  halt()
  const next=['old','lab','compare'].includes(key)?key:'greet'
  // F299 can stand for the entire second half. Restore the exact new frame on return.
  if(next==='old'&&mode!=='old'){
    savedFrame=frame
    frame=oldFrame(frame)
  }
  if(mode==='old'&&next!=='old')frame=oldFrame(savedFrame)===frame?savedFrame:frame*(ratio?2:1)
  mode=next
  master=mode==='old'?old:film
  active=paired()?[old,film]:[master]
  for(const a of all('nav a')){
    if(a.hash==='#'+mode)a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  }
  $('desk').className=paired()?'both':mode
  $('sync').hidden=!paired()
  document.querySelector('aside').hidden=master===old
  $('error').hidden=true
  seek.max=end()
  audio()
  for(const v of [old,film]){
    const fig=v.closest('figure')
    fig.hidden=!active.includes(v)
    if(fig.hidden)continue
    const link=fig.querySelector('a')
    if(v===film){
      link.href=mode==='lab'?'lab.mp4':'greet.mp4'
      link.textContent=mode==='lab'?'V5.5 · 遮头 ↗　绿线着地，橙线离地':'V5.5 · 衔福入门 ↗'
      v.setAttribute('aria-label',link.textContent)
    }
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
  range(master===old?null:segment)
  rates()
  freeze(frame)
  if(!feet)pan(dx,dy)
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
for(const b of all('[data-sync]'))b.onclick=()=>{
  ratio=b.dataset.sync==='ratio'
  mark('sync',b.dataset.sync)
  rates()
  freeze(frame)
}

// Smoothed centres of the four feet in the two 1280 × 720 motion scores.
const focus=[
  [0,498,500],[56,484,495],[98,642,488],[118,685,494],[148,653,502],
  [225,653,505],[243,713,477],[261,651,505],[305,685,507],[315,670,445],[322,712,395],
  [329,759,427],[335,771,490],[364,771,504],[394,700,507],[424,617,538],
  [454,583,590],[599,575,600]
]
const previous=[[0,505,531],[45,510,524],[94,568,585],[112,575,600],[299,575,600]]
function centre(v){
  const pts=v===old?previous:focus, f=target(v,frame)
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
  for(const v of active){
    const [a,b]=feet?centre(v):[0,0]
    v.parentElement.classList.toggle('pan',scale>1)
    v.style.transform='translate('+100*limit(a+x)+'%,'+100*limit(b+y)+'%) scale('+scale+')'
  }
}
function zoom(n,track){
  const factor=n/scale
  scale=n
  feet=track
  mark('zoom',scale)
  $('feet').setAttribute('aria-pressed',feet)
  if(scale===1||factor===1||feet)pan(0,0)
  else pan(dx*factor,dy*factor)
}
$('feet').onclick=()=>zoom(feet?1:Math.max(2,scale),!feet)
for(const b of all('[data-zoom]'))b.onclick=()=>zoom(+b.dataset.zoom,feet&&+b.dataset.zoom>1)
for(const v of [old,film]){
  const box=v.parentElement
  box.onpointerdown=e=>{
    if(scale===1||e.button||!e.isPrimary)return
    box.setPointerCapture(e.pointerId)
    const {e:x,f:y}=new DOMMatrix(getComputedStyle(v).transform)
    box.onpointermove=m=>{
      if(m.pointerId!==e.pointerId)return
      feet=false
      $('feet').setAttribute('aria-pressed',false)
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
window.onhashchange=choose
choose()
