// 实开 cat.html 右窗或 --quiet 单窗小院。无 --route 时不改选路，计时不截图。
'use strict'
const assert=require('node:assert/strict')
const {mkdirSync,writeFileSync,existsSync}=require('node:fs')
const {resolve,relative,isAbsolute,dirname,sep}=require('node:path')
const {pathToFileURL}=require('node:url')
const {parseArgs}=require('node:util')
const report=require('./report.cjs')

function install(config){
  if(window.top!==window)return
  const {version,route}=config
  // 只在两版各自的最新播放器定义完毕、对照页持有引用前接入。旧窗不挂探针。
  const script=version==='61'?'/v61/player.js':'/v62/yard.js'
  document.addEventListener('load',e=>{
    if(e.target.tagName!=='SCRIPT'||!new URL(e.target.src,document.baseURI).pathname.endsWith(script))return
    const original=window.LionPlayer
    window.LionPlayer={...original,mount(el,opts){
      if(!el.closest(config.quiet?'#stage':'#new') || window.qa)return original.mount(el,opts)
      if(route.length&&version==='61'){
        const choose=Mind61.prototype.choose
        Mind61.prototype.choose=function(...args){
          if(!this.qaStarted){
            this.qaStarted=true
            this.tour=route.slice()
          }
          return choose.apply(this,args)
        }
      }
      const ms=t=>Math.round(t*100)/100,now=()=>ms(performance.now())
      const data={start:now(),clips:[],events:[],errors:[],mode:opts.mode,lion:opts.lion,scene:opts.scene??(config.quiet?'C':undefined)}
      const mark=(type,detail={})=>{
        const ev={type,t:now(),key:el.dataset.clip,frame:+el.dataset.frame,...detail}
        data.events.push(ev)
        return ev
      }
      const {onTouch}=opts
      const actor=original.mount(el,{...opts,...(route.length&&version==='62'?{route:route.slice()}:{}),
        onTouch(name){
          // 立即读本次回调时已切换的可见槽，不用时间近似匹配上一段同名动作。
          update()
          mark('reply',{name,index:data.clips.length-1})
          onTouch?.(name)
        }})
      const videos=[...el.querySelectorAll('video')]
      if(!videos.length)throw Error('未找到实片视频层')
      const calls=new Map()
      let visible,clip,done=false
      const quality=v=>v.getVideoPlaybackQuality().droppedVideoFrames
      function update(){
        const v=videos.find(x=>x.style.visibility==='visible')
        if(!v||!el.dataset.clip)return
        const f=+el.dataset.frame
        if(visible!==v||clip.src!==v.src){
          const key=v.src.endsWith('/intro.webm')?'intro':el.dataset.clip
          const film=LionFilms.get(opts.lion,key)
          if(new URL(film.src,document.baseURI).href!==v.src)data.errors.push('片源不符 '+key)
          visible=v
          clip={key,n:film.n,show:now(),src:v.src,drop:quality(v),samples:[],boxes:[]}
          data.clips.push(clip)
        }
        if(!Number.isInteger(f)||f<0||f>=clip.n)data.errors.push('帧号越界 '+clip.key+' '+f)
        if(route.length && clip.boxes.at(-1)?.[0]!==f){
          const box=v.getBoundingClientRect(),scene=el.closest('.scene').getBoundingClientRect()
          const stage=el.getBoundingClientRect()
          clip.boxes.push([f,box.x-scene.x,box.y-scene.y,box.width,scene.width,scene.height,
            stage.width,stage.x+stage.width/2-scene.x-scene.width/2])
        }
      }
      let lookStamp,lastAttention
      const observer=new MutationObserver(changes=>{
        update()
        for(const {attributeName:name} of changes){
          if(name==='data-attention'&&el.dataset.attention!==lastAttention){
            lastAttention=el.dataset.attention
            mark('attention',{value:lastAttention})
          }
          if(name==='data-look'&&el.dataset.look&&el.dataset.look!==lookStamp){
            lookStamp=el.dataset.look
            const event=mark('look',{gesture:+el.dataset.look})
            requestAnimationFrame(()=>{event.refresh=now()})
          }
        }
      })
      observer.observe(el,{attributes:true,attributeFilter:['data-frame','data-clip','data-look','data-attention']})
      let down
      for(const type of ['pointerdown','pointerup','pointercancel','lionmissing'])
        el.addEventListener(type,e=>{
          // V6.1 首次进院时舞台写 idle，实际可见片源是 intro。
          const event=mark(type,{key:clip?.key??el.dataset.clip,x:e.clientX,y:e.clientY,pointer:e.pointerType})
          if(type==='pointerdown')down=event
        },true)
      // 监听器在原播放器之后注册，在同次按下分发结束前确认命中。
      el.addEventListener('pointerdown',()=>{if(down)down.hand=el.dataset.attention==='hand'})
      for(const v of videos){
        const tick=(_,m)=>{
          if(done)return
          if(v===visible && clip.src===v.src){
            const f=Math.round(m.mediaTime*30)
            clip.drop=Math.max(clip.drop,quality(v))
            clip.samples.push([f,now(),ms(m.presentationTime),m.presentedFrames,clip.drop,ms(m.expectedDisplayTime)])
          }
          calls.set(v,v.requestVideoFrameCallback(tick))
        }
        calls.set(v,v.requestVideoFrameCallback(tick))
      }
      update()
      window.qa={el,data,point(){
        const [x,y]=LionFilms.get(opts.lion,clip.key).track[+el.dataset.frame]
        const box=visible.getBoundingClientRect()
        const point=[box.x+x*box.width/1280,box.y+(y+15)*box.height/720]
        if(!el.contains(document.elementFromPoint(...point)))throw Error('头心触点被挡住或不在可视区')
        return point
      },finish(){
        done=true
        observer.disconnect()
        for(const [v,id] of calls)v.cancelVideoFrameCallback(id)
        data.end=now()
        if(clip)clip.drop=Math.max(clip.drop,quality(visible))
        return data
      }}
      return actor
    }}
  },true)
}

async function run(p){
  const {chromium}=require('playwright')
  const browser=await chromium.launch({channel:'msedge',headless:true})
  const errors=[],messages=[]
  try{
    const viewport={width:p.width,height:p.width>700?768:844}
    const page=await browser.newPage({viewport,hasTouch:true,offline:true})
    page.on('pageerror',e=>errors.push(String(e)))
    page.on('console',msg=>{
      if(['warning','error'].includes(msg.type())&&messages.length<30)
        messages.push({type:msg.type(),text:msg.text().slice(0,320),url:msg.location().url})
    })
    await page.addInitScript(install,p)
    const pagePath=resolve(__dirname,'../../v'+p.version,p.quiet?'index.html':'review/cat.html')
    await page.goto(pathToFileURL(pagePath).href+(p.quiet?'?quiet=':'#'+p.scene+'/')+p.lion)
    await page.waitForFunction(()=>window.qa?.data.clips.length>0,null,{timeout:10000})
    if(p.touch){
      const [key,f]=p.touch.split(':')
      await page.locator('#new .lion').scrollIntoViewIfNeeded()
      const session=p.hold?await page.context().newCDPSession(page):null
      await page.waitForFunction(([k,f])=>qa.data.clips.at(-1)?.key===k&&+qa.el.dataset.frame>=f,[key,+f],{timeout:p.seconds*1000})
      const xy=await page.evaluate(()=>qa.point())
      if(p.hold){
        await session.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:xy[0],y:xy[1]}]})
        await page.waitForTimeout(p.hold)
        await session.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})
        await session.detach()
      }else await page.touchscreen.tap(...xy)
    }
    const elapsed=await page.evaluate(()=>performance.now()-qa.data.start)
    await page.waitForTimeout(Math.max(p.touch?2500:0,p.seconds*1000-elapsed))
    const data=await page.evaluate(()=>qa.finish())
    const summary=report(data)
    data.errors.push(...errors)
    writeFileSync(p.out,JSON.stringify({config:p,edge:browser.version(),viewport,...data,messages,summary}),{flag:'wx'})
    if(messages.length)console.warn(messages)
    console.log(summary.clips.map(c=>c.key).join(' → '))
    console.log({ms:summary.ms,seen:summary.samples,drop:summary.dropped,missed:summary.missed,
      merged:summary.merged,cb:summary.callback,submit:summary.submit,join:summary.join,
      tail:summary.tail,touch:summary.touches})
    assert.deepEqual(data.errors,[])
    assert.equal(data.lion,p.lion)
    assert.equal(data.scene,p.scene)
    assert(!data.events.some(e=>e.type==='lionmissing'),'缺片')
    assert(summary.samples>0,'未采到视频回调')
    if(p.touch){
      assert.equal(summary.touches.length,1,'没有落在舞台上')
      const t=summary.touches[0]
      assert.equal(t.key,p.touch.split(':')[0])
      assert.equal(t.pointer,'touch')
      assert(t.up!=null,'手势未正常抬起')
      if(p.version==='62')assert(t.syncHand && t.ink!=null && t.refresh!=null,'手势与首笔眼神未配对')
    }else if(p.route.length){
      const keys=data.clips.map(c=>c.key)
      const start=keys.indexOf(p.route[0])
      assert.deepEqual(keys.slice(start,start+p.route.length),p.route,'未完整走到指定路线，请检查片源或延长时长')
    }
  }finally{await browser.close()}
}

module.exports=install
if(require.main===module){
  const opts={version:'62',scene:'C',lion:'red',width:'390',seconds:'180',route:'',touch:'',hold:'0',out:''}
  const options=Object.fromEntries(Object.entries(opts).map(([k,v])=>[k,{type:'string',default:v}]))
  options.quiet={type:'boolean'}
  const {values:p}=parseArgs({options})
  if(p.quiet)assert(p.version==='62'&&p.scene==='C'&&!p.route,'单窗静观只测 V6.2 小院自主选路')
  assert(['61','62'].includes(p.version) && ['A','C'].includes(p.scene))
  assert(['red','black','gold','white','jade','pink'].includes(p.lion))
  assert(!p.touch||/^[a-zA-Z0-9]+:\d+$/.test(p.touch))
  p.route=p.route?p.route.split(','):[]
  assert(p.route.every(k=>/^[a-zA-Z0-9]+$/.test(k)))
  for(const k of ['width','seconds','hold'])p[k]=Number(p[k])
  assert(p.width>=320&&p.width<=2560&&p.seconds>=2&&p.seconds<=1800&&p.hold>=0&&p.hold<10000)
  const dest=relative(resolve(__dirname,'../../../..'),p.out)
  assert(isAbsolute(p.out)&&(isAbsolute(dest)||dest.startsWith('..'+sep))&&!existsSync(p.out),'请指定库外全新 JSON 文件')
  mkdirSync(dirname(p.out),{recursive:true})
  run(p).catch(e=>{console.error(e);process.exitCode=1})
}
