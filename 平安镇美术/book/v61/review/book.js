// 演出与分镜共用放映机。日常在同一个小院播放器上接真实触摸。
;(()=>{
  'use strict'
  const $=id=>document.getElementById(id)
  const films=window.ReviewFilms, ids=Object.keys(Family), scope=$('scope')
  const nav=[...document.querySelectorAll('nav a')]
  const actions=[...new Set(['greet','intro','listen','knead','scent','doze','tap','gift','pet','stroke','nuzzle','walk','passby','run','dash',...Object.keys(Library)])]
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
  const flowPoints={
    red:[[83,'碎步'],[214,'跃起'],[282,'转身'],[391,'俯拜']],
    black:[[60,'伏冲'],[177,'抖鬃'],[289,'侧送'],[344,'沉拜']],
    gold:[[49,'巡庭'],[133,'望灯'],[219,'转身'],[306,'初揖']],
    white:[[66,'转正'],[161,'雪跃'],[279,'转身'],[378,'伏礼']],
    jade:[[94,'上桩'],[151,'越桩'],[314,'回身'],[425,'拱拜']],
    pink:[[89,'追瓣'],[129,'扑花'],[320,'转身'],[431,'献礼']]
  }
  const numbers='壹贰叁肆伍陆'
  const loose=[-1,-1,-1], ornaments=[0,4,2]
  let mode, id, key, index=0, lineup=ids, revealed=false, dressed=false, live
  let zoom=1, x=0, y=0, gapX=0, gapY=0, drag

  function clamp(value,gap){
    const limit=50*(zoom-1)-Math.abs(gap)
    return Math.max(-limit,Math.min(limit,value))
  }

  function fit(){
    for(const lens of document.querySelectorAll('.lens')){
      const side=$('previous').contains(lens)?1:-1
      lens.style.transform=zoom===1?'':'translate('+(x+side*gapX)+'%,'+(y+side*gapY)+'%) scale('+zoom+')'
    }
  }
  function magnify(n,f=+$('scrub').value){
    zoom=n
    x=y=gapX=gapY=0
    if((mode==='turn'||mode==='stride'||mode==='flow')&&n>1){
      // 只在选点和放大时调整，不追随走动，以保留真实位移。
      const track=LionFilms.get(id,key).track
      let cx,cy
      if(mode==='turn'){
        const [start,end,,dx,dy]=turns[id].find(([a,b])=>a<=f&&f<=b)||[f,f,'',0,0]
        const mid=Math.floor((start+end)/2)
        const face=track[mid], old=BeforeStride61[id].track[mid]
        // 四倍看局部时各自对准同一处眉眼。全幅、两倍和迎面步仍共用一个机位。
        if(n===4){
          gapX=(face[0]-old[0])*50*n/1280
          gapY=(face[1]-old[1])*50*n/720
        }
        cx=(old[0]+face[0])/2+(n===4?dx:0)
        cy=(old[1]+face[1])/2+(n===4?dy:0)
      }else if(mode==='flow'){
        // 按当帧的足心与披面小扣取景，侧身时偏向尾根。播放中不跟随挂点。
        const [,,fx,fy,slots]=track[f]
        const [bx,by]=slots[2]
        cx=(fx+2*bx)/3
        cy=(fy+3*by)/4
      }else{
        const old=BeforeStride61[id].track[f]
        cx=(old[2]+track[f][2])/2
        cy=(old[3]+track[f][3])/2-(n===4?38:90)
      }
      x=clamp((.5-cx/1280)*100*n,gapX)
      y=clamp((.5-cy/720)*100*n,gapY)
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
    x=clamp(drag.x+100*(e.clientX-drag.left)/drag.rect.width,gapX)
    y=clamp(drag.y+100*(e.clientY-drag.top)/drag.rect.height,gapY)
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
  function cues(clip,old,segment){
    const marks=new Map()
    for(const f of clip.keys||[])marks.set(f,'')
    marks.set(0,'起势')
    if(key==='greet'){
      marks.set(clip.catch,'衔取')
      marks.set(clip.drop,'放信')
      marks.set(clip.open,'开笺')
    }
    marks.set(clip.n-1,'末帧')
    if(mode==='stride'){
      marks.set(Math.round((clip.catch+clip.drop)/2),'走近')
      if(segment){
        marks.set(segment[0],'衔信前')
        if(segment[1]!==clip.open)marks.set(segment[1],'放信后')
      }
    }
    if(mode==='repair')for(const [f,label] of Object.entries(repairs[id]))marks.set(+f,label)
    if(mode==='flow')for(const [f,label] of flowPoints[id])marks.set(f,label)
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
      if(segment&&(f<segment[0]||f>segment[1]))continue
      select.add(new Option(films.stamp(f)+' '+label,f))
    }
  }
  function jump(f){
    films.stopAt(f)
    if((mode==='turn'||mode==='stride'||mode==='flow')&&zoom>1)magnify(zoom,f)
  }
  $('keys').onchange=e=>{
    if(e.target.value!=='')jump(+e.target.value)
    e.target.selectedIndex=0
  }
  function labels(){
    const blind=mode==='blind', hidden=blind&&!revealed, daily=mode==='daily'
    const pair=mode==='compare', turn=mode==='turn', stride=mode==='stride', flow=mode==='flow', select=mode==='solo'||pair
    const clip=LionFilms.get(id,key), lion=Family[id], title=clip.title
    $('headline').textContent=hidden?'听步辨狮':daily?lion.name+'的小院':select?lion.name+' · '+(key==='greet'?'拜年':key==='tap'?'招呼':key==='gift'?'回礼':'日常'):lion.name+' · '+title
    $('stamp').textContent=({all:'连映',solo:'独赏',compare:'对照',repair:'返修',turn:'转面',stride:'迎面',flow:'腰尾',daily:'日常',blind:'盲认'})[mode]
    scope.hidden=!stride
    $('turns').hidden=!turn&&!flow
    $('turns').classList.toggle('flow',flow)
    $('turns').setAttribute('aria-label',flow?'定位腰腹与尾':'定位转面')
    $('turns').replaceChildren()
    const points=flow?flowPoints[id].map(([f,label])=>[f,f,label]):turn?turns[id]:[]
    for(const [start,end,label] of points){
      const button=document.createElement('button')
      button.textContent=(flow?label+' ':'')+films.stamp(start)+(end===start?'':'–'+films.stamp(end).slice(1))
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
    $('detail').textContent=mode==='repair'||turn||stride||flow?'对照 V6.0':daily?'招呼对照':pair?'单看新版':'新旧同看'
    if(!OldFilms.has(id,key)){
      $('detail').href='review/cat.html#C/'+id
      $('detail').textContent='小院同看'
    }
    $('repair').hidden=blind||daily||mode==='repair'||key!=='greet'
    $('repair').href=blind?'#repair':'#repair/'+id
    $('order').textContent=(daily?'第'+numbers[index]+'位':'第'+numbers[index]+'场')+' / 陆'
    $('advance').textContent=index===5?(mode==='all'?'从头连映':'回到开头'):daily?'下一位 ›':'下一场 ›'
    $('context').textContent=hidden?'看它怎样迈步、停顿、行礼。猜好后，点揭晓。':lion.title+' · '+lion.trait
    $('note').textContent=daily?'试挂三件，看看它跑动时的样子。':
      blind?'灰度放映 · 每轮打乱顺序，逐场揭晓。':
      flow?'点动作定位。两倍看腰腹和尾梢，四倍看局部，拖动两窗同看。':
      stride?({walk:'衔信走近，放信后重看。',bow:'从衔信看到开笺，循环看拜礼。',six:'从这头狮起，六场接看至开笺。',full:'从起势看到末帧。'})[scope.value]+'放大看掌，拖动同看肩髋。':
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
      button.onclick=()=>show(i,!stride||films.playing)
      return button
    }))
    if(blind){
      for(const label of frames.querySelectorAll('figcaption span'))label.textContent=''
      $('response').textContent=''
      $('detail').removeAttribute('href')
      $('keys').replaceChildren()
    }
  }
  function show(i,auto=false,played=0){
    live?.destroy()
    live=null
    films.close()
    index=i
    id=lineup[i]
    revealed=false
    const blind=mode==='blind', daily=mode==='daily', repair=mode==='repair', turn=mode==='turn', stride=mode==='stride', flow=mode==='flow'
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
      // 三批 V6.1 历史片可见挂点相同，不能套用这次迎面改步后的新片表。
      const archive=stride?'review/stride/':turn?'review/turn/':repair?'audit/before/':null
      const previous=flow?{...clip,src:'review/flow/'+id+'.webm'}:
        archive?{...BeforeStride61[id],src:archive+id+'.webm'}:
        mode==='compare'?OldFilms.get(id,key):null
      const segment=stride&&scope.value!=='full'?[clip.catch-5,scope.value==='walk'?clip.drop+14:clip.open]:null
      $('previous').querySelector('b').textContent=flow?'原稿':stride?'原步':turn?'转面原稿':repair?'返修前':'V6.0'
      $('latest').querySelector('b').textContent=flow?'修订':stride?'新步':turn?'转面修订':repair?'返修后':'V6.1'
      films.open(id,key,previous,()=>{
        if(mode==='all'&&index<lineup.length-1)show(index+1,true)
        if(!segment)return
        if(scope.value!=='six')films.start(true)
        else if(played+1<lineup.length)show((index+1)%lineup.length,true,played+1)
        else played=0
      },segment)
      if(!blind)cues(clip,mode==='compare'&&previous,segment)
    }
    labels()
    if(daily)yard()
    else if(flow)jump(flowPoints[id][0][0])
    else if(turn)jump(turns[id][0][0])
    else if(auto)films.start()
  }
  $('advance').onclick=()=>show((index+1)%lineup.length,true)
  $('reveal').onclick=()=>{revealed=!revealed;labels()}
  $('film').onchange=e=>{key=e.target.value;show(index)}
  scope.onchange=()=>show(index,films.playing||scope.value==='six')
  function route(){
    const [page,actor,action]=location.hash.slice(1).split('/')
    const was=mode
    mode=page==='repair'||modes.includes(page)?page:'all'
    if(mode==='stride')scope.value='walk'
    const selected=ids.includes(actor)?actor:mode==='all'||was==='blind'?ids[0]:id||ids[0]
    const pick=action||(!actor&&(was==='solo'||was==='compare')?key:'greet')
    key=(mode==='solo'||mode==='compare')&&actions.includes(pick)&&LionFilms.has(selected,pick)?pick:'greet'
    if(mode==='compare'&&!OldFilms.has(selected,key))mode='solo'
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
