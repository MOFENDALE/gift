// V6.1 · 透明角色与佩戴共用 1280 × 720 的原画坐标。容器的取景由产品页负责。
;(() => {
  'use strict'
  const mounted = new WeakMap()
  const back = {front:'home',left:'square',right:'center',east:'brake',west:'halt',sit:'up',
    down:'rise',side:'lieback',belly:'curlback',away:'back',distant:'seek',far:'approach'}
  const mobilePoses = new Set(['left','right','east','west','away','distant','far'])
  const linger = new Set(['watch','quiet','peek','yawn'])
  // 对照原动作的眨眼、转耳、尾梢与挂点。旧版 starts<0 只代表没有过渡片。
  const exits={
    idle:[[0,20],[79,91],[229,276],[529,565],[724,741],[855,899]],
    watch:[[0,6],[14,16],[28,30],[85,89],[170,185]],
    quiet:[[0,28],[37,43],[52,62],[91,120],[154,166],[219,242]]
  }
  const neutral=(key,f)=>exits[key]?.some(([a,b])=>a<=f && f<=b) ||
    (f===0 && ['listen','knead','scent','doze'].includes(key))
  // 只在这段姿态里发生触摸才进回正片。每个入口的首格与原片对应帧同姿。
  const turns={
    idle:[[21,44],[92,112],[113,138],[139,166],[167,194],[195,218]],
    watch:[[31,55],[90,115],[116,143]],
    quiet:[[167,190]],
    chase:[[0,23]],
    // 等贴鼻、落掌或耳动处再转向手指，保住抬爪中的支撑关系。
    listen:[[0,46],[47,80],[81,132]],
    knead:[[0,34],[35,82],[83,122]],
    doze:[[0,44],[45,96],[97,144]]
  }
  function returnCut(key,f){
    const cut=turns[key]?.find(([start,end])=>start<=f && f<=end)?.[1]
    return cut && {key:(key==='idle'?'exit':key)+cut,source:key,cut}
  }
  const easing = t => t*t*(3-2*t)
  // 小蝶的停落、起飞和追逐共用视频帧钟。坐标是画右的飞行弧，反向只反投落点。
  const flight={
    sniff:[[0,1000,660],[14,845,524],[33,740,598],[44,710,640],[60,716,641],[73,775,554],[83,830,560]],
    turn:[[0,830,560],[12,889,496],[29,920,441],[48,1006,388],[68,1035,421]],
    walk:[[0,1035,421],[18,1080,345],[36,1150,381],[55,1196,310],[76,1330,180]]
  }
  function butterfly(ctx,key,f,n,side){
    const path=key==='sniff'?'sniff':['turn','right'].includes(key)?'turn':
      ['walk','passby','run','dash'].includes(key)?'walk':null
    if(!path)return
    const t=path==='walk'?81*f/(n-1):f, points=flight[path]
    if(path==='walk' && t>76)return
    let i=1
    while(points[i][0]<t)i++
    const [a,x,y]=points[i-1], [b,X,Y]=points[i]
    const u=(t-a)/(b-a), v=easing(u)
    const perch=path==='sniff' && t>=44 && t<=60
    const phase=(path==='sniff'?0:path==='turn'?83:151)+f
    ctx.save()
    ctx.translate(640+side*(x+(X-x)*v-640), y+(Y-y)*v-(perch?1:8)*Math.sin(Math.PI*u))
    ctx.rotate(side*(perch?.08:.48)+.13*Math.sin(phase*.39))
    ctx.globalAlpha=path==='sniff'?Math.min(1,t/8):1
    const flutter=perch?.46+.17*Math.cos(f*.41):.65+.34*Math.sin(phase*1.16)
    ctx.lineWidth=2
    ctx.strokeStyle='#753216'
    for(const sign of [-1,1]){
      ctx.save()
      ctx.scale(sign*flutter,1)
      ctx.fillStyle='#eb7330'
      ctx.beginPath()
      ctx.moveTo(0,4)
      ctx.bezierCurveTo(9,30,31,13,19,2)
      ctx.bezierCurveTo(41,-29,14,-32,0,-3)
      ctx.closePath()
      ctx.fill()
      ctx.stroke()
      ctx.fillStyle='#ffe79d'
      ctx.beginPath()
      ctx.ellipse(14,-10,4,10,.8,0,Math.PI*2)
      ctx.fill()
      ctx.beginPath()
      ctx.arc(13,9,3,0,Math.PI*2)
      ctx.fill()
      ctx.beginPath()
      ctx.moveTo(0,-5)
      ctx.quadraticCurveTo(1,-13,7,-15)
      ctx.stroke()
      ctx.restore()
    }
    ctx.fillStyle='#622812'
    ctx.beginPath()
    ctx.ellipse(0,1,3,10,0,0,Math.PI*2)
    ctx.fill()
    ctx.restore()
  }
  const layer = 'position:absolute;inset:0;width:100%;height:100%;display:block;pointer-events:none;'

  function outfit(wear) {
    if (!Array.isArray(wear) || wear.length !== 3 ||
      ![...wear].every(i => Number.isInteger(i) && i >= -1 && i < 8))
      throw new RangeError('佩戴需要三个位置，每格填 -1 或 0 到 7。')
    return [...wear]
  }

  function mount(container, {lion='red',scene='C',mode='home',wear=[-1,-1,-1],muted=true,onEnd,onTouch}={}) {
    if (!Object.hasOwn(Family,lion) || !['A','B','C'].includes(scene) ||
      !['home','trial','still','gift','greet'].includes(mode)) throw new RangeError('请确认醒狮、场景和播放方式。')
    wear=outfit(wear)
    const idle=LionFilms.get(lion,'idle')
    mounted.get(container)?.destroy()
    const events=new AbortController()
    const listen=(el,name,fn)=>el.addEventListener(name,fn,{signal:events.signal})
    const interactive=mode==='home'||mode==='trial'
    let opening=!interactive && mode!=='still' && LionFilms.has(lion,mode) ? LionFilms.get(lion,mode) : null
    const track=mode==='greet' && window.Tempo61?.[lion]
    const fps=Array.isArray(track) && track.length===opening?.n*2 ? 60 : 30
    if(fps===60) opening={...opening,src:'tempo/'+lion+'.webm',n:track.length,track}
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
    // meet、right 和专场都有远侧挂饰首次转出。与画笔的临时画布使用相同的上下文提示。
    const ctx=canvas.getContext('2d',{willReadFrequently:true})
    const missing=new Set()
    let mind=window.Mind61 ? new Mind61(lion,scene) : new Mind(scene)
    mind.position='stand'
    let current={key:'still',clip:idle,f:0}, next=null
    let dead=false, paused=false, waiting=true, stopped=false, painted=false
    let clock=0, pointer=null, timer=0, frameRequest=0, openingFrame=0, drift=0, width=1, offset=0
    let ripple, voice
    const suspended=()=>dead||paused||document.hidden
    const automatic=()=>!reduced || mind.nextTouch || mind.tour.length

    // 侧行和追尾时把取景缓缓放宽，接片两端保持相同的倍率及原来的落脚线。
    function frameStage() {
      const {key,clip,f}=current
      const exit=mobilePoses.has(clip.from), enter=mobilePoses.has(clip.to)
      let t=0
      if (key==='chase' || key==='chase23') {
        // 欢迎页取景最紧。F008 尾尖已到左缘，先让半步；F023 四掌未动，还能回望。
        const lead=Math.min(.5,Math.max(0,(.8-width)*5))
        if(key==='chase23')t=lead*(1-f/(clip.n-1))
        else if(f<=23)t=lead*Math.sin(Math.PI/2*Math.min(1,f/9))
        else t=Math.min(1,lead+(1-lead)*(f-23)/25,(clip.n-1-f)/37)
      } else if (exit && enter) t=1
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
      // 侧行时透明底左右各多留 1 CSS 像素。Edge 首次缩到刚好贴边时会漏送约两格。
      width=Math.min(1,(p.width+2)/r.width)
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
      if(mind.moth){
        butterfly(ctx,key,f,clip.n,mind.moth)
        painted=true
      }
    }
    function publish(tick) {
      const elapsed=tick-current.f
      current.f=tick
      // 专场可用原生 60 帧。佩带逐样本绘制，产品进度和收线仍按原 30 帧编号。
      const frame=fps===60?Math.floor(tick/2):tick
      if(fps===60)container.dataset.tick=tick
      if(fps===30 || +container.dataset.frame!==frame)container.dataset.frame=frame
      if(current.key==='greet'){
        voice?.sync()
        // 夹住信后吊绳仍在回收，画外接线要保持到片内绳尾离开的末格。
        const {clip}=current
        const visible=frame>=clip.appear && frame<=(clip.endLine??clip.catch+25)
        if(visible!==!!current.line) {
          current.line=visible
          if(visible)container.dataset.line='on'
          else delete container.dataset.line
        }
      }
      frameStage()
      draw(elapsed>0 ? Math.min(.08,elapsed/fps) : 0)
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
        key=back[(Library[key] || window.Daily61?.[lion]?.[key]).to]
      }
      return true
    }
    function stopClock() {
      clock++
      if (openingFrame) {
        cancelAnimationFrame(openingFrame)
        openingFrame=0
      }
      const v=current.v
      if (!v) return
      v.pause()
      voice?.sync()
      // 暂停前已有一帧送去合成时，允许该帧最后一次更新挂饰。换片和销毁仍撤销回调。
      if (frameRequest && (dead || !suspended() || !v.requestVideoFrameCallback)) {
        if (v.cancelVideoFrameCallback) v.cancelVideoFrameCallback(frameRequest)
        else cancelAnimationFrame(frameRequest)
        frameRequest=0
      }
    }
    function requestFrame() {
      const v=current.v
      if (frameRequest || suspended() || waiting || stopped) return
      const frame=current.tick
      frameRequest=v.requestVideoFrameCallback ? v.requestVideoFrameCallback(frame) : requestAnimationFrame(frame)
    }
    // 挂载首片等首姿稳定。预读的后续片只给接点一次合成机会，避免首帧上传占掉 F001。
    function prime(v) {
      if (openingFrame) return
      const since=performance.now()
      let previous, elapsed=0, stable=0
      function paint(now) {
        openingFrame=0
        if (suspended() || stopped || v!==current.v) return
        if (!current.first) {
          if (now<=since) openingFrame=requestAnimationFrame(paint)
          else { current.started=true;resume() }
          return
        }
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
      if (!current.started) return prime(v)
      requestFrame()
      if (!v.paused) return
      const token=clock
      v.play().catch(error=>{
        if (token!==clock || suspended() || v!==current.v || waiting || error.name==='AbortError') return
        if (!v.muted && error.name==='NotAllowedError') {
          mute(true)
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
      const {key,v,brain,report,clip,via}=current
      if (brain) mind=brain
      // 只向 Mind 登记主动作。回正片不占一个性格选择，也不吃掉触摸。
      if (via) mind.done(via.source,(via.cut+1)/30)
      waiting=false
      poster.style.visibility='hidden'
      canvas.style.visibility='visible'
      v.style.visibility='visible'
      v.muted=mode!=='greet'||muted
      if(mode==='greet' && window.LionVoice && (fps===60 || clip.src==='films/'+lion+'/greet.webm')){
        voice=window.LionVoice.attach(v,'films/'+lion+'/voice.webm',{onBlocked(){
          muted=true
          container.dispatchEvent(new Event('lionmuted'))
        }})
      }
      const job=current
      job.tick=(time,meta)=>{ if (current===job) tick(time,meta) }
      v.onended=()=>{ if (current===job) finish() }
      container.dataset.clip=key
      publish(0)
      // 首段退出时耳朵已落、尾尖已收。长待机保留完整望远，眼睛回到人身上再转场。
      drift=clip.intro ? 85 : 246+Math.floor(Math.random()*21)
      resume()
      if (via) prepare()
      if (report) onTouch?.(current.clip.title)
    }
    function load(key,clip,brain,report=false,via=null) {
      // 连续点按同一动作只更新意图，不重启已在读取的片。
      if (next?.clip.src===clip.src && !next.v.error) {
        Object.assign(next,{brain,report})
        show()
        return
      }
      const v=videos.find(el=>el!==current.v)
      const job=next={key,clip,brain,report,via,v,f:0,first:!current.v,ready:false}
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
        if (via && current!==job && !dead) {
          // 缺少回正片时继续原动作，等安全出口。不能在已停的歪头姿上直切。
          if(waiting){waiting=false;resume()}
          prepare()
          return
        }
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
      if (job.first && v.requestVideoFrameCallback) {
        const id=v.requestVideoFrameCallback((_,meta)=>{
          if (dead || stopped || job!==next && job!==current) return
          job.presented=Math.round(meta.mediaTime*fps)===0
          ready()
        })
        events.signal.addEventListener('abort',()=>v.cancelVideoFrameCallback(id),{once:true})
      }
    }
    function prepare() {
      if (mind.nextTouch && current.v && !waiting) {
        const via=returnCut(current.key,current.f)
        if (via && !missing.has(via.key) && LionFilms.has(lion,via.key)) {
          load(via.key,LionFilms.get(lion,via.key),null,false,via)
          if (current.f===via.cut) finish()
          return
        }
      }
      const brain=mind.clone ? mind.clone() :
        Object.assign(Object.create(Mind.prototype),mind,{tour:mind.tour.slice(),history:new Map(mind.history)})
      if (current.v && !current.via) {
        const {key,clip,f}=current
        const end=key==='idle'?Math.min(drift+1,clip.n):clip.n
        brain.done(key,(waiting?f+1:Math.max(f+1,end))/30)
      }
      const touch=brain.nextTouch
      const key=brain.choose(available)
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
      if(next?.via && current.f!==next.via.cut) {
        // 最后一拍或 ended 直接越过了回正入口，原片已回到正常接点。
        publish(current.clip.n-1)
        prepare()
        return
      }
      if (!interactive) {
        publish(current.clip.n-1)
        stopped=true
        onEnd?.()
        return
      }
      if (!automatic()) return
      if (!mind.nextTouch && linger.has(current.key))
        timer=setTimeout(advance,90+Math.random()*200)
      else advance()
    }
    const free=()=>neutral(current.key,current.f)
    function tick(_,meta) {
      frameRequest=0
      if (dead || waiting || stopped) return
      const {v,clip,key}=current
      const frame=Math.min(clip.n-1,Math.round((meta?.mediaTime??v.currentTime)*fps))
      if (suspended()) {
        if (meta && frame!==current.f) publish(frame)
        return
      }
      // 长抚回环的 F024 可能已提交但 seeked 尚未触发，视频回调的媒体时间优先。
      if ((meta || !v.seeking) && frame!==current.f) {
        // 日常首尾是同一落脚姿。预读到位时就在末姿交接，不把同姿再等一格。
        if(interactive && next?.ready && frame===clip.n-1 && !linger.has(key)) {
          current.f=frame
          finish()
          return
        }
        publish(frame)
        if (interactive) {
          if (next?.via && frame>=next.via.cut) {
            if (frame===next.via.cut) { finish();return }
            // 回调跨过指定帧，不倒跳到已错过的入口，按实际姿势重新选。
            prepare()
            if (waiting) return
          }
          if ((mind.nextTouch || key==='idle' && frame>=drift) && free()) { finish(); return }
          if (key==='pet' && pointer?.stroke && frame>=60 && !mind.nextTouch) v.currentTime=24/30
          if (!next && automatic() && frame>=Math.min(clip.n, key==='idle'?drift:Infinity)-20) prepare()
        }
      }
      requestFrame()
    }
    function react(kind='tap',side='centre') {
      if (!interactive || stopped || suspended() || !['tap','nose','stroke','gift','surprise'].includes(kind)) return
      if(!waiting && !mind.nextTouch && current.f<current.clip.n-12 &&
        (current.key==='tap' && (kind==='tap'||kind==='nose') ||
         current.key==='pet' && kind==='stroke' && current.f<60))return
      mind.touch(kind,side)
      if (waiting) {
        if(next?.via)return
        clearTimeout(timer)
        timer=0
        prepare()
      } else if (free()) {
        // 取消自动计划，已到接点时马上装入最新回应。
        stopClock()
        waiting=true
        prepare()
      } else prepare()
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
    // 只标出实际命中的触点。动作仍等到接点，onTouch 也只在接片时调用。
    function feedback(x,y) {
      if(reduced || !stage.animate)return
      if(!ripple) {
        ripple=part('span')
        ripple.style.cssText+='inset:auto;width:6%;height:auto;aspect-ratio:1;border-radius:50%;'+
          'border:1.5px solid #fff6cc;box-shadow:0 0 0 1px #af512d66;opacity:0;'
      }
      ripple.style.left=x*100/1280+'%'
      ripple.style.top=y*100/720+'%'
      ripple.getAnimations().forEach(a=>a.cancel())
      ripple.animate([{transform:'translate(-50%,-50%) scale(.28)',opacity:.86},
        {transform:'translate(-50%,-50%) scale(1)',opacity:0}],{duration:300,easing:'ease-out'})
    }
    function down(e) {
      if (!e.isPrimary || e.button!==0 || pointer || suspended()) return
      const [x,y]=point(e)
      const [a,b,c,d,slots]=current.clip.track[current.f]
      const z=Math.max(.66,...slots.map(m=>m[3]))
      const head=((x-a)/(247*z))**2+((y-b)/(242*z))**2<=1
      if (!head && ((x-c)/(255*z))**2+((y-d+120)/(173*z))**2>1) return
      container.setPointerCapture(e.pointerId)
      feedback(x,y)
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
    listen(window,'pagehide',()=>{release();stopClock()})
    listen(window,'pageshow',e=>{if(e.persisted)resume()})
    function mute(value) {
      muted=!!value
      if(dead || !current.v || mode!=='greet')return
      if(voice)voice.mute(muted)
      else current.v.muted=muted
    }
    function destroy() {
      if (dead) return
      dead=true
      pause()
      voice?.destroy()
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
      for (const k of ['clip','frame','tick','lion','line']) delete container.dataset[k]
    }
    const api={destroy,react,pause,play(){paused=false;resume()},
      mute,
      dress(value){ if (!dead) { wear=outfit(value);draw() } }}
    mounted.set(container,api)
    container.dataset.lion=lion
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
      if (mode==='trial') {
        if(mind.trial) mind.trial(container.parentElement?.dataset?.view==='welcome')
        else mind.tour=['meet','hello']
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
