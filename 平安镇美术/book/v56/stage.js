// Transparent stage. Only the currently visible clip owns the canvas.
function lionStage(canvas, onRibbon, report) {
  const ctx = canvas.getContext('2d')
  let visible, dirty, painted = false
  const videos = new Map()
  const tracks = window.LionTracks
  const bridge = window.LionBridge
  let session = 0, current, frame = 0, scene, worn, interactive, contact, holding, raf
  const fps = 30
  function video(name) {
    if (!videos.has(name)) {
      const v = document.createElement('video')
      v.muted = true
      v.playsInline = true
      v.preload = 'auto'
      const root = name==='greet' ? 'mobile/' : canvas.dataset.library || 'mobile/'
      v.src = root + name + '.webm'
      videos.set(name, v)
    }
    return videos.get(name)
  }
  function paint(source, name, f) {
    if (name==='greet' && source.tagName==='VIDEO') window.EveShow?.cue(f)
    frame = f
    canvas.dataset.frame = f
    canvas.dataset.clip = name
    if (source !== visible) {
      visible?.remove()
      visible = source
      source.className = 'actor'
      source.setAttribute('aria-hidden','true')
      canvas.before(source)
    }
    if (painted) {
      if (dirty) ctx.clearRect(dirty[0]-185,dirty[1]-70,370,270)
      else ctx.clearRect(0,0,1280,720)
      dirty=null
    }
    painted = worn || name === 'gift'
    // When a second reply arrives the earlier plum knot stays visible.
    if (painted) {
      const key = name === 'intro' ? 'idle' : name
      if (key === 'greet') {
        const [x,y] = dirty = tracks.greet[f]
        ctx.save()
        ctx.translate(x,y)
        ctx.scale(GreetScale[f],GreetScale[f])
        ctx.translate(-x,-y)
        drawRibbon(ctx,key,f)
        ctx.restore()
      } else if (key === 'release') {
        const start = f - f % 7, group = 'exit' + start
        if (!tracks[group]) tracks[group] = tracks.release.slice(start,start+7)
        drawRibbon(ctx,group,f%7)
      } else if (key === 'gift' && worn) {
        if (!tracks.wornGift) tracks.wornGift = tracks.gift
        drawRibbon(ctx, 'wornGift', f)
        if (f < 23 || f >= 119) return
        ctx.save()
        const distance = Math.min(1,(119-f)/25)
        ctx.translate(-11*distance, 7*distance)
        drawRibbon(ctx, key, f)
        ctx.restore()
      } else drawRibbon(ctx, key, f)
    }
  }
  function stop() {
    session++
    cancelAnimationFrame(raf)
    current?.pause()
    if (current) current.onended = current.onerror = null
  }
  function play(name, done, first = 0) {
    stop()
    scene = name
    const id = session, v = current = video(name)
    const limit = (name === 'bridge'||name === 'release') ? first + 6 : Infinity
    if (Math.abs(v.currentTime*fps-first)>.2) v.currentTime = (first + .05) / fps
    if ((first || name==='greet') && !v.seeking && v.readyState>=2) paint(v,name,first)
    let round = 0
    v.playbackRate = 1
    const finish = () => {
      if (session !== id) return
      stop()
      if (name === 'gift') worn = true
      if (done) done()
      else play('idle',null,name==='intro' ? 90 : 0)
    }
    const step = (_, data) => {
      if (session !== id) return
      const f = Math.min(Math.round((data?.mediaTime ?? v.currentTime) * fps), Math.round(v.duration*fps)-1)
      if (!v.seeking && v.readyState >= 2 && f >= first) {
        if (f > limit) return finish()
        if (name==='pet' && !holding && f>=20 && f<=60 && !first && videos.get('release')?.readyState>=2) {
          return play('release',()=>play('pet',null,70),7*Math.round((f-20)/4))
        }
        if (name === 'pet' && holding && f >= 60) {
          v.currentTime = 24 / fps
          v.playbackRate = [.78, .91, .7, 1][round++ % 4]
        } else {
          paint(v, name, f)
          if (name === 'intro' && f>=15 && !videos.has('idle')) video('idle').currentTime = 90/fps
          if ((name === 'idle' || name === 'intro' && f>=54) && interactive && !videos.has('bridge')) video('bridge')
          if (f === limit) return finish()
        }
      }
      schedule()
    }
    function schedule() {
      if (v.requestVideoFrameCallback) v.requestVideoFrameCallback(step)
      else raf = requestAnimationFrame(step)
    }
    function failed() {
      if (session !== id) return
      if (name === 'bridge'||name==='release') return finish()
      stop()
      report('动画暂时无法播放，请用新版 Edge 或 Chrome 打开。仍可读信。')
    }
    v.onended = finish
    v.onerror = failed
    // Prime the cold decoder before starting its clock.
    if (name === 'intro' && v.requestVideoFrameCallback) {
      let started=false
      const start = () => {
        if (started || session !== id) return
        started=true
        if (v.readyState>=2) paint(v,name,0)
        // Let the first transparent draw and the court finish compositing.
        let previous=performance.now(), calm=0
        const waitForPaint = now => {
          if (id !== session) return
          calm = now-previous < 50 ? calm+1 : 0
          previous=now
          if (now < 1900 && calm < 9) return requestAnimationFrame(waitForPaint)
          schedule()
          v.play().catch(failed)
        }
        requestAnimationFrame(waitForPaint)
      }
      v.requestVideoFrameCallback(start)
      setTimeout(start,750)
    } else {
      schedule()
      if (name==='greet' && window.EveShow) window.EveShow.play(v,failed)
      else v.play().catch(failed)
    }
  }
  function show(name, ribbon, active, done) {
    const keep = name==='idle' && (scene==='intro'||scene==='idle') && worn===ribbon
    interactive = active
    worn = ribbon
    holding = false
    contact = null
    canvas.classList.toggle('active', active)
    if (keep) return
    if (name==='card') {
      stop()
      scene='card'
      const id=session
      video('greet')
      const poster=new Image()
      poster.onload=()=>{if(id===session)paint(poster,'greet',0)}
      poster.src='mobile/greet.webp'
      return
    }
    if (name === 'idle' && !videos.has('intro')) name = 'intro'
    play(name, done)
  }
  function respond(name) {
    if (!interactive || !['idle','intro'].includes(scene)) return
    if (name==='pet') video('release')
    const first = bridge.starts[frame]
    const v = videos.get('bridge')
    if (first >= 0 && v?.readyState >= 2) play('bridge', () => play(name), first)
    else play(name)
  }
  const head=new Path2D('M507 115 Q540 122 577 133 L612 159 L661 141 Q704 83 736 81 L728 131 L774 146 Q814 107 841 88 Q881 116 876 177 Q898 201 860 257 L886 303 Q872 315 894 330 Q908 390 830 383 Q808 462 726 457 Q680 454 650 408 Q542 418 548 350 L512 313 Q502 259 556 258 L544 225 Q497 209 507 115Z')
  const body=new Path2D('M366 405 Q402 323 500 333 L566 364 L655 415 L785 475 L780 509 L799 530 Q862 602 727 592 Q731 649 616 634 L578 571 Q551 610 487 592 L478 535 L430 544 Q499 637 370 632 Q314 624 350 559 L342 458Z')
  function hit(e) {
    const rect = canvas.getBoundingClientRect()
    const x = (e.clientX - rect.left) * 1280 / rect.width
    const y = (e.clientY - rect.top) * 720 / rect.height
    const [ax, ay, deg] = (scene==='bridge' ? bridge.track : tracks[scene])?.[frame] || tracks.idle[frame] || [517,366,9]
    if (worn && x > ax-56 && x < ax+52 && y > ay-26 && y < ay+154) return 'ribbon'
    const a=(deg-9)*Math.PI/90, c=Math.cos(a), s=Math.sin(a)
    const u=517+(x-ax)*c+(y-ay)*s, w=366-(x-ax)*s+(y-ay)*c
    ctx.save()
    ctx.resetTransform()
    const part = ctx.isPointInPath(head,u,w) ? 'head' : ctx.isPointInPath(body,x,y) ? 'body' : null
    ctx.restore()
    return part
  }
  canvas.onpointerdown = e => {
    if (!interactive || !e.isPrimary || e.button) return
    const part = hit(e)
    if (!part || (part!=='ribbon' && !['idle','intro'].includes(scene))) return
    canvas.setPointerCapture(e.pointerId)
    contact = {id:e.pointerId,x:e.clientX,y:e.clientY,part}
  }
  canvas.onpointermove = e => {
    if (!interactive) return
    if (!contact) {
      if (e.pointerType==='mouse') canvas.style.cursor = hit(e) ? 'pointer' : ''
    } else if (contact.id===e.pointerId && contact.part==='head' && !holding &&
        Math.hypot(e.clientX-contact.x,e.clientY-contact.y)>7 && hit(e)==='head') {
      holding=true
      respond('pet')
    }
  }
  canvas.onpointerup = canvas.onpointercancel = canvas.onlostpointercapture = e => {
    if (contact?.id !== e.pointerId) return
    const part = contact.part
    contact=null
    if (holding) {
      holding=false
      if (scene==='pet') {
        current.playbackRate = 1.15
        if (frame>20 && frame<55 && videos.get('release')?.readyState<2) current.playbackRate=1.45
      }
    } else if (e.type==='pointerup' && hit(e)===part) {
      if (part==='ribbon') onRibbon()
      else respond('tap')
    }
  }
  ctx.scale(canvas.width/1280,canvas.height/720)
  canvas.onkeydown = e => {
    if (e.key==='Enter' || e.key===' ') {e.preventDefault();respond('tap')}
  }
  return {show,respond}
}
