;(()=>{
 const quiet=()=>document.hidden||matchMedia('(prefers-reduced-motion: reduce)').matches||q.get('lite')==='1'
 let running,firstLetter=true
 window.stopEve=()=>{running?.();running=null}
 window.startEve=()=>{
  stopEve()
  if(quiet()||dlg.open)return
  const layer=el('div',null,'eveLayer'),skip=btn('跳过',stopEve,'eveSkip')
  layer.ariaHidden='true'
  main.append(skip)
  view.insertBefore(layer,tree)
  const stars=[]
  const finish=running=()=>{
   layer.remove();skip.remove()
   for(const node of stars)node.remove()
   document.removeEventListener('visibilitychange',finish)
   if(running===finish)running=null
  }
  document.addEventListener('visibilitychange',finish)
  function add(cls,x=0,y=0){
   const node=el('div',null,cls)
   if(x)node.style.left=x+'%'
   if(y)node.style.top=y+'%'
   layer.append(node)
   return node
  }
  add('eveVeil').animate([{opacity:1},{opacity:0}],{duration:1270,easing:'ease-out',fill:'both'})
  // 坐标以三张夜景原画为准。窗灯、檐灯、桥洞倒影各自点亮。
  const lights=[[[85,23],[5,10],[97,9]],[[5,23],[96,23],[84,27]],[[7,20],[89,66],[89,23]]][theme]
  lights.forEach(([x,y],i)=>add('eveGlow',x,y).animate(
   [{opacity:0},{opacity:.85,offset:.35},{opacity:0}],{delay:190+i*165,duration:1500,fill:'both'}))
  const gifts=tree.querySelectorAll('.unread')
  // 只用八处反光带出亮灯顺序，密集时也不逐个加滤镜。
  for(let i=0;i<gifts.length;i+=Math.ceil(gifts.length/8)){
   const gift=gifts[i],shine=el('i',null,'eveStar')
   gift.insertBefore(shine,gift.lastChild);stars.push(shine)
   shine.animate([{opacity:0},{opacity:.92,offset:.26},{opacity:0}],
    {delay:510+parseFloat(gift.style.top)*13,duration:820,fill:'both'})
  }
  if(theme===0){
   // 花窗院正面是墙，烟花只在檐下留下斜映的余光。
   add('eveReflection').animate([0,.58,.14,.68,0].map(opacity=>({opacity})),
    {delay:1170,duration:1360,fill:'both'})
  }else{
   // 一簇烟花只合成一个小图层，外圈留出细碎的金线。
   const flare=add('eveFlare',theme===1?28:43,theme===1?4.5:3.3)
   let rays=''
   for(let i=0;i<24;i++){
    const r=26+(i*7%19),angle=i*15+2*Math.sin(i)
    rays+='<path transform="rotate('+angle+')" stroke="'+(i%3?'#ffe3a5':'#ff9e77')+'" d="M0 -7 Q-1 -18 0 -'+r+'" />'
   }
   flare.innerHTML='<svg viewBox="-50 -50 100 100" fill="none" stroke-width="2.1" stroke-linecap="round" stroke-dasharray="1 5 8 3 4 3">'+rays+'</svg>'
   flare.animate([{opacity:0,transform:'scale(.12)'},{opacity:.96,transform:'scale(.65)',offset:.16},
    {opacity:.72,transform:'translateY(3%) scale(1)',offset:.49},{opacity:0,transform:'translateY(19%) scale(1.16)'}],
    {delay:1150,duration:1380,fill:'both',easing:'ease-out'})
  }
  layer.animate([{opacity:1},{opacity:1,offset:.87},{opacity:0}],2650).onfinish=()=>{
   if(running===finish)stopEve()
  }
 }
 window.revealGift=(source,dialog,unread)=>{
  if(!unread||!firstLetter||quiet())return
  const gift=dialog.querySelector('.large')
  if(!gift)return
  firstLetter=false
  source?.animate([{rotate:'0deg'},{rotate:'10deg'},{rotate:'-5deg'},{rotate:'0deg'}],480)
  gift.animate([{transform:'translateY(-12px) scale(.68) rotate(-7deg)',opacity:.55},
   {transform:'scale(1.025) rotate(3deg)',opacity:1,offset:.52},
   {transform:'scale(1) rotate(-1deg)',offset:.8},{transform:'none'}],
   {duration:450,easing:'ease-out'})
 }
})()
