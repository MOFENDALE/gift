// 演出与分镜共用放映机。日常在同一个小院播放器上接真实触摸。
;(()=>{
  'use strict'
  const $=id=>document.getElementById(id)
  const films=window.ReviewFilms, ids=Object.keys(Family)
  const nav=[...document.querySelectorAll('nav a')]
  const actions=[...new Set(['greet','tap','gift',...Object.keys(Library)])]
  const modes=nav.map(a=>a.hash.slice(1))
  const repairs={
    red:{72:'耳下颈绒',213:'提绳过须',368:'提后腕'},
    black:{70:'鼓左承重',101:'近掌击鼓',183:'闭睫',203:'远掌落鼓'},
    gold:{133:'昂首颈根',149:'收腕',282:'纸边落定'},
    white:{128:'远眼合帘',160:'耳钱下缘',205:'眼白与鼻珠',341:'提后腕'},
    jade:{58:'试桩',93:'跃起',236:'衔青',239:'颏胸连接'},
    pink:{31:'前后掌错开',102:'后腕离地',370:'信角触地',388:'松口后纸边'}
  }
  // 起止格、看点、四倍取景中心相对该段中间格头心的偏移（1280 × 720）。
  const turns={
    red:[[24,24,'眼圈',12,35],[26,26,'鼻珠',28,28],[29,29,'牙缝',24,61]],
    black:[[40,47,'须尖与牙弧',68,48]],
    gold:[[288,292,'眉上青玉',95,-94]],
    white:[[187,191,'睁眼与颊纹',14,-9],[124,132,'合帘与眼缘',48,-10]],
    jade:[[138,145,'眼眶、鼻珠与嘴角',60,7]],
    pink:[[58,62,'眉上花簪与牙缝',24,-10]]
  }
  const numbers='壹贰叁肆伍陆'
  const loose=[-1,-1,-1], ornaments=[0,4,2]
  let mode, id, key, index=0, lineup=ids, revealed=false, dressed=false, live
  let zoom=1, x=0, y=0, drag

  function fit(){
    for(const lens of document.querySelectorAll('.lens')){
      lens.style.transform=zoom===1?'':'translate('+x+'%,'+y+'%) scale('+zoom+')'
    }
  }
  function magnify(n,f=+$('scrub').value){
    zoom=n
    x=y=0
    if(mode==='turn'&&n>1){
      // 只在选点和放大时按片表取景。逐帧及播放期间保持机位，方便看清轮廓变化。
      const [start,end,,dx,dy]=turns[id].find(([a,b])=>a<=f&&f<=b)||[f,f,'',0,0]
      const [cx,cy]=LionFilms.get(id,key).track[Math.floor((start+end)/2)]
      const limit=50*(n-1)
      const offset=t=>Math.max(-limit,Math.min(limit,(.5-t)*100*n))
      x=offset((cx+(n===4?dx:0))/1280)
      y=offset((cy+(n===4?dy:0))/720)
    }
    drag=null
    $('frames').classList.toggle('zoomed',n>1)
    for(const b of document.querySelectorAll('[data-zoom]'))b.setAttribute('aria-pressed',+b.dataset.zoom===n)
    fit()
  }
  for(const b of document.querySelectorAll('[data-zoom]'))b.onclick=()=>magnify(+b.dataset.zoom)
  const frames=$('frames')
  frames.onpointerdown=e=>{
    const stage=e.target.closest('.stage')
    if(!stage||zoom===1||!e.isPrimary||e.button!==0)return
    frames.setPointerCapture(e.pointerId)
    drag={pointer:e.pointerId,rect:stage.getBoundingClientRect(),x,y,left:e.clientX,top:e.clientY}
  }
  frames.onpointermove=e=>{
    if(drag?.pointer!==e.pointerId)return
    const limit=50*(zoom-1), clamp=n=>Math.max(-limit,Math.min(n,limit))
    x=clamp(drag.x+100*(e.clientX-drag.left)/drag.rect.width)
    y=clamp(drag.y+100*(e.clientY-drag.top)/drag.rect.height)
    fit()
  }
  frames.onlostpointercapture=()=>{drag=null}
  $('phone').onclick=()=>{
    const compact=$('book').classList.toggle('phone')
    $('phone').setAttribute('aria-pressed',compact)
    $('phone').textContent=compact?'恢复宽幅':'手机宽度'
  }

  function outfit(){
    const items=dressed?ornaments:loose
    $('dress').setAttribute('aria-pressed',dressed)
    $('dress').textContent=dressed?'卸下三件':'试挂三件'
    films.dress(items)
    live?.dress(items)
  }
  $('dress').onclick=()=>{dressed=!dressed;outfit()}
  function yard(){
    $('response').textContent='轻点鼻尖，或按住头顶摸一摸'
    live=LionPlayer.mount($('stage'),{lion:id,scene:'C',mode:'trial',wear:dressed?ornaments:loose,
      onTouch(title){$('response').textContent=Family[id].name+' · '+title}})
  }
  for(const button of document.querySelectorAll('[data-touch]'))button.onclick=()=>{
    if(button.dataset.touch==='gift'&&!dressed){dressed=true;outfit()}
    live.react(button.dataset.touch)
  }
  function cues(clip,old){
    const marks=new Map()
    for(const f of clip.keys||[])marks.set(f,'')
    marks.set(0,'起势')
    if(key==='greet'){
      marks.set(clip.catch,'衔取')
      marks.set(clip.drop,'放信')
      marks.set(clip.open,'开笺')
    }
    marks.set(clip.n-1,'末帧')
    if(mode==='repair')for(const [f,label] of Object.entries(repairs[id]))marks.set(+f,label)
    if(mode==='turn')for(const [start,end,label] of turns[id]){
      for(let f=start;f<=end;f++)marks.set(f,label)
    }
    if(old){
      if(old.n!==clip.n)marks.set(old.n-1,'旧版末帧')
      if(key==='greet'){
        marks.set(322,'旧版衔信')
        marks.set(478,'旧版放信')
      }
    }
    const select=$('keys')
    select.replaceChildren(new Option('关键帧',''))
    for(const [f,label] of [...marks].filter(([f])=>Number.isInteger(f)&&f>=0&&f<Math.max(clip.n,old?.n||0)).sort(([a],[b])=>a-b)){
      select.add(new Option(films.stamp(f)+' '+label,f))
    }
  }
  function jump(f){
    films.stopAt(f)
    if(mode==='turn'&&zoom>1)magnify(zoom,f)
  }
  $('keys').onchange=e=>{
    if(e.target.value!=='')jump(+e.target.value)
    e.target.selectedIndex=0
  }
  function labels(){
    const blind=mode==='blind', hidden=blind&&!revealed, daily=mode==='daily'
    const pair=mode==='compare', turn=mode==='turn', select=mode==='solo'||pair
    const clip=LionFilms.get(id,key), lion=Family[id], title=clip.title
    $('headline').textContent=hidden?'听步辨狮':daily?lion.name+'的小院':select?lion.name+' · '+(key==='greet'?'拜年':key==='tap'?'招呼':key==='gift'?'回礼':'日常'):lion.name+' · '+title
    $('stamp').textContent=({all:'连映',solo:'独赏',compare:'对照',repair:'返修',turn:'转面',daily:'日常',blind:'盲认'})[mode]
    $('turns').hidden=!turn
    $('turns').replaceChildren()
    if(turn)for(const [start,end,label] of turns[id]){
      const button=document.createElement('button')
      button.textContent=films.stamp(start)+(end===start?'':'–'+films.stamp(end).slice(1))
      button.title='定位至'+films.stamp(start)+' · '+label
      button.onclick=()=>jump(start)
      $('turns').append(button)
    }
    $('reveal').hidden=!blind
    $('reveal').textContent=hidden?'揭晓':'再遮名'
    $('film').hidden=!select
    $('film').replaceChildren()
    if(select){
      for(const action of actions){
        if(!LionFilms.has(id,action)||pair&&!OldFilms.has(id,action))continue
        const option=new Option(LionFilms.get(id,action).title,action)
        $('film').add(option)
      }
      $('film').value=key
    }
    $('keys').hidden=daily||blind
    $('zoom').hidden=daily
    $('transport').hidden=daily
    $('live').hidden=!daily
    $('yard').hidden=!daily
    frames.hidden=daily
    $('detail').hidden=blind
    $('detail').href='#'+(pair?'solo':'compare')+'/'+id+'/'+(daily?'tap':key)
    $('detail').textContent=mode==='repair'||turn?'对照 V6.0':daily?'招呼对照':pair?'单看新版':'新旧同看'
    $('repair').hidden=blind||daily||mode==='repair'||key!=='greet'
    $('repair').href=blind?'#repair':'#repair/'+id
    $('order').textContent=(daily?'第'+numbers[index]+'位':'第'+numbers[index]+'场')+' / 陆'
    $('advance').textContent=index===5?(mode==='all'?'从头连映':'回到开头'):daily?'下一位 ›':'下一场 ›'
    $('context').textContent=hidden?'看它怎样迈步、停顿、行礼。猜好后，点揭晓。':lion.title+' · '+lion.trait
    $('note').textContent=daily?'试挂三件，看看它跑动时的样子。':
      blind?'灰度放映 · 每轮打乱顺序，逐场揭晓。':
      turn?turns[id].map(t=>t[2]).join('、')+' · 点帧号定位，放大细看。':
      mode==='repair'?'同一场、同一帧。选关键帧查看本次返修处，放大后两窗可联动拖看。':
      pair?'两版同秒起播，短片停在末帧。放大可联动拖看。':
      mode==='all'?'六场依次放映，点小像可换场。':'放大后拖动画面，用左右键可逐帧查看。'
    if(!blind&&!daily&&['tap','gift','greet'].includes(key)&&clip.src===OldFilms.get(id,key).src)
      $('note').textContent='本段沿用 V6.0。'+$('note').textContent
    $('cast').replaceChildren(...lineup.map((actor,i)=>{
      const button=document.createElement('button')
      if(i===index)button.setAttribute('aria-current','true')
      if(blind){
        button.innerHTML='<i>'+numbers[i]+'</i>'
        button.setAttribute('aria-label','第'+numbers[i]+'场')
      }else{
        const info=Family[actor]
        const caption=daily?info.title.split('·')[1]:LionFilms.get(actor,key).title
        button.innerHTML='<img alt="" src="'+info.thumb+'"><span><strong>'+info.name+'</strong><em>'+caption+'</em></span>'
      }
      button.onclick=()=>show(i,true)
      return button
    }))
    if(blind){
      for(const label of frames.querySelectorAll('figcaption span'))label.textContent=''
      $('response').textContent=''
      $('detail').removeAttribute('href')
      $('keys').replaceChildren()
    }
  }
  function show(i,auto=false){
    live?.destroy()
    live=null
    films.close()
    index=i
    id=lineup[i]
    revealed=false
    const blind=mode==='blind', daily=mode==='daily', repair=mode==='repair', turn=mode==='turn'
    const hash=blind?'#blind':'#'+mode+'/'+id+(key==='greet'?'':'/'+key)
    if(location.hash!==hash)history.replaceState(null,'',hash)
    for(const a of nav){
      const active=a.hash==='#'+(repair?'compare':mode)
      if(active)a.setAttribute('aria-current','page')
      else a.removeAttribute('aria-current')
    }
    $('book').classList.toggle('blind',blind)
    magnify(1)
    if(!daily){
      const clip=LionFilms.get(id,key)
      // Both exports use the same timebase and visible ornament anchors.
      const previous=turn?{...clip,src:'review/turn/'+id+'.webm'}:
        repair?{...clip,src:'audit/before/'+id+'.webm'}:
        mode==='compare'?OldFilms.get(id,key):null
      $('previous').querySelector('b').textContent=turn?'转面原稿':repair?'返修前':'V6.0'
      $('latest').querySelector('b').textContent=turn?'转面修订':repair?'返修后':'V6.1'
      films.open(id,key,previous,()=>{
        if(mode==='all'&&index<lineup.length-1)show(index+1,true)
      })
      if(!blind)cues(clip,mode==='compare'&&previous)
    }
    labels()
    if(daily)yard()
    else if(turn)jump(turns[id][0][0])
    else if(auto)films.start()
  }
  $('advance').onclick=()=>show((index+1)%lineup.length,true)
  $('reveal').onclick=()=>{revealed=!revealed;labels()}
  $('film').onchange=e=>{key=e.target.value;show(index)}
  function route(){
    const [page,actor,action]=location.hash.slice(1).split('/')
    const was=mode
    mode=page==='repair'||modes.includes(page)?page:'all'
    const selected=ids.includes(actor)?actor:mode==='all'||was==='blind'?ids[0]:id||ids[0]
    const pick=action||(!actor&&(was==='solo'||was==='compare')?key:'greet')
    key=(mode==='solo'||mode==='compare')&&actions.includes(pick)&&LionFilms.has(selected,pick)?pick:'greet'
    lineup=ids.slice()
    if(mode==='blind'){
      for(let i=lineup.length-1;i>0;i--){
        const j=Math.floor(Math.random()*(i+1))
        ;[lineup[i],lineup[j]]=[lineup[j],lineup[i]]
      }
      films.mute(true)
    }
    films.speed(1)
    show(mode==='blind'?0:lineup.indexOf(selected),mode==='all'||mode==='blind')
  }
  window.addEventListener('hashchange',route)
  route()
})()
