(() => {
  'use strict'
  const $ = id => document.getElementById(id)
  const all = selector => Array.from(document.querySelectorAll(selector))
  const lib = window.Library || {}
  const keys = Object.keys(lib)
  const video = $('movie'), old = $('old'), seek = $('seek'), select = $('key')
  const canvas = document.querySelector('canvas'), pen = canvas.getContext('2d')
  const stamp = f => 'F'+String(f).padStart(3,'0')
  const fps = 30, offset = 224
  let key, clip, active = [], mode = 'mobile', pair = false
  let playing = false, loop = false, frame = 0, speed = 1, raf
  let focus = '', scale = 1, dx = 0, dy = 0, wear = 0, dirty = false
  function press(attr,value) {
    for (const b of all('[data-'+attr+']')) b.setAttribute('aria-pressed',b.dataset[attr]===String(value))
  }
  function pan(x,y) {
    const bound = v => Math.max((1-scale)/2, Math.min((scale-1)/2, v))
    dx = bound(x)
    dy = bound(y)
    if (focus && clip.track?.[frame]) {
      const i = focus==='head'?0:2
      dx = bound((.5-clip.track[frame][i]/1280)*scale)
      dy = bound((.5-clip.track[frame][i+1]/720)*scale)
    }
    for (const v of active) {
      v.parentElement.style.transform = 'translate('+100*dx+'%,'+100*dy+'%) scale('+scale+')'
      v.closest('.screen').classList.toggle('pan',scale>1)
    }
  }
  function zoom(n,target) {
    const ratio = n/scale
    scale = n
    focus = n===1?'':target
    press('focus',focus)
    press('size',scale)
    pan(dx*ratio,dy*ratio)
  }
  for (const screen of all('.screen')) {
    screen.onpointerdown = e => {
      if (scale===1 || !e.isPrimary || e.button) return
      screen.setPointerCapture(e.pointerId)
      const x = dx, y = dy
      screen.onpointermove = m => {
        if (m.pointerId!==e.pointerId) return
        focus = ''
        press('focus','')
        pan(x+(m.clientX-e.clientX)/screen.clientWidth,y+(m.clientY-e.clientY)/screen.clientHeight)
      }
    }
    screen.onlostpointercapture = () => { screen.onpointermove = null }
  }
  function dress(dt) {
    if (dirty) pen.clearRect(0,0,1280,720)
    dirty = mode==='mobile' && wear>0 && !!clip.track?.[frame]?.[4]
    if (dirty) window.bands(pen,clip.track[frame][4],[0,1,2].slice(0,wear),dt)
  }
  function display(f) {
    const delta = f-frame
    frame = f
    seek.value = f
    $('frame').textContent = stamp(f)
    $('time').textContent = (f/fps).toFixed(2)+' / '+(clip.n/fps).toFixed(2)+' 秒'
    $('back').disabled = f===0
    $('step').disabled = f===clip.n-1
    for (const v of active) v.tag.textContent = stamp(f+(v===old?offset:0))
    if (focus) pan(0,0)
    dress(playing?delta/fps:0)
  }
  function pause() {
    cancelAnimationFrame(raf)
    playing = false
    for (const v of active) v.pause()
    $('play').textContent = '播放'
  }
  function locate(v) {
    const target = frame+(v===old?offset:0)
    if (v.readyState && (target || v.currentTime)) v.currentTime = target?(target+.1)/fps:0
  }
  function freeze(f) {
    pause()
    display(Math.min(clip.n-1,Math.max(0,f)))
    for (const v of active) locate(v)
  }
  function fail(message) {
    pause()
    $('error').hidden = false
    $('error').textContent = message
  }
  function finish() {
    if (!playing) return
    freeze(clip.n-1)
    if (loop) start(true)
  }
  function update(f) {
    if (playing && !video.seeking && video.readyState>=2) {
      f = Math.min(clip.n-1,f)
      if (frame!==f) display(f)
      if (pair && !old.seeking && Math.abs((old.currentTime-video.currentTime)*fps-offset)>1)
        old.currentTime = video.currentTime+offset/fps
    }
  }
  function start(replay) {
    if (!$('error').hidden) return
    if (replay || frame===clip.n-1) freeze(0)
    else pause()
    playing = true
    $('play').textContent = '暂停'
    function launch() {
      if (active.some(v=>v.seeking || v.readyState<2)) {
        raf = requestAnimationFrame(launch)
        return
      }
      for (const v of active) {
        v.playbackRate = speed
        v.play().catch(e=>{
          if (e.name!=='AbortError' && playing) fail('无法播放 '+v.getAttribute('src'))
        })
      }
      if (!video.requestVideoFrameCallback) {
        function follow() {
          update(Math.floor(video.currentTime*fps))
          if (playing) raf = requestAnimationFrame(follow)
        }
        follow()
      }
    }
    launch()
  }
  video.onended = finish
  if (video.requestVideoFrameCallback) {
    const submit = (_,data) => {
      update(Math.round(data.mediaTime*fps))
      video.requestVideoFrameCallback(submit)
    }
    video.requestVideoFrameCallback(submit)
    // Keep V5.6 within the 38-frame probe, even if it decodes first.
    const fence = (_,data) => {
      if (playing && pair && !old.seeking && Math.round(data.mediaTime*fps)>=offset+37) old.pause()
      old.requestVideoFrameCallback(fence)
    }
    old.requestVideoFrameCallback(fence)
  }
  for (const v of [video,old]) {
    v.tag = v.closest('figure').querySelector('span')
    v.onloadedmetadata = () => {
      if (!active.includes(v) || !v.readyState) return
      if (Math.round(v.duration*fps)!==(v===old?600:clip.n)) return fail('片长与动作谱不符 · '+v.getAttribute('src'))
      locate(v)
    }
    v.onerror = () => { if (active.includes(v)) fail('片源不可用 · '+v.getAttribute('src')) }
  }
  function load(name,source,compare=false) {
    pause()
    if (name!==key) frame=0
    if (name!==key) { dx=dy=0; scale=1; focus='' }
    key=name
    clip=lib[key]
    pair=compare && key==='probe'
    if (pair && source==='mobile') source='hd'
    mode=source==='mobile' || clip[source]?source:'mobile'
    if (mode==='mobile') pair=false
    const hash='#'+(pair?'compare':name)
    if (location.hash!=='#boards' && location.hash!=='#desk' && location.hash!==hash)
      history.replaceState(null,'',hash)
    active=pair?[old,video]:[video]
    old.closest('figure').hidden=!pair
    $('desk').classList.toggle('pair',pair)
    $('error').hidden=true
    $('compare').textContent=pair?'新版独看':'单掌新旧对照'
    $('compare').setAttribute('aria-pressed',pair)
    $('wear').hidden=mode!=='mobile'
    press('mode',mode)
    press('clip',key)
    const list=$('clips')
    const selected=list.querySelector('[aria-pressed=true]')
    if (selected && !pair && list.clientHeight) {
      const y=selected.getBoundingClientRect().top-list.getBoundingClientRect().top
      if (y<0 || y+selected.offsetHeight>list.clientHeight)
        list.scrollTop+=y-(list.clientHeight-selected.offsetHeight)/2
    }
    select.value=key
    seek.max=clip.n-1
    for (const b of all('[data-mode]')) b.disabled=b.dataset.mode!=='mobile' && !clip[b.dataset.mode]
    for (const b of all('[data-focus]')) b.disabled=!clip.track
    if (!clip.track) focus=''
    $('note').textContent=(pair?'V5.6 F224–261 对 V5.8 F000–037':clip.title+' · '+clip.n+' 格')+
      '　30 帧/秒 · 放大后可拖动'
    for (const v of active) {
      const prior=v===old
      const a=v.closest('figure').querySelector('a')
      a.href=prior?'../v56/'+(mode==='lab'?'lab':'greet')+'.mp4':mode==='mobile'?clip.src:mode+'/'+key+'.mp4'
      const title=(prior||clip.src.startsWith('../v56/')?'V5.6':'V5.8')+' · '+clip.title+(mode==='lab'?' · 去头':'')
      v.setAttribute('aria-label',title)
      a.textContent=title+' ↗'
      if (v.src!==a.href) v.src=a.href
      if (v.error) fail('片源不可用 · '+a.getAttribute('href'))
    }
    freeze(frame)
    zoom(scale,focus)
  }
  if (!keys.length) return fail('未找到动作谱，请检查 library.js。')
  $('count').textContent=keys.length+' 段'
  $('compare').hidden=!lib.probe?.hd
  for (const name of keys) {
    const item=lib[name], b=document.createElement('button'), n=document.createElement('small')
    select.add(new Option(item.title,name))
    b.dataset.clip=name
    n.textContent=item.n+' 格'
    b.append(item.title,n)
    b.onclick=()=>load(name,mode)
    $('clips').append(b)
  }
  select.onchange=()=>load(select.value,mode)
  function skip(d) {load(keys[(keys.indexOf(key)+d+keys.length)%keys.length],mode)}
  $('prev').onclick=()=>skip(-1)
  $('next').onclick=()=>skip(1)
  $('compare').onclick=()=>load('probe',mode==='lab'?'lab':'hd',!pair)
  for (const image of all('.prints img')) {
    function pending() {
      image.parentElement.replaceWith(document.createTextNode(image.alt+' · 尚未载入'))
    }
    if (image.complete && !image.naturalWidth) pending()
    else image.onerror=pending
  }
  for (const b of all('[data-mode]')) b.onclick=()=>load(key,b.dataset.mode,pair&&b.dataset.mode!=='mobile')
  for (const b of all('[data-rate]')) b.onclick=()=>{
    speed=+b.dataset.rate
    press('rate',speed)
    for (const v of active) v.playbackRate=speed
  }
  for (const b of all('[data-wear]')) b.onclick=()=>{
    wear=+b.dataset.wear
    press('wear',wear)
    dress(0)
  }
  press('wear',wear)
  for (const b of all('[data-size]')) b.onclick=()=>zoom(+b.dataset.size,focus)
  for (const b of all('[data-focus]')) b.onclick=()=>focus===b.dataset.focus?zoom(1,''):zoom(Math.max(2,scale),b.dataset.focus)
  $('loop').onclick=()=>{loop=!loop;$('loop').setAttribute('aria-pressed',loop)}
  $('play').onclick=()=>playing?freeze(frame):start(false)
  $('again').onclick=()=>start(true)
  $('step').onclick=()=>freeze(frame+1)
  $('back').onclick=()=>freeze(frame-1)
  seek.oninput=()=>freeze(seek.valueAsNumber)
  document.onkeydown=e=>{
    if (e.altKey || e.ctrlKey || e.metaKey || e.target.matches('select')) return
    if (e.key==='ArrowLeft' || e.key==='ArrowRight') {
      e.preventDefault()
      freeze(frame+(e.key==='ArrowLeft'?-1:1))
    } else if (e.key===' ' && !e.target.matches('button,a')) {
      e.preventDefault()
      $('play').click()
    }
  }
  document.onvisibilitychange=()=>{if (document.hidden && playing) freeze(frame)}
  function route(){
    const name=location.hash.slice(1)
    if (name==='compare' && lib.probe?.hd) load('probe','hd',true)
    else if (Object.hasOwn(lib,name)) load(name,'mobile')
    else if (!clip) load(lib.watch?'watch':keys[0],'mobile')
  }
  window.onhashchange=route
  route()
})()
