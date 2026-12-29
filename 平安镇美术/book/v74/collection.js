const designs={A:'万福迎春',B:'福满枝头',C:'百福团圆'}
const formats={高清:[1800,2400],壁纸:[1440,2560],公开分享:[1500,1200],装裱:[3000,4000]}
async function renderSheet({inks,design,width,height,background,page,pages}){
 const inThread=typeof document==='undefined'
 const surface=(w,h)=>inThread?new OffscreenCanvas(w,h):Object.assign(document.createElement('canvas'),{width:w,height:h})
 const scene=background?await createImageBitmap(background):null
 const canvas=surface(width,height)
 const marks=inks.map((ink,i)=>{
  const size=Math.ceil(Math.min(width,height)*.83/(design==='C'&&!i?1:Math.ceil(Math.sqrt(inks.length))))
  return Ink.draw(surface(size,size),ink,'white')
 })
 const boxes=paintScroll(canvas,{marks,design,scene,page,pages})
 scene?.close()
 for(const c of marks)c.width=0
 const blob=await (inThread?canvas.convertToBlob({type:'image/jpeg',quality:.97}):
  new Promise(resolve=>canvas.toBlob(resolve,'image/jpeg',.97)))
 canvas.width=0
 if(!blob||boxes.length!==inks.length)throw Error('画面生成失败')
 return {boxes,blob}
}
let work,proof
function clearSheet(){
 work?.terminate()
 work=null
 if(proof)URL.revokeObjectURL(proof)
 proof=null
}
function collection(design='A',format='高清',index=0){
 if(guest)return
 if(!Object.hasOwn(designs,design))design='A'
 const all=gifts.filter(g=>g.inkId)
 if(!all.length)return modal('百福图',el('p','从一个福开始，一份也能成画。'),primary('先写一个福',()=>brush()),btn('邀请亲友写福',()=>poster('b')))
 const shared=format==='公开分享'
 const items=shared?all.filter(g=>g.shareInk):all
 const pages=Math.ceil(items.length/25)
 const page=Math.min(index,Math.max(0,pages-1))
 const group=items.slice(page*25,page*25+25)
 const tabs=row(...Object.entries(designs).map(([id,title])=>btn(title,()=>collection(id,format,page),id===design?'selected':'')))
 const sizes=row(...Object.keys(formats).map(k=>btn(k,()=>collection(design,k),k===format?'selected':'')))
 tabs.classList.add('switches');sizes.classList.add('switches')
 const stage=el('div',null,'proof')
 const hint=el('small',shared?'只含获准公开的 '+items.length+' 份笔迹，不含署名和留言。':'私人收藏 · '+items.length+' 份福字，请勿直接转发。点字看原件。')
 const controls=row()
 const parts=[tabs,stage,sizes,hint]
 if(pages>1){
  const prev=btn('上一页',()=>collection(design,format,page-1)),next=btn('下一页',()=>collection(design,format,page+1))
  prev.disabled=!page;next.disabled=page+1===pages
  parts.push(row(prev,el('small','第 '+(page+1)+' / '+pages+' 页'),next))
 }
 modal(demo?'排版样例 · 非来信':'我的百福图',...parts,controls)
 if(!group.length){stage.textContent='还没有获准公开的福字。私人高清收藏不受影响。';return}
 const inks=group.map(inkOf)
 if(inks.some(i=>!i)){stage.textContent='有笔迹未能读取，本页暂不导出。';return}
 const [width,height]=formats[format]
 const current=()=>dlg.open&&stage.isConnected
 stage.textContent='正在装裱…'
 stage.setAttribute('role','status')
 function done({blob,boxes}){
  if(!current())return
  work?.terminate();work=null
  const image=el('img')
  image.alt=designs[design]+' · '+format
  image.src=proof=URL.createObjectURL(blob)
  image.onclick=e=>{
   const r=image.getBoundingClientRect()
   const x=(e.clientX-r.left)*width/r.width,y=(e.clientY-r.top)*height/r.height
   const i=boxes.findIndex(b=>x>=b.x&&y>=b.y&&x<=b.x+b.size&&y<=b.y+b.size)
   if(i>=0)read(gifts.indexOf(group[i]))
  }
  stage.replaceChildren(image)
  const download=el('a','保存'+(pages>1?'本页':format)+'图','primary')
  download.href=proof
  download.download=(shared?'公开':'私人')+'-'+designs[design]+'-'+(page+1)+'共'+pages+'页.jpg'
  if(design==='C'&&format==='装裱'&&!state.printProof){
   controls.append(btn('免费高清',()=>collection(design,'高清',page)),primary('模拟选购 ¥3',()=>{
    modal('团圆装裱版',el('p','3000 × 4000 像素 · 数字画稿'),el('small','仅模拟，未扣款，不含实物。'),row(btn('取消',()=>collection(design,format,page)),primary('确认模拟 ¥3',()=>{state.printProof=true;save();collection(design,format,page)})))
   }))
  }else controls.append(download,btn('祝福册',list))
 }
 function failed(){
  if(current())stage.replaceChildren(btn('未能生成，点此重试',()=>collection(design,format,page)))
 }
 async function produce(){
  const background=design==='B'?await (await fetch(scene.src)).blob():null
  if(!current())return
  const data={design,width,height,inks,background,page:page+1,pages}
  if(!window.Worker||!window.OffscreenCanvas){done(await renderSheet(data));return}
  const source=[makeInk.toString(),'const Ink=makeInk()',paintScroll.toString(),renderSheet.toString(),
   'self.onmessage=async e=>{try{postMessage(await renderSheet(e.data))}catch{postMessage(null)}}'].join(';\n')
  const url=URL.createObjectURL(new Blob([source],{type:'text/javascript'}))
  try{work=new Worker(url)}finally{URL.revokeObjectURL(url)}
  work.onmessage=e=>e.data?done(e.data):failed()
  work.onerror=failed
  work.postMessage(data)
 }
 produce().catch(failed)
}
