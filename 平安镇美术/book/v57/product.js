'use strict'
const $=s=>document.querySelector(s)
const options=new URLSearchParams(location.search)
const styleKey=['A','B','C'].find(k=>k===options.get('style'))||'A'
const [,object,book,invitation,archive,place]={
  A:['灯火平安镇','lamp','album','迎狮入门','万家灯火图','桥灯'],
  B:['东方珍藏绘卷','plum','scroll','启封迎福','百福长卷','梅印'],
  C:['晴窗候信','bell','letter','开窗迎狮','小院岁时记','平安铃']
}[styleKey]
const yard=$('#yard'),lion=$('#lion'),drawer=$('#drawer'),page=$('#page')
document.body.className=styleKey
document.body.insertAdjacentHTML('afterbegin',paints())
$('#scene').src='../v57/'+styleKey+'/scene.webp'
const mark='<img class="mark" src="../v57/marks/'+styleKey+'.svg" alt="平安镇">'
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const go=(id,label,cls='text',extra='')=>'<button class="'+cls+'" data-go="'+id+'" '+extra+'>'+label+'</button>'
const main=(id,label)=>go(id,plaque(styleKey)+'<span>'+label+'</span>','primary')
const icon=(id,name,label)=>go(id,symbol(name),'round','aria-label="'+label+'"')
const family=['姐姐','弟弟','小满']
const wishes=['初三的早班车，记得带上围巾。','年糕给你留着，回来一起煎吧。','等花开了，带上相机去老地方。','别忘了除夕那张全家福。','今年也一起看灯！','愿你常常睡个好觉。','下次来，我来包饺子。','想念你家的桂花茶。','初五河边见。','给你留了靠窗的位子。']
const names=['阿梅','外婆','南南','大哥','小夏','安安','阿姨','知秋','阿遥','阿宁']
const colors=['梅开如意','青竹平安','朱砂纳福']
const amount=Number(options.get('count')??1)
const gifts=Array.from({length:[0,1,5,10,30,100].includes(amount)?amount:1},(_,i)=>({
  id:i+1,name:names[i%10]+(i<10?'':' · '+(1+Math.floor(i/10))),msg:i===8?'':wishes[(i+Math.floor(i/10))%10],color:i%3,seen:i!==0
}))
let draft={to:'阿梅',from:'小林',msg:'给你留了盒糖莲子，是外婆做的。\n初三早些回来，咱们还去河边看狮子。'}
let letter={...draft},pick=0,answer='初三的早班车，记得带上围巾。',version=0,view,delivered=false,sent=false,notify
const newest=()=>gifts[0]
function namesOnPage(){
  // Keep the art clear even after several friends with long names have replied.
  const count=gifts.length
  if(!count)return '这一年的第一幅年画'
  const people=gifts.slice(0,3).map(g=>g.name)
  while(people.length>1&&people.join('、').length>10)people.pop()
  return '<span>'+esc(people.join('、'))+(count>people.length?' 等':'')+' · '+count+' 份心意</span>'+symbol('next')
}
function toast(msg){
  $('#note').textContent=msg
  clearTimeout(notify)
  notify=setTimeout(()=>$('#note').textContent='',2800)
}
function openFromLion(){
  if(!['home','return','album'].includes(view))return
  if(newest())detail(newest())
}
const stage=lionStage(lion,openFromLion,toast)
// Scope the textile palette to this canvas. Preserve the plum blossom, brass rim and turquoise bead.
function textile(canvas, select){
  const violet=['#471533','#943870','#ca6ead','#9e327c','#672060','#ae418b','#64214d','#370d2a','#6d2454','#a94a86','#541439','#922c68']
  const inks=[violet,
    ['#133934','#176053','#65c0ac','#258d81','#153d39','#3e9388','#194f4a','#173837','#214847','#448879','#18403c','#257067'],
    ['#631e12','#b52c16','#ff7850','#d6421e','#963122','#e25327','#7e200e','#511812','#893018','#d04a24','#721908','#b4331d']]
  const ctx=canvas.getContext('2d')
  const gradient=ctx.createLinearGradient.bind(ctx)
  ctx.createLinearGradient=(...args)=>{
    const g=gradient(...args),add=g.addColorStop.bind(g)
    const palette=inks[select()]
    g.addColorStop=(t,c)=>add(t,palette[violet.indexOf(c)]||c)
    return g
  }
  return ctx
}
textile(lion,()=>newest()?.color??0)
function samples(){
  document.querySelectorAll('canvas.sample').forEach(c=>{
    const ctx=textile(c,()=>+c.dataset.tint)
    const [x,y]=LionTracks.idle[0]
    ctx.scale(1.2,1.2)
    ctx.translate(57-x,30-y)
    drawRibbon(ctx,'idle',0)
  })
}
function band(i){
  return '<canvas aria-hidden="true" class="sample" width="138" height="248" data-tint="'+i+'"></canvas>'
}
const year='丁未年 · 春节'
function heading(top,title,sub=''){
  return '<header><small>'+top+'</small><h1>'+title+'</h1>'+(sub?'<p>'+sub+'</p>':'')+'</header>'
}
function strip(){
  const n=gifts.length
  const label=n?'心意 · '+n:'亲友心意'
  const gift=go('list',symbol(object)+'<span>'+label+'</span>','thing')
  const album=go('album',symbol(book)+'<span>我的年册</span>','thing')
  const send=main('write',styleKey==='B'?'执笔寄年信':'写年信拜年')
  return '<nav>'+gift+send+album+'</nav>'
}
// Positions belong to record order. Only the latest knot is worn on the lion.
function traces(){
  const records=gifts.slice().sort((a,b)=>a.id-b.id)
  const count=records.length
  if(!count||!['home','album','public','return'].includes(view))return ''
  const size=count>10?Math.max(10,Math.ceil(count/10)):count>5?5:count
  const chips=[]
  for(let i=0;i<count;i+=size){
    const part=records.slice(i,i+size)
    const j=i/size
    const beads=part.map((g,k)=>{
      const lights=styleKey==='A'
      const r=lights?(k+1)/(size+1):(k+.5)/size
      const dx=lights?3+(2.8+(j%2?-1.5:1.5))*Math.sin(Math.PI*r):5.5+(k%2?-1:1)*(size>5?1.75:2.15)
      return '<i data-record="'+g.id+'" style="--x:'+(r*100)+'%;--y:'+dx+'cqw">'+symbol(object)+'</i>'
    }).join('')
    const at=styleKey==='A'?[j%2?76:0,25+Math.floor(j/2)*2.35]:[j%2?(size===1?93:89):0,19+Math.floor(j/2)*7.4]
    const label='第 '+part[0].id+' 至 '+part.at(-1).id+' 份'+place
    chips.push('<button class="strand n'+Math.min(10,size)+'" data-group="'+i+'" data-size="'+size+'" aria-label="'+label+'" style="left:'+at[0]+'%;top:'+at[1]+'%" '+(view==='public'?'disabled':'')+'>'+beads+'</button>')
  }
  return chips.join('')
}
function showSheet(title,content){
  drawer.innerHTML='<div class="sheetTop"><h2>'+title+'</h2>'+icon('close','close','关闭')+'</div>'+content
  if(!drawer.open)drawer.showModal()
  drawer.scrollTop=0
}
function list(records=gifts){
  showSheet('亲友心意 · '+records.length,records.length?'<input id="query" type="search" placeholder="找名字或编号" aria-label="找名字或编号"><div id="rows"></div>':'<p>今年的第一份心意，会留在这里。</p>'+main('write','写一封年信'))
  if(!records.length)return
  const update=()=>{
    const q=$('#query').value.trim()
    $('#rows').innerHTML=records.filter(g=>g.name.includes(q)||String(g.id).padStart(3,'0').includes(q)).map(g=>
      '<button class="row" data-id="'+g.id+'">'+symbol(object)+'<b>'+esc(g.name)+(g.seen?'':'<em>新</em>')+'</b><small>'+colors[g.color]+' · '+String(g.id).padStart(3,'0')+'</small>'+symbol('next')+'</button>').join('')||'<p>没找到这份心意</p>'
  }
  $('#query').oninput=update
  update()
}
function detail(g){
  g.seen=true
  showSheet(esc(g.name)+' 的心意','<p class="inscribe">'+year+' · '+place+' '+String(g.id).padStart(3,'0')+'</p>'+band(g.color)+'<h3>'+colors[g.color]+'</h3><blockquote>'+esc(g.msg)+'</blockquote>'+go('list','看全部心意','link'))
  samples()
}
function notePaper(edit=false){
  return '<article class="paper">'+(edit?
    '<label>寄给<input required maxlength="12" id="to" value="'+esc(draft.to)+'"></label><textarea id="message" maxlength="300" required aria-label="祝福">'+esc(draft.msg)+'</textarea><label>落款<input required id="from" maxlength="12" value="'+esc(draft.from)+'"></label>':
    '<h2>'+esc(letter.to)+'，见信好</h2><p class="words">'+esc(letter.msg)+'</p><div class="sign">'+esc(letter.from)+'　敬上</div>')+'</article>'
}
function closeSheet(){
  if(drawer.open)drawer.close()
  drawer.innerHTML=''
}
function render(next){
  closeSheet()
  view=next
  yard.dataset.view=view
  const reading=view==='read'
  const g=newest(), who=esc(g?.name||''), worn=!!g
  const {to,from}=letter
  const previous=icon('home','back','回到首页')
  const label=styleKey==='A'?'灯火人间 · 金绣迎岁':styleKey==='B'?'岁朝图  ·  金绣迎春':'金绣的神兽小院'
  let body='',clip='idle',interactive=false,done
  EveShow.route(view==='play'?'play':'home')
  $('#cue').hidden=view!=='play'
  $('#tokens').innerHTML=traces()

  lion.tabIndex=-1
  switch(view){
    case 'home':
      interactive=true
      body='<header>'+mark+'<small>'+label+'</small></header>'+
        '<div class="hello">'+go('pat',styleKey==='C'?'轻轻摸摸我的头':'轻轻摸摸金绣的头','whisper')+'</div>'+strip()
      break
    case 'write':
      body=previous+heading(year,'写一封年信')+'<div class="desk">'+notePaper(true)+go('suggest','✧　AI 帮我拟一封','link')+'</div><footer>'+main('preview','预览年信')+'</footer>'
      break
    case 'read':
    case 'preview':
      body=(reading?'':icon('write','back','继续写信'))+'<div class="desk">'+notePaper()+'</div><footer>'+
        (reading?main('reply','免费系一条彩带')+'<div>'+go('play','再看拜年')+go('leave','送金绣回家')+'</div>':
          main('receive','派金绣送信')+go('write','再改几笔'))+'</footer>'
      break
    case 'receive':
      body=heading('除夕  ·  有狮来访',esc(to)+'，新春好',esc(from)+' 托金绣捎来的年信')+
        '<footer>'+go('play',invitationArt(styleKey,invitation),'openGift')+go('read','直接读信')+'</footer>'
      break
    case 'play':
      clip='greet'
      done=()=>render('read')
      body='<footer>'+go('read','跳过，读年信')+'</footer>'
      break
    case 'reply':
      body=icon('read','back','返回年信')+heading('给 '+esc(from)+' 的回礼','系一份心意')+
        '<div class="desk"><article class="paper"><div class="choices">'+colors.map((c,i)=>'<button class="c'+i+'" data-color="'+i+'" aria-pressed="'+(i===pick)+'">'+band(i)+c+'</button>').join('')+'</div><label>捎句话给'+esc(from)+'（可留白）</label><textarea id="wish" aria-label="回礼留言" maxlength="180" placeholder="新年想对你说…">'+esc(answer)+'</textarea><div class="sign">'+esc(to)+'</div></article></div><footer>'+main('gift','系好送回去')+'</footer>'
      break
    case 'gift':
      clip='gift'
      body=heading('回礼已系好',colors[pick],'金绣会把你的心意带给'+esc(from))+'<footer>'+main('return','随金绣回家')+'</footer>'
      done=()=>stage.show('idle',true,false)
      break
    case 'return':
      clip='return'
      done=()=>stage.show('idle',worn,true)
      body=previous+heading('岁末 · 归家',{A:'金绣踏雪回来了',B:'狮归，福至',C:'金绣回来啦'}[styleKey],g&&delivered?who+' 送来<span>「'+colors[g.color]+'」</span>':'灯火还亮着，陪它坐一会儿吧')+
        '<footer>'+(g&&delivered?go('last',symbol(object)+'<span>'+esc(g.msg||g.name+' 系上了彩带')+'</span>','quote'):'')+
        (g&&delivered?go('album','收进年册'+symbol('next'),'link'):main('home','陪陪金绣'))+'</footer>'
      break
    case 'public':
    case 'album':
      body=(view==='public'?'':previous)+heading(year+'　金绣',archive)+
        '<footer>'+(view==='public'?go('album','返回年册','cleanback')+'<p>轻点画面，隐去操作</p>':
          go('list',namesOnPage(),'quote')+
          '<div>'+go('public','看无名净图')+go('family','合家送福')+'</div>')+'</footer>'
      break
    case 'family':
      body=previous+heading('除夕 · 合家送福','给妈妈的迎春图','一家人托金绣捎来的三句话')+
        '<footer><div class="family">'+family.map((n,i)=>go('member',symbol(['plum','lamp','bell'][i])+n,'thing','data-member="'+i+'"')).join('')+'</div><p>轻点结饰，读读家人的心意</p></footer>'
      break
    default:return render('home')
  }
  page.innerHTML=body
  samples()
  yard.classList.toggle('lengthy',(page.querySelector('h1')?.innerText.length||0)>8||(page.querySelector('header p')?.innerText.length||0)>17)
  if(['read','preview','write','reply'].includes(view))page.querySelector('.desk').insertAdjacentHTML('afterbegin','<div class="rest">'+symbol(styleKey==='B'?'scroll':'letter')+'</div>')
  if(view==='home'&&styleKey==='C')page.querySelector('nav').insertAdjacentHTML('afterbegin','<div class="fold" aria-hidden="true"></div>')
  if(interactive)lion.tabIndex=0
  if(view==='album'||view==='public')page.querySelector('header').insertAdjacentHTML('beforeend','<span class="edition">岁藏</span>')

  stage.show(clip,view==='gift'?gifts.length>1:worn,interactive,done)

}

document.addEventListener('click',e=>{
  const b=e.target.closest('button')
  if(!b){
    if(view==='public')yard.classList.toggle('hiddenUI')
    return
  }
  const {go:action,id,group,size,color,member}=b.dataset
  if(group!=null){
    if(view==='public')return
    const groupGifts=gifts.filter(r=>r.id>Number(group)&&r.id<=Number(group)+Number(size))
    return groupGifts.length===1?detail(groupGifts[0]):list(groupGifts)
  }
  if(id)return detail(gifts.find(g=>g.id===+id))
  if(color!=null){
    pick=+color
    document.querySelectorAll('[data-color]').forEach(el=>el.setAttribute('aria-pressed',el===b))
    return
  }
  if(member!=null)return showSheet(family[member]+' 写给妈妈',symbol(['plum','lamp','bell'][member])+'<blockquote>'+['这次换我们做年夜饭，您坐着等开席。','那棵梅树今年又开了，等您来照张相。','奶奶，压岁钱先收好，下次我请您吃糖葫芦。'][member]+'</blockquote>')
  if(!action)return
  if(action==='close')return closeSheet()
  if(action==='list')return list()
  if(action==='last')return detail(newest())
  if(action==='album'&&view==='public')yard.classList.remove('hiddenUI')
  if(action==='pat')return stage.respond('tap')
  if(action==='suggest'||action==='preview'){
    const to=$('#to').value.trim()
    if(!to)return toast('请先写上对方的称呼')
    if(action==='suggest'){
      $('#message').value=Letters.suggest(to,version++)
      b.textContent='再拟一封'
      return
    }
    draft={to,from:$('#from').value.trim(),msg:$('#message').value.trim()}
    if(!draft.msg||!draft.from)return toast('请留下祝福和落款')
    letter={...draft}
    sent=false
    answer=''
    pick=0
  }
  if(action==='gift'){
    if(sent)return
    answer=$('#wish').value.trim()
    sent={name:letter.to,msg:answer,color:pick,id:gifts.length+1}
    gifts.unshift(sent)
    delivered=true
  }
  if(action==='leave'){
    delivered=false
    return render('return')
  }
  if(action==='read'&&view==='reply')answer=$('#wish').value
  if(action==='write'&&view!=='preview'){
    version=0
    if(sent)draft={from:draft.from,to:'',msg:''}
  }
  if(action==='home'&&view==='write'){
    draft={to:$('#to').value,from:$('#from').value,msg:$('#message').value}
    sent=false
  }
  if(action==='play'){
    const seal=b.querySelector('svg')
    if(seal&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
      const clone=seal.cloneNode(true)
      clone.classList.add('reveal')
      yard.appendChild(clone)
      clone.onanimationend=()=>clone.remove()
    }
  }
  render(action)
})
delivered=!!gifts.length
const start=options.get('view')
render(['home','write','receive','read','reply','return','album','family','public'].includes(start)?start:'home')
