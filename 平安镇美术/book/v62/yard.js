// 一张固定的地面。视频内只记录这一步的位移，下一镜从落脚点出发。
;(()=>{
  const mounted=new WeakMap()
  const exits={intro:[44],listen:[46,80,132],knead:[34,82,122],doze:[44,96,144],
    quiet:[190],watch:[55,115,143],hesitation:[21,50]}
  const common={intro:[[0,20],[79,89]],quiet:[[0,28],[37,43],[52,62],[91,120],[154,166],[219,242]],
    watch:[[0,6],[14,16],[28,30],[85,89],[170,185]]}
  const neutral=(k,f)=>common[k]?.some(([a,b])=>a<=f&&f<=b)
  const clamp=x=>Math.max(-1,Math.min(1,x))
  const ease=x=>.5-.5*Math.cos(Math.PI*Math.max(0,Math.min(1,x)))
  function butterfly(ctx,key,f,n,side,leaving){
    const path=key==='sniff'?0:['turn','right'].includes(key)?1:
      key.startsWith('glance')?2:['run','walk','passby','dash'].includes(key)?3:-1
    if(path<0)return
    const u=f/(n-1)
    const arc=[
      [[945,480],[817,574],[716,619],[731,637],[824,523]],
      [[824,523],[883,393],[1058,357],[1149,313],[1150,252]],
      [[1150,252],[1140,167],[1087,133],[1144,184],[1150,252]],
      [[1150,252],[1168,195],[1191,167],[1221,152],[1230,87]]
    ][path]
    const i=Math.min(3,Math.floor(4*u)),t=ease(4*u-i)
    const [x,y]=arc[i].map((v,j)=>v+(arc[i+1][j]-v)*t)
    // 放弃追逐时仍让蝶飞完离场弧，触摸可先转移注意力。
    const exit=leaving?ease((f-n+15)/14):0
    const a=640+side*(x-640+54*exit),b=y+Math.sin(6*Math.PI*u)*7-103*exit
    ctx.save()
    ctx.translate(a,b)
    ctx.globalAlpha=(path===0?ease(f/11):path===3?ease((.8-u)*3):1)*(1-exit)
    ctx.rotate(side*.36)
    // 青翅与朱金毛、橘灯分色，合翼时仍留出一线金斑。
    ctx.scale(1.03+.46*Math.sin(f*.71),1.35)
    ctx.lineWidth=2.5;ctx.strokeStyle='#123e4c'
    for(const dir of [1,-1]){
      ctx.scale(-1,1)
      ctx.fillStyle='#48c1bd'
      ctx.beginPath();ctx.moveTo(0,5)
      ctx.bezierCurveTo(14,25,28,16,20,3)
      ctx.bezierCurveTo(42,-30,12,-32,0,-5)
      ctx.fill();ctx.stroke()
      ctx.fillStyle='#fff2ac';ctx.beginPath()
      ctx.ellipse(14,-9,4,9,.68,0,7);ctx.fill()
      ctx.beginPath();ctx.arc(12,8,3,0,7);ctx.fill()
    }
    ctx.fillStyle='#123e4c';ctx.fillRect(-2,-8,4,18)
    ctx.restore()
    return [a,b]
  }

  function mount(box,options={}){
    mounted.get(box)?.destroy()
    const {lion='red',scene='C',mode='home',onTouch,onEnd,loop=false,random=Math.random}=options
    if(!['trial','home'].includes(mode)||scene==='B')return Before62.LionPlayer.mount(box,options)
    const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches
    const events=new AbortController()
    const on=(el,name,fn)=>el.addEventListener(name,fn,{signal:events.signal})
    let brain=new Mind62(lion,scene,random),wear=options.wear||[-1,-1,-1]
    const paper=document.createElement('div')
    paper.style.cssText='position:absolute;inset:0;pointer-events:none'
    paper.setAttribute('aria-hidden','true')
    box.append(paper)
    box.dataset.ground='0'
    box.dataset.lion=lion
    function layer(tag){
      const el=document.createElement(tag)
      el.style.cssText='position:absolute;inset:0;width:100%;height:100%'
      paper.append(el)
      return el
    }
    const poster=layer('img')
    poster.alt=''
    poster.src=LionFilms.get(lion,'idle').poster
    const reels=[0,1].map(()=>{
      const v=layer('video')
      v.muted=v.playsInline=v.disablePictureInPicture=true
      v.style.visibility='hidden'
      return v
    })
    const canvas=layer('canvas')
    canvas.width=1280;canvas.height=720
    const ctx=canvas.getContext('2d',{willReadFrequently:true})
    const manual=options.route?.slice()||[]
    let current,next,waiting=true,paused=reduced&&!manual.length,dead=false,rate=1,finished=false
    let hand,look,dx=0,dy=0,painted=false,frameId,animation,revision=0
    const stopped=()=>paused||dead||document.hidden
    const now=()=>performance.now()
    let wander=0,interest=[0,0]
    function draw(dt=0){
      if(!current)return
      const {key,clip,f,v}=current
      const track=clip.track[f]
      if(painted)ctx.clearRect(0,0,1280,720)
      const t=now()
      const watching=look && (hand||brain.want||t<look.until)
      const moth=current.butterfly && butterfly(ctx,key,f,clip.n,current.butterfly,next&&next.brain.focus!=='蝶')
      if(t>wander){
        wander=t+900+random()*2800
        interest=random()<.46?[0,0]:[(random()-.5)*.96,(random()-.63)*.72]
      }
      const [x,y]=track
      let [a,b]=['intro','quiet','peek','sit','wash','glanceL','glanceR'].includes(key)?interest:[0,0]
      if(moth){a=clamp((moth[0]-x)/260)*.74;b=clamp((moth[1]-y)/210)*.58}
      if(watching){a=clamp((look.x-x)/110);b=clamp((look.y-y)/112)}
      if(loop)a=b=0
      const w=watching ? .59 : .32
      dx+=(a-dx)*w;dy+=(b-dy)*w
      const drawn=Gaze62.draw(ctx,v,lion,key,f,track,dx,dy)
      if(drawn&&watching&&box.dataset.look!==look.stamp)box.dataset.look=look.stamp
      if(!watching&&box.dataset.attention!==brain.focus)box.dataset.attention=brain.focus
      const worn=wear.some(i=>i>=0)
      if(worn)Ornaments.bands(ctx,track[4],wear,dt)
      painted=!!(worn||moth||drawn)
    }
    function present(f,locating=false){
      const last=current.f
      current.f=f
      box.dataset.frame=f
      draw(locating?0:Math.min(.08,Math.max(0,f-last)/30))
    }
    function cancel(){
      cancelAnimationFrame(animation)
      if(frameId!==undefined)current?.v.cancelVideoFrameCallback?.(frameId)
      frameId=undefined
    }
    function resume(){
      if(!current||stopped()||finished||waiting)return
      const job=current,v=job.v
      if(job.first){
        // 冷开等首姿被送去合成。先启动媒体时钟会让解码器直接追到 F010。
        cancel()
        let last,stable=0,elapsed=0
        function prime(time){
          if(stopped()||waiting||job!==current)return
          const gap=time-(last??time)
          last=time
          elapsed+=Math.min(40,gap)
          stable=(job.visible||elapsed>=250)&&gap>0&&gap<45&&now()-time<45&&v.readyState>=3?stable+1:0
          if(stable>=4||elapsed>=1000){job.first=false;resume()}
          else animation=requestAnimationFrame(prime)
        }
        animation=requestAnimationFrame(prime)
        return
      }
      const tick=(_,meta)=>{
        if(stopped()||waiting||current!==job)return
        const {clip,key}=job
        const f=Math.min(clip.n-1,Math.round((meta?.mediaTime??v.currentTime)*30))
        if(f!==job.f){
          present(f)
          if(next?.cut!=null && f>=next.cut){
            if(next.cut===f){finish();return}
            plan()
          }
          if(!loop){
            if(brain.want&&!next?.cut&&neutral(key,f)){finish();return}
            if(key==='pet'&&hand?.stroke&&f>=60&&!brain.want){
              v.currentTime=24/30
            }else if(f===clip.n-1&&next?.ready){finish();return}
            else if(!next&&f>=clip.n-19)plan()
          }
        }
        schedule()
      }
      function schedule(){
        if(v.requestVideoFrameCallback)frameId=v.requestVideoFrameCallback(tick)
        else animation=requestAnimationFrame(tick)
      }
      cancel()
      schedule()
      v.play().catch(e=>{if(e.name!=='AbortError'&&current===job&&!stopped())missing(job.key)})
    }
    function missing(key){
      box.dispatchEvent(new CustomEvent('lionmissing',{detail:{key,lion}}))
    }
    function show(){
      if(dead||!waiting||!next?.ready||document.hidden)return
      cancel()
      if(current){
        current.v.pause()
        current.v.style.visibility='hidden'
        current.v.onended=null
      }
      current=next;next=null
      const {key,v,report}=current
      if(current.script)manual.shift()
      brain=current.brain
      current.butterfly=brain.focus==='蝶'?brain.goal:0
      paper.style.transform='translateX('+brain.x/12.8+'%)'
      box.dataset.ground=brain.x
      box.dataset.clip=key
      poster.hidden=true
      v.style.visibility='visible'
      v.playbackRate=rate
      v.onended=()=>{if(v===current.v)finish()}
      waiting=false
      present(0)
      if(report)onTouch?.(current.clip.title)
      if(!paused)animation=requestAnimationFrame(resume)
    }
    function load(key,m,props={}){
      const clip=LionFilms.get(lion,key)
      if(next?.key===key){
        Object.assign(next,{brain:m,cut:null,script:false,report:false},props)
        show()
        return
      }
      const v=reels.find(video=>video!==current?.v)
      const job=next={key,clip,v,f:0,brain:m,first:!current,...props}
      v.onloadeddata=()=>{
        if(dead||job!==next)return
        job.ready=true;show()
      }
      v.onerror=()=>{if(!dead&&[next,current].includes(job))missing(key)}
      v.src=clip.src
      if(job.first)v.requestVideoFrameCallback?.(()=>{job.visible=true})
      v.load()
    }
    function plan(){
      if(!current||dead||loop)return
      const {key,f,clip}=current
      const m=brain.clone()
      if(m.want&&!waiting&&!neutral(key,f)){
        const cut=exits[key]?.find(i=>i>=f)
        if(cut!=null){
          const bridge=(key==='intro'?'exit':key)+cut
          load(bridge,m,{cut})
          if(f===cut)finish()
          return
        }
      }
      m.arrive(key,clip,(m.want&&neutral(key,f)?f+1:clip.n)/30)
      const script=manual.length>0
      const ask=m.want
      const choice=script?manual[0]:m.choose()
      if(LionFilms.get(lion,choice).from!==m.position)
        throw Error(key+' → '+choice+' 姿态接点不符')
      load(choice,m,{script,report:ask&&!m.want})
    }
    function finish(){
      if(waiting||dead)return
      cancel()
      current.v.pause()
      if(loop){finished=true;present(current.clip.n-1);onEnd?.();return}
      waiting=true
      if(next?.cut!=null && current.f!==next.cut)next=null
      if(!next)plan()
      show()
    }
    function focus(x,y,stamp=now()){
      look={x,y,stamp:String(stamp),until:now()+1050}
      box.dataset.attention='hand'
      draw()
    }
    function react(kind='tap',side='centre'){
      if(dead||loop||!current)return
      manual.length=0
      if(!look||now()>look.until){
        const [x,y]=current.clip.track[current.f]
        focus(x+(side==='left'?-92:92),y-83)
      }
      if(reduced)paused=false
      if(kind==='stroke'&&current.key==='pet'&&current.f<60)return
      brain.touch(kind,side)
      plan()
      if(!waiting&&neutral(current.key,current.f)){finish();return}
      if(!waiting&&current.v.paused)resume()
    }
    function point(e){
      const b=paper.getBoundingClientRect()
      return [(e.clientX-b.left)*1280/b.width,(e.clientY-b.top)*720/b.height]
    }
    function stroke(){
      if(hand&&!hand.stroke){hand.stroke=true;react('stroke',hand.side)}
    }
    function release(e){
      if(!hand||e&&hand.id!==e.pointerId)return
      const h=hand
      hand=null
      clearTimeout(h.timer)
      if(box.hasPointerCapture(h.id))box.releasePointerCapture(h.id)
      if(!h.stroke&&e?.type==='pointerup')react(h.nose?'nose':'tap',h.side)
    }
    on(box,'pointerdown',e=>{
      if(!e.isPrimary||e.button||hand||loop||!current)return
      const [x,y]=point(e),[a,b,c,d]=current.clip.track[current.f]
      const head=Math.hypot((x-a)/247,(y-b)/245)<=1
      if(!head&&Math.hypot((x-c)/250,(y-d+130)/168)>1)return
      box.setPointerCapture(e.pointerId)
      hand={x,y,id:e.pointerId,head,nose:Math.hypot(x-a,y-b)<65,side:x<a?'left':'right'}
      focus(x,Math.abs(y-b)<16?b-58:y)
      if(head)hand.timer=setTimeout(stroke,260)
    })
    on(box,'pointermove',e=>{
      if(hand?.id!==e.pointerId)return
      const [x,y]=point(e)
      focus(x,y,look.stamp)
      if(hand.head&&Math.hypot(x-hand.x,y-hand.y)>16)stroke()
    })
    for(const name of ['pointerup','pointercancel','lostpointercapture'])on(box,name,release)
    on(box,'keydown',e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();if(!e.repeat)react()}})
    on(box,'click',e=>{if(!e.detail)react()})
    function pause(){
      paused=true;cancel();current?.v.pause();release()
    }
    function play(){
      paused=false
      if(waiting)show()
      else if(finished){
        finished=false
        current.v.currentTime=0
        present(0);resume()
      }else resume()
    }
    on(document,'visibilitychange',()=>{if(document.hidden){cancel();current?.v.pause();release()}else if(!paused)play()})
    async function seek(f){
      const rev=++revision
      pause()
      while(!current&&!dead&&revision===rev)await new Promise(requestAnimationFrame)
      if(dead||revision!==rev)return
      const {v,clip}=current
      f=Math.max(0,Math.min(clip.n-1,f))
      finished=false
      if(Math.round(v.currentTime*30)!==f||v.seeking){
        v.currentTime=(f+.2)/30
        while((v.seeking||v.readyState<2)&&revision===rev&&!dead)await new Promise(requestAnimationFrame)
        await new Promise(requestAnimationFrame)
      }
      if(revision===rev&&!dead)present(f,true)
    }
    function destroy(){
      dead=true;pause();events.abort()
      for(const v of reels){
        v.onerror=v.onended=v.onloadeddata=null
        v.removeAttribute('src');v.load()
      }
      paper.remove()
      mounted.delete(box)
      for(const k of ['clip','frame','lion','ground','attention','look'])delete box.dataset[k]
    }
    const api={destroy,pause,play,seek,react,rate(n){rate=n;if(current)current.v.playbackRate=n},
      dress(value){wear=value;draw()},mute(){}}
    mounted.set(box,api)
    const first=manual[0]||(mode==='trial'?(box.parentElement.dataset.view==='welcome'?'listen':'tap'):'intro')
    load(first,brain,{script:!!manual.length})
    return api
  }
  window.LionPlayer={mount}
})()
