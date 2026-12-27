// 各片均为 30 fps，左右同秒。短片先落在自己的末格，长片继续走。
window.ReviewFilms=(()=>{
  'use strict'
  const $=id=>document.getElementById(id), fps=30
  const stamp=f=>'F'+String(f).padStart(3,'0')
  const slider=$('scrub'),play=$('play'),audio=$('audio')
  const steps=[]
  let panels=[],master,key,frame=0,rate=1,running=false,sound=false,run=0,raf=0
  let wear=[-1,-1,-1],done,range,hold
  const first=()=>range?.[0]??0
  const last=()=>range?.[1]??master.clip.n-1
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
  function readout(f){
    $('frame').textContent=stamp(f)
    $('elapsed').textContent=range?stamp(first())+' – '+stamp(last()):
      (f/fps).toFixed(2)+' / '+(master.clip.n/fps).toFixed(2)+' 秒'
  }
  function buttons(f){
    $('prev').disabled=f===first()
    $('next').disabled=f===last()
  }
  function timeline(f){
    frame=f
    slider.value=f
    buttons(steps.at(-1)??f)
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
    if(!p.v.readyState)return
    // 慢放暂停时，时钟仍在本格，解码器却可能已经送出下一格。只跳过短片持末。
    if(f>target&&!p.v.seeking&&p.frame===target)return
    p.v.currentTime=target?(target+.2)/fps:0
  }
  function pause(){
    running=false
    steps.length=0
    run++
    cancelAnimationFrame(raf)
    clearTimeout(hold)
    hold=null
    for(const p of panels){
      p.v.pause()
      if(p.v.playbackRate!==rate)p.v.playbackRate=rate
    }
    play.textContent='播放'
    play.setAttribute('aria-pressed','false')
  }
  function locate(f){
    timeline(f)
    for(const p of panels)seek(p,f)
  }
  function stopAt(f){
    if(!master)return
    pause()
    locate(Math.min(last(),Math.max(first(),f)))
  }
  const settled=()=>panels.every(p=>!p.v.seeking&&p.v.readyState>=2&&p.frame===Math.min(frame,p.clip.n-1))
  // 连按只排步进，两个解码器都交出本格后才请求下一格。拖动和重播可直接打断。
  function advance(){
    if(settled())locate(steps.shift())
    if(steps.length)raf=requestAnimationFrame(advance)
  }
  function step(delta){
    const f=(steps.at(-1)??frame)+delta
    if(f<first()||f>last())return
    if(running)return stopAt(f)
    steps.push(f)
    buttons(f)
    if(steps.length===1)advance()
  }
  function fail(p,message){
    if(!panels.includes(p))return
    pause()
    p.notice.textContent=message
    p.notice.hidden=false
    master=null
    for(const el of [play,$('replay'),$('prev'),$('next'),slider])el.disabled=true
  }
  function align(v){
    // 双窗只微调无声原片。逐次跳到另一窗的当前时刻，会把解码等待带进下一次校正。
    const old=panels[0].v
    if(old.paused||old.seeking||old.readyState<2)return
    const gap=(v.currentTime-old.currentTime)*fps
    const drift=Math.abs(gap)
    if(drift>=.5&&drift<=1.25)return
    const target=drift<.5?rate:rate*(gap>0?1.06:.94)
    if(old.playbackRate!==target)old.playbackRate=target
  }
  function tick(p,f){
    // 定位期间仍显示上一幅，帧签和三挂只跟随浏览器实际交出的画面。
    if(!master||range&&f<first())return
    const entering=range&&p.frame===0
    if(p.frame!==f)mark(p,f,running)
    if(entering&&panels.every(q=>q.frame>=first()))$('frames').classList.remove('opening')
    if(p===master)readout(p.frame)
    if(!running)return
    // 让解码器顺播到末格。只有回调跨过末格时，才补一次定位。
    if(range&&f>=last()){
      if(p.v.seeking&&frame!==last())return
      p.v.pause()
      if(f>last()){
        clearTimeout(hold)
        hold=null
        seek(p,last())
        return
      }
      if(p===master)timeline(f)
      if(hold==null&&panels.every(q=>q.frame===last()))hold=setTimeout(()=>{pause();done()},1000/fps/rate)
      return
    }
    if(p.v.paused||p.v.seeking||p.v.readyState<2)return
    p.voice?.sync()
    if(!p.old&&panels.length===2)align(p.v)
    if(p===master)timeline(f)
  }
  function start(replay=false){
    if(!master)return
    if(replay||frame===last())stopAt(first())
    else pause()
    running=true
    play.textContent='暂停'
    play.setAttribute('aria-pressed','true')
    const ticket=run
    function launch(){
      if(ticket!==run)return
      if(range ? !settled() : panels.some(p=>p.v.readyState<2||p.v.seeking)){
        raf=requestAnimationFrame(launch)
        return
      }
      const latest=panels.at(-1)
      const from=latest.v.currentTime, startFrame=frame
      function begin(p){
        if(ticket!==run||startFrame>=p.clip.n-1)return
        // 声音设备冷启动时，playing 事件比有声窗的时钟早到。
        if(p.old&&!latest.v.muted&&!latest.v.paused&&latest.v.currentTime===from){
          raf=requestAnimationFrame(()=>begin(p))
          return
        }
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
      begin(latest)
      if(panels.length===2)begin(panels[0])
      if(!master.v.requestVideoFrameCallback){
        const follow=()=>{
          if(ticket!==run)return
          for(const p of panels)tick(p,Math.floor(p.v.currentTime*fps))
          if(!range||panels.some(p=>!p.v.paused))raf=requestAnimationFrame(follow)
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
      if(!p.old&&panels.length===2)panels[0].v.playbackRate=rate
      mark(p,p.clip.n-1,true)
      if(p===master){
        pause()
        for(const q of panels)if(q.frame!==q.clip.n-1)seek(q,last())
        timeline(last())
        readout(last())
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
    }else v.onseeked=()=>tick(p,Math.floor(v.currentTime*fps))
    v.src=clip.src
    if(!old&&key==='greet'){
      p.voice=LionVoice.attach(v,'films/'+id+'/voice.webm',{onBlocked:()=>mute(true)})
    }
    if(range)p.output.textContent=stamp(first())
    else mark(p,0)
  }
  function close(){
    pause()
    for(const p of panels){
      const v=p.v
      p.voice?.destroy()
      v.onerror=v.onloadedmetadata=v.onended=v.onseeked=null
      if(p.request!=null)v.cancelVideoFrameCallback(p.request)
      if(p.painted)p.ctx.clearRect(0,0,1280,720)
      v.removeAttribute('src')
      v.load()
    }
    master=null
    panels=[]
  }
  function open(id,action,previous,onEnd,segment){
    key=action
    done=onEnd
    range=segment
    frame=first()
    $('previous').hidden=!previous
    $('frames').classList.toggle('paired',!!previous)
    // 本地影片可能在定位前先交出 F000。两窗都到选段起点再一起显示。
    $('frames').classList.toggle('opening',!!range)
    if(previous)attach(id,true,previous)
    attach(id,false,LionFilms.get(id,key))
    master=panels.reduce((a,b)=>a.clip.n>b.clip.n?a:b)
    slider.min=first()
    slider.max=last()
    play.disabled=$('replay').disabled=slider.disabled=false
    audio.hidden=key!=='greet'
    mute(!sound)
    timeline(frame)
    readout(frame)
  }
  function speed(value){
    rate=value
    for(const b of document.querySelectorAll('[data-rate]'))b.setAttribute('aria-pressed',+b.dataset.rate===rate)
    for(const p of panels)p.v.playbackRate=rate
  }
  for(const b of document.querySelectorAll('[data-rate]'))b.onclick=()=>speed(+b.dataset.rate)
  play.onclick=()=>running?stopAt(frame):start()
  $('prev').onclick=()=>step(-1)
  $('next').onclick=()=>step(1)
  $('replay').onclick=()=>start(true)
  slider.oninput=()=>stopAt(+slider.value)
  audio.onclick=()=>mute(sound)
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&running)stopAt(frame)})
  document.addEventListener('keydown',e=>{
    if(!master||e.target.closest('select,input')||e.ctrlKey||e.metaKey||e.altKey)return
    if(e.key==='ArrowLeft'||e.key==='ArrowRight')step(e.key==='ArrowLeft'?-1:1)
    else if(e.key===' '&&!e.target.closest('button,a'))play.click()
    else return
    e.preventDefault()
  })
  return {open,close,start,stopAt,mute,speed,stamp,get playing(){return running},
    dress(items){wear=items;for(const p of panels)mark(p,p.frame)}}
})()
