// node measure.cjs [--baseline] [--suite greet|path|touch|exits|switch] [--lion red] [--wear=142]
//   [--sound on|off|toggle] [--fps 30|60] [--rounds 2] [--hot 1] [--loops 1] [--desktop] [--out 目录]
'use strict'
const assert=require('node:assert/strict')
const {mkdirSync,writeFileSync}=require('node:fs')
const {isAbsolute,join,resolve,relative,sep}=require('node:path')
const {pathToFileURL}=require('node:url')
const {parseArgs}=require('node:util')
const {chromium}=require('playwright')
const probe=require('./probe.cjs')
const report=require('./report.cjs')
const {values:p}=parseArgs({options:{
  ...Object.fromEntries(['baseline','desktop','final'].map(k=>[k,{type:'boolean',default:false}])),
  ...Object.fromEntries(Object.entries({suite:'greet',lion:'red',wear:'142',sound:'on',
    fps:'30',rounds:'2',hot:'1',loops:'1',out:process.env.LION_PROOF}).map(([k,v])=>[k,{type:'string',default:v}]))
}})
for(const k of ['rounds','hot','loops']){
  assert(/^\d+$/.test(p[k])&&+p[k]>=(k==='hot'?0:1),k)
  p[k]=+p[k]
}
assert(/^[0-7-]{3}$/.test(p.wear))
assert(['red','black','gold','white','jade','pink'].includes(p.lion))
assert(['on','off','toggle'].includes(p.sound))
assert(['greet','path','touch','switch','exits'].includes(p.suite))
assert(p.fps==='30' || p.fps==='60' && p.suite==='greet' && !p.baseline,'60 帧只用于 V6.1 专场')
const fps=Number(p.fps)
const sampleAttr=fps===60?'data-tick':'data-frame'
assert(p.out && isAbsolute(p.out),'请用 --out 指定库外绝对目录')
const outside=relative(resolve(__dirname,'../../../..'),p.out)
assert(isAbsolute(outside)||outside.startsWith('..'+sep),'测量记录请放在工程外')
const version=p.baseline?'v60':'v61'
const url=pathToFileURL(resolve(__dirname,'..','..',version,'index.html')).href+(fps===60?'?fps=60':'')
const route='meet right walk brake turn dash halt right run brake hop home sit up settle stretch chase'.split(' ')
const chain=Array.from({length:p.loops},()=>route).flat()
// 固定前置动作，触发点调用公开 react。回应动作由本狮当时的 Mind 决定。
const inputs={
  0:{key:'idle',at:44,kind:'stroke'},
  2:{key:'idle',at:106,kind:'tap'},
  3:{key:'tap',at:14,kind:'stroke'},
  6:{key:'quiet',at:190,kind:'tap'},
  8:{key:'watch',at:90,kind:'stroke'},
  11:{key:'chase',at:8,kind:'tap'}
}
const script={
  path:{route:chain},
  exits:{route:'pet idle tap pet meet quiet hello watch petface home chase tap'.split(' '),inputs}
}
if(p.final && p.suite==='exits'){
  script.exits.route.push('listen','scent','knead','scent','settle','doze','stroke')
  inputs[13]={key:'listen',at:81,kind:'nose'}
  inputs[15]={key:'knead',at:35,kind:'nose'}
  inputs[18]={key:'doze',at:45,kind:'stroke'}
}
const viewport=p.desktop?{width:1366,height:768}:{width:390,height:844}
const tag=[version,p.suite,p.lion,p.wear,p.sound,viewport.width].join('-')+(fps===60?'-60fps':'')
const out=resolve(p.out,tag)
mkdirSync(out,{recursive:true})

async function run(page,round,hot,errors){
  const press=name=>page.locator('[data-go="'+name+'"]:visible').first()[p.desktop?'click':'tap']()
  const at=name=>page.locator('#phone[data-view="'+name+'"]').waitFor()
  const when=(fn,arg,timeout=10000)=>page.waitForFunction(fn,arg,{polling:50,timeout})
  const frame=(key,n)=>when(([k,n])=>{
    const stage=document.getElementById('stage')
    return stage.dataset.clip===k && +stage.dataset.frame>=n
  },[key,n])
  if(!hot){
    await page.goto(url+'#public/2028',{waitUntil:'load'})
    if(fps===60)assert(await page.evaluate(id=>{
      const track=window.Tempo61?.[id]
      return Array.isArray(track) && track.length===LionFilms.get(id,'greet').n*2
    },p.lion),'缺少本狮 60 帧轨迹')
    await page.evaluate(probe,{route:[],...script[p.suite],fps})
    await page.evaluate(({lion,wear})=>{
      const S=TownStore
      S.choose(lion,lion==='red'?'owned':'single')
      window.cardId=S.invite().id
      Array.from(wear).forEach((ch,i)=>{
        if(ch==='-')return
        S.as(i===1?'mei':'xia')
        const gift=S.give(cardId,{index:+ch,from:i===1?'阿梅':'小夏',msg:''})
        S.as('ning')
        S.wear(i,gift.id)
      })
      const letter=S.send({to:'mei',body:'初三一起去看灯。'})
      if(letter.wear.join()!==Array.from(wear,ch=>ch==='-'?-1:+ch).join())throw Error('挂饰未配齐')
      window.letterId=letter.id
      window.lengths=Object.fromEntries(Object.keys(Family).map(k=>[k,LionFilms.get(k,'greet').n]))
    },p)
    if(p.final){
      assert(!p.baseline)
      await page.evaluate(({lion,suite})=>{
        const ids=suite==='switch'?Object.keys(Family):[lion]
        for(const id of ids) {
          const keys=suite==='greet'?['greet']:suite==='touch'?['tap','gift']:suite==='path'?[]:['tap']
          for(const key of keys){
            const clip=LionFilms.get(id,key)
            if(clip.src!=='films/'+id+'/'+key+'.webm'||clip.track.length!==clip.n)
              throw Error('仍是旧片或轨迹异常 '+id+' '+key)
          }
        }
        if(!window.Mind61)throw Error('日常决策尚未就绪')
        if(suite==='greet' && !Number.isInteger(LionFilms.get(lion,'greet').endLine))
          throw Error('尚无正式收线帧')
      },p)
    }
    await page.evaluate(()=>document.fonts.ready)
  }
  const enter=async(view,person='ning')=>page.evaluate(([v,person])=>{
    TownStore.as(person)
    meter.mark('enter',v)
    location.hash=v==='receive'?'receive/'+letterId:v==='visit'?'visit/'+cardId:v
  },[view,person])
  const stamp=await page.evaluate(()=>{
    const d=meter.data
    return [d.clips.length,d.events.length,d.tasks.length,performance.now()]
  })
  if(p.suite==='greet'){
    if(!hot){
      await enter('receive','mei')
      await at('receive')
      if(p.sound==='on')await press('sound')
    }
    await press(hot?'replay':'perform')
    await at('show')
    if(p.sound==='toggle'){
      await frame('greet',8)
      await press('sound')
      await frame('greet',48)
      await press('sound')
      if(p.baseline){
        await frame('greet',70)
        await page.evaluate(()=>{meter.mark('pause');meter.actor.pause()})
      }else{
        await page.evaluate(f=>{meter.pauseAt=f},70*fps/30)
        await when(()=>meter.pauseAt===0)
        await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(resolve)))
        const pauseFrame=await page.evaluate(()=>meter.data.events.findLast(e=>e[0]==='pause')[2])
        assert.equal(await page.locator('#stage').getAttribute(sampleAttr),String(pauseFrame))
      }
      const t=await page.locator('#stage').getAttribute(sampleAttr)
      await page.waitForTimeout(350)
      assert.equal(await page.locator('#stage').getAttribute(sampleAttr),t)
      await page.evaluate(()=>{meter.mark('resume');meter.actor.play()})
    }
    const n=await page.evaluate(l=>lengths[l],p.lion)
    await when(()=>document.getElementById('showNext')?.textContent==='展开年信',null,n*1000/30+15000)
    assert.equal(await page.locator('#stage').getAttribute('data-frame'),String(n-1))
    assert.equal(await page.locator('#stage').getAttribute('data-tick'),fps===60?String(2*n-1):null)
    // 读布局放在计时结束之后，保留实际取景的版次依据。
    await page.evaluate(()=>{
      const w=id=>document.getElementById(id)?.getBoundingClientRect().width
      meter.data.clips.at(-1).layout={phone:w('phone'),stage:w('stage'),tether:w('tether')}
    })
    if(hot===p.hot){
      await press('read')
      await at('read')
      assert.match(await page.locator('.letterText').innerText(),/初三一起/)
      assert.equal(await page.locator('#stage video').count(),0)
    }
  }else if(p.suite==='exits'){
    await enter('home')
    await when(([first,final])=>{
      const rows=meter.data.clips.slice(first)
      if(final)return rows.at(-2)?.key==='doze96' && rows.at(-1)?.key==='stroke' && rows.at(-1).published>=5
      return ['chase','chase23'].includes(rows.at(-2)?.key) && rows.at(-1)?.key==='tap' && rows.at(-1).published>=5
    },[stamp[0],p.final],75000)
  }else if(p.suite==='path'){
    await enter('home')
    await at('home')
    await when(([num,first])=>{
      const last=meter.data.clips[first+num]
      return last && (last.published===last.n-1 || meter.data.clips.length>first+num+1)
    },[chain.length,stamp[0]],chain.length*5500+15000)
    assert.deepEqual(await page.evaluate(([first,n])=>meter.data.clips.slice(first,first+n).map(v=>v.key),
      [stamp[0],chain.length+1]),['idle',...chain])
  }else if(p.suite==='touch'){
    await enter('home')
    await frame('idle',2)
    const r=await page.locator('#stage').boundingBox()
    // 新版鼻尖会先嗅手。点画右眉间才能和原招呼、长抚、赠礼按同一口径比较。
    const x=r.x+r.width*.61,y=r.y+r.height*.36
    for(let i=0;i<4;i++){
      if(p.desktop)await page.mouse.click(x,y)
      else await page.touchscreen.tap(x,y)
      await page.waitForTimeout(75)
    }
    await frame('tap',14)
    const cdp=p.desktop?null:await page.context().newCDPSession(page)
    if(p.desktop){
      await page.mouse.move(x,y)
      await page.mouse.down()
      await page.mouse.move(x+14,y+4,{steps:5})
    }else{
      await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]})
      await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x+14,y:y+4}]})
    }
    await frame('pet',27)
    await when(()=>meter.data.clips.at(-1)?.media.some(e=>e[0]==='seeked'))
    if(p.desktop)await page.mouse.up()
    else{
      await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})
      await cdp.detach()
    }
    await frame('pet',75)
    await enter('visit','mei')
    await at('visit')
    await press('give')
    await press('tie')
    await frame('gift',24)
    await when(()=>meter.data.clips.at(-1)?.media.some(e=>e[0]==='ended'))
  }else{
    await enter('choose')
    await at('choose')
    for(let i=0;i<p.loops;i++)for(const id of ['red','black','gold','white','jade','pink']){
      await press('try:'+id)
      await when(id=>{
        const s=document.getElementById('stage')
        return s.dataset.lion===id && Number(s.dataset.frame)>=8
      },id)
    }
  }
  if(p.suite!=='greet'){
    await enter('public/2028')
    await at('public')
  }
  const data=await page.evaluate(([c,e,t,start])=>{
    const d=meter.data
    return {clips:d.clips.slice(c),events:d.events.slice(e),tasks:d.tasks.slice(t),errors:d.errors,
      elapsed:Math.round(performance.now()-start)}
  },stamp)
  if(p.suite==='path')data.clips=data.clips.slice(0,chain.length+1)
  const result={version,round,hot,viewport,fps,browser:page.context().browser().version(),final:p.final,
    date:new Date().toISOString(),suite:p.suite,lion:p.lion,wear:p.wear,sound:p.sound,...data}
  const name=join(out,round+'-'+hot)
  writeFileSync(name+'.json',JSON.stringify(result))
  const summary=report(result)
  writeFileSync(name+'-stats.json',JSON.stringify(summary,null,2)+'\n')
  console.log(tag,round+'-'+hot,JSON.stringify(summary.total))
  assert.deepEqual(errors,[])
  assert.deepEqual(data.errors,[])
  assert(data.clips.length)
  for(const r of data.clips)assert.deepEqual(r.layerMismatch,[],r.key+' 挂点')
  if(p.suite==='exits'){
    assert.equal(summary.replies.length,Object.keys(inputs).length)
    if(!p.baseline){
      const idle=summary.replies[1],quiet=summary.replies[3]
      assert(idle.via?.startsWith('exit') || idle.exit>=229)
      assert(quiet.via==='quiet190' || quiet.exit>=219)
      if(p.final){
        assert.equal(summary.replies[0].via,'exit44')
        assert.equal(idle.via,'exit112')
        assert.equal(quiet.via,'quiet190')
        assert.equal(summary.replies[4].via,'watch115')
        assert.equal(summary.replies[5].via,'chase23')
        assert.deepEqual(summary.replies.slice(6).map(r=>[r.via,r.reply]),
          [['listen132','scent'],['knead82','scent'],['doze96','stroke']])
      }
    }
    console.table(summary.replies)
  }
  if(p.suite==='greet'){
    const g=data.clips[0]
    assert.equal(g.key,'greet')
    assert.equal(g.lion,p.lion)
    assert.equal(g.published,g.n-1)
    assert.equal(g.muted,p.sound!=='on')
    if(p.sound==='on'||(p.baseline && p.sound==='toggle'))assert(g.audio>0,'有声时未见音轨解码')
    if(p.sound!=='toggle')assert.equal(g.voiceBytes,undefined,'预开声或静音不应额外加载')
    if(p.sound==='toggle') {
      if(p.baseline){
        const changes=g.media.filter(e=>e[0]==='volumechange')
        assert(changes.some(e=>e[3]===false) && changes.at(-1)[3]===true)
      }else{
        assert(g.voiceBytes>0 && g.voicePaused,'途中开声需解码并能停声')
        assert.equal(g.extraVideo,0,'不能为过渡音轨再解一路视频')
        assert(g.voice?.length>10 && g.voice.some(([,ms])=>Math.abs(ms)<50),'检查实际播放的音频时钟')
        console.log('开声采样',g.voice.length,'媒体时钟差 ms',report.stats(g.voice.map(([,ms])=>Math.abs(ms))))
      }
      assert(g.media.some(e=>e[0]==='pause') && g.media.filter(e=>e[0]==='playing').length>=2)
    }
    assert.equal(data.events.filter(e=>e[0]==='end').length,1)
    if(p.final){
      const line=data.events.filter(e=>e[0]==='cord').map(e=>e[2])
      assert.deepEqual(line.map(x=>x[0]),[true,false])
      const {appear,endLine}=g.marks
      for(const [on,f] of line)
        assert.equal(f,g.samples.find(([n])=>n>=(on?appear:endLine+1))[0])
    }
  }
}

;(async()=>{
  for(let round=1;round<=p.rounds;round++){
    const b=await chromium.launch({channel:'msedge',headless:true})
    try {
      const page=await b.newPage({viewport,deviceScaleFactor:1,hasTouch:!p.desktop,isMobile:!p.desktop,
        offline:true,locale:'zh-CN',reducedMotion:'no-preference'})
      page.setDefaultTimeout(11000)
      const errors=[]
      page.on('pageerror',e=>{console.error(e.message);errors.push(e.message)})
      page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())})
      for(let hot=0;hot<=p.hot;hot++)await run(page,round,hot,errors)
    } finally {await b.close()}
  }
})().catch(e=>{console.error(e);process.exitCode=1})
