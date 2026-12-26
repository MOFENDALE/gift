// The picker sends a design number. Dressing always uses a particular received gift.
;(() => {
  'use strict'
  const O=window.Ornaments
  const slots=['左带','右带','福扣']
  const node=(tag,cls,text)=>{
    const e=document.createElement(tag)
    if(cls) e.className=cls
    if(text!==undefined) e.textContent=text
    return e
  }
  const button=(cls,text,action)=>{
    const b=node('button',cls,text)
    b.type='button'
    b.onclick=action
    return b
  }

  O.picker=(el,index,onPick)=>{
    const box=node('div','og-pick')
    const list=node('div','og-designs')
    const wish=node('div','og-wish')
    list.setAttribute('role','group')
    list.setAttribute('aria-label','挑一件挂饰')
    wish.setAttribute('aria-live','polite')
    function select(i) {
      Array.from(list.children).forEach((b,n)=>b.setAttribute('aria-pressed',n===i))
      wish.textContent=O.wishes[i] || '挑一件挂饰，送一份心意'
    }
    O.names.forEach((name,i)=>{
      const b=button('',undefined,()=>{select(i);onPick(i)})
      b.append(O.thumb(i),node('span','',name))
      list.append(b)
    })
    select(index)
    box.append(list,wish)
    el.replaceChildren(box)
  }

  const paths={
    close:'M6 6L18 18M18 6L6 18',back:'M16 4L8 12L16 20',next:'M9 6L15 12L9 18',
    add:'M6 12H18M12 6V18',search:'M17 10A7 7 0 1 1 3 10A7 7 0 0 1 17 10M15 15L21 21',
    lock:'M5 10H19V21H5ZM8 10V7A4 4 0 0 1 16 7V10M12 14V17',
    unlock:'M5 10H19V21H5ZM8 10V7A4 4 0 0 1 16 7M12 14V17'
  }
  function icon(name) {
    const svg=document.createElementNS('http://www.w3.org/2000/svg','svg')
    svg.setAttribute('viewBox','0 0 24 24')
    svg.setAttribute('aria-hidden','true')
    const path=document.createElementNS(svg.namespaceURI,'path')
    path.setAttribute('d',paths[name])
    svg.append(path)
    return svg
  }
  const send=(name,detail)=>window.dispatchEvent(new CustomEvent(name,{detail}))
  const find=(s,id)=>s.gifts.find(g=>g.id===id)
  // A hundred receipts share at most eight small, transparent images.
  const swatches=[]
  function mini(i) {
    swatches[i]??=O.thumb(i).toDataURL()
    const img=new Image()
    img.alt=''
    img.src=swatches[i]
    return img
  }

  O.open=(id,year)=>{
    const d=document.getElementById('wardrobe')
    const S=window.TownStore
    const start=S.state(year)
    let filter='',scroll=0,preferred=-1
    const heading=node('div','og-head')
    const content=node('div','og-body')
    const message=node('div','og-error')
    message.setAttribute('role','alert')
    const title=node('h2')
    title.id='og-title'
    title.tabIndex=-1
    d.setAttribute('aria-labelledby',title.id)
    d.replaceChildren(heading,content,message)
    const close=button('og-close',undefined,()=>d.close())
    close.append(icon('close'))
    close.setAttribute('aria-label','关闭装扮')
    const back=button('og-back',undefined,()=>browse())
    back.append(icon('back'))
    back.setAttribute('aria-label','回到心意簿')
    heading.append(back,title,close)
    function layout(label,detail) {
      back.hidden=!detail
      title.textContent=label
      content.replaceChildren()
      message.textContent=''
      if(!d.open) d.showModal()
      title.focus({preventScroll:true})
      content.scrollTop=0
    }
    function current() {
      const s=S.state(start.year)
      if(s.me!==start.me) {
        d.close()
        throw Error('身份已切换，请重新打开。')
      }
      // Incoming records are newest first. Only their receipt order is shown to the owner.
      return {...s,gifts:s.gifts.map((g,i)=>({...g,no:String(s.gifts.length-i).padStart(3,'0')}))}
    }
    const fail=e=>{message.textContent=e.message}
    function rack(s,selected,target=-1) {
      const rack=node('div','og-rack')
      const ids=s.slots.slice()
      const pos=selected?ids.indexOf(selected.id):-1
      if(selected && target>=0 && target!==pos) {
        if(pos>=0) ids[pos]=null
        ids[target]=selected.id
      }
      slots.forEach((name,i)=>{
        const g=find(s,ids[i])
        const b=button('og-slot',undefined,()=>{
          if(selected) {
            const y=content.scrollTop
            detail(selected.id,i)
            content.scrollTop=y
            content.querySelectorAll('.og-slot')[i]?.focus({preventScroll:true})
          }
          else if(g) detail(g.id)
          else {preferred=preferred===i?-1:i;browse()}
        })
        const label=node('span','',name)
        if(s.locks[i]) label.append(icon('lock'))
        const status=g?g.from+' · '+O.names[g.index]+' · '+g.no:'空位'
        b.append(label,g?O.thumb(g.index,i===2):icon('add'),node('small','',g?g.from:'空位'))
        b.setAttribute('aria-label',name+'，'+status+(s.locks[i]?'，已固定':''))
        b.setAttribute('aria-pressed',i===target)
        b.disabled=selected ? s.archived || s.locks[pos] || s.locks[i] : !g&&(s.archived||!s.gifts.length)
        rack.append(b)
      })
      return rack
    }
    function browse() {
      try {
        const s=current()
        layout((s.archived?s.year+' · ':'')+'心意簿',false)
        if(s.lion) content.append(node('p','og-note',s.name+'的装扮'+(s.archived?' · 往届留念':'')),rack(s,null,preferred))
        if(!s.gifts.length) {
          content.append(node('p','og-empty',s.archived?'这一年没有收到挂饰。':'收到的挂饰会收在这里。'))
          return
        }
        const heading=node('div','og-count')
        const count=node('small')
        heading.append(node('strong','',preferred<0?'亲友的心意':'挑一件佩在'+slots[preferred]),count)
        const search=node('label','og-search')
        const input=node('input')
        input.type='search'
        input.placeholder='按署名、编号、款式或留言查找'
        input.setAttribute('aria-label','搜索心意')
        input.value=filter
        search.append(icon('search'),input)
        const list=node('div','og-list')
        content.append(heading,search,list)
        function rows() {
          const q=filter.trim().replace(/^#/,'')
          const result=s.gifts.filter(g=>!q || [g.from,g.no,O.names[g.index],g.hidden?'':g.msg].some(x=>x.includes(q)))
          count.textContent=(q?result.length+' / ':'')+s.gifts.length+' 份'
          list.replaceChildren()
          if(!result.length)list.append(node('p','og-empty','没有找到这份心意'))
          for(const g of result) {
            const pos=s.slots.indexOf(g.id)
            const row=button('og-row',undefined,()=>{
              scroll=content.scrollTop
              detail(g.id,preferred)
            })
            const who=node('span')
            const tag=node('span','og-badge',g.hidden?'除夕启封':!g.seen?'新到':g.msg?'已读':'未留言')
            if(!g.hidden&&!g.seen)tag.classList.add('og-fresh')
            who.append(node('b','',g.from),node('small','',g.no+' · '+O.names[g.index]+(pos>=0?' · '+slots[pos]:'')))
            row.append(mini(g.index),who,tag,icon('next'))
            list.append(row)
          }
        }
        input.oninput=()=>{filter=input.value;scroll=0;rows()}
        rows()
        content.scrollTop=scroll
      } catch(e) {fail(e)}
    }
    function detail(id,target=-1) {
      try {
        const s=current(),g=find(s,id)
        if(!g) return browse()
        const pos=s.slots.indexOf(id)
        const fixed=pos>=0&&s.locks[pos]
        const editable=!!s.lion&&!s.archived
        if(!editable||fixed||s.locks[target]||target<0) {
          target=pos>=0||!editable?pos:s.slots.indexOf(null)
          if(target<0&&editable)target=s.locks.indexOf(false)
        }
        const preview=editable&&!fixed&&target>=0&&target!==pos
        layout(O.names[g.index]+' · '+g.no,true)
        const note=node('div','og-gift')
        const words=node('div')
        words.append(node('h3','',g.from+'的心意'))
        words.append(g.hidden?node('p','og-secret','除夕再打开这句密语'):node('p',g.msg?'':'og-blank',g.msg||'只送挂饰，未留文字'))
        note.append(O.thumb(g.index),words)
        content.append(note)
        if(!editable) {
          content.append(node('p','og-note',s.archived?s.year+' 年的心意 · 只供回看':'请狮后就可以佩戴了。'))
          if(s.archived&&s.lion) content.append(rack(s,g,pos))
        } else {
          const look=s.wear.slice()
          if(preview) {
            if(pos>=0)look[pos]=-1
            look[target]=g.index
          }
          const portrait=node('canvas','og-fitting')
          portrait.setAttribute('role','img')
          portrait.setAttribute('aria-label',s.name+'的装扮')
          portrait.width=442;portrait.height=442
          content.append(portrait)
          O.portrait(portrait,s.lion,look).catch(()=>{portrait.hidden=true})
          const label=fixed?'已固定在'+slots[pos]:target<0?'三个位置已固定，解除一个再佩戴':
            preview?'给'+s.name+'试戴 · '+slots[target]:'已佩在'+slots[pos]+'，可选其他位置'
          const bar=rack(s,g,target)
          content.append(node('p','og-note',label),bar)
          const actions=node('div','og-actions')
          function save(action,next) {
            try {
              const now=current()
              if(now.archived || now.lion!==s.lion || now.slots.some((x,i)=>x!==s.slots[i]||now.locks[i]!==s.locks[i])) {
                detail(id)
                throw Error('装扮已变动，请按最新位置再确认。')
              }
              const updated=action()
              preferred=-1
              next()
              send('dress',{wear:updated.wear})
            } catch(e) {fail(e)}
          }
          if(pos>=0&&!preview){
            const lock=button('',fixed?'解除固定':'固定',()=>save(()=>S.lock(pos,!fixed),()=>detail(id)))
            lock.prepend(icon(fixed?'unlock':'lock'))
            actions.append(lock)
            if(!fixed)actions.append(button('og-main','取下',()=>save(()=>S.wear(pos,null),browse)))
          }
          if(preview) {
            const prior=s.slots[target]
            const apply=prior?'换下 '+find(s,prior).no+'，戴这件':'佩到'+slots[target]
            actions.append(button('og-main',apply,()=>save(()=>S.wear(target,id),browse)))
          }
          if(!actions.childElementCount)actions.append(button('','回到心意簿',browse))
          content.append(actions)
        }
        if(!g.hidden&&!g.seen) {
          S.seen(g.id)
          send('giftread',{id:g.id})
        }
      } catch(e) {fail(e)}
    }
    d.onclose=()=>{
      if(!d.open){
        d.replaceChildren()
        d.onclose=null
      }
    }
    if(id&&find(start,id))detail(id)
    else browse()
  }
})()
