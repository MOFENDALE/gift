const $=s=>document.querySelector(s), main=$('main'), dlg=$('dialog'),tree=$('#tree'),lion=$('#lion'), scene=$('#scene'),foot=$('footer')
const el=(tag,text,cls)=>{let e=document.createElement(tag);if(text!=null)e.textContent=text;if(cls)e.className=cls;return e}
function btn(text,fn,cls){let b=el('button',text,cls);b.type='button';b.onclick=fn;return b}
function row(...items){let r=el('div',null,'row');r.append(...items);return r}
const primary=(s,f)=>btn(s,f,'primary')
function icon(i,cls){let a=el('img',null,cls);a.src=icons[i];a.alt=charms[i].name;return a}
dlg.onclose=()=>{if(!dlg.open)dlg.replaceChildren()}; function modal(title,...items){
 let close=btn('×',()=>dlg.close(),'close');close.ariaLabel='关闭'
 dlg.replaceChildren(close,el('h2',title),...items)
 if(!dlg.open)dlg.showModal()
 dlg.scrollTop=0
}
let timer
function say(s){clearTimeout(timer);$('output').textContent=s;timer=setTimeout(()=>$('output').textContent='',2200)}
const key='pingan-v70', blank=()=>({home:false,theme:0,night:false,guard:false,gifts:[]})
let mine=blank()
try{mine=JSON.parse(localStorage.getItem(key))||mine}catch{say('本次体验仅在当前页面保留')}
let state=mine,draft=null,version=0
const samples=n=>Array.from({length:n},(_,slot)=>({slot,type:slot%8,name:['小满','阿婆','阿诚','春桃','阿远','小杏','阿宁','表姐','小林','豆豆'][slot%10]+(slot>=10?' · '+(slot+1):''),msg:['今年也一起去花市吧！','记得回家吃饭，糖环给你留着。','愿你新岁睡得香，醒来有好事。','暑假我还带你去河边。'][slot%4],time:'样例 · 腊月',open:false}))
function save(){if(state===mine)try{localStorage.setItem(key,JSON.stringify(mine))}catch{say('无法保存，请勿关闭页面')}}
function swing(node,guardian=false){
 if(matchMedia('(prefers-reduced-motion: reduce)').matches)return
 node.animate((guardian?[0,-6,3,0]:[0,24,-15,9,-4,2,0]).map(a=>({rotate:a+'deg'})),{duration:guardian?700:1450,easing:'ease-out'})
}
lion.onclick=()=>{swing(lion,true);say('金绣陪你守岁')}
function drawGifts(){
 tree.replaceChildren()
 const {gifts,theme}=state,layout=geometry(theme,gifts)
 gifts.forEach((g,i)=>{
  const b=btn('',()=>read(i)), {x,y,w}=layout[i]
  b.style.cssText='left:'+x+'%;top:'+y+'%;width:'+w+'%'
  b.append(icon(g.type));b.ariaLabel=draft?'已挂福的位置':g.name+'的'+charms[g.type].name
  b.disabled=!!draft;b.classList.toggle('opened',!!g.open);tree.append(b)
 })
 if(draft){
  points[theme].map(([x,y],slot)=>({x,y,slot})).filter(p=>!gifts.some(g=>g.slot===p.slot)).slice(0,4).forEach(({x,y,slot})=>{
   let b=btn('+',()=>hang(slot),'spot');b.ariaLabel='挂在枝头 '+(slot+1)
   b.style.left=x+'%';b.style.top=y+'%';tree.append(b)
  })
 }
}
async function render(){
 const id=++version,{theme,night,home,guard,gifts}=state
 const src=await art(theme+(night?3:0))
 if(id!==version)return
 scene.src=src;main.style.setProperty("--wall","url("+src+")");main.classList.toggle('night',night)
 lion.hidden=!guard
 if(guard)art(6).then(a=>$('#lion img').src=a)
 $('#lab').disabled=!!draft
 $('#lab').textContent=state===mine?'本地试映':'样例对照'
 drawGifts()
 foot.replaceChildren()
 if(draft)foot.append(el('h1','点一个枝头，系上'+charms[draft.type].name),row(btn('改一改',()=>write(draft)),btn('取消',cancel)))
 else if(!home)foot.append(el('h1','一棵年桔，满树祝福'),el('p','桔取「吉」意，迎一树好彩头'),primary('免费迎桔回家',()=>{state.home=true;save();render()}))
 else if(night)foot.append(el('h1',gifts.length?'灯火亮了，拆福吧':'一树大吉，岁岁平安'),row(...(gifts.length?[primary('拆福 · 看落款',list)]:[]),btn('存年画',()=>poster(true)),btn('回到年前',toggle)))
 else foot.append(el('p',gifts.length?'心意已系上枝头，除夕夜再读':'小院春早，金桔正好'),row(primary('邀亲友挂福',()=>poster(false)),btn('模拟除夕夜',toggle)),row(btn('亲友视角',()=>write()),...(gifts.length?[btn('看落款',list)]:[])))
}
function cancel(){draft=null;render()}
async function toggle(){
 state.night=!state.night;save()
 await render()
 if(state.night&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
  scene.animate([{filter:'brightness(.38)'},{filter:'brightness(1.14)'},{filter:'none'}],1200)
  if(state.guard)swing(lion,true)
 }
}
function write(prev){
 if(state.gifts.length>=50)return modal('枝头已满',el('p','本地试作最多容纳五十份，已有心意都已留好。'))
 let type=prev?.type??0
 const grid=el('div',null,'choices'),meaning=el('p'),form=el('form')
 function choose(i){type=i;meaning.textContent=charms[i].meaning;Array.from(grid.children).forEach((b,j)=>b.classList.toggle('selected',i===j))}
 charms.forEach((c,i)=>{let b=btn(c.name,()=>choose(i));b.prepend(icon(i));grid.append(b)});choose(type)
 const name=el('input'),msg=el('textarea')
 name.placeholder='你的署名';name.maxLength=12;msg.placeholder='写一句你们才懂的话…';msg.rows=3;msg.maxLength=160
 for(const f of [name,msg]){f.required=true;f.ariaLabel=f.placeholder;f.oninput=()=>f.setCustomValidity('')}
 name.value=prev?.name||'';msg.value=prev?.msg||''
 form.append(grid,meaning,name,msg,el('small','挂饰和落款可见，正文留给院主除夕读。仅本机模拟。'),el('button','选个枝头','primary'))
 form.onsubmit=e=>{
  e.preventDefault()
  for(const f of [name,msg])if(!f.value.trim()){f.setCustomValidity('请写下内容');f.reportValidity();return}
  draft={type,name:name.value.trim(),msg:msg.value.trim()};dlg.close();render()
 }
 modal('送一份好意头',form)
}
async function hang(slot){
 if(!draft)return
 state.gifts.push({...draft,slot,time:new Date().toLocaleString('zh-CN'),open:false})
 draft=null;save();await render();swing(tree.lastChild);if(state.guard)swing(lion,true)
 say('已挂好 · 回到院主小院')
}
function list(){
 const input=el('input'),box=el('div')
 input.placeholder='查署名或挂件';input.ariaLabel=input.placeholder
 input.oninput=()=>{
  box.replaceChildren()
  state.gifts.forEach((g,i)=>{
   const label=g.name+' · '+charms[g.type].name
   if(!label.includes(input.value.trim()))return
   const b=btn(label+(state.night?(g.open?'　已拆':'　未拆'):''),()=>read(i),'item')
   b.prepend(icon(g.type));box.append(b)
  })
  if(!box.childElementCount)box.textContent='没找到这份祝福'
 }
 input.oninput();modal('枝头的落款',input,box)
}
function read(i){
 const g=state.gifts[i]
 if(state.night){g.open=true;save();drawGifts()}
 const items=[icon(g.type,'seal'),el('div',state.night?g.msg:'除夕灯亮，再读这份心意。','letter'),el('p','来自 '+g.name),el('small',g.time)]
 const next=state.gifts.findIndex(v=>!v.open)
 modal(charms[g.type].meaning,...items,row(btn('看落款',list),btn('找这件',()=>{dlg.close();swing(tree.children[i]);tree.children[i].focus()}),...(state.night&&next>=0?[primary('拆下一份',()=>read(next))]:[])))
}
async function poster(keepsake){
 const canvas=el('canvas');canvas.width=900;canvas.height=1600
 const ctx=canvas.getContext('2d')
 await scene.decode();ctx.drawImage(scene,0,0,900,1600)
 // 公开卡只读画作，年画额外绘制挂件；两者都不绘制落款和正文。
 if(keepsake){
  if(state.guard){
   const pet=$('#lion img')
   await pet.decode()
   ctx.save();ctx.translate(960,1195);ctx.scale(-1,1)
   ctx.drawImage(pet,0,0,378,213);ctx.restore()
  }
  const layout=geometry(state.theme,state.gifts)
  for(const [i,g] of state.gifts.entries()){
   const img=icon(g.type);await img.decode()
   const {x,y,w}=layout[i];ctx.drawImage(img,x*9,y*16,w*9,w*13.5)
  }
 }
 const shade=ctx.createLinearGradient(0,1300,0,1600);shade.addColorStop(0,'transparent');shade.addColorStop(1,'#320908fa')
 ctx.fillStyle=shade;ctx.fillRect(0,1300,900,300)
 ctx.textAlign='center';ctx.fillStyle='#fff0bf';ctx.font='bold 51px KaiTi,serif'
 ctx.fillText(keepsake?'平安镇 · 一树好年景':'来我家，给年桔挂个福吧',450,1474)
 ctx.font='31px Microsoft YaHei';ctx.fillText(keepsake?'丁未新春  ·  岁岁平安':'平安镇  ·  你写的话，除夕夜我才读得到',450,1542)
 const img=el('img',null,'poster'),link=el('a','保存图片','primary')
 img.src=link.href=canvas.toDataURL('image/jpeg',.94);link.download=keepsake?'平安镇年画.jpg':'年桔邀请.jpg'
 modal(keepsake?'收藏这一年':'邀你来小院',img,el('small',keepsake?'年画不含落款和留言。':'一份好意头就够了，不用发红包。此卡仅作展示，不联网。'),row(link,...(keepsake?[]:[btn('模拟朋友打开',()=>write())])))
}
function lab(){
 const opts=(arr,sel,fn)=>row(...arr.map((x,i)=>btn(x,()=>{fn(i);save();render();lab()},sel===i?'selected':'')))
 const nums=[0,1,5,10,30,50]
 modal('小院试映',el('small','仅本机模拟，无账户或真实投递。请勿填写隐私。'),opts(names,state.theme,i=>state.theme=i),
 opts(['年前','除夕夜'],+state.night,i=>state.night=!!i),opts(['无醒狮','金绣守岁'],+state.guard,i=>state.guard=!!i),
 el('p','临时样例 · 不会改写自己的祝福'),opts(nums.map(n=>n+' 份'),state===mine?-1:nums.indexOf(state.gifts.length),i=>{state={...state,home:true,gifts:samples(nums[i])};draft=null}),
 row(btn('回我的树',()=>{state=mine;draft=null;dlg.close();render()}),btn('三院画册',()=>location.href='gallery.html')),primary('看看小院',()=>dlg.close()))
}
$('#lab').onclick=lab
$('#clean').onclick=e=>{e.stopPropagation();main.classList.add('pure')}
main.addEventListener('click',e=>{if(main.classList.contains('pure')){e.stopPropagation();main.classList.remove('pure')}},true)
const plate=new URLSearchParams(location.search).get('plate')
if(/^[012][0123]$/.test(plate)){
 const [theme,stage]=plate.split('').map(Number)
 state={theme,home:true,night:stage>=2,guard:stage===3,gifts:samples([0,5,30,30][stage])}
 main.classList.add('pure');main.inert=true
}
render()
