function list(){
 if(guest)return
 const f=input('查署名或挂饰',24), box=el('div'), filter=btn('只看未拆',()=>{unread=!unread;filter.textContent=unread?'显示全部':'只看未拆';update()})
 let unread=false
 function update(){
  const matches=gifts.filter(g=>(!unread||!g.open)&&(g.name+' '+titles[g.type]).includes(f.value.trim()))
  matches.reverse().sort((a,b)=>Number(!!b.pin)-Number(!!a.pin))
  box.replaceChildren()
  let cursor=0
  const more=btn('继续查看',page)
  function page(){
   more.remove()
   for(const g of matches.slice(cursor,cursor+12)){
    const b=btn(g.name+' · '+titles[g.type],()=>read(gifts.indexOf(g)),'item')
    b.prepend(giftIcon(g))
    b.append(el('small',(g.pin?'置顶':g.slot==null?'册中':'树上')+' · '+(g.open?'已读':'未拆')))
    box.append(b)
   }
   cursor+=12
   if(cursor<matches.length)box.append(more)
  }
  page()
  if(!matches.length)box.textContent=gifts.length?'没有相符的祝福':'写下新年愿望，除夕再读。'
 }
 f.oninput=update
 update()
 modal('丁未 · 祝福册',el('p','共 '+gifts.length+' 份 · 树上 '+displayed().length+' 件'),f, row(filter,...(displayed().length?[btn('一键整理',arrange)]:[])),box)
}
function arrange(){
 const movable=displayed().filter(g=>!g.pin)
 const fixed=new Set(displayed().filter(g=>g.pin).map(g=>g.slot))
 const slots=points[theme].map((_,i)=>i).filter(i=>!fixed.has(i))
 movable.sort((a,b)=>a.type-b.type)
 const old=movable.map(g=>g.slot)
 movable.forEach((g,i)=>g.slot=slots[i])
 paint()
 const cancel=()=>{movable.forEach((g,i)=>g.slot=old[i]);paint()}
 modal('整理预览',el('p','按款式重新布置，置顶挂饰不动。'),row(btn('恢复原位',()=>dlg.close()),primary('保留布置',()=>{dlg.removeEventListener('close',cancel);save();dlg.close()})))
 dlg.addEventListener('close',cancel,{once:true})
}
function locate(g){
 dlg.close()
 const b=nodeFor(g)
 if(!b)return
 swing(b)
 b.focus()
 b.classList.add('found')
 setTimeout(()=>b.classList.remove('found'),2200)
}
function read(i){
 if(preview!==null||placing||!gifts[i])return
 stopEve()
 const g=gifts[i],b=nodeFor(g)
 if(guest){swing(b);if(g.inkId&&(g.shareInk||g.id===sent?.id))modal('福字挂签',giftIcon(g,'large'));return}
 const opening=night&&!g.open
 if(opening){
  g.open=true;save();b?.classList.remove('unread')
  nightFooter()
 }
 const next=gifts.findIndex(v=>!v.open)
 const actions=[btn('祝福册',list)]
 if(g.inkId&&inkOf(g))actions.push(btn('放大笔迹',()=>enlarge(g)))
 if(g.slot!=null){
  actions.push(btn('找这件',()=>locate(g)),btn(g.pin?'取消置顶':'置顶',()=>{g.pin=!g.pin;save();read(i)}))
  if(!g.pin)actions.push(btn('收起',()=>{g.slot=null;save();render();list()}))
 }
 if(!g.pin)actions.push(btn(g.slot==null?'挂到树上':'换枝',()=>place({move:g.id,type:g.type})))
 const letter=el('div',night?g.msg:'除夕夜，灯亮再拆。','letter')
 const image=giftIcon(g,'large')
 if(g.inkId&&inkOf(g))image.onclick=()=>enlarge(g)
 modal(titles[g.type],image,letter,el('p','来自 '+g.name+' · '+g.time),
  ...(night?[next>=0?primary('拆下一份',()=>read(next)):primary('珍藏百福图',()=>collection())]:[]),row(...actions))
 revealGift(b,dlg,opening)
}
function place(d){
 placing=d;dlg.close();render()
}
function setupPlacement(){
 const d=placing, g=gifts.find(g=>g.id===d.move)
 const targets=points[theme].map(([x,y],slot)=>({x,y,slot,other:gifts.find(v=>v.slot===slot)}))
  .filter(p=>!p.other||g&&!p.other.pin||p.other.id===d.edit)
 const pad=el('div',null,'branches'), token=giftIcon(g||d,'token'),note=el('p','点枝头或拖动挂饰，再确认')
 let choice
 function choose(p){
  choice=p
  token.style.left=p.x+'%';token.style.top=p.y+'%'
  note.textContent=!p.other||p.other===g||!g?'已选枝头 · 可点别处换枝':(g.slot==null?'收起':'换位')+'「'+p.other.name+'的'+titles[p.other.type]+'」'
  ok.disabled=false
 }
 const ok=primary(g?'确认布置':d.type>=8&&!d.paid&&!d.ink?'试挂':'确认挂上',()=>{
  if(!choice)return
  if(!g)return hang(choice.slot)
  if(choice.other)choice.other.slot=g.slot
  g.slot=choice.slot
  placing=null;save();render();locate(g)
 })
 ok.disabled=true
 const cancel=btn('取消',()=>{placing=null;render();if(!g)d.ink?finishInk(d):write(d)})
 foot.append(note,row(cancel,ok))
 if(!targets.length){note.textContent=g?'请先取消一件挂饰的置顶':'树上已满，返回仍可送入祝福册';return}
 for(const p of targets){
  const dot=btn('',()=>choose(p),'bud')
  dot.style.left=p.x+'%';dot.style.top=p.y+'%'
  dot.ariaLabel='选枝 '+(p.slot+1)
  pad.append(dot)
 }
 pad.append(token);view.append(pad)
 let rect
 const nearest=e=>{
  const x=(e.clientX-rect.left)*100/rect.width,y=(e.clientY-rect.top)*100/rect.height
  const dist=p=>(x-p.x)**2+3.16*(y-p.y)**2
  const best=targets.reduce((a,b)=>dist(a)<dist(b)?a:b)
  if(best!==choice)choose(best)
 }
 pad.onpointerdown=e=>{
  e.stopPropagation()
  e.preventDefault()
  rect=pad.getBoundingClientRect()
  pad.setPointerCapture(e.pointerId)
  if(e.target!==token)nearest(e)
 }
 pad.onpointermove=e=>{if(pad.hasPointerCapture(e.pointerId))nearest(e)}
 if(g?.slot!=null&&!g.pin)choose(targets.find(p=>p.slot===g.slot))
}
