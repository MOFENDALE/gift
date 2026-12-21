'use strict'
const $=id=>document.getElementById(id)
const all=s=>[...document.querySelectorAll(s)]
const fps=30
function mark(attr,value) {
  for(const b of all(`[data-${attr}]`)) b.setAttribute('aria-pressed',b.dataset[attr]===String(value))
}

const shots={
  idle:  [900, [41,198,353,425,471,655,710,814], '常驻中的七次眨眼与低头看爪。'],
  tap:   [75,  [35,51,54,60], '轻点后歪头，眨眼回正。'],
  pet:   [90,  [12,17,24,59,69,74,80], '按住时循环 F024–059，松手后抬眼。'],
  gift:  [120, [23,27,67,88,97,104], '这里看接礼时的神情，彩带在年信中实时绘制。'],
  chase: [162, [31,63,94,101,115,139], '从回望到扑空，留意侧转时的眉梢与眼帘。'],
  bridge:[203, [0,14,49,98,147,196], ''],
  eyes:  [0,   [], '特写已放慢一半。画内标原镜帧号，进度条按本片计帧。'],
  greet: [300, [12,113,153,169,179,211,261], '除夕 · 第一封年信'],
  return:[75, [15,36,49,60], '回家回应 · 梅扣由年信页实时叠加。', ['看梅扣','凑近','垂首','回看']],
  release:[77, Array.from({length:11},(_,i)=>i*7), '']
}
let clip
const videos=all('#reels video'), [old,latest]=videos, seek=$('seek')
let master=latest, active=[], view='both', speed=1, frame=0, running=false, tick=0
let scale=1, dx=0, dy=0
const label=f=>'F'+String(f).padStart(3,'0')

const position=()=>Math.min(master.count-1,Math.floor(master.currentTime*fps))
function display(f) {
  frame=f
  seek.value=f
  if (clip==='bridge') $('hint').textContent='回正 · 第 '+(1+Math.floor(f/7))+' / 29 组，每组 7 帧。'
  if (clip==='release') {
    const i=Math.floor(f/7)
    $('hint').textContent=`第 ${i+1} / 11 组 · 第 ${f%7+1} / 7 帧 · 从摸头 ${label(20+i*4)} 松手，接回 F069。各组独立。`
  }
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
  v.tag=v.closest('figure').querySelector('span')
  v.onloadedmetadata=()=>{
    if(!active.includes(v)||v.readyState<1)return
    const n=Math.round(v.duration*fps)
    if(!Number.isFinite(n)||!n||(v.count&&n!==v.count)) return fail(v)
    v.count=n
    if(clip==='eyes'&&n===340) stops([0,40,80,240,280],['常眨','歪头','轻抚','扑空','致谢'])
    $('reels').style.setProperty('--ratio',v.videoWidth/v.videoHeight)
    seek.max=n-1
    display(frame)
    seekTo(v)
  }
  v.onerror=()=>{if(active.includes(v))fail(v)}
})
function selectView(next) {
  halt()
  master=next==='old'?old:latest
  view=next
  active=view==='both'?videos:[master]
  mark('view',view)
  $('error').hidden=true
  $('reels').classList.toggle('both',view==='both')
  for (const v of videos) {
    const show=active.includes(v)
    const fig=v.closest('figure')
    fig.hidden=!show
    if (!show) continue
    const href=(v===old?'../v53/':'')+clip+'.mp4'
    fig.querySelector('a').href=href
    if(v.getAttribute('src')!==href) v.src=href
  }
  seek.max=Math.max(0,master.count-1)
  freeze(frame)
  setRate()
  for (const v of active) if(v.error)fail(v)
}
function stops(points,names) {
  $('stops').replaceChildren(...points.map((f,i)=>{
    const b=document.createElement('button')
    b.textContent=names?names[i]+' '+label(f):label(f)
    b.onclick=()=>freeze(f)
    return b
  }))
  $('stops').hidden=!points.length
}
function choose() {
  const key=location.hash.slice(1)
  clip=Object.hasOwn(shots,key)?key:'idle'
  const [n,points,note,names]=shots[clip]
  for (const a of all('nav a')) {
    if (a.hash==='#'+clip) a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  }
  const single=['eyes','greet','return','release'].includes(clip)
  $('screens').hidden=single
  $('hint').textContent=note
  stops(points,names)
  $('reels').style.removeProperty('--ratio')
  for (const v of videos) {
    v.count=n
    v.setAttribute('aria-label',(v===old?'V5.3 ':'V5.4 ')+document.querySelector('nav [aria-current]').textContent)
  }
  scale=1
  mark('zoom',1)
  pan(0,0)
  frame=0
  selectView(single?'new':'both')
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
  if (!$('error').hidden||active.some(v=>!v.count)) return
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
// Centre the first enlargement on the brows. Keep a fixed camera during playback.
function eyeCentre() {
  if (clip==='eyes') return [964,353]
  if (clip==='greet') return [frame<70?648:745,frame>=154&&frame<=185?368:266]
  if (clip!=='chase') return [718,clip==='pet'||clip==='release'?290:270]
  // Approximate gaze centres for the V5.3 chase, in 1280 × 720 stage coordinates.
  const points=[[0,718,270],[31,658,279],[63,530,295],[94,700,326],[101,870,217],
    [115,986,358],[139,964,342],[161,917,291]]
  const i=points.findIndex(p=>p[0]>=frame)
  if (!i) return points[0].slice(1)
  const [a,x,y]=points[i-1], [b,u,v]=points[i], t=(frame-a)/(b-a)
  return [x+t*(u-x),y+t*(v-y)]
}
for (const b of all('[data-zoom]')) b.onclick=()=>{
  const prev=scale
  scale=+b.dataset.zoom
  mark('zoom',scale)
  if (scale===1) return pan(0,0)
  if (prev!==1&&prev!==scale) return pan(dx*scale/prev,dy*scale/prev)
  const [x,y]=eyeCentre()
  pan((.5-x/1280)*scale,(.5-y/720)*scale)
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


document.onkeydown=e=>{
  if (!master.count||e.ctrlKey||e.metaKey||e.altKey) return
  if (e.key===' '&&!e.target.matches('button,a')) {
    e.preventDefault()
    $('play').click()
  }
  if (['ArrowLeft','ArrowRight'].includes(e.key)) {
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
