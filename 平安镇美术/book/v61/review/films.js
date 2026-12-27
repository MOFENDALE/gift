// 各片均为 30 fps，左右同秒。短片先落在自己的末格，长片继续走。
window.ReviewFilms=(()=>{
  'use strict'
  const $=id=>document.getElementById(id), fps=30
  const stamp=f=>'F'+String(f).padStart(3,'0')
  const slider=$('scrub'),play=$('play'),audio=$('audio')
  let panels=[],master,key,frame=0,rate=1,running=false,sound=false,run=0,raf=0
  let wear=[-1,-1,-1],done
  const last=()=>master.clip.n-1
  function mark(p,f,moving=false){
    f=Math.min(f,p.clip.n-1)
    const elapsed=f-p.frame
    if(!elapsed&&moving)return
    p.frame=f
    p.v.dataset.frame=f
    p.output.textContent=stamp(f)
    if(p.painted)p.ctx.clearRect(0,0,1280,720)
    const worn=key==='gift'&&f<23?[-1,wear[1],wear[2]]:wear
    p.painted=worn.some(i=>i!==-1)
    if(p.painted)Ornaments.bands(p.ctx,p.clip.track[f][4],worn,moving?elapsed/fps:0)
  }
  function timeline(f){
    frame=f
    slider.value=f
    $('frame').textContent=stamp(f)
    $('elapsed').textContent=(f/fps).toFixed(2)+' / '+(master.clip.n/fps).toFixed(2)+' 秒'
    $('prev').disabled=f===0
    $('next').disabled=f===last()
  }
  function mute(value){
    sound=!value
    for(const p of panels){
      if(p.voice)p.voice.mute(!sound)
      else p.v.muted=true
    }
    audio.textContent=sound?'关锣鼓':'开锣鼓'
    audio.setAttribute('aria-pressed',String(sound))
  }
  function seek(p,f){
    const target=Math.min(p.clip.n-1,f)
    mark(p,target)
    if(p.v.readyState)p.v.currentTime=target?(target+.2)/fps:0
  }
  function pause(){
    running=false
    run++
    cancelAnimationFrame(raf)
    for(const p of panels)p.v.pause()
    play.textContent='播放'
    play.setAttribute('aria-pressed','false')
  }
  function stopAt(f){
    if(!master)return
    pause()
    f=Math.min(last(),Math.max(0,f))
    timeline(f)
    for(const p of panels)seek(p,f)
  }
  function fail(p,message){
    if(!panels.includes(p))return
    pause()
    p.notice.textContent=message
    p.notice.hidden=false
    master=null
    for(const el of [play,$('replay'),$('prev'),$('next'),slider])el.disabled=true
  }
  function tick(p,f){
    if(!running||p.v.seeking||p.v.readyState<2)return
    p.voice?.sync()
    mark(p,f,true)
    if(p!==master)return
    timeline(Math.min(f,last()))
    for(const other of panels){
      if(other===master||other.v.seeking||other.v.ended)continue
      if(f>=other.clip.n-1){
        if(!other.v.paused){
          other.v.pause()
          seek(other,f)
        }
      }else if(Math.abs(other.v.currentTime-p.v.currentTime)>2/fps){
        other.v.currentTime=p.v.currentTime
      }
    }
  }
  function start(replay=false){
    if(!master)return
    if(replay||frame===last())stopAt(0)
    else pause()
    running=true
    play.textContent='暂停'
    play.setAttribute('aria-pressed','true')
    const ticket=run
    function launch(){
      if(ticket!==run)return
      if(panels.some(p=>p.v.readyState<2||p.v.seeking)){
        raf=requestAnimationFrame(launch)
        return
      }
      for(const p of panels){
        if(frame>=p.clip.n-1)continue
        p.v.playbackRate=rate
        p.v.play().catch(error=>{
          if(ticket!==run||error.name==='AbortError')return
          if(!p.v.muted&&error.name==='NotAllowedError'){
            mute(true)
            start()
          }else{
            stopAt(frame)
            $('note').textContent='请点播放，继续从这一格看。'
          }
        })
      }
      if(!master.v.requestVideoFrameCallback){
        const follow=()=>{
          if(ticket!==run)return
          for(const p of panels)tick(p,Math.floor(p.v.currentTime*fps))
          raf=requestAnimationFrame(follow)
        }
        follow()
      }
    }
    launch()
  }
  function attach(id,old,clip){
    const box=$(old?'previous':'latest')
    const v=box.querySelector('video')
    const p={old,clip,v,output:box.querySelector('output'),notice:box.querySelector('.notice'),
      ctx:box.querySelector('canvas').getContext('2d',{willReadFrequently:true}),frame:0}
    panels.push(p)
    p.notice.hidden=true
    box.querySelector('figcaption span').textContent=clip.title
    v.onloadedmetadata=()=>{
      if(Math.round(v.duration*fps)!==clip.n)return fail(p,'片长与帧表不符')
      if(frame)seek(p,frame)
    }
    v.onerror=()=>fail(p,'这段片还没有打开，请换一场。')
    v.onended=()=>{
      if(!running)return
      mark(p,p.clip.n-1,true)
      if(p===master){
        pause()
        timeline(last())
        done()
      }
    }
    if(v.requestVideoFrameCallback){
      function paint(_,meta){
        if(!panels.includes(p))return
        tick(p,Math.round(meta.mediaTime*fps))
        p.request=v.requestVideoFrameCallback(paint)
      }
      p.request=v.requestVideoFrameCallback(paint)
    }
    v.src=clip.src
    if(!old&&key==='greet'){
      p.voice=LionVoice.attach(v,'films/'+id+'/voice.webm',{onBlocked:()=>mute(true)})
    }
    mark(p,0)
  }
  function close(){
    pause()
    for(const p of panels){
      const v=p.v
      p.voice?.destroy()
      v.onerror=v.onloadedmetadata=v.onended=null
      if(p.request!=null)v.cancelVideoFrameCallback(p.request)
      if(p.painted)p.ctx.clearRect(0,0,1280,720)
      v.removeAttribute('src')
      v.load()
    }
    master=null
    panels=[]
  }
  function open(id,action,pair,onEnd){
    key=action
    done=onEnd
    frame=0
    $('previous').hidden=!pair
    $('frames').classList.toggle('paired',pair)
    if(pair)attach(id,true,OldFilms.get(id,key))
    attach(id,false,LionFilms.get(id,key))
    master=panels.reduce((a,b)=>a.clip.n>b.clip.n?a:b)
    slider.max=last()
    play.disabled=$('replay').disabled=slider.disabled=false
    audio.hidden=key!=='greet'
    mute(!sound)
    timeline(0)
  }
  function speed(value){
    rate=value
    for(const b of document.querySelectorAll('[data-rate]'))b.setAttribute('aria-pressed',+b.dataset.rate===rate)
    for(const p of panels)p.v.playbackRate=rate
  }
  for(const b of document.querySelectorAll('[data-rate]'))b.onclick=()=>speed(+b.dataset.rate)
  play.onclick=()=>running?stopAt(frame):start()
  $('prev').onclick=()=>stopAt(frame-1)
  $('next').onclick=()=>stopAt(frame+1)
  $('replay').onclick=()=>start(true)
  slider.oninput=()=>stopAt(+slider.value)
  audio.onclick=()=>mute(sound)
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&running)stopAt(frame)})
  document.addEventListener('keydown',e=>{
    if(!master||e.target.closest('select,input')||e.ctrlKey||e.metaKey||e.altKey)return
    if(e.key==='ArrowLeft'||e.key==='ArrowRight')stopAt(frame+(e.key==='ArrowLeft'?-1:1))
    else if(e.key===' '&&!e.target.closest('button,a'))play.click()
    else return
    e.preventDefault()
  })
  return {open,close,start,stopAt,mute,speed,stamp,
    dress(items){wear=items;for(const p of panels)mark(p,p.frame)}}
})()
