// V6.0 · 透明角色与佩戴共用 1280 × 720 的原画坐标。容器的取景由产品页负责。
;(() => {
  'use strict'
  const mounted = new WeakMap()
  const routes = {
    red:   {stand:'meet hello', front:'hello'},
    black: {stand:'meet hop', front:'right run brake'},
    gold:  {stand:'meet watch', front:'turn passby halt'},
    white: {stand:'settle peek nuzzle', front:'quiet'},
    jade:  {stand:'chase', front:'turn dash halt'},
    pink:  {stand:'tap', front:'petface'}
  }
  const back = {front:'home',left:'square',right:'center',east:'brake',west:'halt',sit:'up',
    down:'rise',side:'lieback',belly:'curlback',away:'back',distant:'seek',far:'approach'}
  const mobilePoses = new Set(['left','right','east','west','away','distant','far'])
  const lively = ['hop','chase','dash','run']
  const easing = t => t*t*(3-2*t)
  const layer = 'position:absolute;inset:0;width:100%;height:100%;display:block;pointer-events:none;'

  function outfit(wear) {
    if (!Array.isArray(wear) || wear.length !== 3 ||
      ![...wear].every(i => Number.isInteger(i) && i >= -1 && i < 8))
      throw new RangeError('佩戴需要三个位置，每格填 -1 或 0 到 7。')
    return [...wear]
  }

  // 只在落稳的姿势选动作。触摸优先于偏好，跑跳的冷却沿用 Mind。
  function choose(mind, lion, available) {
    const s = mind.position, intent = mind.nextTouch
    const favorite = routes[lion][s]
    if (intent === 'surprise' && !favorite) return available(back[s]) ? back[s] : undefined
    const ago=k=>mind.steps-(mind.history.get(k)??-100)
    if (favorite && !mind.tour.length) {
      const path=favorite.split(' ')
      const safe=!path.some(k=>lively.includes(k)) || lively.every(k=>ago(k)>=5)
      const eager=mind.steps===1 || (mind.steps>4 && mind.random()<.28)
      if (intent==='surprise' || (!intent && safe && eager && mind.scene!=='B' && ago(path[0])>3)) {
        mind.tour=safe && path.every(available) ? path : [s==='stand'?'tap':'hello']
        mind.nextTouch=null
      }
    }
    const key=mind.choose()
    if (available(key)) return key
    mind.tour=[]
    const fallback=s==='stand' ? ['tap','idle','meet'] : [back[s]]
    return fallback.find(k=>available(k) && ago(k)>1) || fallback.find(available)
  }

  function mount(container, {lion='red',scene='C',mode='home',wear=[-1,-1,-1],muted=true,onEnd,onTouch}={}) {
    if (!Object.hasOwn(routes,lion) || !['A','B','C'].includes(scene) ||
      !['home','trial','still','gift','greet'].includes(mode)) throw new RangeError('请确认醒狮、场景和播放方式。')
    wear=outfit(wear)
    const idle=LionFilms.get(lion,'idle')
    mounted.get(container)?.destroy()
    const events=new AbortController()
    const listen=(el,name,fn)=>el.addEventListener(name,fn,{signal:events.signal})
    const interactive=mode==='home'||mode==='trial'
    const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches
    const stage=document.createElement('div')
    stage.style.cssText=layer+'transform-origin:50% 89.3%;'
    stage.setAttribute('aria-hidden','true')
    container.append(stage)
    function part(tag) {
      const el=document.createElement(tag)
      el.style.cssText=layer
      stage.append(el)
      return el
    }
    const poster=part('img')
    poster.alt=''
    const videos=Array.from({length:interactive?2:mode==='still'?0:1},()=>{
      const v=part('video')
      v.muted=true
      v.playsInline=true
      v.disablePictureInPicture=true
      v.preload='auto'
      v.style.visibility='hidden'
      return v
    })
    const canvas=part('canvas')
    canvas.style.visibility='hidden'
    canvas.width=1280
    canvas.height=720
    const ctx=mode==='greet' ? canvas.getContext('2d',{willReadFrequently:true}) : canvas.getContext('2d')
    const missing=new Set()
    let mind=new Mind(scene)
    mind.position='stand'
    let current={key:'still',clip:idle,f:0}, next=null
    let dead=false, paused=false, waiting=true, stopped=false, painted=false
    let pointer=null, timer=0, frameRequest=0, openingFrame=0, drift=0, width=1, offset=0
    const suspended=()=>dead||paused||document.hidden
    const automatic=()=>!reduced || mind.nextTouch || mind.tour.length

    // 侧行和追尾时把取景缓缓放宽，接片两端保持相同的倍率及原来的落脚线。
    function frameStage() {
      const {key,clip,f}=current
      const exit=mobilePoses.has(clip.from), enter=mobilePoses.has(clip.to)
      let t=0
      if (key==='chase') t=Math.min(1,f/25,(clip.n-1-f)/37)
      else if (exit && enter) t=1
      else if (enter) t=Math.min(1,f/36)
      else if (exit) t=Math.min(1,(clip.n-1-f)/36)
      if (!t || width>=1) {
        if (stage.style.transform) stage.style.transform=''
        return
      }
      const u=easing(t)
      stage.style.transform='translateX('+(offset*u)+'%) scale('+(1-(1-width)*u)+')'
    }
    function resize() {
      const r=container.getBoundingClientRect(), p=container.parentElement?.getBoundingClientRect()
      if (!r.width || !p) return
      width=Math.min(1,p.width/r.width)
      offset=((p.left+p.right-r.left-r.right)/2)/r.width*100
      frameStage()
    }
    const observer=new ResizeObserver(resize)
    observer.observe(container)
    resize()
    function draw(dt=0) {
      const {key,clip,f}=current
      if (painted) ctx.clearRect(0,0,1280,720)
      const worn=key==='gift' && f<23 ? [-1,wear[1],wear[2]] : wear
      painted=worn.some(i=>i!==-1)
      if (painted) Ornaments.bands(ctx,clip.track[f][4],worn,dt)
    }
    function publish(frame) {
      const elapsed=frame-current.f
      current.f=frame
      container.dataset.frame=frame
      frameStage()
      draw(elapsed>0 ? Math.min(.08,elapsed/30) : 0)
    }
    function notify(key) {
      if (dead || missing.has(key)) return
      missing.add(key)
      container.dispatchEvent(new CustomEvent('lionmissing',{detail:{lion,key}}))
    }
    // 分批出片时先核实回程。例如已有向右转，但没有右侧回正，就暂时不转。
    function available(key) {
      while (key) {
        if (missing.has(key) || !LionFilms.has(lion,key)) return false
        key=back[Library[key].to]
      }
      return true
    }
    function stopClock() {
      if (openingFrame) {
        cancelAnimationFrame(openingFrame)
        openingFrame=0
      }
      const v=current.v
      if (!v) return
      v.pause()
      if (frameRequest) {
        if (v.cancelVideoFrameCallback) v.cancelVideoFrameCallback(frameRequest)
        else cancelAnimationFrame(frameRequest)
        frameRequest=0
      }
    }
    function requestFrame() {
      const v=current.v
      if (frameRequest || suspended() || waiting || stopped) return
      frameRequest=v.requestVideoFrameCallback ? v.requestVideoFrameCallback(tick) : requestAnimationFrame(tick)
    }
    // 先把专场首姿、挂饰和庭院合到同一屏，再交给原片声画时钟。
    function primeGreet(v) {
      if (openingFrame) return
      let previous, elapsed=0, stable=0
      function paint(now) {
        openingFrame=0
        if (suspended() || stopped || v!==current.v) return
        // 冷启时一次合成可能阻塞数秒，不能把这段停顿都算作首姿的展示时间。
        const gap=now-(previous??now)
        previous=now
        elapsed+=Math.min(gap,40)
        // 部分浏览器暂停时不回报视频帧，低刷新屏也可能一直达不到连续绘制条件。
        const visible=current.presented || !v.requestVideoFrameCallback || elapsed>=250
        const fresh=gap>0 && gap<45 && performance.now()-now<45
        stable=visible && fresh && v.readyState>=3 && !v.seeking ? stable+1 : 0
        if (stable>=4 || elapsed>=1000) {
          current.started=true
          resume()
        } else openingFrame=requestAnimationFrame(paint)
      }
      openingFrame=requestAnimationFrame(paint)
    }
    function resume() {
      if (suspended() || stopped) return
      if (waiting) {
        if (next?.ready) show()
        else if (!next && current.v && !timer && automatic()) advance()
        return
      }
      const v=current.v
      if (!v) return
      if (mode==='greet' && !current.started) return primeGreet(v)
      requestFrame()
      if (!v.paused) return
      v.play().catch(error=>{
        if (suspended() || v!==current.v || waiting || error.name==='AbortError') return
        if (!v.muted && error.name==='NotAllowedError') {
          muted=v.muted=true
          container.dispatchEvent(new Event('lionmuted'))
          resume()
        }
        else { stopClock(); notify(current.key) }
      })
    }
    function show() {
      if (!next || !waiting || !next.ready || timer || suspended()) return
      stopClock()
      if (current.v) {
        current.v.onended=current.v.onerror=null
        current.v.style.visibility='hidden'
      }
      current=next
      next=null
      const {key,v,brain,report}=current
      if (brain) mind=brain
      waiting=false
      poster.style.visibility='hidden'
      canvas.style.visibility='visible'
      v.style.visibility='visible'
      v.muted=mode!=='greet'||muted
      v.onended=finish
      container.dataset.clip=key
      publish(0)
      drift=mind.steps===0 ? 80 : 112+Math.floor(Math.random()*200)
      resume()
      if (report) onTouch?.(current.clip.title)
    }
    function load(key,clip,brain,report=false) {
      const v=videos.find(el=>el!==current.v)
      const job=next={key,clip,brain,report,v,f:0,ready:false}
      const ready=()=>{
        if (dead || next!==job || v.seeking || v.readyState<2) return
        job.ready=true
        v.onloadeddata=v.onseeked=null
        show()
      }
      v.onended=null
      v.onloadeddata=v.onseeked=ready
      v.onerror=()=>{
        if (dead || next!==job && current!==job) return
        if (clip.intro) {
          if (current===job) { stopClock();waiting=true }
          load(key,idle)
          return
        }
        if (current===job) { stopClock(); stopped=true }
        else next=null
        notify(key)
        if (interactive && !dead && waiting && current.v && !stopped) advance()
      }
      v.muted=true
      if (v.getAttribute('src')!==clip.src || v.error) {
        v.src=clip.src
        v.load()
      } else {
        v.pause()
        if (v.currentTime) v.currentTime=0
        ready()
      }
      // 首格可能先于 loadeddata 抵达。直接在装片时观察，暂停时也能显示这一格。
      if (mode==='greet' && v.requestVideoFrameCallback) {
        const id=v.requestVideoFrameCallback((_,meta)=>{
          if (dead || stopped) return
          job.presented=Math.round(meta.mediaTime*30)===0
          ready()
        })
        events.signal.addEventListener('abort',()=>v.cancelVideoFrameCallback(id),{once:true})
      }
    }
    function prepare() {
      const brain=Object.assign(Object.create(Mind.prototype),mind,{history:new Map(mind.history)})
      if (current.v) brain.done(current.key,(current.f+1)/30)
      const touch=brain.nextTouch
      const key=choose(brain,lion,available)
      if (!key) return
      const clip=LionFilms.get(lion,key)
      if (clip.from!==brain.position) throw new Error('动作接点不匹配：'+key)
      load(key,clip,brain,!!touch&&!brain.nextTouch)
    }
    function advance() {
      clearTimeout(timer)
      timer=0
      if (dead || stopped || !interactive) return
      if (suspended()) return
      if (next) show()
      else prepare()
    }
    function finish() {
      if (dead || waiting || stopped) return
      stopClock()
      waiting=true
      if (!interactive) {
        publish(current.clip.n-1)
        stopped=true
        onEnd?.()
        return
      }
      if (!automatic()) return
      if (!mind.nextTouch && ['watch','quiet','peek','yawn'].includes(current.key))
        timer=setTimeout(advance,350+Math.random()*900)
      else advance()
    }
    function free() {
      const {key,clip,f}=current
      if (key==='idle') return LionBridge.starts[f]<0
      if (key==='watch') return (f>=14&&f<26) || (f>=80&&f<=88) || f>=171
      return key==='quiet' && clip.track[f][1]>=295 && !(f>42&&f<53 || f>134&&f<156)
    }
    function tick(_,meta) {
      frameRequest=0
      if (suspended() || waiting || stopped) return
      const {v,clip,key}=current
      const frame=Math.min(clip.n-1,Math.round((meta?.mediaTime??v.currentTime)*30))
      if (!v.seeking && frame!==current.f) {
        publish(frame)
        if (interactive) {
          if ((mind.nextTouch || key==='idle' && frame>=drift) && free()) { finish(); return }
          if (key==='pet' && pointer?.stroke && frame>=60 && !mind.nextTouch) v.currentTime=24/30
          if (!next && automatic() && frame>=Math.min(clip.n, key==='idle'?drift:Infinity)-16) prepare()
        }
      }
      requestFrame()
    }
    function react(kind='tap',side='centre') {
      if (!interactive || stopped || suspended() || !['tap','nose','stroke','gift','surprise'].includes(kind)) return
      mind.touch(kind,side)
      next=null
      if (waiting) advance()
      else if (free()) finish()
      else prepare()
    }

    function point(e) {
      const r=stage.getBoundingClientRect()
      return [(e.clientX-r.left)*1280/r.width,(e.clientY-r.top)*720/r.height]
    }
    function stroke() {
      if (!pointer || pointer.stroke) return
      pointer.stroke=true
      react('stroke',pointer.side)
    }
    function down(e) {
      if (!e.isPrimary || e.button!==0 || pointer || suspended()) return
      const [x,y]=point(e)
      const [a,b,c,d,slots]=current.clip.track[current.f]
      const z=Math.max(.66,...slots.map(m=>m[3]))
      const head=((x-a)/(247*z))**2+((y-b)/(242*z))**2<=1
      if (!head && ((x-c)/(255*z))**2+((y-d+120)/(173*z))**2>1) return
      container.setPointerCapture(e.pointerId)
      pointer={id:e.pointerId,x,y,head,nose:Math.hypot(x-a,y-b-15)<63*z,side:x<a?'left':'right'}
      if (head) pointer.timer=setTimeout(stroke,310)
    }
    function move(e) {
      if (pointer?.id!==e.pointerId || !pointer.head) return
      const [x,y]=point(e)
      if (Math.hypot(x-pointer.x,y-pointer.y)>17) stroke()
    }
    function release(e) {
      if (!pointer || e && e.pointerId!==pointer.id) return
      const p=pointer
      pointer=null
      clearTimeout(p.timer)
      if (container.hasPointerCapture(p.id)) container.releasePointerCapture(p.id)
      if (!p.stroke && e?.type==='pointerup') react(p.nose?'nose':'tap',p.side)
    }
    if (interactive) {
      listen(container,'pointerdown',down)
      listen(container,'pointermove',move)
      for (const type of ['pointerup','pointercancel','lostpointercapture']) listen(container,type,release)
      listen(container,'keydown',e=>{
        if (e.key==='Enter'||e.key===' ') { e.preventDefault(); if (!e.repeat) react() }
      })
      listen(container,'click',e=>{ if (!e.detail) react() })
    }
    function pause() {
      paused=true
      release()
      stopClock()
    }
    listen(document,'visibilitychange',()=>{ if (document.hidden) { release();stopClock() } else resume() })
    function destroy() {
      if (dead) return
      dead=true
      pause()
      clearTimeout(timer)
      events.abort()
      observer.disconnect()
      poster.onerror=poster.onload=null
      poster.removeAttribute('src')
      for (const v of videos) {
        v.onended=v.onerror=v.onloadeddata=v.onseeked=null
        v.muted=true
        v.pause()
        v.removeAttribute('src')
        v.load()
      }
      stage.remove()
      mounted.delete(container)
      for (const k of ['clip','frame','lion']) delete container.dataset[k]
    }
    const api={destroy,react,pause,play(){paused=false;resume()},
      mute(value){ muted=!!value; if (!dead && current.v && mode==='greet') current.v.muted=muted },
      dress(value){ if (!dead) { wear=outfit(value);draw() } }}
    mounted.set(container,api)
    container.dataset.lion=lion
    const opening=!interactive && mode!=='still' && LionFilms.has(lion,mode) ? LionFilms.get(lion,mode) : null
    if (opening) current={key:mode,clip:opening,f:0}
    container.dataset.clip=current.key
    poster.onload=()=>{ canvas.style.visibility='visible' }
    poster.onerror=()=>{ poster.style.visibility='hidden';notify('poster') }
    if (opening?.poster || LionFilms.has(lion,'idle')) poster.src=opening?.poster || idle.poster
    else queueMicrotask(()=>notify('poster'))
    publish(0)
    if (opening) load(mode,opening)
    else if (interactive && !reduced) {
      // 试养直接从该狮站姿起，避免为切换候选先读三十秒的全段待机。
      if (mode==='trial' && routes[lion].stand.split(' ').every(available)) {
        mind.tour=routes[lion].stand.split(' ')
        prepare()
      } else if (LionFilms.has(lion,'idle')) {
        const short=LionFilms.has(lion,'intro')
        load('idle',short ? {...LionFilms.get(lion,'intro'),intro:true} : idle)
      }
      else if (available('tap')) load('tap',LionFilms.get(lion,'tap'))
      else queueMicrotask(()=>notify('idle'))
    } else if (!interactive && mode!=='still') queueMicrotask(()=>notify(mode))
    return api
  }

  window.LionPlayer=Object.freeze({mount})
})()
