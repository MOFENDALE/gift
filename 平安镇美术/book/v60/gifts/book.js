// This proof book has no store. Its controls change only the two pictured examples.
;(() => {
  'use strict'
  const $=id=>document.getElementById(id)
  const O=window.Ornaments
  const materials=[
    '梅花珐琅钿扣，紫缎上绣着一枝折梅，金线一路滚到双燕尾。',
    '碧玉环中嵌着一叶金竹，带尾以一颗青珠收住短穗。',
    '四回盘结扣着菱形福牌，朱缨藏在浑圆的带梢下。',
    '双须挑起一尾红白锦鲤，鳞边描金，分岔的蓝尾会随身摆。',
    '八角日轮扣，灯腹以金肋分瓣，琥珀色的灯芯亮在正中。',
    '月牙扣衔着一弯螺钿，桂花落在月边，白兔回头望。',
    '罗盘作扣，三面帆压过青色浪头，舟下垂一束绿穗。',
    '一朵桃花压住金扇骨，粉绢折面上又开了一枝。'
  ]
  const reduced=matchMedia('(prefers-reduced-motion: reduce)')
  const c=$('pendant').querySelector('canvas').getContext('2d')
  const stud=$('brooch').getContext('2d')
  let chosen=0,anim
  function touch() {
    cancelAnimationFrame(anim)
    let start=0,prev=0
    const show=now=>{
      if(!start)start=now
      const t=(now-start)/1000
      const shove=t<.42?Math.sin(t*Math.PI/.42)**2:0
      c.setTransform(2.4,0,0,2.4,0,0)
      c.clearRect(0,0,192,233)
      O.bands(c,[[96+22*shove,55-shove*8,shove*18,1,1]],[chosen,-1,-1],prev?(now-prev)/1000:0)
      prev=now
      if(t<2.1&&!reduced.matches)anim=requestAnimationFrame(show)
    }
    show(performance.now())
  }
  function select(i) {
    chosen=i
    Array.from($('case').children).forEach((b,j)=>b.setAttribute('aria-pressed',i===j))
    $('name').textContent=O.names[i]
    $('craft').textContent=materials[i]
    $('wish').textContent=O.wishes[i]
    $('number').textContent='第'+'一二三四五六七八'[i]+'件'
    stud.setTransform(3,0,0,3,0,0)
    stud.clearRect(0,0,80,80)
    O.bands(stud,[null,null,[40,40,0,1,1]],[-1,-1,i])
    $('pendant').setAttribute('aria-label','轻碰'+O.names[i]+'，看穗子回摆')
    touch()
  }
  O.names.forEach((name,i)=>{
    const b=document.createElement('button')
    b.append(O.thumb(i),name)
    b.onclick=()=>select(i)
    $('case').append(b)
  })
  $('pendant').onclick=touch
  select(0)
  const form=document.querySelector('form')
  const slots=[...document.querySelectorAll('.slots select')]
  const cards={}
  let revision=0
  async function update() {
    const token=++revision
    const settings={lion:$('lion').value,name:$('nick').value,from:$('from').value,to:$('to').value,wear:slots.map(s=>+s.value)}
    $('warning').textContent=''
    try {
      for(const type of ['invite','letter']){
        const result=await O.card($(type),{type,...settings})
        if(token!==revision)return
        cards[type]=result
      }
    } catch(e) {
      if(token===revision)$('warning').textContent=e.message
    }
  }
  for(const {title,id} of Object.values(Family))$('lion').add(new Option(title,id))
  slots.forEach((s,k)=>{
    s.add(new Option('空位',-1))
    O.names.forEach((name,i)=>s.add(new Option(name,i,i===[0,3,7][k],i===[0,3,7][k])))
  })
  form.oninput=e=>{
    if(e.target===$('lion'))$('nick').value=Family[e.target.value].name
    update()
  }
  form.onsubmit=e=>e.preventDefault()
  form.onreset=()=>requestAnimationFrame(update)
  $('try').onclick=()=>{
    slots[0].value=chosen
    update()
    location.hash='cards'
    $('cards').scrollIntoView({block:'start'})
  }
  $('empty').onclick=()=>{slots.forEach(s=>s.value=-1);update()}
  for(const b of document.querySelectorAll('[data-open]')) {
    b.onclick=()=>{
      const type=b.dataset.open
      if(!cards[type])return
      const {title,canvas}=cards[type]
      $('detail-title').textContent=title
      $('image').src=$('download').href=canvas.toDataURL()
      $('image').alt=title
      $('download').download=type==='invite'?'平安镇-系彩邀请.png':'平安镇-拜年.png'
      $('detail').showModal()
    }
  }
  $('close').onclick=()=>$('detail').close()
  update()
})()
