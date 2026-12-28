// 只给脚本注入可复现的计时事件。不加载 Playwright，不启动浏览器。
'use strict'
const assert=require('node:assert/strict')
const {runInNewContext}=require('node:vm')
const install=require('./watch.cjs')
const report=require('./report.cjs')

const events={},dataset={clip:'right',frame:'0'}
let now=0,loaded,observer,refresh,reply
function video(name,visibility){
  return {style:{visibility},src:'file:///book/v62/films/red/'+name+'.webm',
    getVideoPlaybackQuality(){return {droppedVideoFrames:this.drop||0}},
    requestVideoFrameCallback(cb){this.tick=cb},cancelVideoFrameCallback(){delete this.tick}}
}
const one=video('right','visible'),two=video('nose','hidden')
const stage={dataset,closest:k=>k==='#new',querySelectorAll:()=>[one,two],
  addEventListener:(k,fn,capture)=>events[capture?k:k+'Bubble']=fn}
const env={
  URL,performance:{now:()=>now},
  document:{baseURI:'file:///book/v61/',addEventListener:(_,fn)=>loaded=fn},
  MutationObserver:class{constructor(fn){observer=fn}observe(){}disconnect(){}},
  requestAnimationFrame:fn=>refresh=fn,
  LionFilms:{get:(_,k)=>({n:69,src:'../v62/films/red/'+k+'.webm'})},
  LionPlayer:{mount(el,options){reply=options.onTouch}}
}
env.top=env.window=env
runInNewContext('('+install+')({version:"62",route:[]})',env)
loaded({target:{tagName:'SCRIPT',src:'file:///book/v62/yard.js'}})
env.LionPlayer.mount(stage,{lion:'red',scene:'C',mode:'home'})
function sample(v,t,f,submitted){
  now=t
  dataset.frame=String(f)
  v.tick(t,{mediaTime:f/30,presentationTime:t-4,presentedFrames:submitted,expectedDisplayTime:t+10})
}
sample(one,10,0,1)
sample(one,43,1,2)
now=53
events.pointerdown({pointerType:'touch'})
dataset.attention='hand'
events.pointerdownBubble()
observer([{attributeName:'data-attention'}])
now=65
events.pointerup({pointerType:'touch'})
now=73
dataset.look='53.5'
observer([{attributeName:'data-look'}])
now=81
refresh()
one.drop=1
sample(one,110,3,4)
sample(one,143,3,5)
now=155
one.style.visibility='hidden'
two.style.visibility='visible'
dataset.clip='nose'
dataset.frame='0'
reply('鼻尖')
sample(two,197,1,1)
now=200
events.pointerdown({pointerType:'touch'})
observer([{attributeName:'data-look'}]) // 重读旧时间不得算新眼神
now=230
sample(two,230,2,2)
const data=env.qa.finish()
assert.equal(data.errors.length,0)
assert.equal(data.events.filter(e=>e.type==='look').length,1)
assert(!one.tick&&!two.tick)
const summary=report(data)
assert.deepEqual(summary.submit,{p95:67,p99:67,max:67})
assert.deepEqual([summary.dropped,summary.missed,summary.merged,summary.repeats],[1,1,1,1])
const [hit,ignored]=summary.touches
assert.deepEqual([hit.hand,hit.eyes,hit.ink,hit.refresh,hit.show,hit.move,hit.upToReply],[0,20,19.5,28,102,144,90])
assert(hit.syncHand)
assert.equal(hit.reply,'nose')
assert.deepEqual([ignored.eyes,ignored.reply,ignored.move],[null,null,null])
assert.equal(report({...data,clips:[{key:'scent',show:150,samples:[[8,220,215,1,0]],drop:0}]}).missed,7)
// 静观入口只传狮名，舞台不在新旧对照的右窗中。
env.qa=null
runInNewContext('('+install+')({version:"62",route:[],quiet:true})',env)
loaded({target:{tagName:'SCRIPT',src:'file:///book/v62/yard.js'}})
env.LionPlayer.mount({...stage,closest:k=>k==='#stage'},{lion:'red'})
assert.equal(env.qa.finish().scene,'C')
console.log('QA 事件自检通过。眼神、触摸、回应、漏号、合并、重复和掉帧分计。')
