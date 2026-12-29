// 每笔保留原始笔序与相对毫秒。预览、挂件与高清画从同一组点重绘。
function makeInk(){
 const black='#211514'
 function prepare(canvas){
  const c=canvas.getContext('2d')
  c.setTransform(canvas.width/1000,0,0,canvas.height/1000,0,0)
  c.clearRect(0,0,1000,1000)
  return c
 }
 function pigment(c,ink){
  if(ink.color==='black')return black
  const foil=c.createLinearGradient(0,0,350,1000)
  ;['#ffc65e','#fff3ab','#ffc362','#fff0a6','#ffcf71'].forEach((color,i)=>foil.addColorStop(i/4,color))
  return foil
 }
 function pen(c){
  let last,pressure=18,travel=0
  return (x,y,t,remaining=Infinity)=>{
   // 等比例收进笔锋安全区，保留边缘原坐标。
   x=40+.92*x;y=40+.92*y
   const prev=last||{x,y,t,r:11}
   const dx=x-prev.x,dy=y-prev.y,d=Math.hypot(dx,dy)
   if(last&&d===0)return
   const speed=d/Math.max(2,t-prev.t)
   travel+=d
   const weight=10+25/(1+speed*.47)+4*Math.abs(dy)/(d||1)
   pressure+=(weight-pressure)*Math.min(1,d/52)
   const r=Math.min(pressure,12+travel*.52,6+remaining*.66)
   if(last){
    const a=dy/d,b=-dx/d
    c.beginPath()
    c.moveTo(prev.x+a*prev.r,prev.y+b*prev.r)
    c.lineTo(x+a*r,y+b*r)
    c.lineTo(x-a*r,y-b*r)
    c.lineTo(prev.x-a*prev.r,prev.y-b*prev.r)
    c.fill()
   }
   c.beginPath()
   c.arc(x,y,r,0,Math.PI*2)
   c.fill()
   last={x,y,t,r}
  }
 }
 function paint(c,strokes,color){
  c.fillStyle=color
  for(const s of strokes){
   const append=pen(c)
   // 末段按实际行程收锋，短点保留形状。
   let k=s.length-3,left=0
   for(;k>=3&&left<55;k-=3)left+=Math.hypot(s[k]-s[k-3],s[k+1]-s[k-2])
   for(let i=0;i<s.length;i+=3){
    if(i>k)left-=Math.hypot(s[i]-s[i-3],s[i+1]-s[i-2])
    append(s[i],s[i+1],s[i+2],i<=k?Infinity:Math.max(0,left))
   }
  }
 }
 function draw(canvas,ink,color){
  const c=prepare(canvas)
  paint(c,ink.strokes,color||pigment(c,ink))
  return canvas
 }
 // 独立描写的示范中心线，只用在描红、现成福和明确标注的样例。
 function sample(i=0){
  const paths=[
   [165,98,220,122,263,160,255,189],
   [79,303,128,311,290,263,324,280,285,354,202,465,111,550,54,593],
   [228,457,238,511,232,750,224,872,213,932],
   [252,484,308,502,359,558,362,584],
   [387,180,455,184,725,129,835,113,906,135,874,146],
   [457,294,475,321,493,470,494,486],
   [473,312,761,260,809,279,800,316,769,430],
   [488,454,627,431,748,414,808,432],
   [393,557,411,592,423,828,432,894],
   [415,593,715,541,854,534,897,569,877,812,853,902,813,860],
   [633,574,639,622,629,837],
   [435,720,701,684,789,688],
   [432,861,645,831,807,827,856,847]
  ]
  const v=(a)=>i?Math.sin(i*7.41+a*8.7):0
  const strokes=paths.map((path,j)=>{
   const s=[]
   let t=0
   for(let n=0;n<path.length;n+=2){
    const X=path[n],Y=path[n+1]
    const x=X+v(1)*.09*(500-Y)+v(2+j)*13+v(j+n)*7
    const y=Y+v(4)*.06*(X-500)+v(8+j)*14+v(j-n)*9
    if(n===0)s.push(Math.round(x),Math.round(y),0)
    else{
     const a=s.at(-3),b=s.at(-2),d=Math.hypot(x-a,y-b)
     const count=Math.ceil(d/16)
     for(let k=1;k<=count;k++){
      const f=k/count
      t+=d/count*(.73+.38*Math.cos(f*5+i+j)+.35*v(11))
      s.push(Math.round(a+(x-a)*f),Math.round(b+(y-b)*f),Math.round(t))
     }
    }
   }
   return s
  })
  return {v:1,color:i%4===3?'black':'gold',preset:true,strokes}
 }
 function charm(canvas,ink){
  const c=prepare(canvas)
  c.save()
  c.scale(1,2/3)
  const gradient=(x,y,x2,y2,...colors)=>{
   const g=c.createLinearGradient(x,y,x2,y2)
   colors.forEach((p,i)=>g.addColorStop(i/(colors.length-1),p))
   return g
  }
  const metal=gradient(0,200,1000,1100,'#8f4513','#f9b841','#fff5b2','#bd691a','#ffdf77','#824821')
  const silk=gradient(365,0,635,0,'#6c090d','#e43519','#f66425','#be1015','#790615')
  function line(d,color,width){
   c.lineWidth=width;c.strokeStyle=color;c.stroke(new Path2D(d))
  }
  function bead(x,y,r,jade=false){
   const g=c.createRadialGradient(x-r*.35,y-r*.43,2,x,y,r)
   ;(jade?['#c3ffde','#4ba284','#16614e','#052e2d']:['#fffbe2','#ffd16a','#bc6516','#743817']).forEach((p,i)=>g.addColorStop(i/3,p))
   c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fillStyle=g;c.fill()
  }
  c.lineJoin=c.lineCap='round'
  const cord='M492 211 Q462 95 467 40 C469 6 531 6 533 40 Q534 97 508 211'
  line(cord,'#731307',27);line(cord,'#f44819',15);line(cord,'#ffb849',4)
  for(let side of [-1,1]){
   c.save();c.translate(500,145);c.scale(side,1)
   const knot='M-34 46 C77 -46 135 30 71 42 Q25 47 -4 4'
   line(knot,'#780d0a',31);line(knot,'#eb3219',19);line(knot,'#ffab4c',4)
   c.restore()
  }
  bead(500,117,34)
  bead(500,173,45,true)
  line('M500 1093L500 1264',silk,34)
  c.fillStyle=silk
  c.fill(new Path2D('M463 1231Q459 1334 388 1467Q499 1506 612 1467Q540 1335 537 1231Z'))
  for(let i=-9;i<=9;i++){
   line('M'+(500+i*3.8)+' 1250Q'+(500+i*5)+' 1379 '+(500+i*11.7)+' '+(1491-i*i*.31),i%2?'#ffa44677':'#75050977',5)
  }
  bead(500,1175,47,true)
  bead(500,1232,44)
  line('M454 1260Q500 1276 546 1260','#ffd072',14)
  if(ink.frame){
   const ring=ink.frame===1
   c.translate(500,658)
   if(ring){
    const jade=gradient(-360,-410,275,422,'#0e3e35','#85bea1','#164f49','#092c2f')
    const disc=(r,fill,stroke,w)=>{
     c.beginPath();c.arc(0,0,r,0,2*Math.PI);c.fillStyle=fill;c.fill()
     c.strokeStyle=stroke;c.lineWidth=w;c.stroke()
    }
    disc(465,jade,metal,23)
    for(let j=0;j<24;j++){
     c.rotate(Math.PI/12)
     line('M-49 -417Q-8 -465 0 -412Q3 -391 24 -405Q43 -431 21 -427','#f3d698',6)
     if(j%6===5)bead(0,-420,28)
    }
    disc(369,gradient(-300,-320,300,300,'#931515','#cd321e','#85151a'),metal,16)
   }else{
    c.save();c.rotate(Math.PI/4)
    c.fillStyle=gradient(-330,-300,330,280,'#a80e14','#e63c24','#990811')
    c.fillRect(-334,-334,668,668);c.strokeStyle=metal;c.lineWidth=16;c.strokeRect(-334,-334,668,668)
    for(let j=0;j<4;j++){
     c.rotate(Math.PI/2)
     line('M-294 -152V-207H-251V-175H-273V-273H-175V-251H-207V-294H-152',metal,9)
     bead(-281,-281,21,true)
    }
    c.restore()
   }
   // 正向缩放整个书写方框，最靠边的笔画也留在内圈内。
   const size=ring?502:452
   c.translate(-size/2,-size/2);c.scale(size/1000,size/1000)
   paint(c,ink.strokes,pigment(c,ink));c.restore()
   return canvas
  }
  // 硬胎海棠形金边，留出完整的正向书写面。
  const shape=new Path2D('M176 231L385 231Q500 137 615 231H824Q830 323 940 341V973Q833 997 824 1084H615Q500 1171 385 1084H176Q165 993 60 973V341Q164 320 176 231Z')
  function plaque(size,offset,fill,stroke,w){
   c.save()
   c.translate(500,658+offset);c.scale(size,size);c.translate(-500,-658)
   c.fillStyle=fill;c.fill(shape)
   c.lineWidth=w;c.strokeStyle=stroke;c.stroke(shape);c.restore()
  }
  plaque(1,18,'#671314','#47170c',26)
  plaque(1,0,metal,'#8b3d14',10)
  plaque(.955,0,gradient(100,200,850,1100,'#a5080a','#dd2619','#bd1512','#950911'),'#7c2713',6)
  plaque(.905,0,'transparent','#f3b643',5)
  for(const sx of [-1,1])for(const sy of [-1,1]){
   c.save();c.translate(500,658);c.scale(sx,sy)
   line('M-369 -164V-237Q-368 -291 -326 -291C-260 -293 -300 -220 -325 -257M-280 -340Q-219 -347 -169 -340','#ffc650',5)
   line('M-342 -309Q-306 -317 -279 -349Q-281 -305 -342 -309','#ffc650',6)
   bead(-361,-282,13)
   c.restore()
  }
  for(let i=0;i<52;i++){
   c.fillStyle=i%2?'#ffd88155':'#ffd78133'
   c.fillRect(187+(237*i%620),342+(83*i%642),4+i%7,3+i%3)
  }
  c.translate(98,256);c.scale(.804,.804)
  paint(c,ink.strokes,pigment(c,ink))
  c.restore()
  return canvas
 }
 function editor(initialInk){
  const element=document.createElement('section')
  element.className='ink-editor'
  element.innerHTML='<div class="ink-paper"><canvas class="ink-guide" hidden aria-hidden="true"></canvas><canvas class="ink-pad" aria-label="写下你的福"></canvas><canvas class="ink-live" aria-hidden="true"></canvas></div><div class="ink-tools"><button type="button">金字</button><button type="button">黑墨</button><button type="button">描红</button><button type="button">撤销</button><button type="button">重写</button><button type="button">现成福</button></div>'
  const [guide,pad,live]=element.querySelectorAll('canvas')
  for(const a of [guide,pad,live])a.width=a.height=768
  const [yellow,inkBlack,trace,undo,reset,preset]=element.querySelectorAll('button')
  let ink=initialInk?JSON.parse(JSON.stringify(initialInk)):{v:1,color:'gold',strokes:[]}
  let active,restore
  function buttons(){
   yellow.ariaPressed=ink.color==='gold'
   inkBlack.ariaPressed=ink.color==='black'
   trace.ariaPressed=!guide.hidden
   undo.disabled=!ink.strokes.length&&!restore
   reset.disabled=!ink.strokes.length
   preset.ariaPressed=!!ink.preset
  }
  function refresh(){
   draw(pad,ink);buttons()
  }
  for(const button of [yellow,inkBlack])button.onclick=()=>{
   if(active)return
   ink.color=button===yellow?'gold':'black';refresh()
  }
  trace.onclick=()=>{
   guide.hidden=!guide.hidden
   if(!guide.hidden)draw(guide,sample(),'#ffe5aa')
   buttons()
  }
  undo.onclick=()=>{
   if(active)return
   if((ink.preset||!ink.strokes.length)&&restore){ink=restore;restore=null}
   else if(ink.preset){delete ink.preset;ink.strokes=[]}
   else ink.strokes.pop()
   refresh()
  }
  reset.onclick=()=>{
   if(active)return
   restore=ink
   ink={v:1,color:ink.color,strokes:[]};refresh()
  }
  preset.onclick=()=>{
   if(active)return
   if(ink.preset){undo.click();return}
   restore=ink;ink={...sample(),color:ink.color};refresh()
  }
  function point(e){
   const {rect,start,s,append}=active
   const clamp=n=>Math.round(Math.max(0,Math.min(1000,n)))
   const x=clamp((e.clientX-rect.left)/rect.width*1000)
   const y=clamp((e.clientY-rect.top)/rect.height*1000)
   if(s.at(-3)===x&&s.at(-2)===y)return
   const t=Math.max(s.at(-1)||0,Math.round(e.timeStamp-start))
   s.push(x,y,t)
   append(x,y,t)
  }
  pad.onpointerdown=e=>{
   if(active||e.button!==0)return
   e.preventDefault()
   pad.setPointerCapture(e.pointerId)
   if(ink.preset){
    ink=restore||{v:1,color:ink.color,strokes:[]}
    restore=null;refresh()
   }
   const c=prepare(live)
   c.fillStyle=pigment(c,ink)
   active={id:e.pointerId,start:e.timeStamp,rect:pad.getBoundingClientRect(),s:[],append:pen(c)}
   point(e)
  }
  pad.onpointermove=e=>{
   if(e.pointerId!==active?.id)return
   for(const p of e.getCoalescedEvents?.()||[])point(p)
   point(e)
  }
  pad.onpointerup=pad.onpointercancel=pad.onlostpointercapture=e=>{
   if(e.pointerId!==active?.id)return
   if(e.type==='pointerup')point(e)
   ink.strokes.push(active.s)
   const c=pad.getContext('2d')
   paint(c,[active.s],pigment(c,ink))
   prepare(live)
   active=null;buttons()
   element.dispatchEvent(new Event('change',{bubbles:true}))
  }
  pad.oncontextmenu=e=>e.preventDefault()
  refresh()
  return {element,value:()=>ink.strokes.length?JSON.parse(JSON.stringify(ink)):null}
 }
 return {editor,draw,charm,sample}
}
globalThis.Ink=makeInk()
