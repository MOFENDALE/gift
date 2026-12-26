// 同动作按帧号比较。长片记时，短片播完停在自己的最后一格。
window.AlbumFilms = (() => {
  'use strict'
  const $ = id => document.getElementById(id)
  const fps = 30
  const stamp = n => 'F'+String(n).padStart(3,'0')
  const ids = Object.keys(Family)
  const action = $('action'), scrub = $('scrub')
  let actors, key, pair, panels = [], master
  let frame = 0, running = false, speed = 1, adorned = false, sound = false, raf = 0, epoch = 0
  const ready = () => panels.filter(p => p.clip && !p.failed)
  const end = () => (master?.clip.n ?? 1)-1
  const local = (p,f) => Math.min(f,p.clip.n-1)

  const groups = {}
  for (const [name,clip] of Object.entries(Library)) {
    const group = name==='probe' ? '探掌试演' :
      ['down','sit','side','belly'].some(s=>s===clip.from || s===clip.to) ? '小憩与翻身' :
      !['front','stand'].includes(clip.from) || !['front','stand'].includes(clip.to) ? '行走与转身' : '日常与问候'
    if (!groups[group]) {
      groups[group] = document.createElement('optgroup')
      groups[group].label = group
      action.append(groups[group])
    }
    groups[group].append(new Option(clip.title,name))
  }
  function mark(p,f,moving=false) {
    const progress = f-p.frame
    if (moving && !progress) return
    p.frame = f
    p.video.dataset.frame = f
    p.label.textContent = stamp(f)
    if (p.drawn) p.ctx.clearRect(0,0,1280,720)
    if (adorned) {
      const wear = key==='gift' && f<23 ? [-1,1,2] : [0,1,2]
      Ornaments.bands(p.ctx,p.clip.track[f][4],wear,moving && progress>0 ? Math.min(.08,progress/fps) : 0)
    }
    p.drawn = adorned
  }
  function status(f) {
    frame = f
    scrub.value = f
    $('frame').textContent = stamp(f)
    $('elapsed').textContent = (f/fps).toFixed(2)+' / '+((end()+1)/fps).toFixed(2)+' 秒'
    $('prev').disabled = f===0
    $('next').disabled = f===end()
    $('play').textContent = running ? '暂停' : '播放'
  }
  function audio() {
    const lead = ready()[0]
    const enabled = sound && key==='greet'
    for (const p of panels) p.video.muted = !(enabled && p===lead)
    $('audio').hidden = key!=='greet'
    $('audio').disabled = !lead
    $('audio').setAttribute('aria-pressed',enabled)
    $('audio').textContent = enabled && lead ? '关声音 · '+Family[lead.id].name : '开声音'
  }
  function pause() {
    running = false
    epoch++
    cancelAnimationFrame(raf)
    for (const p of panels) p.video.pause()
    $('play').textContent = '播放'
  }
  function seek(p,f) {
    const v = p.video
    if (v.readyState && (f || v.currentTime)) v.currentTime = f ? (f+.12)/fps : 0
  }
  function freeze(f) {
    pause()
    f = Math.max(0,Math.min(end(),f))
    status(f)
    for (const p of ready()) {
      const target = local(p,f)
      mark(p,target)
      seek(p,target)
    }
  }
  function report() {
    master = ready().sort((a,b) => b.clip.n-a.clip.n)[0]
    scrub.max = end()
    for (const el of [$('play'),$('replay'),scrub,$('dress')]) el.disabled = !master
    if (!master) $('note').textContent = '所选片段尚未入册。'
    else if (ready().length<panels.length) $('note').textContent = '仅播放已入册的一侧。'
    else if (ready().some(p=>p.clip.n!==master.clip.n)) $('note').textContent = '两场同帧起，先谢幕的一侧留在末帧。'
    else $('note').textContent = pair ? '同帧对照 · 每秒 30 帧' : '每秒 30 帧'
    audio()
    freeze(frame)
  }
  function fail(p,message) {
    if (p.failed || !panels.includes(p)) return
    p.failed = true
    p.notice.hidden = false
    p.notice.textContent = message
    p.label.textContent = '—'
    report()
  }
  function update(p,f) {
    if (!running || p.failed || p.video.seeking || !p.video.readyState) return
    mark(p,local(p,f),true)
    if (p!==master) return
    status(local(p,f))
    for (const q of ready()) {
      if (p===q || q.video.seeking) continue
      const v = q.video
      if (f>=q.clip.n-1) {
        if (!v.paused) {
          v.pause()
          seek(q,q.clip.n-1)
          mark(q,q.clip.n-1)
        }
      } else if (!v.ended && Math.abs(v.currentTime-p.video.currentTime)>1.5/fps) {
        v.currentTime = p.video.currentTime
      }
    }
  }
  function start(replay=false) {
    if (!master) return
    if (replay || frame===end()) freeze(0)
    else pause()
    running = true
    const run = epoch
    $('play').textContent = '暂停'
    function launch() {
      if (run!==epoch) return
      if (ready().some(p=>p.video.readyState<2 || p.video.seeking)) {
        raf = requestAnimationFrame(launch)
        return
      }
      for (const p of ready()) {
        if (frame>=p.clip.n-1) continue
        p.video.playbackRate = speed
        p.video.play().catch(error => {
          if (run!==epoch || error.name==='AbortError') return
          freeze(frame)
          $('note').textContent = '未能起播，请再按播放。'
        })
      }
      if (!master.video.requestVideoFrameCallback) {
        const follow = () => {
          if (run!==epoch) return
          for (const p of ready()) update(p,Math.floor(p.video.currentTime*fps))
          raf = requestAnimationFrame(follow)
        }
        follow()
      }
    }
    launch()
  }
  function close() {
    pause()
    for (const p of panels) {
      const v = p.video
      v.onloadedmetadata = v.onerror = v.onended = null
      if (p.request!=null) v.cancelVideoFrameCallback(p.request)
      if (v.hasAttribute('src')) {
        v.removeAttribute('src')
        v.load()
      }
    }
    panels = []
    master = undefined
    $('screens').replaceChildren()
  }
  function add(id,slot) {
    const box = $('screen').content.firstElementChild.cloneNode(true)
    const choice = box.querySelector('select')
    const p = {id,video:box.querySelector('video'),label:box.querySelector('output'),
      ctx:box.querySelector('canvas').getContext('2d'),notice:box.querySelector('.notice')}
    const v = p.video
    const source = LionFilms.has(id,key) ? LionFilms.get(id,key) : null
    const link = box.querySelector('.role')
    for (const k of ids) choice.add(new Option(Family[k].name,k))
    choice.value = id
    choice.setAttribute('aria-label',slot?'第二位醒狮':'第一位醒狮')
    choice.onchange = () => {
      if (actors[1-slot]===choice.value) actors[1-slot]=id
      actors[slot]=choice.value
      load(key)
    }
    link.textContent = source && key==='greet' ? source.title : Family[id].title
    link.href = '#art/'+id
    link.title = '看'+Family[id].name+'的原画'
    $('screens').append(box)
    panels.push(p)
    if (!source) {
      p.notice.textContent = Family[id].name+' · 此段待入册'
      p.notice.hidden = false
      p.label.textContent = '—'
      return
    }
    p.clip = source
    v.onloadedmetadata = () => {
      if (Math.round(v.duration*fps)!==source.n) return fail(p,'片长和动作谱不符')
      seek(p,local(p,frame))
    }
    v.onerror = () => fail(p,'此段未能打开')
    v.onended = () => { if (p===master && running) freeze(end()) }
    if (v.requestVideoFrameCallback) {
      function tick(_,meta) {
        update(p,Math.round(meta.mediaTime*fps))
        if (panels.includes(p)) p.request = v.requestVideoFrameCallback(tick)
      }
      p.request = v.requestVideoFrameCallback(tick)
    }
    v.src = source.src
  }
  function load(next) {
    close()
    if (next!==key) frame = 0
    key = next
    action.value = key
    action.hidden = key==='greet'
    $('chapter').textContent = key==='greet'?'拜年专场':'日常同赏'
    $('solo').setAttribute('aria-pressed',!pair)
    $('pair').setAttribute('aria-pressed',pair)
    add(actors[0],0)
    if (pair) add(actors[1],1)
    report()
  }
  function open(left,right,both,clip) {
    actors = [left,right===left ? ids.find(k=>k!==left) : right]
    frame = 0
    pair = both
    load(clip)
  }
  action.onchange = () => load(action.value)
  $('solo').onclick = () => { if (pair) { pair=false;load(key) } }
  $('pair').onclick = () => { if (!pair) { pair=true;load(key) } }
  $('prev').onclick = () => freeze(frame-1)
  $('next').onclick = () => freeze(frame+1)
  $('play').onclick = () => running ? freeze(frame) : start()
  $('replay').onclick = () => start(true)
  $('audio').onclick = () => { sound=!sound;audio() }
  $('dress').onclick = () => {
    adorned = !adorned
    $('dress').setAttribute('aria-pressed',adorned)
    $('dress').textContent = adorned?'挂饰 · 三件':'挂饰 · 无'
    for (const p of ready()) mark(p,p.frame)
  }
  scrub.oninput = () => freeze(+scrub.value)
  for (const b of document.querySelectorAll('[data-rate]')) b.onclick = () => {
    speed = +b.dataset.rate
    for (const other of document.querySelectorAll('[data-rate]')) other.setAttribute('aria-pressed',other===b)
    for (const p of ready()) p.video.playbackRate = speed
  }
  document.addEventListener('visibilitychange',() => { if (document.hidden && running) freeze(frame) })
  document.addEventListener('keydown',e => {
    if (!master || e.target.matches('input,select,button,a')) return
    if (e.key==='ArrowRight' || e.key==='ArrowLeft') freeze(frame+(e.key==='ArrowRight'?1:-1))
    else if (e.key===' ') $('play').click()
    else return
    e.preventDefault()
  })
  return {open,close}
})()
