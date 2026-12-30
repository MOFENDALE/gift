const paint=require('./paint')
// 微信 Canvas 2D 直接重描中心线，避免转成位图缩放与重复申请画布。
module.exports=function compose(c,marks,design,page,pages,scene){
 const W=1000,H=4000/3,X=W/2,Y=H/2,z=1.536,pi=Math.PI,tau=2*pi
 const n=marks.length,B=design==='B',C=design==='C',boxes=[]
 if(n>25||B&&!scene)throw Error('画稿未就绪')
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
 function path(draw,fill,stroke,line=1){
  c.beginPath();draw()
  if(fill){c.fillStyle=fill;c.fill()}
  if(stroke){c.lineWidth=line;c.strokeStyle=stroke;c.stroke()}
 }
 function disc(x,y,r,fill,stroke,line){
  path(()=>c.arc(x,y,r,0,tau),fill,stroke,line)
 }
 function text(str,x,y,size,color,gap=0){
  c.fillStyle=color;c.font='bold '+size+'px KaiTi,serif'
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
  c.lineWidth=.7;c.strokeStyle=B?'rgba(142,88,36,.16)':'rgba(252,214,145,.12)'
  c.beginPath()
  for(let j=0;j<680;j++){
   if(j&&j%64===0){c.stroke();c.beginPath()}
   const x=rand()*W,y=rand()*H
   c.moveTo(x,y);c.lineTo(x+rand()*17-7,y+rand()*4-2)
  }
  c.stroke()
  if(!B){
   // 按行织边，避免将千余个相交圆送入一次路径栅格化。
   c.strokeStyle='rgba(255,210,120,.056)'
   for(let y=0;y<H+36;y+=36){
    c.beginPath()
    for(let x=0;x<W+36;x+=36){
     if(x>130&&x<W-130&&y>175&&y<H-175)continue
     c.moveTo(x+25,y);c.arc(x,y,25,0,tau)
    }
    c.stroke()
   }
  }
  for(let j=0;j<340;j++){
   const size=rand()**5*2.6+.4
   rect(rand()*W,rand()*H,size*1.4,size,B?'rgba(140,63,20,.26)':'rgba(249,215,144,.32)')
  }
 }
 function blossom(x,y,s,color){
  at(x,y,s,0,()=>{
   for(let j=0;j<5;j++){
    c.rotate(tau/5)
    path(()=>{c.moveTo(0,0);c.quadraticCurveTo(-14,-12,-7,-20);c.quadraticCurveTo(-4,-24,0,-21);c.quadraticCurveTo(4,-24,7,-20);c.quadraticCurveTo(14,-12,0,0)},color)
   }
   disc(0,0,4.5,B?'#edaf52':wine)
  })
 }
 function frame(){
  const tone=B?'#a26a38':'#eab96b'
  for(const i of [23,30,47])rect(i,i,W-2*i,H-2*i,tone,i===30?3:1.3)
  for(const sx of [-1,1])for(const sy of [-1,1]){
   c.save();c.translate(sx<0?W:0,sy<0?H:0);c.scale(sx,sy)
   path(()=>{c.moveTo(47,153);c.lineTo(47,95);c.lineTo(79,95);c.lineTo(79,111);c.lineTo(63,111);c.lineTo(63,63);c.lineTo(111,63);c.lineTo(111,79);c.lineTo(95,79);c.lineTo(95,47);c.lineTo(153,47);c.moveTo(39,135);c.lineTo(55,135);c.lineTo(55,119);c.lineTo(39,119);c.lineTo(39,39);c.lineTo(119,39);c.lineTo(119,55);c.lineTo(135,55);c.lineTo(135,39)},null,tone,2.6)
   blossom(91,91,.55,tone);c.restore()
  }
 }
 function cloud(x,y,s,flip,tone){
  at(x,y,s,0,()=>{
   c.scale(flip,1)
   path(()=>{c.moveTo(0,20);c.lineTo(108,20);c.bezierCurveTo(145,20,132,-9,114,4);c.bezierCurveTo(132,-26,75,-38,70,-8);c.bezierCurveTo(47,-30,27,2,55,5);c.quadraticCurveTo(61,5,62,0);c.moveTo(34,11);c.lineTo(102,11);c.quadraticCurveTo(120,11,109,7);c.moveTo(50,32);c.lineTo(161,32);c.moveTo(172,32);c.lineTo(191,32);c.moveTo(26,42);c.lineTo(98,42)},null,tone,2.2)
  })
 }
 function floralRing(x,y,r,tone){
  disc(x,y,r,null,tone,2)
  disc(x,y,r*.977,null,tone,1)
  at(x,y,r/100,0,()=>{
   const petal=()=>{c.moveTo(-6,97);c.quadraticCurveTo(-4,94,0,93);c.quadraticCurveTo(4,94,6,97);c.quadraticCurveTo(0,94,-6,97)}
   for(let i=0;i<48;i++){c.rotate(tau/48);path(petal,tone)}
  })
 }
 function stamp(x,y,size,dark=false){
  const mark=marks[boxes.length]
  const l=x-size/2,top=y-size/2,box={x:l,y:top,size}
  // 只接受私藏画稿单独传入的题款，绝不从记录的署名或留言自行取值。
  const name=typeof mark.signature==='string'?mark.signature.trim():''
  const font=Math.min(30,size*.228)
  const gap=name?font*1.24:0
  paint.draw(c,dark?{...mark,black:true}:mark,l+gap/2,top,size-gap,!dark)
  if(name){
   const chars=Array.from(name),limit=Math.floor(size*.94/font)
   const str=chars.length>limit?chars.slice(0,limit-1).join('')+'…':name
   const width=Array.from(str).length*font,cy=top+size-font*.5
   text(str,x,cy,font,dark?red:'#ffedbb')
   box.signature={x:x-width/2,y:cy-font/2,width,height:font}
  }
  boxes.push(box)
 }
 function grid(x,y,w,h){
  if(n===5&&!B){
   const unit=Math.min(w,h)/3
   for(const [a,b] of [[0,0],[-1,-1],[1,-1],[-1,1],[1,1]]){
    const cx=x+a*unit,cy=y+b*unit
    disc(cx,cy,unit*.51,null,'#f5b767',2)
    disc(cx,cy,unit*.486,null,'#dc893e',1)
    stamp(cx,cy,unit*.675)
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
      path(()=>{c.moveTo(-50,-42);c.lineTo(-42,-50);c.lineTo(42,-50);c.lineTo(50,-42);c.lineTo(50,42);c.lineTo(42,50);c.lineTo(-42,50);c.lineTo(-50,42);c.closePath()},gradient(c,-50,-50,50,50,'#8f281e','#ba3c22','#8c211a'),'#c8914a',1.7)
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
  const h=H*(n>10?.41:.47),w=h*.792,x=X,y=H*.14+h/2
  at(x,y,1,0,()=>{
   const a=w/2,b=h/2,r=a*.49
   const aperture=()=>{
    c.moveTo(-a,-b+r);c.arcTo(-a,-b,0,-b,r);c.arcTo(a,-b,a,0,r)
    c.arcTo(a,b,0,b,r);c.arcTo(-a,b,-a,0,r);c.closePath()
   }
   c.save();c.beginPath();aperture();c.clip()
   const scale=Math.max(w/scene.width,h/scene.height),iw=scene.width*scale,ih=scene.height*scale
   c.drawImage(scene,-iw/2,-h/2-(ih-h)*.48,iw,ih)
   c.restore()
   path(aperture,null,'#732d1f',14);path(aperture,null,'#eac475',5)
  })
  for(const sign of [1,-1]){
   c.save();c.translate(x+sign*(w/4+191),y);c.scale(sign*.78,.86)
   path(()=>{c.moveTo(-28,210);c.quadraticCurveTo(95,82,10,-104);c.quadraticCurveTo(-30,-158,28,-208);c.moveTo(41,43);c.quadraticCurveTo(35,-36,92,-81);c.moveTo(45,65);c.lineTo(90,22)},null,'#73402b',5)
   for(const [u,v,a] of [[14,-115,-1],[32,-49,.8],[58,-39,-.8],[44,85,.45],[38,105,1.1],[80,-75,.34],[18,-196,-.5]]){
    at(u,v,1,a,()=>{
     path(()=>{c.moveTo(0,0);c.quadraticCurveTo(-15,-50,27,-68);c.quadraticCurveTo(43,-25,0,0)},ink)
     path(()=>{c.moveTo(1,-4);c.lineTo(23,-60)},null,'#c39c55',1.3)
    })
   }
   for(const [u,v] of [[9,-88],[78,33],[18,99]]){
    disc(u,v,27,gradient(c,u-24,v-22,u+18,v+22,'#ffcd58','#ef9024','#bf4116'),'#a34f19',1.5)
    blossom(u-3,v-21,.31,ink)
   }
   for(const [u,v] of [[71,-68],[27,158],[23,-179]])blossom(u,v,.47,red)
   c.restore()
  }
  grid(X,(H*.904+H*.14+h)/2,804,H*.733-h)
 }
 function ram(x,y,flip){
  c.save();c.translate(x,y);c.scale(flip*.82,.82)
  const flax='#f5d08d',bronze='#bc8748'
  path(()=>{c.moveTo(-59,22);c.lineTo(-68,65);c.lineTo(-49,65);c.lineTo(-48,58);c.lineTo(-57,56);c.lineTo(-29,27);c.moveTo(23,22);c.lineTo(49,64);c.lineTo(64,64);c.lineTo(63,58);c.lineTo(55,55);c.lineTo(44,13)},bronze)
  path(()=>{c.moveTo(-76,-6);c.quadraticCurveTo(-97,-6,-94,-24);c.quadraticCurveTo(-91,-34,-80,-27);c.quadraticCurveTo(-74,-24,-80,-19);c.quadraticCurveTo(-84,-15,-87,-20);c.quadraticCurveTo(-92,-12,-75,-14);c.bezierCurveTo(-36,-54,14,1,37,-57);c.quadraticCurveTo(74,-93,83,-53);c.lineTo(97,-37);c.quadraticCurveTo(96,-25,82,-25);c.lineTo(80,-9);c.lineTo(72,-18);c.quadraticCurveTo(64,-6,49,15);c.lineTo(43,60);c.lineTo(52,62);c.lineTo(53,69);c.lineTo(33,69);c.lineTo(25,23);c.quadraticCurveTo(0,40,-32,24);c.lineTo(-32,38);c.lineTo(-52,60);c.lineTo(-42,64);c.lineTo(-43,70);c.lineTo(-64,70);c.lineTo(-63,56);c.lineTo(-54,39);c.quadraticCurveTo(-84,25,-76,-6);c.closePath()},flax)
  path(()=>{c.moveTo(31,-57);c.quadraticCurveTo(12,-76,15,-59);c.quadraticCurveTo(21,-45,37,-47)},flax)
  path(()=>{c.moveTo(32,-22);c.quadraticCurveTo(57,-9,68,-14);c.lineTo(62,-2);c.quadraticCurveTo(43,1,29,-15);c.lineTo(7,4);c.lineTo(12,-13);c.lineTo(-9,-21);c.quadraticCurveTo(18,-19,32,-22)},'#d04b29')
  disc(78,-45,3.7,ink)
  disc(49,-56,27,bronze,flax,2.8)
  path(()=>{c.moveTo(65,-37);c.bezierCurveTo(32,-12,7,-74,50,-75);c.bezierCurveTo(83,-73,67,-31,46,-46);c.bezierCurveTo(34,-54,48,-69,55,-58);c.quadraticCurveTo(59,-51,51,-53)},null,ink,5)
  disc(46,2,6,bronze,ink,2.5)
  blossom(-17,3,.62,ink)
  path(()=>{c.moveTo(-35,7);c.bezierCurveTo(-42,17,-64,12,-58,-3);c.quadraticCurveTo(-50,-14,-44,-6);c.quadraticCurveTo(-40,0,-49,2);c.moveTo(-1,10);c.quadraticCurveTo(12,12,19,2)},null,ink,3.5)
  c.restore()
 }
 function sprig(x,y,angle,size){
  at(x,y,size,angle,()=>{
   path(()=>{
    c.moveTo(-68,4);c.quadraticCurveTo(-21,-21,8,-2);c.quadraticCurveTo(38,14,68,4)
    c.moveTo(7,-2);c.quadraticCurveTo(27,-18,46,-24)
    c.moveTo(-13,-10);c.quadraticCurveTo(-22,10,-44,14)
   },null,'#ce974d',2.2)
   for(const [u,v,a] of [[-34,-11,.4],[-28,8,.9],[20,4,.3],[51,7,-.6],[21,-12,-.9]]){
    at(u,v,1,a,()=>path(()=>{c.moveTo(0,0);c.quadraticCurveTo(-8,-9,-24,-6);c.quadraticCurveTo(-16,5,0,0)},'#90b39a'))
   }
   blossom(0,-6,.89,'#e9ac54');blossom(40,-22,.58,'#ffdf97')
   disc(-45,14,7,'#e85b35','#ffce7c',1.5)
  })
 }
 function roundel(){
  const r=414
  const pair=n===2,q=pair?0:n-1,center=n<=2?.837:n<=10?.483:n<16?.51:.56
  const angle=q?pi/q:0,orb=n<=10?300:r*.759
  const sr=Math.min(n<=10?84:76,orb*Math.sin(angle)*.94)
  for(const f of [-1,1]){
   cloud(X+f*r*.6,Y-f*r*.91,.98,f,'#e3b769')
   cloud(X+f*r*.71,Y-f*r*.77,.74,f,'#71ac9b')
  }
  disc(X,Y,r*1.035,'#082c34','#e1ad59',4)
  floralRing(X,Y,r,'#e0b05c')
  if(q){
   disc(X,Y,orb,null,'#9d814b',1.7)
   for(let j=0;j<q;j++){
    const a=(j*2+1)*angle-pi/2,x=X+orb*Math.cos(a),y=Y+orb*Math.sin(a)
    if(q<=7)sprig(x,y,a+pi/2,Math.min(1.4,(orb*Math.sin(angle)-sr)/72))
    else if(q<=15)blossom(x,y,.43,'#dfaa56')
   }
  }
  disc(X,Y,r*center,gradient(c,X-r*.4,Y-r*.6,X+r*.5,Y+r*.5,'#731721','#b63220','#8c1418'),'#ffdb83',6)
  disc(X,Y,r*center*.94,null,'#efbd68',1.5)
  if(n<=2){
   for(const sign of [-1,1])sprig(X,Y+sign*(pair?226:273),sign===1?pi:0,pair?1.62:1.22)
  }
  if(pair){
   for(const side of [-1,1])stamp(X+side*145,Y,265)
   blossom(X,Y,.55,'#f3c276')
  }else stamp(X,Y,r*center*(n===1?1.22:1.31))
  for(let j=0;j<q;j++){
   const theta=j*2*angle-pi/2,x=X+orb*Math.cos(theta),y=Y+orb*Math.sin(theta)
   disc(x,y,sr,'#f9e2b0','#c78b39',2.2)
   disc(x,y,sr*.916,null,'#b66c36',1)
   stamp(x,y,sr*1.265,true)
  }
  for(const sign of [-1,1]){
   const x=X+sign*(296),y=H*.832
   ram(x,y,-sign)
   cloud(x+sign*88,y+60,.83,-sign,'#eab768')
   cloud(x+sign*62,y+85,.56,-sign,'#76b3a5')
  }
 }
 c.save();c.setTransform(z,0,0,z,0,0);c.lineJoin='round';c.lineCap='round'
 paper();frame()
 if(!n){
  floralRing(X,Y,285,B?red:'#f0c77e')
  text('一字即可成画',X,Y,48,B?red:leaf,8)
 }else if(C)roundel()
 else if(B)courtyard()
 else{
  for(const sign of [-1,1]){
   cloud(X+sign*W*.225,H*.109,.82,sign,'#eab466')
   cloud(X+sign*W*.215,H*.912,.78,sign,'#eab466')
  }
  grid(X,Y+5,W*.785,H*.681)
 }
 const ty=B?H*.09:H*.102
 text(B?'福满枝头':C?'全家福':'万福迎春',X-15,ty,68,B?red:leaf,17)
 seal(X+(C?144:174),ty)
 if(C)text('今年的全家福，每个人亲手写一个福',X,207,23,'#e4c58b',4)
 const foot='平安镇  ·  二〇二七丁未年'+(pages>1?'   '+page+' / '+pages:'')
 text(foot,X,H*.926,pages>1?24:26,B?ink:'#f8d891')
 c.restore()
 return boxes
}
