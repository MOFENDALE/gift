// 单位毫秒。用同一份原始记录重算，不把页面写出的帧号当成浏览器的呈交计数。
'use strict'
const {stats}=require('../../v61/player/report.cjs')
const round=n=>Math.round(n*100)/100
const elapsed=(a,b)=>a==null||b==null?null:round(b-a)

function report({clips,events,start,end}){
  const callbacks=[],submits=[],joins=[],anomalies=[]
  let prev,missed=0,merged=0,repeats=0,dropped=0
  const rows=clips.map(({key,show,samples,drop},index)=>{
    const first=samples.find(s=>s[0]>0)
    const join=elapsed(prev?.[2],first?.[2])
    if(join!=null && join>=0)joins.push(join)
    const waiting=elapsed(show,first?.[1])
    dropped+=drop
    // 装片时可已提交零帧。首个回调晚于 F001 时，单记夹在中间的缺号。
    const headGap=Math.max(0,(samples[0]?.[0]??0)-1)
    missed+=headGap
    if(headGap||samples[0]?.[4])anomalies.push({index,key,b:samples[0][0],headGap,drops:samples[0][4]})
    for(let i=1;i<samples.length;i++){
      const [a,t,p,n]=samples[i-1], [b,u,q,m]=samples[i]
      if(b<a){
        anomalies.push({index,key,a,b,rewind:true})
        continue // 抚摸回环
      }
      const cb=round(u-t),dt=round(q-p)
      missed+=Math.max(0,b-a-1)
      merged+=Math.max(0,m-n-1)
      if(b===a)repeats++
      if(a>0){
        callbacks.push(cb)
        submits.push(dt)
      }
      if(b!==a+1 || m!==n+1 || cb>=50 || dt>=50 || samples[i][4]>samples[i-1][4])
        anomalies.push({index,key,a,b,cb,dt,presented:m-n,drops:samples[i][4]-samples[i-1][4]})
    }
    prev=samples.at(-1)
    return {key,ms:elapsed(show,clips[index+1]?.show??end),first:samples[0]?.[0],last:prev?.[0],
      callbacks:samples.length,drop,waiting,join,tail:elapsed(prev?.[1]??show,clips[index+1]?.show??end)}
  })
  const touches=events.filter(e=>e.type==='pointerdown').map(down=>{
    const until=events.find(e=>e.type==='pointerdown'&&e.t>down.t)?.t??end
    const after=events.filter(e=>e.t>=down.t&&e.t<until)
    const get=type=>after.find(e=>e.type===type)
    const eye=after.find(e=>e.type==='look' && e.gesture>=down.t-.01 && e.gesture<=e.t+.01)
    const answer=get('reply')
    // 只认播放器实际发回的 onTouch。无回应时不把下一段自主行为当作回应。
    const move=answer&&clips[answer.index]?.samples.find(s=>s[0]>0&&s[1]>=answer.t&&s[1]<until)
    return {key:down.key,frame:down.frame,pointer:down.pointer,up:elapsed(down.t,get('pointerup')?.t),
      syncHand:down.hand,hand:elapsed(down.t,after.find(e=>e.type==='attention'&&e.value==='hand')?.t),
      eyes:elapsed(down.t,eye?.t),ink:elapsed(eye?.gesture,eye?.t),refresh:elapsed(down.t,eye?.refresh),
      reply:answer?.key??null,show:elapsed(down.t,answer?.t),move:elapsed(down.t,move?.[1]),
      upToReply:elapsed(get('pointerup')?.t,answer?.t)}
  })
  const actions={}
  for(const c of rows)actions[c.key]=(actions[c.key]||0)+1
  return {ms:elapsed(start,end),firstPose:elapsed(start,clips[0]?.show),clips:rows,
    actions,samples:rows.reduce((n,c)=>n+c.callbacks,0),callback:stats(callbacks),submit:stats(submits),
    join:stats(joins),tail:rows.at(-1)?.tail,dropped,missed,merged,repeats,anomalies,touches}
}

module.exports=report
if(require.main===module){
  const fs=require('node:fs')
  for(const file of process.argv.slice(2))console.log(JSON.stringify(report(JSON.parse(fs.readFileSync(file))),null,2))
}
