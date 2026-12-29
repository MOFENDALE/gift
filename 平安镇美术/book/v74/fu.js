// 每件笔迹独立存一次。拆信、整理时只更新小院索引。
const drafts=new Map()
function inkOf(g){
 if(g.ink)return g.ink
 if(!g.inkId)return null
 if(!drafts.has(g.inkId)){
  try{
   const ink=demo?Ink.sample(Number(g.inkId.split('-')[1])):JSON.parse(localStorage.getItem(key+':'+g.inkId))
   if(ink)drafts.set(g.inkId,ink)
  }catch{return null}
 }
 return drafts.get(g.inkId)
}
// 只缓存缩略画布，原稿始终按独立笔迹编号读取。
const miniatures=new Map()
let painter
function smallCharm(c,id,ink){
 const draw=source=>c.getContext('2d').drawImage(source,0,0)
 if(!id||!window.OffscreenCanvas||!window.Worker)return Ink.charm(c,ink)
 if(!painter){
  const source=makeInk.toString()+';const ink=makeInk();self.onmessage=({data})=>{const b=ink.charm(new OffscreenCanvas(96,144),data.ink).transferToImageBitmap();postMessage({id:data.id,b},[b])}'
  const url=URL.createObjectURL(new Blob([source],{type:'text/javascript'}))
  try{painter=new Worker(url)}catch{return Ink.charm(c,ink)}finally{URL.revokeObjectURL(url)}
  painter.onmessage=({data:{id,b}})=>{
   const entry=miniatures.get(id)
   if(!entry){b.close();return}
   entry.image=b
   entry.waiting.splice(0).forEach(fn=>fn(b))
   trimMiniatures()
  }
  painter.onerror=()=>{
   painter.terminate();painter=null
   for(const entry of miniatures.values()){
    entry.image?.close()
    if(entry.waiting.length){
     const fallback=el('canvas');fallback.width=96;fallback.height=144
     Ink.charm(fallback,entry.ink);entry.waiting.forEach(fn=>fn(fallback))
    }
   }
   miniatures.clear()
  }
 }
 if(!miniatures.has(id)){
  miniatures.set(id,{waiting:[],ink})
  painter.postMessage({id,ink})
 }
 const entry=miniatures.get(id)
 if(entry.image)draw(entry.image)
 else entry.waiting.push(draw)
 trimMiniatures()
}
function trimMiniatures(){
 for(const [id,entry] of miniatures){
  if(miniatures.size<=72)break
  if(entry.image){entry.image.close();miniatures.delete(id)}
 }
}
function giftIcon(g,cls){
 if(g.type!==12)return icon(g.type,cls)
 if(guest&&!g.shareInk&&sent?.id!==g.id&&!g.ink)return icon(0,cls)
 const ink=inkOf(g)
 if(!ink)return el('span','缺稿',cls)
 const c=el('canvas',null,cls)
 c.width=cls==='large'?400:96;c.height=c.width*1.5
 c.ariaLabel='福字挂签'
 if(cls)Ink.charm(c,ink)
 else smallCharm(c,g.inkId,ink)
 return c
}
function enlarge(g){
 const c=el('canvas',null,'manuscript')
 c.width=c.height=1100
 Ink.draw(c,inkOf(g),inkOf(g).color==='black'?'#241710':'#ffe496')
 modal('原笔迹',c,el('p',g.name+' · '+g.time),btn('返回',()=>read(gifts.indexOf(g))))
}
function brush(d={}){
 const editor=Ink.editor(d.ink)
 const note=el('small','字可以不好看，福一定要你写。')
 const next=primary('写好了',()=>{
  const ink=editor.value()
  if(!ink){note.textContent='请在红纸上写字，或选一个现成福。';return}
  finishInk({...d,ink,type:12})
 })
 modal('写一个福',note,editor.element,next)
}
function finishInk(d){
 const name=input('署名（可不填）',12,d.name||''),msg=input('留句话，除夕才读（可不填）',160,d.msg||'',true)
 const label=el('label','允许其他访客看到笔迹及用于公开百福图')
 const grant=el('input');grant.type='checkbox';grant.checked=!!d.shareInk;label.prepend(grant)
 const data=()=>({...d,name:name.value.trim(),msg:msg.value.trim(),shareInk:grant.checked})
 const slot=()=>gifts.find(g=>g.id===d.edit)?.slot??empty()[0]
 const back=btn('再写写',()=>brush(data()))
 const auto=primary(slot()==null?'送入祝福册':'免费送福',()=>hang(slot(),data()))
 const ornament=giftIcon(d,'large'),frames=['海棠金签','如意玉璧','方胜红笺']
 const change=btn('换福牌 · '+frames[d.ink.frame||0],()=>{
  d.ink.frame=((d.ink.frame||0)+1)%frames.length
  Ink.charm(ornament,d.ink);change.textContent='换福牌 · '+frames[d.ink.frame]
 })
 modal('福到枝头',ornament,change,name,msg,el('small','院主可查看并保存笔迹，署名和留言仅供院主阅读。'),label,
  row(back,...(slot()!=null?[btn('选枝',()=>place(data()))]:[]),auto))
}
