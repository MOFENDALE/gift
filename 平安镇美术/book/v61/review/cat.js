// 两边各自按真实触摸和落姿选下一段，只有换狮、换景和重来会重新起步。
;(()=>{
  'use strict'
  const $=id=>document.getElementById(id)
  const cast=$('cast'), book=$('book')
  const panes=[BeforeCat,window].map(({LionPlayer,LionFilms},i)=>{
    const box=$(i?'new':'old')
    const stage=box.querySelector('.lion'), label=box.querySelector('output')
    function caption(){
      const {lion,clip}=stage.dataset
      if(!lion)return
      if(clip==='still'){label.textContent='静候';return}
      // 进院短片与长待机都以 idle 落脚，按实际露出的影片区分，不读预载槽。
      const visible=[...stage.querySelectorAll('video')].find(v=>v.style.visibility==='visible')
      const key=clip==='idle'&&visible?.getAttribute('src')?.endsWith('/intro.webm')?'intro':clip
      label.textContent=LionFilms.get(lion,key).title
    }
    new MutationObserver(caption).observe(stage,{attributes:true,attributeFilter:['data-clip']})
    return {box,stage,player:LionPlayer}
  })
  let scene,lion,view='both'
  function display(reset){
    $('pair').classList.toggle('single',view!=='both')
    $('restart').textContent=view==='both'?'一起重来':'重新开始'
    $('hint').textContent=view==='old'?'切到同看或新版，可以轻点鼻尖、抚摸头顶。':
      '让它自己玩一会儿，再轻点新版的鼻尖，或按住头顶摸一摸。'
    for(const b of document.querySelectorAll('[data-view]'))b.setAttribute('aria-pressed',b.dataset.view===view)
    for(const pane of panes){
      const {box,stage,player}=pane
      if(reset){
        pane.actor?.destroy()
        pane.actor=null
      }
      box.hidden=view!=='both'&&view!==box.id
      if(box.hidden)pane.actor?.pause()
      else if(pane.actor)pane.actor.play()
      else{
        box.querySelector('span').textContent=Family[lion].name
        pane.actor=player.mount(stage,{lion,scene,mode:scene==='C'?'home':'trial'})
      }
    }
  }
  function route(){
    const [place,id]=location.hash.slice(1).split('/')
    scene=place==='A'?'A':'C'
    lion=Object.hasOwn(Family,id)?id:'red'
    book.dataset.scene=scene
    const title=(scene==='C'?'小院':'试养')+'旧版 / 新版'
    book.querySelector('h1').textContent=title
    document.title=title+' · 平安镇'
    $('daily').href='review.html#daily/'+lion
    for(const b of document.querySelectorAll('button[data-scene]'))b.setAttribute('aria-pressed',b.dataset.scene===scene)
    for(const b of cast.children)b.setAttribute('aria-pressed',b.dataset.lion===lion)
    display(true)
  }
  for(const info of Object.values(Family)){
    const button=document.createElement('button')
    button.dataset.lion=info.id
    const image=document.createElement('img')
    image.src=info.thumb
    image.alt=''
    button.append(image,info.name)
    button.onclick=()=>{if(info.id!==lion)location.hash=scene+'/'+info.id}
    cast.append(button)
  }
  for(const button of document.querySelectorAll('button[data-scene]'))button.onclick=()=>{
    if(button.dataset.scene!==scene)location.hash=button.dataset.scene+'/'+lion
  }
  for(const button of document.querySelectorAll('[data-view]'))button.onclick=()=>{
    if(view===button.dataset.view)return
    view=button.dataset.view
    display(false)
  }
  $('restart').onclick=()=>display(true)
  window.addEventListener('hashchange',route)
  route()
})()
