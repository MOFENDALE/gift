'use strict'
;(()=>{
const $=id=>document.getElementById(id)
const house=$('house'), stage=$('stage'), [one,two]=stage.querySelectorAll('video')
const canvas=stage.querySelector('canvas'),ctx=canvas.getContext('2d')
const query=new URLSearchParams(location.search),scene=query.get('scene')
const mind=new Mind(['A','B','C'].includes(scene)?scene:'C')
if(mind.scene==='A'&&query.has('tour'))
  mind.tour='turn lantern square right away back seek approach turn dash halt right run brake'.split(' ')
if(mind.scene==='C'&&query.has('nap'))
  mind.tour='sit wash up settle peek nuzzle snuggle bellyup bellyrub curlback siderub lieback yawn stretch'.split(' ')
const rooms={A:'桥畔看花灯',B:'松间听鹤鸣',C:'晴窗候你归'}
document.body.insertAdjacentHTML('beforeend',paints())
Library.intro={...Library.idle,n:90,src:'../v56/mobile/intro.webm'}
const ticks=[]
const started=performance.now()
let clip='',f=0,front=two,serial=0,plan=null,pointer=null,since=0,paused=false
let hint=0,last=0,drift=0,timer,waiting=false,queued=false
let requestedRoom=null
let wear=Wardrobe.wear(),hold=false
function room(k){
  mind.scene=k;mind.returning=false
  house.className=k
  frameRoom()
  $('world').src='../v57/'+k+'/scene.webp'
  $('mark').src='../v57/marks/'+k+'.svg'
  $('verse').textContent=rooms[k]
  for(const b of house.querySelectorAll('[data-scene]')) b.setAttribute('aria-pressed',b.dataset.scene===k)
  drawToken()
}
function drawToken(){
  const n=Wardrobe.count(),kind={A:'lamp',B:'plum',C:'bell'}[mind.scene]
  $('ward').innerHTML=plaque(mind.scene)+symbol('plum')+'心意簿 · '+n
  $('receive').innerHTML=symbol('letter')+'收一份新礼'
  $('tokens').innerHTML=''
  const per=Math.max(1,Math.ceil(n/10))
  for(let i=0;i<Math.min(10,Math.ceil(n/per));i++){
    const el=document.createElement('button')
    const id=Math.min(n,(i+1)*per)
    const edge=6+(Math.floor(i/2)%2)*11
    el.style.left=i%2?'calc('+(100-edge)+'% - 42px)':(edge-4)+'%'
    el.style.top=((mind.scene==='A'?24:20)+Math.floor(i/2)*4.2)+'%'
    el.className='solo'
    el.innerHTML=symbol(kind)
    const count=id-i*per
    if(count>1)el.insertAdjacentHTML('beforeend','<small>'+count+'</small>')
    el.ariaLabel=(count>1?'这组有'+count+'份，查看':'')+'第'+id+'份心意'
    el.onclick=()=>Wardrobe.open(id)
    $('tokens').append(el)
  }
}
function say(text,ms=3000){
  clearTimeout(hint)
  $('status').textContent=text
  hint=setTimeout(()=>$('status').textContent='',ms)
}
// Widen the courtyard framing for the pounce. Keep the floor at the same height.
function frameRoom(){
  if(clip!=='chase'||mind.scene!=='C'){
    stage.style.transform=''
    return
  }
  const u=Math.max(0,Math.min(1,f/25,(251-f)/37)),wide=u*u*(3-2*u)
  stage.style.transform='translate('+(-50-3.2*wide/1.26)+'%,-89%) scale('+(1-.20*wide/1.26)+')'
}
function draw(now){
  if(clip==='chase'||stage.style.transform)frameRoom()
  const points=Library[clip]?.track[f]?.[4]
  ctx.clearRect(0,0,1280,720)
  if(points)bands(ctx,points,wear,last?Math.min(.08,(now-last)/1000):0)
  last=now
}
function buffer(){return front===one?two:one}
function load(video,key){
  if(video.dataset.key===key)return
  video.dataset.key=key
  video.muted=true
  video.onerror=null
  video.onended=null
  video.src=Library[key].src
  video.preload='auto'
  video.load()
}
function play(key){
  clearTimeout(timer)
  const video=buffer(),id=++serial
  let forecast
  const next=Library[key]
  const requested=performance.now()
  waiting=false;queued=false
  load(video,key)
  const init=()=>{
    if(id!==serial)return
    video.onloadeddata=null
    video.playbackRate=(key==='watch'||key==='peek')?.9+Math.random()*.1:1
    video.pause()
    if(video.currentTime>0)video.currentTime=0
    const show=()=>{
      if(id!==serial)return
      video.onseeked=null
      front.pause();front.className=''
      front=video;front.className='live'
      since=performance.now()
      ticks.push({key,first:Math.round(since-requested),time:Math.round(since),scene:mind.scene,frames:0,max:0,gaps:0,miss:0})
      if(ticks.length>128)ticks.shift()
      clip=key; f=0;plan=null
      stage.dataset.clip=key;stage.dataset.frame=0
      draw(performance.now())
      const sample=ticks.at(-1)
      sample.clock=Math.round(performance.now()-started)
      sample.intervals=[]
      sample.dropped0=video.getVideoPlaybackQuality().droppedVideoFrames
      video.requestVideoFrameCallback(update)
      // Present the first transparent layer and its ornaments before starting the clock.
      let stable=0,previous=0
      function start(now){
        if(id!==serial||paused)return
        stable=now-previous<48&&video.readyState>=3?stable+1:0
        previous=now
        if(id===1&&(now-since<150||stable<4)&&now-since<2500){requestAnimationFrame(start);return}
        sample.start=Math.round(performance.now()-requested)
        video.play().catch(()=>{if(id===serial)say('再轻点一下，唤醒金绣')})
      }
      start(since)
    }
    if(video.seeking)video.onseeked=show
    else show()
  }
  function update(now,m){
    if(id!==serial)return
    const frame=Math.max(0,Math.min(next.n-1,Math.round(m.mediaTime*30)))
    const rec=ticks.at(-1)
    if(!rec.frames){rec.present=Math.round(now-requested);rec.initial=frame}
    if(frame>0&&rec.motion==null)rec.motion=Math.round(now-requested)
    if(rec.frames) {
      rec.intervals.push(Math.round(now-rec.prev))
      rec.max=Math.max(rec.max,Math.round(now-rec.prev))
      rec.gaps+=now-rec.prev>80?1:0
      rec.miss+=Math.max(0,frame-f-1)
    }
    rec.frames++;rec.prev=now;rec.dropped=video.getVideoPlaybackQuality().droppedVideoFrames-rec.dropped0
    f=frame;stage.dataset.frame=f
    draw(now)
    if(key==='quiet'&&(mind.nextTouch||requestedRoom)&&next.track[f][1]>=295&&!(f>42&&f<53||f>134&&f<156)){
      video.pause();finish();return
    }
    if(key==='watch'&&(mind.nextTouch||requestedRoom)&&((f>=14&&f<26)||(f>=80&&f<=88)||f>=171)){
      video.pause();finish();return
    }
    if(key==='intro'&&f>=8&&f<42&&mind.nextTouch&&LionBridge.starts[f]<0){
      video.pause();finish();return
    }
    if(key==='idle'&&f>=12&&LionBridge.starts[f]<0&&(mind.nextTouch||requestedRoom||f>=drift)){
      video.pause();finish();return
    }
    if(key==='pet'&&hold&&f>=60&&f<=63&&!mind.nextTouch)video.currentTime=24/30
    if(!plan&&f>=next.n-20){
      forecast=Object.assign(Object.create(Mind.prototype),mind,{history:new Map(mind.history)})
      forecast.done(key,next.n/30)
      plan=forecast.choose()
      load(buffer(),plan)
    }
    video.requestVideoFrameCallback(update)
  }
  function finish(){
    if(id!==serial||waiting)return
    waiting=true
    if(requestedRoom&&['stand','front'].includes(next.to)){
      room(requestedRoom);requestedRoom=null
    }
    const fast=mind.returning||!!mind.nextTouch
    const idle=key==='watch'||key==='peek'||key==='idle'||key==='yawn'
    const pause=fast||!idle?0:300+Math.random()*1300
    timer=setTimeout(()=>{
      if(id!==serial)return
      if(paused){queued=true;return}
      if(plan&&forecast.scene===mind.scene&&forecast.returning===mind.returning&&!mind.nextTouch){
        Object.assign(mind,forecast)
      }else{
        mind.done(key,f/30)
        plan=mind.choose()
      }
      play(plan)
    },pause)
  }
  if(key==='idle')drift=110+Math.floor(Math.random()*210)
  video.onended=finish
  video.onerror=()=>{if(id===serial)say('未能加载动作，请重新打开画册',8000)}
  if(video.readyState>=2)init()
  else video.onloadeddata=init
}
function attention(type,x){
  mind.touch(type,x)
  if(waiting&&!paused){
    clearTimeout(timer)
    mind.done(clip,f/30)
    play(mind.choose())
  }
}
function point(e){
  const r=stage.getBoundingClientRect()
  return [(e.clientX-r.left)*1280/r.width,(e.clientY-r.top)*720/r.height]
}
function stroke(){
  if(pointer&&!pointer.moved){
    pointer.moved=true;hold=true
    say('耳朵慢慢松下来了')
    attention('stroke',pointer.side)
  }
}
stage.onpointerdown=e=>{
  if(!e.isPrimary||e.button!==0||!clip)return
  const [x,y]=point(e),[a,b,c,d,items]=Library[clip].track[f]
  const z=Math.max(.62,...items.map(m=>m[3]))
  const face=((x-a)/(247*z))**2+((y-b)/(242*z))**2
  if(face>1.1&&((x-c)/(256*z))**2+((y-d+118)/(175*z))**2>1)return
  const spot=$('touch'),rect=house.getBoundingClientRect()
  spot.style.left=e.clientX-rect.left-22+'px';spot.style.top=e.clientY-rect.top-22+'px'
  spot.animate([{opacity:.92,transform:'scale(.28)'},{opacity:0,transform:'scale(1.4)'}],{duration:450})
  stage.setPointerCapture(e.pointerId)
  pointer={x,y,face:face<1,nose:Math.hypot(x-a,y-b-15)<63,side:x<a?'left':'right'}
  if(pointer.face)pointer.timer=setTimeout(stroke,310)
}
stage.onpointermove=e=>{
  if(!pointer||!e.isPrimary)return
  const [x,y]=point(e)
  if(pointer.face&&Math.hypot(pointer.x-x,pointer.y-y)>17)stroke()
}
function stop(e){
  if(!pointer)return
  clearTimeout(pointer.timer)
  if(e.type==='pointerup'&&!pointer.moved)attention(pointer.nose?'nose':'tap',pointer.side)
  hold=false;pointer=null
}
stage.onpointerup=stage.onpointercancel=stop
stage.onclick=e=>{if(!e.detail)attention('tap','centre')}
$('ward').onclick=()=>Wardrobe.open()
$('receive').onclick=()=>Wardrobe.receive()
window.addEventListener('newgift',()=>attention('gift','centre'))
window.addEventListener('dress',()=>{wear=Wardrobe.wear();drawToken();draw(performance.now())})
function visibility(){
  paused=document.hidden||$('wardrobe').open
  if(paused){front.pause();return}
  if(queued){mind.done(clip,f/30);play(mind.choose())}
  else if(!waiting&&clip)front.play().catch(()=>{})
}
new MutationObserver(visibility).observe($('wardrobe'),{attributeFilter:['open']})
document.addEventListener('visibilitychange',visibility)
for(const b of house.querySelectorAll('[data-scene]')){
  b.onclick=()=>{const k=b.dataset.scene
    requestedRoom=null;mind.returning=false;mind.tour=[]
    if(mind.scene===k)return
    if(clip&&(!['stand','front'].includes(Library[clip].to)||(!waiting&&['brake','halt','center','square','chase','rise','stretch'].includes(clip)))){
      requestedRoom=k;mind.returning=true;say('等金绣走回来…')
    }else{room(k);say(rooms[k])}}
}
window.observation=()=>({scene:mind.scene,focus:mind.focus,place:mind.position,rest:mind.rest,energy:mind.energy,clip,f,ticks})
if(query.has('observe')){
  const el=document.createElement('output')
  el.id='clock'
  house.append(el)
  let elapsed=0,prev=performance.now()
  const interval=setInterval(()=>{
    const now=performance.now()
    if(clip&&!paused)elapsed+=(now-prev)/1000
    prev=now
    el.textContent=elapsed<180?'静看 · '+Math.floor(elapsed/60)+'′'+String(Math.floor(elapsed%60)).padStart(2,'0')+'″':'已陪伴三分钟'
    if(elapsed>=180)clearInterval(interval)
  },500)
}
room(mind.scene)
say('碰碰鼻尖，或轻轻摸摸头',6400)
play(mind.scene==='C'?'intro':'watch')
})()
