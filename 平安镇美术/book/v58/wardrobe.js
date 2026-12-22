// Local dress rehearsal. A slot holds a gift ID, never just its colour.
;(() => {
  'use strict'
  const types=['梅开如意','青竹平安','朱砂纳福']
  const slots=['左带','右带','福扣']
  const names=['阿梅','外婆','南南','大哥','小夏','安安','阿姨','知秋','阿遥','阿宁']
  const wishes=[
    '初三的早班车，记得带上围巾。','年糕给你留着，回来一起煎吧。','等花开了，带上相机去老地方。',
    '别忘了除夕那张全家福。','今年也一起看灯！','愿你常常睡个好觉。','下次来，我来包饺子。',
    '想念你家的桂花茶。','初五河边见。','给你留了靠窗的位子。','愿你新岁平安，事事有回音。'
  ]
  const family='沈林许唐陈陶周顾江宋'
  const given=['小荷','望舒','云生','念安','知远','明月','青竹','小满','怀春','小禾']
  function gift(id) {
    const i=id-1
    const name=names[i] || family[Math.floor((i-10)/10)%10]+given[i%10]
    return {id,name,no:String(id).padStart(3,'0'),index:i%3,msg:wishes[i%wishes.length]}
  }

  const requested=Number(new URLSearchParams(location.search).get('count')??1)
  const seed=[0,1,5,10,30,100].includes(requested)?requested:1
  const key='pingan.v58.gifts.'+seed
  const validId=(n,max)=>Number.isInteger(n)&&n>0&&n<=max
  let local=true
  function load() {
    try {
      const v=JSON.parse(localStorage.getItem(key))
      if(Number.isSafeInteger(v?.count)&&v.count>=seed&&Array.isArray(v.ids)&&v.ids.length===3&&
        v.ids.every((n,i)=>n===0||validId(n,v.count)&&v.ids.indexOf(n)===i)&&
        Array.isArray(v.locks)&&v.locks.length===3&&v.locks.every((locked,i)=>
          typeof locked==='boolean'&&(!locked||v.ids[i]))) return v
    } catch (error) { if(!(error instanceof SyntaxError)) local=false }
    return {count:seed,ids:[1,2,3].map(i=>seed>=i?i:0),locks:[false,false,false]}
  }
  let state=load()
  const wear=()=>state.ids.map(id=>id?gift(id).index:-1)
  function save() {
    try { localStorage.setItem(key,JSON.stringify(state)) } catch { local=false }
    window.dispatchEvent(new Event('dress'))
  }
  window.addEventListener('storage',e=>{
    if(!local||e.key!==key)return
    state=load()
    if(dialog()?.open)open(selected)
    window.dispatchEvent(new Event('dress'))
  })
  const dialog=()=>document.getElementById('wardrobe')
  const find=q=>dialog().querySelector(q)
  const paths={
    close:'M6 6L18 18M18 6L6 18',back:'M15 4L7 12L15 20',
    next:'M9 5L16 12L9 19',add:'M5 12H19M12 5V19',
    search:'M17 10A7 7 0 1 1 3 10A7 7 0 1 1 17 10M15 15L21 21',
    lock:'M5 10H19V21H5ZM8 10V7A4 4 0 0 1 16 7V10M12 14V17',
    unlock:'M5 10H19V21H5ZM8 10V7A4 4 0 0 1 16 7M12 14V17'
  }
  const icon=name=>'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+paths[name]+'"/></svg>'
  const art=(index,stud=false,small=false)=>'<canvas width="'+(small?72:240)+'" height="'+(small?120:400)+'" aria-hidden="true" data-index="'+index+'"'+(stud?' data-stud':'')+'></canvas>'
  const samples=new Map()
  function paint(root) {
    root.querySelectorAll('canvas[data-index]').forEach(c=>{
      const key=c.width+'-'+c.dataset.index+'-'+c.hasAttribute('data-stud')
      const ctx=c.getContext('2d')
      if(samples.has(key))return ctx.drawImage(samples.get(key),0,0)
      ctx.scale(c.width/120,c.width/120)
      if(c.hasAttribute('data-stud')) window.bands(ctx,[null,null,[60,100,0,1.83,1]],[-1,-1,+c.dataset.index],0)
      else window.swatch(ctx,+c.dataset.index)
      const copy=document.createElement('canvas')
      copy.width=c.width
      copy.height=c.height
      copy.getContext('2d').drawImage(c,0,0)
      samples.set(key,copy)
    })
  }
  let selected=0,target=-1,query='',listScroll=0
  function layout(title,body) {
    const d=dialog()
    const fresh=!d.open
    d.innerHTML='<div class="wd-head">'+(selected?'<button data-act="back" aria-label="回到回礼簿">'+icon('back')+'</button>':'')+
      '<h2 id="wd-title">'+title+'</h2><button aria-label="关闭装扮" data-act="close">'+icon('close')+'</button></div>'+
      '<div class="wd-body">'+body+(!local?'<p class="wd-tip">当前浏览器只在本次打开时保留装扮。</p>':'')+'</div>'
    d.setAttribute('aria-labelledby','wd-title')
    find('#wd-title').tabIndex=-1
    d.onclick=click
    paint(d)
    if(fresh) d.showModal()
    find('#wd-title').focus({preventScroll:true})
  }
  function rack() {
    const ids=state.ids.slice()
    const pos=ids.indexOf(selected)
    if(selected&&target>=0&&target!==pos) {
      if(pos>=0)ids[pos]=ids[target]
      ids[target]=selected
    }
    return '<div class="wd-rack">'+slots.map((name,i)=>{
      const id=ids[i],g=id&&gift(id)
      const mark=state.locks[i]?icon('lock'):''
      const hint=id?g.name+'的'+types[g.index]+(mark?'，已锁定':''):'空位'
      const active=target===i
      return '<button data-slot="'+i+'" aria-label="'+name+'，'+hint+'" aria-pressed="'+active+'"'+
        (selected&&(state.locks[i]||state.locks[pos])?' disabled':'')+'><span>'+name+mark+'</span>'+
        (id?art(g.index,i===2):'<i>'+icon('add')+'</i>')+'<small>'+(id?g.name:'空位')+'</small></button>'
    }).join('')+'</div>'
  }
  function rows() {
    const q=query.trim().replace(/^#/,'')
    let html='',matches=0
    for(let id=state.count;id>0;id--){
      const g=gift(id),pos=state.ids.indexOf(id)
      if(q&&!g.name.includes(q)&&!g.no.includes(q)&&!types[g.index].includes(q)&&!g.msg.includes(q)) continue
      matches++
      html+='<button class="wd-row" data-id="'+id+'">'+art(g.index,false,true)+
        '<span><b>'+g.name+'</b><small>'+types[g.index]+' · '+g.no+'</small></span>'+
        (pos<0?'':'<em>'+(state.locks[pos]?icon('lock'):'')+slots[pos]+'</em>')+icon('next')+'</button>'
    }
    const list=find('.wd-list')
    list.innerHTML=html||'<p class="wd-tip">没有找到这份回礼</p>'
    find('.wd-count').textContent=q?matches+' / '+state.count:state.count+' 份'
    paint(list)
  }
  function browse(slot=-1,focusId=0) {
    selected=0
    target=slot
    const title=slot<0?'装扮金绣':'为'+slots[slot]+'挑一份回礼'
    layout(title,rack()+'<div class="wd-line"><h3>回礼簿 <small class="wd-count"></small></h3>'+
      '<button data-act="receive">'+icon('add')+'模拟来礼</button></div>'+
      (state.count?'<label class="wd-search">'+icon('search')+'<input type="search" placeholder="找亲友、编号、款式或留言" aria-label="查找回礼"></label><div class="wd-list"></div>':
        '<p class="wd-tip">金绣还在等第一份回礼。</p>'))
    if(!state.count)return
    const input=find('input')
    const list=find('.wd-list')
    input.value=query
    input.oninput=()=>{
      query=input.value
      rows()
      list.scrollTop=0
    }
    rows()
    // Keep the search bar still while the result count changes under a thumb.
    list.style.height=Math.min(5,state.count)*69+'px'
    list.scrollTop=listScroll
    if(focusId) find('[data-id="'+focusId+'"]')?.focus({preventScroll:true})
  }
  function detail(id,incoming=false) {
    selected=id
    const g=gift(id),pos=state.ids.indexOf(id)
    const locked=pos>=0&&state.locks[pos]
    if(locked||target<0||state.locks[target]) target=pos>=0?pos:state.ids.indexOf(0)
    if(target<0) target=state.locks.indexOf(false)
    const other=state.ids[target]
    let apply=''
    if(!locked&&target>=0&&target!==pos) {
      const label=other?(pos<0?'换下'+gift(other).name+'的'+slots[target]:'与'+slots[target]+'对调'):'佩到'+slots[target]
      apply='<button class="wd-main" data-act="apply">'+label+'</button>'
    }
    const preview='<div class="wd-note">'+art(g.index)+'<div><small>'+types[g.index]+' · '+g.no+'</small><h3>'+g.name+'的心意</h3><p>'+g.msg+'</p></div></div>'
    const using=pos>=0?'已佩在'+slots[pos]:'选择佩戴位置'
    const status=locked?'已锁定，解锁后可以换卸':target<0?'三个位置都已锁定，请先解锁一件':
      apply?'试戴 · '+slots[target]+'<small class="wd-count">点下方位置切换</small>':using
    layout(incoming?'金绣带回了新礼':'亲友回礼',preview+'<div class="wd-line"><h3>'+status+'</h3></div>'+rack()+
      '<div class="wd-actions">'+(pos>=0?'<button data-act="lock">'+icon(locked?'unlock':'lock')+(locked?'解锁':'锁定')+'</button>':'')+
      (pos>=0&&!locked&&!apply?'<button data-act="off">取下</button>':'')+apply+
      (!apply&&pos<0?'<button data-act="back">回到回礼簿</button>':'')+'</div>')
  }
  function click(e) {
    const b=e.target.closest('button')
    if(!b||b.disabled)return
    const {act,id,slot}=b.dataset
    if(act==='close')return dialog().close()
    if(act==='back')return browse(-1,selected)
    if(act==='receive')return receive()
    if(id||slot!==undefined){
      if(!selected)listScroll=find('.wd-list')?.scrollTop||0
      if(id)return detail(+id)
      const i=+slot
      if(selected) {
        if(state.locks[state.ids.indexOf(selected)]||state.locks[i])return
        target=i
        detail(selected)
        find('[data-slot="'+i+'"]').focus({preventScroll:true})
      } else if(state.ids[i]) {
        target=i
        detail(state.ids[i])
      } else {
        browse(target===i?-1:i)
        find('[data-slot="'+i+'"]').focus({preventScroll:true})
      }
      return
    }
    const pos=state.ids.indexOf(selected)
    if(!selected)return
    if(act==='lock'&&pos>=0){
      state.locks[pos]=!state.locks[pos]
      target=pos
      save()
      detail(selected)
      find('[data-act=lock]').focus({preventScroll:true})
      return
    }
    if(pos>=0&&state.locks[pos])return
    if(act==='off'&&pos>=0)state.ids[pos]=0
    else if(act==='apply'&&target>=0&&!state.locks[target]) {
      if(pos>=0)state.ids[pos]=state.ids[target]
      state.ids[target]=selected
    } else return
    save()
    browse(-1,selected)
  }
  function open(id) {
    query=''
    listScroll=0
    target=-1
    if(validId(id,state.count)) detail(id)
    else browse()
  }
  function receive() {
    state.count++
    save()
    query=''
    listScroll=0
    target=-1
    detail(state.count,true)
    window.dispatchEvent(new CustomEvent('newgift',{detail:gift(state.count)}))
  }
  window.Wardrobe={open,wear,count:()=>state.count,receive}
})()
