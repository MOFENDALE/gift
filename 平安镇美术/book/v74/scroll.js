// The same renderer runs in a page and as a serialized function in the export worker.
function paintScroll(canvas,{design,marks,scene,page=1,pages=1}){
 const c=canvas.getContext('2d'),z=Math.min(canvas.width,canvas.height)/1000
 const W=canvas.width/z,H=canvas.height/z,X=W/2,Y=H/2,pi=Math.PI,tau=2*pi
 const n=marks.length,B=design==='B',C=design==='C',wide=W>H,boxes=[]
 if(n<1||n>25||!['A','B','C'].includes(design)||B&&!scene)throw Error('请先选择画心和一至二十五份福字')
 const surface=w=>typeof OffscreenCanvas==='undefined'?Object.assign(document.createElement('canvas'),{width:w,height:w}):new OffscreenCanvas(w,w)
 function gradient(ctx,x,y,x2,y2,...colors){
  const g=ctx.createLinearGradient(x,y,x2,y2)
  colors.forEach((s,i)=>g.addColorStop(i/(colors.length-1),s))
  return g
 }
 const gold=['#bb762d','#ffe5a0','#f2c779','#fff2bb','#d49746']
 const leaf=gradient(c,0,0,W,H,...gold),red='#982f20',wine='#641712',ink='#193f41'
 function rect(x,y,w,h,color,line=0){
  if(line){c.lineWidth=line;c.strokeStyle=color;c.strokeRect(x,y,w,h)}
  else{c.fillStyle=color;c.fillRect(x,y,w,h)}
 }
 function at(x,y,scale,angle,draw){
  c.save();c.translate(x,y);c.rotate(angle);c.scale(scale,scale);draw();c.restore()
 }
 function path(p,fill,stroke,line=1){
  if(typeof p==='string')p=new Path2D(p)
  if(fill){c.fillStyle=fill;c.fill(p)}
  if(stroke){c.lineWidth=line;c.strokeStyle=stroke;c.stroke(p)}
 }
 function disc(x,y,r,fill,stroke,line){
  const p=new Path2D()
  p.arc(x,y,r,0,tau);path(p,fill,stroke,line)
 }
 function text(str,x,y,size,color,gap=0){
  c.fillStyle=color;c.font='bold '+size+'px KaiTi,STKaiti,"Noto Serif SC",serif'
  c.textAlign='center';c.textBaseline='middle'
  if(!gap)c.fillText(str,x,y)
  else Array.from(str).forEach((s,i)=>c.fillText(s,x+(i-(str.length-1)/2)*(size+gap),y))
 }
 function seal(x,y){
  at(x,y,1,-.045,()=>{
   rect(-20,-36,40,72,B?red:'#a12921')
   rect(-18,-34,36,68,'#ffdaa0',1.8)
   text('平',0,-14,27,'#ffe5b2');text('安',0,15,27,'#ffe5b2')
  })
 }
 let seed=2027
 const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)
 function paper(){
  const colors=B?['#efd4a0','#fff4d8','#f8e8bd','#f5d7a2']:C?['#102935','#1a5057','#133942','#081e2a']:['#670e13','#b7211d','#a61916','#630e12']
  rect(0,0,W,H,gradient(c,0,0,W,H,...colors))
  // A bounded seamless tile keeps the number of draw calls independent of print resolution.
  const tile=surface(384),t=tile.getContext('2d')
  t.strokeStyle=B?'#9c673120':'#fdd98b16'
  for(let i=0;i<1900;i++){
   const x=rand()*384,y=rand()*384
   t.beginPath();t.moveTo(x,y);t.lineTo(x+rand()*22-11,y+rand()*6-3);t.stroke()
  }
  if(!B){
   t.strokeStyle='#fbd8920c';t.lineWidth=1.6
   for(let x=0;x<=384;x+=48)for(let y=0;y<=384;y+=48){
    t.beginPath();t.arc(x,y,24,0,tau);t.stroke()
   }
  }
  c.save();c.scale(.55,.55)
  rect(0,0,W/.55,H/.55,c.createPattern(tile,'repeat'));c.restore()
  for(let i=0;i<660;i++){
   const x=rand()*W,y=rand()*H,s=rand()**4*2.5+.35
   rect(x,y,s*1.5,s,B?'#a6652c58':'#ffdf8e68')
  }
 }
 function blossom(x,y,s,color){
  at(x,y,s,0,()=>{
   for(let j=0;j<5;j++){
    c.rotate(tau/5)
    path('M0 0Q-14 -12 -7 -20Q-4 -24 0 -21Q4 -24 7 -20Q14 -12 0 0',color)
   }
   disc(0,0,4.5,B?'#edaf52':wine)
  })
 }
 function frame(){
  const tone=B?'#a26a38':'#eab96b'
  for(const i of [23,30,47])rect(i,i,W-2*i,H-2*i,tone,i===30?3:1.3)
  for(const sx of [-1,1])for(const sy of [-1,1]){
   c.save();c.translate(sx<0?W:0,sy<0?H:0);c.scale(sx,sy)
   path('M47 153V95H79V111H63V63H111V79H95V47H153M39 135H55V119H39V39H119V55H135V39',null,tone,2.6)
   blossom(91,91,.55,tone);c.restore()
  }
 }
 function cloud(x,y,s,flip,tone){
  at(x,y,s,0,()=>{
   c.scale(flip,1)
   path('M0 20H108C145 20 132 -9 114 4C132 -26 75 -38 70 -8C47 -30 27 2 55 5Q61 5 62 0M34 11H102Q120 11 109 7M50 32H161M172 32H191M26 42H98',null,tone,2.2)
  })
 }
 function floralRing(x,y,r,tone){
  disc(x,y,r,null,tone,2)
  disc(x,y,r*.977,null,tone,1)
  at(x,y,r/100,0,()=>{
   const petal=new Path2D('M-6 97Q-4 92 0 90Q4 92 6 97Q0 93 -6 97')
   for(let i=0;i<48;i++){c.rotate(tau/48);path(petal,tone)}
  })
 }
 function stamp(x,y,size,dark=false){
  const bitmap=marks[boxes.length],px=Math.max(1,Math.ceil(size*z))
  const tile=surface(px),t=tile.getContext('2d')
  t.imageSmoothingQuality='high'
  t.drawImage(bitmap,0,0,px,px)
  t.globalCompositeOperation='source-in'
  t.fillStyle=dark?gradient(t,0,0,px,px,ink,'#101e20','#473021'):gradient(t,0,0,px*.56,px,...gold)
  t.fillRect(0,0,px,px)
  const l=x-size/2,top=y-size/2
  c.drawImage(tile,l,top,size,size)
  boxes.push({x:l*z,y:top*z,size:size*z})
  tile.width=tile.height=1
 }
 function grid(x,y,w,h){
  if(n===5&&!B){
   const unit=Math.min(w,h)/3
   for(const [a,b] of [[0,0],[-1,-1],[1,-1],[-1,1],[1,1]]){
    const cx=x+a*unit,cy=y+b*unit
    disc(cx,cy,unit*.51,null,'#f5b767',2)
    disc(cx,cy,unit*.486,null,'#dc893e',1)
    stamp(cx,cy,unit*.73)
   }
   return
  }
  let cols=1,pitch=0
  for(let k=1;k<=n;k++){
   const p=Math.min(w/k,h/Math.ceil(n/k))
   if(p>pitch){pitch=p;cols=k}
  }
  const rows=Math.ceil(n/cols)
  let left=n
  for(let j=0;j<rows;j++){
   const count=Math.ceil(left/(rows-j))
   left-=count
   for(let i=0;i<count;i++){
    const cx=x+pitch*(i-(count-1)/2),cy=y+pitch*(j-(rows-1)/2)
    if(B){
     const side=pitch*.88
     at(cx,cy,side/100,0,()=>{
      path('M-50 -42L-42 -50H42L50 -42V42L42 50H-42L-50 42Z',gradient(c,-50,-50,50,50,'#8f281e','#ba3c22','#8c211a'),'#c8914a',1.7)
      rect(-44,-44,88,88,'#f2b768',.6)
     })
     stamp(cx,cy,pitch*.72)
    }else{
     if(n===1)floralRing(cx,cy,pitch*.54,'#e4a654')
     else blossom(cx,cy+pitch*.434,pitch*.00145,'#df9a42')
     stamp(cx,cy,pitch*(n===1?.68:.76))
    }
   }
  }
 }
 function courtyard(){
  const h=wide?792:H*(n>10?.42:.48),w=wide?494:Math.min(640,h*.792)
  const x=wide?W*.276:X,y=wide?Y:H*.14+h/2
  at(x,y,1,0,()=>{
   const aperture=new Path2D()
   const a=w/2,b=h/2,r=Math.min(a,b)*.49
   aperture.moveTo(-a,-b+r);aperture.arcTo(-a,-b,0,-b,r)
   aperture.arcTo(a,-b,a,0,r);aperture.arcTo(a,b,0,b,r)
   aperture.arcTo(-a,b,-a,0,r);aperture.closePath()
   c.save();c.clip(aperture)
   const scale=Math.max(w/scene.width,h/scene.height),iw=scene.width*scale,ih=scene.height*scale
   c.drawImage(scene,-iw/2,-h/2-(ih-h)*.48,iw,ih)
   c.restore()
   path(aperture,null,'#732d1f',14)
   path(aperture,null,'#eac475',5)
  })
  if(!wide)for(const sign of [1,-1]){
   c.save();c.translate(x+sign*(w/4+191),y);c.scale(sign*.78,.86)
   path('M-28 210 Q95 82 10 -104 Q-30 -158 28 -208M41 43Q35 -36 92 -81M45 65L90 22',null,'#73402b',5)
   for(const [u,v,a] of [[14,-115,-1],[32,-49,.8],[58,-39,-.8],[44,85,.45],[38,105,1.1],[80,-75,.34],[18,-196,-.5]]){
    at(u,v,1,a,()=>{
     path('M0 0Q-15 -50 27 -68Q43 -25 0 0',ink)
     path('M1 -4L23 -60',null,'#c39c55',1.3)
    })
   }
   for(const [u,v] of [[9,-88],[78,33],[18,99]]){
    disc(u,v,27,gradient(c,u-24,v-22,u+18,v+22,'#ffcd58','#ef9024','#bf4116'),'#a34f19',1.5)
    blossom(u-3,v-21,.31,ink)
   }
   for(const [u,v] of [[71,-68],[27,158],[23,-179]])blossom(u,v,.47,red)
   c.restore()
  }
  if(wide)grid(W*.715,Y+12,W*.426,H*.62)
  else grid(X,(H*.904+H*.14+h)/2,804,H*.733-h)
 }
 function ram(x,y,flip){
  c.save();c.translate(x,y);c.scale(flip*.82,.82)
  const flax='#f5d08d',bronze='#bc8748'
  path('M-59 22L-68 65H-49L-48 58L-57 56L-29 27M23 22L49 64H64L63 58L55 55L44 13',bronze)
  path('M-76 -6Q-97 -6 -94 -24Q-91 -34 -80 -27Q-74 -24 -80 -19Q-84 -15 -87 -20Q-92 -12 -75 -14C-36 -54 14 1 37 -57Q74 -93 83 -53L97 -37Q96 -25 82 -25L80 -9L72 -18Q64 -6 49 15L43 60L52 62L53 69H33L25 23Q0 40 -32 24L-32 38L-52 60L-42 64L-43 70H-64L-63 56L-54 39Q-84 25 -76 -6Z',flax)
  path('M31 -57Q12 -76 15 -59Q21 -45 37 -47',flax)
  path('M32 -22 Q57 -9 68 -14L62 -2Q43 1 29 -15L7 4L12 -13L-9 -21Q18 -19 32 -22','#d04b29')
  disc(78,-45,3.7,ink)
  disc(49,-56,27,bronze,flax,2.8)
  path('M65 -37C32 -12 7 -74 50 -75C83 -73 67 -31 46 -46C34 -54 48 -69 55 -58Q59 -51 51 -53',null,ink,5)
  disc(46,2,6,bronze,ink,2.5)
  blossom(-17,3,.62,ink)
  path('M-35 7C-42 17 -64 12 -58 -3Q-50 -14 -44 -6Q-40 0 -49 2M-1 10Q12 12 19 2',null,ink,3.5)
  c.restore()
 }
 function roundel(){
  const r=wide?335:414
  const q=n-1,center=n===1?.82:n<7?.52:n<16?.51:.56
  const angle=q?pi/q:0,orb=r*.759
  const sr=Math.min(r*.196,q<2?r*.20:orb*Math.sin(angle)*.94)
  for(const f of [-1,1]){
   cloud(X+f*r*.6,Y-f*r*.91,1.32,f,'#e3b769')
   cloud(X+f*r*.71,Y-f*r*.77,.97,f,'#71ac9b')
  }
  disc(X,Y,r*1.035,'#082c34','#e1ad59',4)
  floralRing(X,Y,r,'#e0b05c')
  disc(X,Y,r*.758,null,'#9d814b',1.7)
  for(let j=0;j<32;j++){
   const a=j*pi/16
   blossom(X+r*.755*Math.cos(a),Y+r*.755*Math.sin(a),.34,'#ab884d')
  }
  disc(X,Y,r*center,gradient(c,X-r*.4,Y-r*.6,X+r*.5,Y+r*.5,'#731721','#b63220','#8c1418'),'#ffdb83',6)
  disc(X,Y,r*center*.94,null,'#efbd68',1.5)
  stamp(X,Y,r*center*1.26)
  for(let j=0;j<q;j++){
   const theta=j*2*angle+(q===1?pi/2:-pi/2),x=X+orb*Math.cos(theta),y=Y+orb*Math.sin(theta)
   disc(x,y,sr,'#f9e2b0','#c78b39',2.2)
   disc(x,y,sr*.916,null,'#b66c36',1)
   stamp(x,y,sr*1.22,true)
  }
  for(const sign of [-1,1]){
   const x=X+sign*(wide?433:296),y=H*.832
   ram(x,y,-sign)
   cloud(x+sign*88,y+60,.83,-sign,'#eab768')
   cloud(x+sign*62,y+85,.56,-sign,'#76b3a5')
  }
 }
 c.save();c.setTransform(z,0,0,z,0,0);c.lineJoin='round';c.lineCap='round'
 paper();frame()
 if(C)roundel()
 else if(B)courtyard()
 else{
  for(const sign of [-1,1]){
   cloud(X+sign*W*.225,H*.109,.82,sign,'#eab466')
   cloud(X+sign*W*.215,H*.912,.78,sign,'#eab466')
  }
  grid(X,Y+5,W*.785,H*.681)
 }
 const tx=B&&wide?W*.715:X,ty=B?H*.09:H*.102
 const title=B?'福满枝头':C?'百福团圆':'万福迎春'
 text(title,tx-15,ty,wide?62:68,B?red:leaf,17)
 seal(tx+174,ty)
 const foot=pages>1?'丁未新春  ·  '+page+' / '+pages:'平安镇  ·  丁未新春'
 text(foot,tx,H*.926,29,B?ink:'#f8d891')
 c.restore()
 return boxes
}
