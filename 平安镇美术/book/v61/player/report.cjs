// 毫秒，最近秩百分位。保留起播、手动暂停、触控回环和片间等待的原始间隔。
const ms=n=>Math.round(n*100)/100
function stats(values){
  const a=[...values].sort((a,b)=>a-b)
  if(!a.length)return null
  const rank=p=>a[Math.ceil(p*a.length)-1]
  return {p95:rank(.95),p99:rank(.99),max:a.at(-1)}
}
module.exports=function report(d,series) {
  const limit=1500/(d.fps||30)
  const intervals=[],submits=[],callbackLag=[],all=[],switches=[],joins=[]
  const clips=d.clips.map((r,i)=>{
    const {media}=r
    const s=r.prepared?[r.prepared,...r.samples]:r.samples
    const times=[],gaps=[],exceptions=[]
    const play=media.find(m=>m[0]==='play')?.[1]
    const prev=d.clips[i-1]?.samples.at(-1)
    const entry=d.events.filter(e=>e[0]==='mount' && e[1]<=r.show).at(-1)
    const handoff=prev && entry?.[1]<prev[1] ? ms(r.show-prev[1]):null
    if(handoff!==null)switches.push(handoff)
    let same=0,coalesced=0,unobserved=s[0]?.[0]||0
    for(let j=0;j<s.length;j++){
      const [f,t,n,submitted,expected,dropped]=s[j]
      if(f!==0)callbackLag.push(ms(t-expected))
      if(!j)continue
      const [a,b,c,x,,q]=s[j-1]
      const callback=ms(t-b),submit=ms(submitted-x)
      // 已呈交的帧可能在按下暂停后才回调。跨过恢复操作的那一段才包含人为等待。
      const pause=d.events.some(e=>e[0]==='resume'&&e[1]>=b&&e[1]<t)
      const type=pause?'pause':f<a?'loop':a===0?'start':null
      if(f===a)same++
      coalesced+=Math.max(0,n-c-1)
      unobserved+=Math.max(0,f-a-1)
      if(type || callback>=limit || submit>=limit || f!==a+1 || n!==c+1 || dropped>q)
        exceptions.push({from:a,to:f,callback,submit,type,presented:n-c,drops:dropped-q})
      if(type!=='pause')all.push(a===0?ms(t-r.show):callback)
      if(type)continue
      times.push(callback)
      gaps.push(submit)
    }
    intervals.push(...times)
    submits.push(...gaps)
    const firstMove=s.find(v=>v[0]>0)
    // 两片接点同姿，F000 可能在后台早已提交。只比较同次挂载的旧片最后回调和新片首动。
    const join=handoff!==null && firstMove ? {from:prev[0],to:firstMove[0],
      callback:ms(firstMove[1]-prev[1]),submit:ms(firstMove[3]-prev[3])}:null
    if(join)joins.push(join.submit)
    const action=d.events.filter(e=>e[1]<=r.show&&['click','enter','pointerup','pointerdown'].includes(e[0])).at(-1)
    const landmarks={}
    for(const [label,f] of Object.entries(r.marks||{})){
      const i=s.findIndex(row=>row[0]>=f)
      landmarks[label]={target:f,frame:s[i]?.[0],gap:i>0?ms(s[i][1]-s[i-1][1]):null}
    }
    return {key:r.key,n:r.n,seen:s.length,first:s[0]?.[0],last:s.at(-1)?.[0],landmarks,action,
      prepared:r.prepared?ms(r.show-r.prepared[1]):0,
      firstMove:firstMove&&ms(firstMove[1]-r.show),actionToShow:action&&ms(r.show-action[1]),
      playToMove:firstMove&&play&&ms(firstMove[1]-play),
      transition:handoff,join,callback:stats(times),submit:stats(gaps),
      same,coalesced,unobserved,dropped:r.dropped,sync:r.sync.length,layer:r.layerMismatch.length,exceptions}
  })
  const replies=[]
  for(const [i,r] of d.clips.entries()){
    if(!r.intent)continue
    const {kind,t,frame}=r.intent
    const next=d.clips[i+1]
    const via=/^(exit|watch|quiet|chase|listen|knead|doze)\d+$/.test(next?.key)?next.key:null
    const reply=via?d.clips[i+2]:next
    const moved=row=>row.samples.find(v=>v[0]>0)?.[1]
    replies.push({key:r.key,kind,frame,exit:r.samples.at(-1)?.[0],via,reply:reply.key,
      move:ms(moved(next)-t),show:ms(reply.show-t),response:ms(moved(reply)-t)})
  }
  const sum=key=>clips.reduce((a,b)=>a+(b[key]||0),0)
  const total={clips:clips.length,seen:sum('seen'),dropped:sum('dropped'),same:sum('same'),
    coalesced:sum('coalesced'),unobserved:sum('unobserved'),sync:sum('sync'),layer:sum('layer'),
    callback:stats(intervals),submit:stats(submits),callbackLag:stats(callbackLag),
    withStart:stats(all),transition:stats(switches),joinSubmit:stats(joins)}
  if(series)for(const [name,list] of Object.entries({intervals,submits,callbackLag,all,switches,joins}))
    (series[name]??=[]).push(...list)
  return {total,clips,replies}
}
module.exports.stats=stats

// 对原始逐帧记录合并取秩，不能用几组 P99 的均值代替。
if(require.main===module){
  const {readdirSync,readFileSync}=require('node:fs')
  const {join}=require('node:path')
  const [root,version='v61']=process.argv.slice(2)
  const rows=[],groups=new Map()
  for(const folder of readdirSync(root).filter(s=>s.startsWith(version+'-'))){
    for(const file of readdirSync(join(root,folder)).filter(s=>/^\d+-\d+\.json$/.test(s))){
      const d=JSON.parse(readFileSync(join(root,folder,file),'utf8'))
      const temp=d.hot?'热':'冷'
      const key=d.suite==='greet'?d.suite+temp+(d.fps===60?'60fps':''):d.suite
      if(!groups.has(key))groups.set(key,{series:{},runs:[]})
      const group=groups.get(key)
      const summary=module.exports(d,group.series)
      const {clips,total:t}=summary
      group.runs.push(t)
      const first=clips[0]
      const outliers=clips.flatMap(r=>{
        const rows=r.exceptions.filter(v=>!v.type)
          .map(v=>(r.key==='greet'?'':r.key)+' F'+v.from+'→'+v.to+' '+v.callback+'/'+v.submit)
        const j=r.join
        if(d.suite==='path' && j && (j.to!==1 || j.submit>=50 || j.callback>=50))
          rows.unshift('接 '+r.key+' F'+j.to+' '+j.callback+'/'+j.submit)
        return rows
      })
      const title=[d.suite,d.lion,d.wear,d.sound,d.viewport.width,d.round+temp,(d.fps||30)+'fps'].join(' ')
      rows.push([title,t.seen,t.dropped,t.unobserved,t.coalesced,t.same,t.sync,t.layer,
        first.actionToShow,first.firstMove,t.callback?.p95,t.callback?.p99,t.callback?.max,t.submit?.max,
        outliers.join('、')||'—'])
    }
  }
  if(!rows.length)throw Error('目录下未见测量数据')
  console.log('| 项目 | 回调 | 掉帧 | 缺号 | 合并 | 同号 | 同步疑点 | 错层 | 按下到首姿 | 首姿到首动 | P95 | P99 | 最大 | 提交最大 | 异常的回调/提交 |')
  console.log('|'+ '---|'.repeat(rows[0].length))
  for(const row of rows)console.log('| '+row.join(' | ')+' |')
  for(const [key,{series,runs}] of groups){
    const sum=k=>runs.reduce((a,r)=>a+r[k],0)
    const pooled=Object.fromEntries(Object.entries(series).map(([k,values])=>[k,stats(values)]))
    console.log(key,sum('seen'),sum('dropped'),sum('unobserved'),sum('coalesced'),sum('same'),
      sum('sync'),sum('layer'),JSON.stringify(pooled))
  }
}
