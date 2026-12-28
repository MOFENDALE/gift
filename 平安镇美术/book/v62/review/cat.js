// 小院各自选路。定机位复用 V6.1 逐格放映机，实页窗只由产品播放器出图。
;(()=>{
  'use strict'
  const $=id=>document.getElementById(id)
  const films=ReviewFilms, sample=$('sample'), raw=$('original').querySelector('img')
  const original=$('original').querySelector('canvas').getContext('2d')
  const screen=$('latest').querySelector('video')
  const short=matchMedia('(max-height:690px)')
  const modes={C:'小院同看',A:'试养同看',step:'定机位',proof:'同帧核对'}
  const ids=Object.keys(Family)
  let mode,id,key,view='both',wear=[-1,-1,-1],actor,historyFrame,loaded=false,session=0
  let revision=0,proofFrame,zoom=1,x=0,y=0,drag
  const live=()=>mode==='C'||mode==='A'
  const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active))
  const status=text=>{
    $('status').textContent=text
    $('status').hidden=!text
  }
  if(!window.Proof62||!window.Motion62||LionPlayer===Before62.LionPlayer||LionFilms===Before62.LionFilms){
    $('controls').hidden=$('pair').hidden=true
    status('未能打开新版小院，请检查 V6.1 和 V6.2 文件夹是否完整。')
    return
  }

  // file:// 的两页没有共享 DOM。旧页只接受查看方式与三件试挂，不交换个人记录。
  function tell(cmd){
    if(loaded)historyFrame.contentWindow.postMessage({cmd,session,scene:mode,lion:id,wear,short:short.matches},'*')
  }
  short.addEventListener('change',()=>tell('size'))
  window.addEventListener('message',({source,data})=>{
    if(source!==historyFrame?.contentWindow||data?.session!==session||typeof data.title!=='string')return
    $('old').querySelector('output').textContent=data.title
  })
  new MutationObserver(()=>{
    const {clip}=$('stage').dataset
    if(!live()||!clip)return
    $('new').querySelector('output').textContent=clip==='still'?'静候':LionFilms.get(id,clip).title
  }).observe($('stage'),{attributes:true,attributeFilter:['data-clip']})

  function close(){
    revision++
    actor?.destroy()
    actor=null
    tell('close')
    historyFrame?.remove()
    historyFrame=null
    loaded=false
    films.close()
    raw.removeAttribute('src')
    $('frames').classList.remove('pending')
    status('')
  }
  function display(){
    $('pair').classList.toggle('single',view!=='both')
    $('restart').textContent=view==='both'?'一起重来':'重新开始'
    $('note').textContent=view==='old'?'切到同看或新版，可以轻点鼻尖、抚摸头顶。':'先看它自己玩，再轻点新版鼻尖，或按住头顶轻抚。'
    for(const b of $('views').querySelectorAll('[data-view]'))pressed(b,b.dataset.view===view)
    const wasOldHidden=$('old').hidden,wasNewHidden=$('new').hidden
    $('old').hidden=view==='new'
    $('new').hidden=view==='old'
    if(historyFrame&&wasOldHidden!==$('old').hidden)tell($('old').hidden?'pause':'play')
    if(!historyFrame&&!$('old').hidden){
      session++
      const el=historyFrame=document.createElement('iframe')
      el.title='V6.1 '+Family[id].name
      el.tabIndex=-1
      el.onload=()=>{
        if(historyFrame!==el)return
        loaded=true
        tell('open')
        if($('old').hidden)tell('pause')
      }
      el.src='../v62/review/before.html'
      $('old').querySelector('.room').append(el)
    }
    if($('new').hidden)actor?.pause()
    else if(actor){if(wasNewHidden)actor.play()}
    else{
      const trial=mode==='A'
      $('stage').parentElement.dataset.view=trial?'choose':'home'
      actor=LionPlayer.mount($('stage'),{lion:id,scene:mode,mode:trial?'trial':'home',wear})
    }
  }
  function restart(){
    close()
    for(const figure of $('pair').children){
      figure.querySelector('span').textContent=Family[id].name
      figure.querySelector('output').textContent='候场'
    }
    display()
  }
  $('restart').onclick=restart
  for(const b of $('views').querySelectorAll('[data-view]'))b.onclick=()=>{
    if(view===b.dataset.view)return
    view=b.dataset.view
    display()
  }

  function ink(){
    original.clearRect(0,0,1280,720)
    Ornaments.bands(original,LionFilms.get(id,key).track[proofFrame][4],wear,0)
  }
  $('dress').onclick=()=>{
    const on=wear[0]===-1
    wear=on?[0,4,2]:[-1,-1,-1]
    pressed($('dress'),on)
    $('dress').textContent=on?'卸下三件':'试挂三件'
    tell('dress')
    actor?.dress(wear)
    films.dress(wear)
    if(mode==='proof')ink()
  }

  // 只在主动放大时取中心。播放和步进不跟着头移动，三窗使用同一取景。
  function fit(){
    const bound=(zoom-1)*50
    x=Math.max(-bound,Math.min(bound,x))
    y=Math.max(-bound,Math.min(bound,y))
    for(const el of document.querySelectorAll('.lens'))
      el.style.transform=zoom===1?'':'translate('+x+'%,'+y+'%) scale('+zoom+')'
  }
  function magnify(size){
    zoom=size
    const f=mode==='proof'?proofFrame:+screen.dataset.frame
    const {track,n}=LionFilms.get(id,key)
    const [cx,cy]=track[Math.min(n-1,f||0)]
    x=(.5-cx/1280)*100*zoom
    y=(.5-cy/720)*100*zoom
    $('frames').classList.toggle('zoom',zoom>1)
    for(const b of document.querySelectorAll('[data-zoom]'))pressed(b,+b.dataset.zoom===size)
    fit()
  }
  for(const b of document.querySelectorAll('[data-zoom]'))b.onclick=()=>magnify(+b.dataset.zoom)
  $('frames').onpointerdown=e=>{
    const el=e.target.closest('.stage')
    if(!el||zoom===1||!e.isPrimary||e.button!==0)return
    el.setPointerCapture(e.pointerId)
    drag={id:e.pointerId,x,y,left:e.clientX,top:e.clientY,w:el.clientWidth,h:el.clientHeight}
  }
  $('frames').onpointermove=e=>{
    if(drag?.id!==e.pointerId)return
    x=drag.x+100*(e.clientX-drag.left)/drag.w
    y=drag.y+100*(e.clientY-drag.top)/drag.h
    fit()
  }
  $('frames').onlostpointercapture=()=>{drag=null}

  function verify(f){
    proofFrame=f
    const request=++revision
    $('frames').classList.add('pending')
    status('正在对齐 '+films.stamp(f))
    for(const b of $('points').children)pressed(b,+b.dataset.f===f)
    raw.src='../v62/proof/'+id+'-'+key+'-'+f+'.png'
    films.stopAt(f)
    ink()
    let ready=false
    const since=performance.now()
    Promise.all([raw.decode(),actor.seek(f)]).then(()=>{
      if(request!==revision)return
      ready=true
    }).catch(()=>{
      if(request===revision){revision++;status('这一格未能打开，请换一格再试。')}
    })
    function wait(){
      if(request!==revision)return
      if(ready&&!screen.seeking&&screen.readyState>=2&&+screen.dataset.frame===f&&
         sample.dataset.clip===key&&+sample.dataset.frame===f){
        for(const el of [$('original'),$('actual')])el.querySelector('output').textContent=films.stamp(f)
        $('frames').classList.remove('pending')
        status('')
      }else if(performance.now()-since>10000)status('尚未对齐这一格，请重新选帧。')
      else requestAnimationFrame(wait)
    }
    wait()
  }
  function moveProof(delta){
    const list=Proof62[id][key]
    const f=list[list.indexOf(proofFrame)+delta]
    if(f!=null)go(mode,key,f)
  }
  window.addEventListener('keydown',e=>{
    if(mode!=='proof'||e.target.closest('input,select')||e.ctrlKey||e.altKey||e.metaKey)return
    if(e.key==='ArrowRight'||e.key==='ArrowLeft')moveProof(e.key==='ArrowRight'?1:-1)
    else if(e.key!==' '||e.target.closest('button,a'))return
    e.preventDefault()
    e.stopPropagation()
  },true)

  function inspect(f,changed,keepLens){
    const proof=mode==='proof',list=Proof62[id][key]??[]
    if(changed){
      $('frames').classList.toggle('triple',proof)
      $('original').hidden=$('actual').hidden=!proof
      $('transport').hidden=proof
      $('latest').querySelector('b').textContent=proof?'编码':'V6.2'
      $('points').hidden=!list.length
      $('points').replaceChildren()
      for(const num of list){
        const b=document.createElement('button')
        b.textContent=films.stamp(num)
        b.dataset.f=num
        b.onclick=()=>proof?go(mode,key,num):films.stopAt(num)
        $('points').append(b)
      }
      $('note').textContent=proof?'三窗同帧。看眼睫和须边请用 2×，放大后可一起拖动。':
        '按同一秒对看，较短的一段停在末格。左右键逐帧，放大后可拖动两窗。'
      films.open(id,key,proof?null:Before62.LionFilms.get(id,key),()=>{})
      if(proof)actor=LionPlayer.mount(sample,{lion:id,scene:'C',mode:'home',wear,route:[key],loop:true})
    }
    if(proof)verify(list.includes(f)?f:list.includes(36)?36:list[0])
    else if(Number.isInteger(f))films.stopAt(f)
    else films.start(true)
    if(changed&&!keepLens)magnify(1)
  }

  function go(next,action=key,f){
    const parts=[next,id]
    if(action&&['step','proof'].includes(next))parts.push(action)
    if(Number.isInteger(f))parts.push(f)
    const hash='#'+parts.join('/')
    if(location.hash!==hash)location.hash=hash
    else if(next==='proof')verify(f)
  }
  function route(){
    const [tab,lion,clip,point]=location.hash.slice(1).split('/')
    const next=Object.hasOwn(modes,tab)?tab:'C'
    const who=ids.includes(lion)?lion:'red'
    const keys=next==='proof'?Object.keys(Proof62[who]):
      ['turn','right','square','center','meet','home','passby','walk','dash','run','halt','brake']
    const action=next==='step'||next==='proof'?keys.includes(clip)?clip:'turn':null
    const keepLens=mode===next&&key===action
    const changed=!keepLens||id!==who
    if(changed&&(next==='step'||next==='proof'))close()
    mode=next;id=who;key=action
    const label=Family[id].name+' · '+modes[mode]
    $('book').dataset.scene=mode
    $('book').querySelector('h1').textContent=label
    document.title=label+' · 平安镇'
    for(const b of document.querySelectorAll('[data-mode]'))pressed(b,b.dataset.mode===mode)
    for(const b of $('cast').children)pressed(b,b.dataset.lion===id)
    $('views').hidden=$('pair').hidden=!live()
    $('inspect').hidden=$('bench').hidden=live()
    if(live())return restart()
    if(changed){
      $('action').replaceChildren(...keys.map(k=>new Option(LionFilms.get(id,k).title,k)))
      $('action').value=key
    }
    inspect(Number(point),changed,keepLens)
  }
  for(const b of document.querySelectorAll('[data-mode]'))b.onclick=()=>{
    const next=b.dataset.mode
    if(next===mode)return
    // 从核对窗回同一格，便于前后各走几格看换面；原画只在实有的采样点停。
    if(mode==='proof'&&next==='step')return go(next,key,proofFrame)
    const list=Proof62[id][key]
    if(mode==='step'&&next==='proof'&&list){
      const f=+screen.dataset.frame
      return go(next,key,list.reduce((a,b)=>Math.abs(b-f)<Math.abs(a-f)?b:a))
    }
    go(next)
  }
  $('action').onchange=e=>go(mode,e.target.value)
  for(const lion of ids){
    const info=Family[lion], button=document.createElement('button'), img=document.createElement('img')
    button.dataset.lion=lion
    img.src=info.thumb
    img.alt=''
    button.append(img,info.name)
    button.onclick=()=>{
      if(id===lion)return
      const f=mode==='proof'?proofFrame:mode==='step'&&!films.playing?+$('scrub').value:null
      location.hash=[mode,lion,key,f].filter(v=>v!=null).join('/')
    }
    $('cast').append(button)
  }
  window.addEventListener('hashchange',route)
  route()
})()
