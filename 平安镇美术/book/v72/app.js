const $=s=>document.querySelector(s), main=$('main'), dlg=$('dialog'),tree=$('#tree'),scene=$('#scene'),foot=$('footer')
const el=(tag,text,cls)=>{let e=document.createElement(tag);if(text!=null)e.textContent=text;if(cls)e.className=cls;return e}
function btn(text,fn,cls){let b=el('button',text,cls);b.type='button';b.onclick=fn;return b}
function row(...items){let r=el('div',null,'row');r.append(...items);return r}
const primary=(s,f)=>btn(s,f,'primary')
function icon(i,cls){let a=el('img',null,cls);a.src=pieces[i];a.alt=titles[i];return a}
dlg.onclose=()=>{if(!dlg.open)dlg.replaceChildren()}; function modal(title,...items){
 let close=btn('关闭',()=>dlg.close(),'close');close.ariaLabel='关闭'
 dlg.replaceChildren(close,el('h2',title),...items)
 if(!dlg.open)dlg.showModal()
 dlg.scrollTop=0
}
let timer
function say(s){clearTimeout(timer);$('output').textContent=s;timer=setTimeout(()=>$('output').textContent='',2200)}
const samples=n=>Array.from({length:n},(_,slot)=>({slot,type:slot%8,name:['小满','阿婆','阿诚','春桃','阿远','小杏','阿宁','表姐','小林','豆豆'][slot%10]+(slot>=10?' · '+(slot+1):''),msg:['今年也一起去花市吧！','记得回家吃饭，糖环给你留着。','愿你新岁睡得香，醒来有好事。','暑假我还带你去河边。'][slot%4],time:'样例 · 腊月',open:false}))

const view=$('#view'),plaque=$('#plaque'),head=$('header')
const titles='红灯笼 福袋 中国结 金元宝 锦鲤 平安符 如意 小葫芦 团圆宫灯 双鱼莲佩'.split(' ')
const wishes='阖家团圆 福气盈门 同心长久 招财进宝 年年有余 岁岁平安 万事如意 福禄双全 万家灯火，等你回家 与你相伴，连年有余'.split(' ')
const q=new URLSearchParams(window.reviewQuery||location.search)
const key=q.has('second')?'pingan72-guest-home':'pingan72'
const demo=q.has('sample'),night=q.get('night')==='1',guest=q.get('guest'),pure=q.has('pure')
const motion=!matchMedia('(prefers-reduced-motion: reduce)').matches
let state={home:false,theme:0,owner:'',owned:[0],gifts:[]},storageOK=true
if(!demo)try{
 const saved=localStorage.getItem(key)
 const previous=saved??localStorage.getItem(key.replace('72','71'))
 if(previous){
  const record=JSON.parse(previous)
  if(!Array.isArray(record?.gifts)||!Array.isArray(record.owned))throw Error('无法读取旧院')
  state=record
  if(saved===null)localStorage.setItem(key,previous)
 }
}catch{storageOK=false;say('本页体验，原记录未覆盖')}
if(demo){
 state={home:true,owner:'阿梅',owned:[0],theme:[1,2].includes(+q.get('theme'))?+q.get('theme'):0,gifts:samples(Math.max(0,Math.min(50,+q.get('sample'))))}
 if(q.has('fine'))state.gifts.slice(0,2).forEach((g,i)=>g.type=8+i)
 if(q.get('welcome')==='1')state.home=false
}
const gifts=state.gifts
if(!demo){
 // 亲友在同一浏览器另一个窗口挂福时保留当前输入。
 function sync(){
  try{
   const latest=JSON.parse(localStorage.getItem(key))
   if(!latest||JSON.stringify(state)===JSON.stringify(latest))return
   gifts.splice(0,gifts.length,...latest.gifts)
   Object.assign(state,latest,{gifts})
   if(preview!=='yard')theme=state.theme
   render()
  }catch{say('本机记录暂时无法读取')}
 }
 window.addEventListener('pageshow',sync)
 window.addEventListener('storage',sync)
}
let theme=state.theme,placing=null,preview=null,version=0,sent=false
let previewNight=false
function save(){
 if(demo)return
 if(!storageOK)return say('仅本页保留，请勿关闭页面')
 try{localStorage.setItem(key,JSON.stringify(state))}catch{storageOK=false;say('无法保存，请勿关闭页面')}
}
function tag(){return state.owner?state.owner+'的小院':'平安小院'}
function swing(b){
 if(!motion||!b)return
 b.getAnimations().forEach(a=>a.cancel())
 b.animate([0,23,-16,10,-5,2,-.6,0].map((a,i)=>({rotate:a+'deg',translate:'0 '+[0,3,1,0,0,0,0,0][i]+'px'})),{duration:1660,easing:'ease-in-out'})
}
function paint(){
 tree.querySelectorAll('.spot').forEach(b=>b.remove())
 // 试挂与落位用同一组挂点，修改时原位替换，不写入信件。
 const shown=gifts.slice()
 if(preview&&preview!=='yard'){
  const i=preview.edit?shown.findIndex(g=>g.slot===preview.edit.slot):shown.length
  shown[i]=preview
 }
 const layout=geometry(theme,shown)
 while(tree.childElementCount>shown.length)tree.lastElementChild.remove()
 shown.forEach((g,i)=>{
  const {x,y,w}=layout[i],b=tree.children[i]||btn('',()=>read(i))
  const shape=[theme,night||previewNight,g.slot,g.type].join('/')
  if(b.dataset.shape!==shape){
   if(b.firstChild?.alt!==titles[g.type])b.replaceChildren(icon(g.type))
   b.firstChild.style.height=(100-(g.slot%4)*2)+'%'
   const branch=veil(x+w/2,y)
   if(b.children.length===1)b.append(branch)
   else b.lastChild.replaceWith(branch)
   b.style.rotate=((g.slot*7)%9-4)+'deg'
   b.dataset.shape=shape
  }
  b.style.left=x+'%';b.style.top=y+'%';b.style.width=w+'%'
  b.ariaLabel=guest?titles[g.type]:g.name+'的'+titles[g.type]
  b.classList.toggle('lit',(night||previewNight)&&[0,8].includes(g.type))
  b.classList.toggle('unread',night&&!guest&&!g.open&&!pure)
  b.disabled=!!placing
  if(!b.parentNode)tree.append(b)
  if(g!==gifts[i])swing(b)
 })
 if(placing)empty().slice(0,4).forEach(i=>{
  const [x,y]=points[theme][i],b=btn('+',()=>hang(i),'spot')
  b.ariaLabel='挂在枝头'+(i+1);b.style.left=x+'%';b.style.top=y+'%';tree.append(b)
 })
}
function empty(){return points[theme].map((_,i)=>i).filter(i=>!gifts.some(g=>g.slot===i))}
let current=-1
async function render(){
 if(preview&&preview!=='yard'&&!preview.edit&&gifts.length>=50){
  preview=null
  say('枝头已满，未模拟购买')
 }
 if(preview&&preview!=='yard'&&preview.slot!==preview.edit?.slot&&!empty().includes(preview.slot)){
  preview.slot=preview.edit?.slot??empty()[0]
  say('枝头已被选，已调整试挂位置')
 }
 const dark=night||previewNight
 const id=++version,index=theme+(dark?3:0)
 if(current!==index||gifts.length&&!window.pieces){
  main.inert=true
  const busy=setTimeout(()=>{if(id===version)main.setAttribute('aria-busy','true')},100)
  let src
  try{
   const [image]=await Promise.all([backdrop(index).then(decode),gifts.length?ornaments():null])
   src=image.src
  }catch{
   if(id===version)modal('画面暂未载入',el('p','请保留相邻的原画目录。'),primary('重新载入',()=>{dlg.close();render()}))
   return
  }finally{
   clearTimeout(busy)
   if(id===version){main.inert=false;main.removeAttribute('aria-busy')}
  }
  if(id!==version)return
  if(current!==index){
   if(current!==-1&&motion){
    const old=scene.cloneNode()
    old.removeAttribute('id');old.className='dusk'
    view.insertBefore(old,tree)
    old.animate([{opacity:1},{opacity:0}],200).onfinish=()=>old.remove()
   }
   current=index
   scene.src=src;main.style.setProperty('--wall','url('+src+')')
   breeze(view,theme,dark)
   if(dark&&motion){
    if(pure)lightUp()
    else scene.animate([{opacity:.76},{opacity:1}],480)
   }
  }
 }else{main.inert=false;main.removeAttribute('aria-busy')}
 paint();plaque.hidden=!state.owner||!!guest||placing||preview!==null
 plaque.textContent=tag();plaque.onclick=sign
 head.replaceChildren(el('strong','平安镇'));foot.replaceChildren()
 if(pure){
  main.classList.add('pure')
  if(gifts.length&&motion)setTimeout(()=>{swing(tree.firstChild);tug(...points[theme][gifts[0].slot])},500)
  return
 }
 if(placing){
  foot.append(el('p','点枝头的＋，也可以自动选位置'),row(btn('返回修改',()=>{let d=placing;placing=null;render();write(d)}),primary('帮我挂好',()=>hang(empty()[0]))))
 }else if(preview!==null){
  const buy=preview==='yard'
  if(buy)head.append(btn('看卡面',()=>poster('trial')))
  if(!night)head.append(btn(previewNight?'看白天':'看夜景',()=>{previewNight=!previewNight;render()}))
  foot.append(el('p',buy?names[theme]+' · 当年庭院':'赠送'+titles[preview.type]+' · 一份'),
   row(btn('返回',cancelPreview),primary('模拟购买 ¥'+(buy?6:1),confirmBuy)),el('p','体验演示，不会扣款'))
 }else if(guest){
  head.replaceChildren(el('strong',tag()),btn('我也迎桔',()=>location.href=new URL('?second=1',location.href)))
  if(sent)foot.append(el('h1','挂好啦，除夕见'),row(btn('修改祝福',undo),btn('回到小院',()=>{sent=false;render()})))
  else foot.append(el('h1',guest==='a'?'来给我的年桔挂个福吧':'送你一颗大吉'),el('p',guest==='a'?'你写的话，除夕夜我才读得到':'祝你新的一年万事顺意，不必回礼'),primary('免费挂个福',()=>write()))
 }else if(night){
  head.append(btn('保存年画',()=>poster('save')))
  nightFooter()
 }else if(!state.home){
  foot.append(el('h1','一棵年桔，满树祝福'),el('p','桔取吉意，迎一树好彩头'),primary('免费迎桔回家',()=>{state.home=true;save();render()}))
 }else{
  head.append(btn('我的小院',settings))
  foot.append(el('p',gifts.length?'心意已挂好，除夕夜拆开':'有桔就有吉，愿你一年好光景'),primary('邀请亲友',()=>poster('b')))
 }
}
function nightFooter(){
 const left=gifts.filter(g=>!g.open).length
 if(left&&foot.querySelector('.row')){foot.firstChild.textContent=left+' 份心意等你拆';return}
 if(left)foot.replaceChildren(el('h1',left+' 份心意等你拆'),row(primary('拆一份祝福',()=>read(gifts.findIndex(g=>!g.open))),btn('找祝福',list)))
 else foot.replaceChildren(el('h1','一树大吉，岁岁平安'),gifts.length?primary('重读祝福',list):el('p','平安镇祝你新春如意'))
}
async function lightUp(){
 const day=el('img',null,'dusk')
 day.src=await backdrop(theme)
 await day.decode()
 view.insertBefore(day,tree)
 const dim=day.animate([{opacity:1},{opacity:.97,filter:'sepia(.4) brightness(.72)',offset:.5},{opacity:0,filter:'brightness(.55)'}],3500)
 dim.onfinish=()=>day.remove()
 for(const lamp of tree.querySelectorAll('.lit'))lamp.animate([{filter:'brightness(.72)'},{filter:'brightness(1.65)'},{filter:'none'}],{delay:2150,duration:1700,fill:'backwards'})
}
function settings(){
 modal('我的小院',row(btn('小院署名',sign),btn('写个心愿',()=>write()),btn('换庭院',yards)),row(btn('保存年画',()=>poster('save')),...(gifts.length?[btn('看落款',list)]:[])))
}
function input(label,max,value='',multi=false){
 const f=el(multi?'textarea':'input');f.maxLength=max;f.placeholder=label;f.ariaLabel=label;f.value=value
 if(multi)f.rows=2
 f.onfocus=()=>setTimeout(()=>f.scrollIntoView({block:'nearest'}),300)
 return f
}
function sign(back){
 const n=input('怎么称呼你？',6,state.owner)
 modal('小院署名',n,el('small','会写在木牌和邀请卡上。留空即可移除。'),primary('保存',()=>{state.owner=n.value.trim();save();dlg.close();render();if(typeof back==='string')poster(back)}))
}
function yards(){
 modal('换庭院',el('small','预览不收费 · 模拟购买仅本机生效'),...names.map((s,i)=>btn(s+(state.owned.includes(i)?' · 使用':' · 试住 ¥6'),()=>{
  theme=i;dlg.close()
  if(state.owned.includes(i)){state.theme=i;save()}else preview='yard'
  render()
 },'item')))
}
function cancelPreview(){
 previewNight=false
 const last=preview;preview=null;theme=state.theme;render()
 if(last==='yard')yards();else write(last)
}
function confirmBuy(){
 if(!preview)return
 previewNight=false
 const d=preview;preview=null
 if(d==='yard'){state.owned.push(theme);state.theme=theme;save();render();if(storageOK)say('已模拟换院 · 未扣款')}
 else {hang(d.slot,{...d,paid:true});if(storageOK)say('已模拟挂福 · 未扣款')}
}
function write(d={}){
 if(!window.pieces){
  const note=el('p','正在取挂饰…')
  modal(guest?'挂一份祝福':'我的新年愿望',note)
  ornaments().then(()=>{if(dlg.open&&note.isConnected)write(d)},()=>{
   if(dlg.open&&note.isConnected)modal('挂饰未载入',primary('重试',()=>write(d)))
  })
  return
 }
 if(gifts.length>=50&&!d.edit)return modal('枝头已满',el('p','这棵树已挂好五十份心意。'))
 let type=d.type??0
 const grid=el('div',null,'grid'),hint=el('small'),name=input('署名（可不填）',12,d.name||''),msg=input(guest?'写句话，或送出上面的祝福':'写下心愿，除夕再读',160,d.msg||'',true)
 const data=()=>({type,name:guest?name.value.trim():'我',msg:msg.value.trim(),paid:d.paid&&d.type===type,edit:d.edit,slot:d.slot,free:type<8?type:d.free??0})
 const backToFree=()=>write({...data(),type:data().free,paid:false})
 const auto=primary('挂上树',()=>hang(empty().includes(d.slot)?d.slot:d.edit?.slot??empty()[0],data()))
 const manual=btn('自己选枝',()=>place(data()))
 function choose(i){
  type=i;hint.textContent='「'+wishes[i]+'」 · 留空即送这句话'
  Array.from(grid.children).forEach((b,j)=>b.classList.toggle('selected',j===i))
  auto.textContent=i>=8&&!data().paid?'试挂 ¥1':'挂上树'
  manual.hidden=gifts.length===50
  manual.textContent=i>=8&&!data().paid?'选枝试挂':'自己选枝'
 }
 titles.slice(0,8).forEach((s,i)=>{const b=btn(s,()=>choose(i));b.prepend(icon(i));grid.append(b)})
 choose(type)
 const premium=btn('看看两款特别礼物',()=>{
  modal('特别礼物',el('small','单份 ¥1 · 模拟赠送，不扣款'),...[8,9].map(i=>btn(titles[i]+' · '+wishes[i],()=>write({...data(),type:i,paid:false}),'item')),btn('返回免费款',backToFree))
  ;[...dlg.querySelectorAll('.item')].forEach((b,j)=>b.prepend(icon(8+j)))
 })
 modal(guest?'挂一份祝福':'我的新年愿望',...(type>=8?[icon(type,'large'),el('p',titles[type]),btn('换回免费款',backToFree)]:[grid]),hint,...(guest?[name]:[]),msg,row(manual,auto),...(guest?[premium]:[]))
}
function place(d){placing=d;dlg.close();render()}
function hang(slot,d=placing){
 if(!d)return
 if(d.edit&&!gifts.some(g=>g.slot===d.edit.slot))return say('原祝福已变更，请重新打开')
 if(slot!=null&&slot!==d.edit?.slot&&!empty().includes(slot))slot=empty()[0]
 if(slot==null){placing=null;render();return say('枝头已满，未送出')}
 dlg.close()
 if(d.type>=8&&!d.paid){placing=null;preview={...d,slot};render();return}
 const {edit,free,...details}=d
 const i=edit?gifts.findIndex(g=>g.slot===edit.slot):gifts.length
 const today=new Date(),time=[today.getFullYear(),today.getMonth()+1,today.getDate()].join('/')
 gifts[i]={...details,name:d.name||'一位朋友',msg:d.msg||wishes[d.type],slot,time,open:false}
 placing=null;sent=guest?gifts[i]:false;save()
 render().then(()=>{swing(tree.children[i]);tug(...points[theme][slot]);if(!guest&&storageOK)say('愿望已封好，除夕见')})
}
function undo(){
 write({...sent,edit:{slot:sent.slot}})
}
function list(){
 const f=input('查署名或挂件',24),box=el('div')
 f.oninput=()=>{
  const term=f.value.trim()
  const matches=rows.filter(b=>b.textContent.includes(term))
  box.replaceChildren(...(matches.length?matches:['没有找到，请换个名字试试']))
 }
 const rows=gifts.map((g,i)=>{
  const b=btn(g.name+' · '+titles[g.type]+(night&&!g.open?'　待拆':''),()=>read(i),'item')
  b.prepend(icon(g.type));return b
 })
 f.oninput();modal('枝头的心意',f,box)
}
function read(i){
 if(preview!==null)return
 const g=gifts[i]
 if(guest){swing(tree.children[i]);return}
 if(night&&!g.open){
  g.open=true;save()
  tree.children[i].classList.remove('unread')
  nightFooter()
 }
 const next=gifts.findIndex(v=>!v.open)
 modal(titles[g.type],icon(g.type,'large'),el('div',night?g.msg:'除夕夜，灯亮再拆。','letter'),el('p','来自 '+g.name+' · '+g.time),row(btn('找这件',()=>{dlg.close();swing(tree.children[i])}),btn('看落款',list),...(night&&next>=0?[primary('拆下一份',()=>read(next))]:[])))
}

// 缓存键只包含公开画面。记录来信、阅读和落款都不会改变邀请卡。
const cards=new Map()
function snapshot(mode){
 return {mode:mode==='trial'?'b':mode,src:scene.src,theme,owner:state.owner,
  items:mode==='save'?gifts.map(({type,slot})=>({type,slot})):[]}
}
function drawCard(canvas,{mode,owner,items,layout},images){
 const keep=mode==='save',ctx=canvas.getContext('2d',{willReadFrequently:true})
 ctx.drawImage(images.get('scene'),0,0,900,1600)
 layout.forEach(({x,y,w},i)=>ctx.drawImage(images.get(items[i].type),x*9,y*16,w*9,w*13.5))
 const shade=ctx.createLinearGradient(0,1240,0,1600)
 shade.addColorStop(0,'transparent');shade.addColorStop(1,'#2a0802')
 ctx.fillStyle=shade;ctx.fillRect(0,1240,900,360)
 ctx.textAlign='center';ctx.fillStyle='#fff3cc'
 const label=owner?owner+'的小院':'平安小院'
 for(const [y,size,line] of [[1390,37,keep?'平安镇 · 丁未新春':(owner||'好友')+' · 平安镇'],[1470,55,keep?label:mode==='a'?'来给我的年桔挂个福吧':'送你一颗大吉，万事顺意'],[1540,33,keep?'一棵年桔，满树祝福':mode==='a'?'免费留一句祝福，除夕我才读得到':'来小院看看吧 · 免费挂福，不必回礼']]){
  ctx.font='bold '+size+'px KaiTi,serif';ctx.fillText(line,450,y,855)
 }
}
async function makeJPEG({data:{card,sources}}){
 const images=new Map(),start=performance.now()
 try{
  await Promise.all(sources.map(async ([key,file])=>images.set(key,await createImageBitmap(file))))
  const canvas=new OffscreenCanvas(900,1600),decoded=performance.now()
  drawCard(canvas,card,images)
  const drawn=performance.now()
  const blob=await canvas.convertToBlob({type:'image/jpeg',quality:.95})
  postMessage({blob,decode:decoded-start,draw:drawn-decoded,encode:performance.now()-drawn})
 }catch{postMessage(null)}
 finally{for(const img of images.values())img.close()}
}
async function offscreen(card,sources){
 // 本地直接打开时不能从 file: 启动外部 Worker。
 const files=await Promise.all(sources.map(async ([k,url])=>[k,await (await fetch(url)).blob()]))
 const url=URL.createObjectURL(new Blob([drawCard.toString(),'\nself.onmessage=',makeJPEG.toString()],{type:'text/javascript'}))
 let worker,timer
 try{
  worker=new Worker(url)
  const start=performance.now()
  const {blob,...detail}=await new Promise((resolve,reject)=>{
   timer=setTimeout(reject,6000)
   worker.onmessage=e=>e.data?resolve(e.data):reject()
   worker.onerror=reject
   worker.postMessage({card,sources:files})
  })
  performance.measure('card-worker',{start,detail})
  performance.clearMeasures('card-worker')
  return blob
 }finally{clearTimeout(timer);worker?.terminate();URL.revokeObjectURL(url)}
}
async function encodeCard(data){
 const {src,theme,items}=data,card={...data,layout:geometry(theme,items)}
 const sources=[['scene',src],...Array.from(new Set(items.map(g=>g.type)),i=>[i,pieces[i]])]
 let blob
 if(window.Worker&&window.OffscreenCanvas)try{blob=await offscreen(card,sources)}catch{}
 if(!blob){
  const canvas=el('canvas')
  canvas.width=900;canvas.height=1600
  const images=await Promise.all(sources.map(async ([k,url])=>[k,await decode(url)]))
  drawCard(canvas,card,new Map(images))
  blob=await new Promise(resolve=>canvas.toBlob(resolve,'image/jpeg',.95))
  canvas.width=0
 }
 if(!blob)throw Error('编码失败')
 const url=URL.createObjectURL(blob)
 try{return await decode(url)}catch(e){URL.revokeObjectURL(url);throw e}
}
async function poster(mode){
 const keep=mode==='save',trial=mode==='trial',data=snapshot(mode),id=JSON.stringify(data)
 const title=trial?'邀请卡预览':keep?'收藏这一年':'邀请亲友'
 const tabs=()=>row(btn('送颗大吉',()=>poster('b'),mode==='b'?'selected':''),btn('请来挂福',()=>poster('a'),mode==='a'?'selected':''))
 const note=el('p',keep?'正在装裱年画…':'正在绘制邀请卡…')
 note.setAttribute('role','status')
 modal(title,...(keep||trial?[]:[tabs()]),note)
 if(!cards.has(id)){
  const task=encodeCard(data)
  cards.set(id,task)
  if(cards.size>3){
   const first=cards.keys().next().value
   cards.get(first).then(img=>URL.revokeObjectURL(img.src),()=>{})
   cards.delete(first)
  }
  task.catch(()=>{if(cards.get(id)===task)cards.delete(id)})
 }
 let img
 try{img=await cards.get(id)}catch{
  if(dlg.open&&note.isConnected)modal('图片未生成',primary('重新生成',()=>poster(mode)))
  return
 }
 if(!dlg.open||!note.isConnected)return
 if(id!==JSON.stringify(snapshot(mode)))return poster(mode)
 img.className='card';img.alt=title
 if(trial)return modal(title,img,el('small','只展示小院和公开署名，不含亲友留言。'),primary('继续试住',()=>dlg.close()))
 const a=el('a',keep?'保存年画':'保存邀请卡','primary')
 a.href=img.src;a.download=keep?'年桔年画.jpg':'平安镇邀请.jpg'
 modal(title,...(!keep?[tabs()]:[]),img,el('small',keep?'年画不印亲友落款或留言。':'仅本地演示，卡片不含私人祝福。'),row(a,...(!keep?[btn('修改署名',()=>sign(mode))]:[])))
}
render()
