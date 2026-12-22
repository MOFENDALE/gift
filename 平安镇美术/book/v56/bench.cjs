// node bench.cjs 55|56 output.jsonl [full,worn,ribbon,lights,yard,alpha,hd,mute] [1366,390]
const {chromium}=require('playwright')
const {resolve}=require('node:path')
const {pathToFileURL}=require('node:url')
const {appendFileSync}=require('node:fs')
const assert=require('node:assert/strict')
const [rev,out,groups='full,worn,ribbon,lights,yard,alpha,hd',sizes='1366,390']=process.argv.slice(2)
assert(['55','56'].includes(rev)&&out)
assert(groups.split(',').every(g=>['full','worn','ribbon','lights','yard','alpha','hd','mute'].includes(g)))
assert(sizes.split(',').every(w=>Number.isInteger(+w)&&+w>0))
const base=pathToFileURL(resolve(__dirname,'../v'+rev,'index.html')).href

function probe({worn,raf}){
  if(worn && location.protocol==='file:'){
    const id='1700000000000-'+'a'.repeat(32)
    const key='pingan.eve.v54:'+id
    localStorage.setItem(key,JSON.stringify({id,worn:false,name:'金绣',to:'小明',from:'阿清',body:'新春快乐'}))
    localStorage.setItem(key+'/open','1')
    localStorage.setItem(key+'/'+id,JSON.stringify({id,from:'小明',body:'新春好'}))
  }
  const tasks=[]
  new PerformanceObserver(l=>tasks.push(...l.getEntries().map(e=>[e.startTime,e.duration]))).observe({type:'longtask',buffered:true})
  window.record=v=>{
    let data=[],start,prev
    const ticks=[]
    if(raf)requestAnimationFrame(function observe(t){
      ticks.push(t)
      requestAnimationFrame(observe)
    })
    function next(now,m){
      if(data) {
        data.push([now,Math.round(30*m.mediaTime),m.presentedFrames,m.expectedDisplayTime,1000*m.processingDuration])
        v.requestVideoFrameCallback(next)
      }
    }
    window.begin=()=>{
      start=performance.now()
      ticks.length=0
      prev=v.getVideoPlaybackQuality()
      data=[]
      window.result=null
    }
    begin()
    v.requestVideoFrameCallback(next)
    v.addEventListener('ended',()=>{
      const q=v.getVideoPlaybackQuality()
      const samples=data.slice()
      const gaps=samples.slice(1).map(([n,f,k,e],i)=>[n-data[i][0],data[i][1],f,k-data[i][2],e-data[i][3]])
      const pct=(xs,p)=>xs.slice().sort((a,b)=>a-b)[Math.ceil(xs.length*p)-1]
      const worst=gaps.slice().sort((a,b)=>b[0]-a[0])[0]
      const long=tasks.filter(([n])=>n>=start)
      const intervals=ticks.slice(1).map((n,i)=>n-ticks[i])
      window.result={
        raf:raf?{count:ticks.length,p50:pct(intervals,.5),p95:pct(intervals,.95),
                 p99:pct(intervals,.99),max:Math.max(...intervals),
                 typicalFrameGap:pct(gaps.map(g=>g[0]),.5)}:undefined,
        initial:samples[0][1],first:samples[0][0]-start,frames:new Set(samples.map(r=>r[1])).size,
        drops:q.droppedVideoFrames-prev.droppedVideoFrames,
        total:q.totalVideoFrames-prev.totalVideoFrames,
        p95:pct(gaps.map(g=>g[0]),.95),p99:pct(gaps.map(g=>g[0]),.99),
        decode99:pct(samples.map(r=>r[4]),.99),worst,
        maxSkip:Math.max(samples[0][1],599-samples.at(-1)[1],...gaps.map(g=>g[2]-g[1]-1)),
        local:Math.max(...gaps.filter(g=>g[1]<=170&&g[2]>=155).map(g=>g[0])),
        second:samples.find(r=>r[1]>0)[0]-start,afterStart:Math.max(...gaps.filter(g=>g[1]>0).map(g=>g[0])),long,slow:gaps.filter(g=>g[0]>=65),last:samples.at(-1)[1],
        muted:v.muted,elapsed:performance.now()-start
      }
    })
  }
  const create=document.createElement.bind(document)
  document.createElement=function(tag,...args){
    const node=create(tag,...args)
    if(tag==='video')record(node)
    return node
  }
}

async function run(width,group){
  const b=await chromium.launch({channel:'msedge',args:['--autoplay-policy=no-user-gesture-required']})
  try{
    const p=await b.newPage({viewport:{width,height:width<700?844:768},isMobile:width<700,hasTouch:width<700})
    p.on('pageerror',e=>console.error(e))
    await p.addInitScript(probe,{worn:group==='worn',raf:process.env.EVE_RAF==='1'})
    const product=['full','worn','mute'].includes(group)
    if(product) {
      await p.goto(base+'#show')
      if(group==='mute')await p.evaluate(()=>document.querySelector('#sound').click())
      assert.equal(await p.evaluate(()=>Letters.state().letters.some(l=>l.reply)),group==='worn')
    }
    else {
      await p.goto(pathToFileURL(resolve(__dirname,'bench.html')).href)
      await p.evaluate(async({base,group})=>{
        const load=async(name)=>{
          const s=document.createElement(name.endsWith('.js')?'script':'link')
          if(s.tagName==='LINK'){s.rel='stylesheet';s.href=new URL(name,base)}
          else s.src=new URL(name,base)
          await new Promise((ok,no)=>{s.onload=ok;s.onerror=no;document.head.append(s)})
        }
        const yard=document.querySelector('#yard'),c=document.querySelector('canvas')
        await load('../v54/letter.css')
        await load('eve.css')
        if(['hd','alpha'].includes(group)){
          yard.style.background='#fff8ed'
          yard.replaceChildren()
        }else{
          if(group==='yard')yard.querySelectorAll('.lamp').forEach(e=>e.remove())
          else{
            await load('eve.js')
            EveShow.route('show')
          }
          if(group==='ribbon'){
            window.LionTracks={}
            await load('show.js')
            await load('../v53/ribbon.js')
          }
        }
        const v=document.createElement('video')
        v.playsInline=true
        v.className='actor'
        if(c.isConnected)c.before(v)
        else yard.append(v)
        const ctx=c.getContext('2d')
        ctx.scale(.75,.75)
        if(window.EveShow){
          v.requestVideoFrameCallback(function frame(_,m){
            const f=Math.min(599,Math.round(m.mediaTime*30))
            EveShow.cue(f)
            if(group==='ribbon'){
              ctx.clearRect(0,0,1280,720)
              const [x,y]=LionTracks.greet[f]
              ctx.save()
              ctx.translate(x,y)
              ctx.scale(GreetScale[f],GreetScale[f])
              ctx.translate(-x,-y)
              drawRibbon(ctx,'greet',f)
              ctx.restore()
            }
            v.requestVideoFrameCallback(frame)
          })
        }
        v.src=new URL(group==='hd'?'greet.mp4':'mobile/greet.webm',base)
        if(window.EveShow)EveShow.play(v,()=>{throw Error('playback')})
        else await v.play()
      },{base,group})
    }
    for(const pass of ['cold','replay']){
      if(pass==='replay'){
        await p.evaluate(product=>{
          begin()
          if(product)document.querySelector('[data-act="show"]').click()
          else document.querySelector('video').play()
        },product)
      }
      await p.waitForFunction(()=>window.result,null,{polling:150,timeout:34000})
      const r=await p.evaluate(()=>result)
      assert(r.last>=595&&r.elapsed>19000)
      if(product)assert.equal(r.muted,group==='mute')
      const row={rev,width,group,pass,edge:b.version(),...r}
      appendFileSync(out,JSON.stringify(row,(_,v)=>typeof v==='number'?Math.round(v*100)/100:v)+'\n')
      console.log(width,group,pass,r.frames,r.drops,r.worst,r.local)
    }
  }finally{await b.close()}
}
;(async()=>{for(const g of groups.split(','))for(const w of sizes.split(','))await run(+w,g)})().catch(e=>{console.error(e);process.exitCode=1})
