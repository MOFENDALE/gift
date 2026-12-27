// 在独立浏览器上下文直开本地产品。--watch 不控制选路，另两项只固定要测的起始姿态。
const run=require('../ui/browser.cjs')
const assert=require('node:assert/strict')
const {resolve}=require('node:path')
const {writeFileSync}=require('node:fs')

run('index.html',async(page,{width,touch,check})=>{
  const folder=process.env.V61_SHOTS
  const wait=(key,at=0)=>page.waitForFunction(([key,f])=>{
    const d=document.querySelector('#stage').dataset
    return d.clip===key && +d.frame>=f
  },[key,at])
  const shot=async name=>{
    if(folder)await page.screenshot({path:resolve(folder,width+'-'+name+'.jpg'),quality:91})
  }
  const home=async(id,plan=[],roll)=>{
    await page.evaluate(([lion,plan,roll])=>{
      TownStore.choose(lion,lion==='red'?'owned':'single')
      if(plan.length){
        const RealMind=window.YardMind??=Mind61
        window.Mind61=class extends RealMind {
          constructor(...args){super(...args);this.tour=plan;if(roll)this.random=()=>roll}
        }
      }
      location.hash='home'
    },[id,plan,roll])
    await wait('idle',1)
  }
  await wait('listen',2)
  await page.evaluate(()=>{
    const stage=document.getElementById('stage')
    window.log=[]
    stage.addEventListener('lionmissing',e=>log.push([-1,e.detail.key]))
    new MutationObserver(()=>{
      const {clip}=stage.dataset
      if(clip && clip!==log.at(-1)?.[1])log.push([Math.round(performance.now()),clip])
    }).observe(stage,{attributes:true,attributeFilter:['data-clip']})
  })

  if(process.argv.includes('--butterfly')){
    // 把随机数落在两侧的追蝶选项，仍由实际选路和片钟驱动。
    for(const [side,roll,turn,gait] of [['left',.55,'turn','dash'],['right',.8,'right','walk']]){
      await home('jade',['meet','watch'],roll)
      for(const [k,f] of [['sniff',45],[turn,38],[gait,11]]){
        await wait(k,f)
        await shot(side+'-'+k)
        const x=await page.evaluate(()=>{
          const c=document.querySelector('#stage canvas')
          const data=c.getContext('2d').getImageData(0,0,c.width,c.height).data
          let sum=0,n=0
          for(let i=3;i<data.length;i+=4)if(data[i]>100){sum+=((i-3)/4)%c.width;n++}
          return sum/n
        })
        assert(side==='left'?x<640:x>640,side+' '+k+' '+x)
      }
      await page.evaluate(()=>location.hash='choose')
      await wait('tap')
    }
    return
  }
  if(process.argv.includes('--watch')){
    for(const i of [6,50,99,142]){
      await wait('listen',i)
      await shot('firefly-'+i)
    }
    await home('gold')
    const start=Date.now()
    for(let i=0;i<45;i++){
      await page.waitForTimeout(Math.max(0,start+i*4000-Date.now()))
      await shot('yard-'+i)
    }
    await page.waitForTimeout(Math.max(1,start+180000-Date.now()))
    const log=await page.evaluate(()=>window.log)
    assert(log.length>5 && log.every(([t])=>t>=0))
    assert(!log.some(([,k])=>k==='tap'||k==='pet'))
    if(folder)writeFileSync(resolve(folder,width+'-yard.json'),JSON.stringify(log))
    console.log('180s',log.map(([t,k])=>k+'@'+t).join(' '))
    return
  }
  const hand=async(key,f,via,response)=>{
    await wait(key,f)
    const [x,y]=await page.evaluate(()=>{
      const s=document.getElementById('stage')
      const r=s.firstElementChild.getBoundingClientRect()
      const d=s.dataset
      const [x,y]=LionFilms.get(d.lion,d.clip).track[+d.frame]
      return [r.left+x*r.width/1280,r.top+(y+15)*r.height/720]
    })
    const time=Date.now()
    if(touch)await page.touchscreen.tap(x,y)
    else await page.mouse.click(x,y)
    await wait(via,2)
    const turn=Date.now()-time
    await shot(via)
    await wait(response,1)
    console.log(width,key,'→',via,turn,'ms →',response,Date.now()-time,'ms')
    await wait(response,32)
    await check(response)
    await shot(response+'-'+key)
  }
  await hand('listen',23,'listen46','scent')
  await home('red',['knead'])
  await hand('knead',57,'knead82','scent')
  await page.evaluate(()=>location.hash='choose')
  await wait('tap')
  await home('white',['settle','doze'])
  await hand('doze',70,'doze96','stroke')
  const log=await page.evaluate(()=>window.log)
  assert(log.every(([t])=>t>=0))
  assert(!log.slice(log.findLastIndex(([,k])=>k==='doze')).some(([,k])=>k==='rise'))
}).catch(e=>{console.error(e);process.exitCode=1})
