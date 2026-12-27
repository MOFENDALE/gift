// 由 measure.cjs 装在独立的测试页，产品不加载。只记录元数据，计时期间不读回画布。
module.exports = function probe({route,inputs,fps=30}) {
  const stage=document.getElementById('stage')
  const readTick=()=>Number(stage.dataset.tick??stage.dataset.frame)
  const phone=document.getElementById('phone')
  const start=performance.now()
  const ms=n=>Math.round(n*100)/100
  const now=()=>ms(performance.now()-start)
  const data={clips:[],events:[],tasks:[],errors:[]}
  const mark=(event,value)=>data.events.push([event,now(),value])
  if (PerformanceObserver.supportedEntryTypes.includes('longtask')) {
    new PerformanceObserver(list=>{
      for(const t of list.getEntries())data.tasks.push([ms(t.startTime-start),ms(t.duration)])
    }).observe({type:'longtask'})
  }
  stage.addEventListener('lionmissing',e=>data.errors.push(e.detail.key))
  stage.addEventListener('lionmuted',()=>mark('refused'))
  for(const event of ['pagehide','pageshow'])window.addEventListener(event,()=>mark(event))
  document.addEventListener('click',e=>{
    const name=e.target.closest('[data-go]')?.dataset.go
    if (name) mark('click',name)
  },true)
  for (const type of ['pointerdown','pointerup','pointercancel'])
    stage.addEventListener(type,()=>mark(type),true)

  // 仅连续接片项目固定选片顺序。保留产品里的预读、换帧、交互和视频时钟。
  if(route.length){
    const Type=window.Mind61 || Mind
    const choose=Type.prototype.choose
    Type.prototype.choose=function(...args) {
      const key=route[this.steps-1]
      if(!key || this.nextTouch)return choose.apply(this,args)
      if((Library[key] || window.Daily61?.[this.lion]?.[key])?.from!==this.position)throw new Error('接点不同 '+key)
      this.tour=[]
      return key
    }
  }

  const paint=Ornaments.bands
  let overlay=null, draws=0
  Ornaments.bands=function(ctx,track,wear,dt) {
    if(stage.contains(ctx.canvas)){overlay={track,wear};draws++}
    return paint.call(this,ctx,track,wear,dt)
  }
  const {mount}=LionPlayer
  let actor
  // 音频按需创建且不插入页面，只在测试页旁听。绝不把静音视频里的解码量当作开声成功。
  let voice=null
  const create=document.createElement.bind(document)
  document.createElement=(tag,...args)=>{
    const el=create(tag,...args)
    if(tag==='audio')voice=el
    return el
  }
  window.meter={data,mark,get actor(){return actor}}
  window.LionPlayer={mount(node,opts) {
    if (node!==stage) return mount(node,opts)
    const {lion,mode,wear}=opts
    mark('mount',[lion,mode,wear])
    let current=null,clip=null,visible=null,closed=false,ordinal=-1
    const ids=new Map(), first=new Map()
    const quality=(r,v)=>{
      const q=v.getVideoPlaybackQuality()
      r.total=q.totalVideoFrames
      r.dropped=q.droppedVideoFrames
      r.audio=v.webkitAudioDecodedByteCount
      r.muted=v.muted
      if(voice && r.key==='greet'){
        r.voiceBytes=voice.webkitAudioDecodedByteCount
        r.extraVideo=voice.webkitVideoDecodedByteCount
        r.voicePaused=voice.paused && voice.muted
      }
    }
    const videos=()=>Array.from(node.querySelectorAll('video'))
    const api=mount(node,{...opts,
      onTouch:name=>{mark('touch',name);opts.onTouch?.(name)},
      onEnd:()=>{mark('end',stage.dataset.frame);opts.onEnd?.()}
    })
    function checkLayer(f) {
      const track=clip.track[f][4]
      const wearing=wear.some((id,i)=>id>=0 && !(i===0 && current.key==='gift' && f<23))
      if(wearing && (!overlay || !draws || (overlay.track!==track &&
          JSON.stringify(overlay.track)!==JSON.stringify(track))))current.layerMismatch.push(f)
      draws=0
    }
    function change(){
      const {clip:key}=node.dataset
      const v=members.find(el=>el.style.visibility==='visible')
      if(!v || closed)return
      const frame=readTick()
      if(fps===60 && (node.dataset.tick==null || Math.floor(frame/2)!==+node.dataset.frame))
        data.errors.push('60 帧与产品进度不符 '+frame)
      if(v!==visible){
        visible=v
        if(!/^(exit|watch|quiet|chase|listen|knead|doze)\d+$/.test(key))ordinal++
        clip=LionFilms.get(lion,key==='idle' && v.src.endsWith('/intro.webm')?'intro':key)
        if(fps===60){
          const track=Tempo61[lion]
          clip={src:'tempo/'+lion+'.webm',n:track.length,track}
        }
        const src=v.getAttribute('src')
        if(new URL(clip.src,location.href).href!==v.src)data.errors.push('片源 '+src)
        current={lion,key,n:clip.n,src,show:now(),samples:[],layerMismatch:[],sync:[],media:[]}
        if(key==='greet'){
          const cut=window.Shows61?.[lion]??{appear:171,catch:322,drop:478,open:clip.n-1}
          current.marks={appear:cut.appear,catch:cut.catch,endLine:cut.endLine,drop:cut.drop,open:cut.open}
          if(fps===60)for(const name in current.marks)
            current.marks[name]=current.marks[name]*2+(name==='endLine'?1:0)
        }
        data.clips.push(current)
        // 隐藏预载的 F000 只在换片后记为可见，不算入该片原速间隔。
        if(first.get(v)?.src===v.currentSrc)current.prepared=first.get(v).sample
        first.delete(v)
      }
      checkLayer(frame)
      current.published=frame
      const input=inputs?.[ordinal]
      if(input && !current.intent && frame>=input.at && key===input.key){
        current.intent={kind:input.kind,frame,t:now()}
        mark('request',current.intent)
        api.react(input.kind)
      }
    }
    const members=videos()
    const observer=new MutationObserver(change)
    observer.observe(stage,{attributes:true,attributeFilter:['data-frame','data-tick','data-clip']})
    for(const v of members) {
      for(const name of ['play','playing','pause','waiting','ended','volumechange','seeking','seeked']){
        v.addEventListener(name,()=>{
          if(closed || visible!==v)return
          current.media.push([name,now(),Math.round(v.currentTime*fps),v.muted])
          if(name==='ended'){current.ended=now();quality(current,v)}
        })
      }
      function frame(_,m){
        if(closed)return
        const f=Math.round(m.mediaTime*fps), t=now()
        const sample=[f,t,m.presentedFrames,ms(m.presentationTime-start),
          ms(m.expectedDisplayTime-start),v.getVideoPlaybackQuality().droppedVideoFrames]
        if(f===0 && v!==visible)first.set(v,{src:v.currentSrc,sample})
        if(v===visible) {
          const r=current
          quality(r,v)
          if(voice && !voice.paused && !voice.muted && !voice.seeking && voice.readyState>=2){
            if(!v.muted)data.errors.push('两路声音重复')
            ;(r.voice??=[]).push([f,ms(1000*(voice.currentTime-v.currentTime))])
          }
          r.samples.push(sample)
          // 在已送帧、播放器可能尚未收到它的时刻暂停，复现玄雷末格挂饰落后一帧。
          if(window.meter.pauseAt && f>=window.meter.pauseAt){
            window.meter.pauseAt=0
            mark('pause',f)
            api.pause()
          }
          // 本次合成前对照已发布帧。避免将回调注册顺序误算为叠层滞后。
          requestAnimationFrame(()=>{
            if(!closed && current===r && readTick()!==f)
              r.sync.push([f,readTick(),now()])
          })
        }
        ids.set(v,v.requestVideoFrameCallback(frame))
      }
      ids.set(v,v.requestVideoFrameCallback(frame))
    }
    actor={...api,destroy(){
      if(closed)return
      closed=true
      observer.disconnect()
      if(current)quality(current,visible)
      for(const [v,id] of ids)v.cancelVideoFrameCallback(id)
      api.destroy()
      if(voice && (!voice.paused || !voice.muted || voice.hasAttribute('src')))
        data.errors.push('过渡音轨未卸载')
      voice=null
      if(members.some(v=>!v.paused||!v.muted||v.isConnected||v.hasAttribute('src')))
        data.errors.push('旧片未卸载')
      mark('destroy',[lion,mode])
    }}
    change()
    return actor
  }}
  new MutationObserver(()=>mark('view',phone.dataset.view)).observe(phone,{attributes:true,attributeFilter:['data-view']})
  const modern=!!window.Shows61
  new MutationObserver(()=>mark('cord',[modern?stage.dataset.line==='on':stage.classList.contains('cord'),
    readTick()])).observe(stage,{attributes:true,attributeFilter:[modern?'data-line':'class']})
}
