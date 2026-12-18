// 雪里灯市 · 数绘底稿；双倍采样落笔。
const {createCanvas,Path2D}=require('@napi-rs/canvas');
const fs=require('node:fs'),path=require('node:path');
const out=process.argv[2]||__dirname;
const S=2,pi=Math.PI,{sin,cos,abs,pow}=Math;
let c,seed=883;
const rnd=()=>(seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296;
const r=(a,b)=>a+rnd()*(b-a),pick=a=>a[Math.floor(rnd()*a.length)];
function paper(w,h){c=createCanvas(w*S,h*S).getContext('2d');c.scale(S,S);c.lineJoin=c.lineCap='round'}
function shade(g,cs){cs.forEach((col,i)=>g.addColorStop(i/(cs.length-1),col));return g}
const wash=(y,Y,...a)=>shade(c.createLinearGradient(0,y,0,Y),a);
function box(x,y,w,h,col){c.fillStyle=col;c.fillRect(x,y,w,h)}
function oval(x,y,w,h,col,a=0){c.beginPath();c.ellipse(x,y,w,h,a,0,2*pi);c.fillStyle=col;c.fill()}
function glow(x,y,w,h,col,mid){c.save();c.translate(x,y);c.scale(w,h);
  oval(0,0,1,1,shade(c.createRadialGradient(0,0,0,0,0,1),[col,mid||col.slice(0,7)+'22',col.slice(0,7)+'00']));c.restore()}
function ink(d,f,s,w=1){let p=typeof d==='string'?new Path2D(d):d;
  if(f){c.fillStyle=f;c.fill(p)}if(s){c.lineWidth=w;c.strokeStyle=s;c.stroke(p)}return p}
const line=(d,s,w)=>ink(d,null,s,w);
function poly(a,f,s,w){let p=new Path2D();p.moveTo(a[0],a[1]);for(let i=2;i<a.length;i+=2)p.lineTo(a[i],a[i+1]);return ink(p,f,s,w)}
const dash=(x,y,a,b,col,w)=>poly([x,y,a,b],null,col,w);
function local(x,y,k,fn,angle=0){c.save();c.translate(x,y);c.rotate(angle);c.scale(k,k);fn();c.restore()}
function scumble(x,y,w,h,col,n=18){for(let i=0;i<n;i++){
  let t=r(-1,1),a=x+w*(1-t*t)*r(-1,1);oval(a,y+t*h,r(.06,.5)*w,r(.02,.25)*h,col,r(-.06,.04))}}
function finish(name){
  // Let the paint break at the fibres without blurring the fine ink.
  let {width:w,height:h}=c.canvas,src=c.getImageData(0,0,w,h),b=src.data;
  let map=Float32Array.from({length:65536},()=>rnd()-.5);
  function grain(x,y){let a=x|0,d=y|0,i=(a+257*d)&65535;x-=a;y-=d;
    return (map[i]*(1-x)+map[(i+1)&65535]*x)*(1-y)+(map[(i+257)&65535]*(1-x)+map[(i+258)&65535]*x)*y}
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    let i=(x+y*w)*4;if(!b[i+3])continue;
    let n=grain(x/9,y/11)*9+grain(x/51,y/56)*10+(rnd()+rnd()-1)*22+grain(x/2.7,y/2.3)*12;
    for(let j=0;j<3;j++)b[i+j]+=n;
  }
  let a=b.slice();const off=(u,v)=>Math.round(grain(u/14,v/14)*2.5+grain(u/5,v/5)*1.6+r(-.84,.84));
  for(let y=5;y<h-5;y++)for(let x=5;x<w-5;x++){
    let i=4*(x+y*w),j=i+4*(off(x,y)+w*off(y,x));if(a[i+3]||a[j+3])b.set(a.subarray(j,j+4),i);
  }
  c.resetTransform();c.putImageData(src,0,0);let v=createCanvas(w/S,h/S);v.getContext('2d').drawImage(c.canvas,0,0,w/S,h/S);
  fs.writeFileSync(path.join(out,name+'.webp'),v.toBuffer('image/webp',94));console.log(name);
}
const dark='#19243b',snow='#c4dde5';
function lantern(x,y,k){local(x,y,k,()=>{
  glow(0,0,158,154,'#ff7b1db5','#ff8b392a');
  for(let i=-6;i<=6;i++)dash(i,48,i+r(-3,2),r(90,103),pick(['#ae2534','#ed4a28','#ffb144']),1.8);
  oval(0,57,9,9,'#ffb83d');oval(0,52,5,3,'#ffe5a1');
  for(let j of [-1,1]){box(-23,j*43-6,46,12,'#763637');box(-19,j*43-3,36,4,'#ffb440')}
  oval(0,0,53,44,shade(c.createRadialGradient(-4,2,3,-3,0,55),['#fff6ae','#ffcc4d','#ff722a','#ed371e','#9d2027']));
  for(let i=-3;i<=3;i++)line(`M${i*6} -41 Q${i*27} 0 ${i*6} 41`,'#8a2b247c',1.6);
  for(let s of [-1,1]){line(`M-34 ${s*33} Q0 ${s*46} 34 ${s*33}`,'#ffd470',2.5);
    for(let i=-5;i<=5;i++)oval(i*6,s*(34-i*i*.27),1.5,1.7,'#ffe99b')}
  ink('M0 -22 Q4 -9 18 0 Q5 8 0 22 Q-7 7 -18 0 Q-5 -10 0 -22Z','#ffdb60','#dc601c',2);
  for(let i=0;i<5;i++)oval(sin(i*1.257)*5,cos(i*1.257)*5,3.3,4.2,'#ec6426',-i*1.257);
  oval(0,0,3,3,'#fff9b1');glow(-4,5,45,35,'#ffeb8777');
})}
function pine(x,y,h,col){dash(x,y,x,y-h,col,1.6);for(let u=0;u<18;u++){
  let t=r(.04,1);dash(x,y-h+t*h*.8,x+r(-1,1)*t*h*.33,y-h+t*h,col,h*.06)}}
function sky(){
  box(0,0,1080,990,wash(0,930,'#0e213e','#19385e','#315985','#6289a1','#ffa767'));
  glow(702,735,520,420,'#ffbb7980','#f2bea22f');
  for(let i=0;i<250;i++)scumble(r(-60,1150),r(30,770),r(22,200),r(5,45),pick(['#b1e7ea06','#2028590a','#dbb2ca08']));
  for(let i=0;i<180;i++){
    let x=r(0,1080),y=r(0,642),w=pow(rnd(),3)*2+.35;oval(x,y,w,w,'#ffebcbbd');if(w>2)glow(x,y,13,13,'#ffe8a8a8')}
  for(let [x,y,k] of [[70,432,1.2],[895,510,-1],[410,615,.65]])local(x,y,1,()=>{
    c.scale(k,abs(k));
    ink('M-220 89 Q-140 68 -51 56 Q-28 11 33 25 C61 -10 100 -5 119 11 Q135 28 157 18 Q201 -1 258 60 L476 68 L276 78 L-190 102',wash(0,95,'#c9e7ef24','#ebd9d100'));
    line('M-13 24 Q20 23 42 13 Q95 -8 119 12 M164 17 Q210 3 248 50 L267 58 L349 62','#f0dac62f',2);
    for(let j=0;j<36;j++)scumble(r(0,273),r(43,79),r(28,103),r(2,7),'#ffe4be09');
  });
  for(let j=0;j<3;j++){
    let a=[-40,939];for(let x=-40;x<1140;x+=7){let y=604+69*j+77*sin(x/204+j*.4-.8)+29*sin(x/65+j)+8*cos(x/18+j)+r(-5,5);
      a.push(x,y);if(j===2)pine(x,y,r(13,52),'#315374')}
    poly(a.concat(1140,940),wash(566+j*66,846+j*33,['#4b7393','#375979','#294365'][j],'#b7bec4'));
    for(let i=0;i<72;i++)scumble(r(-10,1110),r(725+j*37,805+j*43),r(23,140),r(4,20),'#e7e3d90d');
  }
}
function roof(x,y,w,h){local(x,y,1,()=>{
  const e=t=>h*(1-.23*t*t-.37*pow(abs(t),12)),top=t=>h*(.065-.1*t*t);
  let a=[],b=[],lip=[];for(let i=-40;i<=40;i++){let t=i/40;a.push(t*w,e(t));b.unshift(t*w*.665,top(t));lip.unshift(t*w,e(t)+h*.15)}
  poly(a.concat(lip),'#182038');poly(a.concat(b),wash(0,h+2,'#263860','#7193ae','#273451'),dark,2);
  let n=Math.floor(w/8);
  for(let i=-n;i<=n;i++){
    let t=i/n,X=t*w,Y=e(t),u=X*.665,v=top(t),d=`M${u} ${v} Q${X*.8} ${Y*.79} ${X} ${Y}`;
    line(d,'#15253bbf',w/n*.65);line(d,pick(['#799bb9','#4b7392','#94b3c9']),w/n*.31);
    if(rnd()<.64)line(`M${u} ${v} Q${X*.79} ${Y*.71} ${X*.938} ${Y*r(.81,.97)}`,'#c3dcecaa',w/n*.37);
    oval(X,Y+2,3.9,3.8,dark);oval(X,Y+1,2.7,1.8,'#6a86a4');
    if(i%2===0)dash(X,Y+6,X*.984,Y+9,'#bb714d',2.6);
  }
  poly(a,null,'#add3e6',2);poly(b,null,dark,9);poly(b.map((v,i)=>i%2?v-3:v),null,snow,5);
  for(let i=0;i<w*.42;i++){
    let t=r(-1,1);oval(t*w*.676,top(t)-5,r(4,12),r(1,4),'#d1e8eb');
    if(rnd()<.32)oval(t*w,e(t)-3,r(3,10),r(1.5,3),'#b6d5df',-.28*t);
  }
  for(let j of [-1,1]){
    let X=j*w;line(`M${X*.67} -2 Q${X*.72} ${h*.54} ${X} ${e(1)} l${j*5} -10`,dark,6);
    line(`M${X*.67} -4 Q${X*.72} ${h*.51} ${X} ${e(1)-3}`,'#e0eef0',3);
  }
})}
function windowPane(x,y,w,h,on){
  box(x-4,y-5,w+8,h+9,'#352a39');box(x,y,w,h,on?wash(y,y+h,'#d65428','#ffd369','#ffe194','#ff993b'):'#59657e');
  if(on)glow(x+w*.5,y+h*.55,w*1.5,h*1.35,'#ffb32877','#ff73351c');
  for(let t=0;t<=4;t++)box(x+t*w*.25-1,y,2,h,'#613439');
  for(let t of [.14,.31,.78,.90])box(x,y+t*h,w,2,'#743c33');
  for(let u=0;u<4;u++)line(`M${x+u*w/4} ${y+h*.14}l${w/8} ${h*.17}l${w/8} ${-h*.17}`,'#a95334',1.8);
  dash(x-3,y+h+4,x+w+4,y+h+4,'#f19d54',2);
}
function storey(x,y,w,h){
  box(x-w,y,w*2,h,wash(y,y+h,'#172038','#805350','#302539'));
  let n=Math.max(2,Math.round(w*2/55)),s=w*2/n;
  for(let j=0;j<=n;j++){
    let X=x-w+j*s;
    if(j<n)windowPane(X+s*.13,y+h*.23,s*.74,h*.61,rnd()>.16);
    box(X-5,y,10,h+7,'#301f30');box(X-3,y+3,2,h,'#ab5935');
    box(X-12,y+8,24,6,'#843932');box(X-9,y+13,18,3,'#ff9845');
  }
  for(let k=0;k<3;k++)box(x-w-9,y+h+k*6,2*w+18,6,['#a45935','#462936','#2c2935'][k]);
  box(x-w-8,y+h+1,2*w+16,2,'#f59956');
}
function house(x,y,k,upper){local(x,y,k,()=>{
  box(-143,-49,286,58,'#323549');storey(0,-152,143,111);roof(0,-235,202,85);
  if(upper){storey(0,-305,112,91);roof(0,-401,167,94)}
  for(let j of [-1,1]){
    let X=159*j;dash(X,-196,X,-144,'#5e3034',3);lantern(X,-125,.45);
    if(upper){dash(X*.82,-375,X*.82,-307,dark,3);lantern(X*.82,-292,.35)}
  }
  for(let j=-4;j<=4;j++){let X=j*35;box(X,-45,33,19,'#50637a');box(X-1,-45,34,3,'#b0c9d4')}
})}
function pagoda(x,y,k){local(x,y,k,()=>{
  for(let i=0;i<5;i++){
    let w=75-i*9,h=i===4?65:38,Y=-i*56;
    box(-w*.6,Y-35,w*1.2,48,'#514451');
    for(let j=-2;j<=2;j++){box(j*w*.24-4,Y-22,8,21,'#ffb851');glow(j*w*.24,Y-10,19,22,'#ffc15588')}
    box(-w*.76,Y-3,w*1.52,4,'#f49141');
    let p=`M${-w} ${Y-48} Q${-w*.37} ${Y-32} 0 ${Y-29-h} Q${w*.38} ${Y-35} ${w} ${Y-48}`;
    ink(p+`Q0 ${Y-6} ${-w} ${Y-48}`,'#273853');line(p,snow,2);
    for(let j of [-1,1])oval(w*j,Y-44,3,4,'#ffbd57');
  }
  dash(0,-317,0,-359,'#3c2b42',3);for(let i=0;i<4;i++)oval(0,-318-i*6,7-i,3,'#ffb256');
})}
function bridge(){local(449,963,1,()=>{
  let d='M-307 -22 C-231 -35 -120 -141 0 -142 C112 -143 208 -48 302 -26 L310 6 H118 A118 103 0 0 0 -118 6 H-310Z';
  ink('M-128 2 A128 109 0 0 1 128 3 L100 3 A92 86 0 0 0 -84 4Z','#19213c');
  c.save();c.clip(ink(d,wash(-148,0,'#9fb1c1','#626885','#1b2b48'),dark,3));
  for(let j=0;j<10;j++)for(let i=-9;i<9;i++){
    let x=i*40+j%2*20,y=-149+15*j;box(x,y,38,13,pick(['#121b313d','#e9eaed29','#f2d49322']));
    dash(x,y,x+36,y,'#3234458d',1);
  }
  for(let i=0;i<24;i++){
    let a=i*pi/24,b=a+pi/24;
    poly([118*cos(a),-103*sin(a),142*cos(a),-126*sin(a),142*cos(b),-126*sin(b),118*cos(b),-103*sin(b)],pick(['#9ba6b0','#787d94','#bbac9a']),dark,1.5);
    dash(140*cos(a),-124*sin(a),140*cos(b),-124*sin(b),'#e1dabca8',1.8);
  }
  c.restore();line('M-118 3 A118 104 0 0 1 118 3','#f6ab5d',2);
  const y=t=>-145+129*(1-cos(t*pi*.5));
  for(let h of [0,30]){
    let a=[];for(let i=-50;i<=50;i++)a.push(i*6,y(i/50)-h);
    poly(a,null,'#242840',12);poly(a,null,'#817884',8);poly(a.map((v,i)=>i%2?v-4:v),null,snow,4);
  }
  for(let i=-8;i<=8;i++){
    let X=i*37,Y=y(X/300);box(X-5,Y-39,10,40,'#37405c');box(X-4,Y-37,5,36,'#b2a99a');
    oval(X,Y-39,7,6,'#48536c');oval(X,Y-42,7.5,3.8,snow);
    if(abs(i)%4===2){box(X-2,Y-64,4,24,dark);lantern(X,Y-64,.225)}
  }
})}
function river(){
  const top=966;
  let ref=createCanvas(2160,816);ref.getContext('2d').drawImage(c.canvas,0,-2*top+816);
  box(0,top,1080,420,wash(top,1310,'#42748b','#18405f','#152544'));
  c.save();c.globalAlpha=.55;
  for(let y=0;y<357;y+=2){let d=(r(-2,2)+sin(y*.32))*(1+y/50);c.drawImage(ref,0,810-y*2,2160,5,d,top+y,1080,2.1)}
  c.restore();
  for(let [x,w] of [[91,72],[182,45],[264,27],[350,19],[491,26],[589,24],[703,33],[806,41],[909,57],[1040,56]]){
    glow(x,1054,w*2,192,'#ff9d3d70','#f8935025');
    for(let j=0;j<129;j++){
      let y=pow(rnd(),1.7)*319,X=x+r(-1,1)*(w*.47+y*.15);
      oval(X,top+y,r(.2,1)*(8+y*.062),r(.4,1.9),pick(['#ff9729bc','#ffc16dbc','#ffd486bb','#f7744d88','#ffd78668']),r(-.09,.09));
    }
  }
  for(let i=0;i<900;i++){
    let x=r(0,1080),y=r(top,1300);oval(x,y,r(6,70),r(.4,2),pick(['#93dffa44','#111b405c','#ffecbb47','#1e3651b2']),r(-.04,.04))}
}
function town(){
  paper(1080,1320);sky();pagoda(656,829,.77);
  for(let x=-20;x<1170;x+=95)house(x,899,r(.32,.5),rnd()>.75);
  box(0,831,1080,140,wash(830,961,'#8a97b300','#83a3c9','#34567a'));
  for(let i=0;i<42;i++)pine(r(0,1080),897,r(33,106),pick(['#2b425e','#324665','#243c5b']));
  for(let x=-45;x<1130;x+=126)house(x,936,r(.36,.51),rnd()>.8);
  glow(531,878,367,128,'#ffad5675');bridge();
  house(225,962,.62,false);house(802,963,.71,false);house(925,963,.98,true);house(76,960,.87,true);
  river();finish('river');
}
town();
// Red plum with a white reverse to the petals. The central stamens catch lamp light.
function bloom(x,y,k){local(x,y,k,()=>{
  oval(1,2,9,8,'#602038b8');let cols=pick([['#c1294b','#fc5260','#ff96a0'],['#933251','#ec3659','#ff676e'],['#e85c6c','#ffa29b','#ffe2c2']]);
  for(let j=0;j<5;j++)local(0,0,r(.86,1.27),()=>{
    ink('M0 0 C-12 -6 -3 -14 1 -11 C5 -12 9 -4 0 0',wash(-11,-1,cols[2],cols[1],cols[0]));
    line('M-2 -10 Q1 -12 3 -10','#ffedcd88',1.3);
  },j*1.257+r(-.18,.18));
  oval(0,0,3.5,3.5,'#9f183f'); for(let i=0;i<7;i++)oval(4*sin(i*.9),4*cos(i*.9),.97,1.1,'#ffe195');
},r(0,6))}
function twig(x,y,a,l,k,depth){
  let X=x+l*cos(a),Y=y+l*sin(a),mx=(x+X)/2+r(-15,15),my=(y+Y)/2+r(-12,12);
  let d=`M${x} ${y} Q${mx} ${my} ${X} ${Y}`;
  line(d,'#14192d',k+1);line(d,pick(['#532e3c','#3b2636','#2f273a']),k*.67);
  if(k>5){line(`M${x} ${y-k*.34} Q${mx} ${my-k*.44} ${X} ${Y-k*.3}`,'#8797ae',k*.33);
    if(rnd()<.71)line(`M${x} ${y-k*.53} Q${mx} ${my-k*.61} ${X} ${Y-k*.5}`,snow,k*.22)}
  if(depth>0){twig(X,Y,a+r(-.6,.6),l*r(.59,.87),k*.59,depth-1);
    twig(X,Y,a+pick([-1,1])*r(.55,1.37),l*r(.45,.81),k*.5,depth-1)}
  if(depth<=2){
    for(let z=0;z<3;z++){
      let t=r(.1,1),u=x*(1-t)+X*t,v=y*(1-t)+Y*t,U=u+r(-10,10),V=v+r(-16,9);
      dash(u,v,U,V,'#2c1f34',1.8);oval(U,V,r(2,5),r(3,6),pick(['#f36873','#a32244','#f2a09b']),a);
      if(rnd()<.37)bloom(U,V,r(.42,1.12));
    }
    if(rnd()<.62)bloom(X,Y,r(.47,1.23));
  }
}
function branch(d,lit,ice){
  c.save();c.clip(ink(d,wash(0,1052,'#332338','#201930','#443347','#181b33','#352840'),dark,4));
  for(let i=0;i<15000;i++){
    let x=r(-20,1110),y=r(-10,1380);oval(x,y,r(.3,2.8),r(2,12),pick(['#be666038','#120c2460','#e3d0aa23']),r(-1.6,1.6));
  }
  for(let w of [48,29,21,9,3])line(lit,pick(['#f2aa6433','#fbb15626','#c0754c41']),w);
  c.restore();
  if(ice){line(ice,'#6583a4',22);line(ice,'#9ab7cf',17);c.save();c.translate(0,-6);line(ice,'#d4e9ef',11);c.restore()}
}
function plum(){
  paper(1080,1920);
  let rim=shade(c.createLinearGradient(0,0,1080,0),['#0d132aa1','#0d132a00','#0d132a00','#0d132aa1']);box(0,0,1080,1320,rim);
  for(let i=0;i<400;i++){
    let x=r(0,1080),y=r(-180,370)-sin(x*pi/1080)*260;
    glow(x,y,r(11,78),r(20,57),pick(['#611b4375','#10122f94','#d93b4a50']));
  }
  twig(17,612,-1.1,176,29,5);twig(1034,571,-1.2,169,35,4);
  branch('M-58 1449 L-30 671 Q34 611 50 484 C72 329 -72 279 -19 114 L22 205 L72 303 Q73 231 199 135 L311 80 Q205 158 173 235 C134 257 91 387 123 470 Q120 613 20 749 L12 1001 L65 1167 Q67 1240 162 1310 L33 1294 L-3 1483Z',
    'M34 1267 Q-36 670 30 738 C147 497 117 417 106 336 Q157 191 226 156','M90 587 Q129 486 105 375 M84 289 Q140 180 231 136');
  branch('M-45 79 Q110 120 216 88 C320 77 375 -33 545 16 L722 -27 L561 40 C516 64 433 18 387 67 Q341 111 228 140 C143 142 112 250 75 269 L38 253 L75 189 L-43 161Z',
    'M-13 160 Q191 184 306 115 L423 44 M431 43 Q546 59 620 20','M3 94 Q155 116 222 87 C319 65 368 -24 514 13');
  branch('M1137 917 L1050 728 C986 636 1033 573 994 447 L930 344 L1027 415 Q1007 246 828 210 L661 145 L586 152 L687 116 L864 158 Q934 151 805 15 L951 85 L994 -46 L1058 -28 C945 120 1148 196 1072 338 L1094 577 L1116 678Z',
    'M1047 736 C990 611 1064 562 960 383 M1036 394 Q1022 218 829 203 L692 145',
    'M689 118 Q857 175 918 157 M923 116 L861 57 M948 89 L1006 -9');
  for(let d of ['M8 864 Q-11 713 72 603 Q127 482 86 337 Q85 308 132 259','M45 590 Q109 510 89 403 M99 507 L80 575','M38 1277 C-1 1169 3 1104 -11 1031','M8 158 Q161 152 208 121 L293 102','M1035 553 Q1055 481 1028 444 M1026 304 C993 208 954 195 856 186','M1012 238 Q941 116 993 66']){
    line(d,'#161225',9);c.save();c.translate(4,-1);line(d,'#ab6750',2);c.restore();}
  for(let a of [[-5,54,.46,162,35,4],[191,99,-.71,122,19,4],[356,39,.71,91,13,3],[91,376,-.68,103,18,3],[40,672,-.63,99,16,3],[1087,161,3.77,159,21,4],[878,181,-2.91,118,16,3],[1020,420,-2.63,104,12,3],[1012,486,2.49,70,9,2],[704,13,2.84,99,18,3],[78,135,.7,105,14,3]])twig(...a);
  for(let [x,y,k] of [[104,500,1.28],[181,420,.51],[986,313,.97],[1049,391,.54]])glow(x,y,207*k,239*k,'#ff992c9a','#ff834033');
  // Broken wet edges of snow against bark, a few opaque streaks of old wood.
  for(let d of ['M93 287 Q126 208 196 158','M58 637 L92 535 M114 450 L103 389','M698 115 L782 131 L865 151 M82 96 Q165 99 218 78']){
    line(d,'#e6f3f3',5);c.save();c.translate(2,-4);line(d,'#f7f4e6',2);c.restore();
  }
  for(let d of ['M63 392 Q89 416 64 488 L67 457','M111 323 L122 307 M144 172 L213 138 L246 136 M122 137 L145 142','M27 661 L21 692 L48 656 M17 1094 L16 1118 L31 1154 M28 1127 L71 1206','M1028 410 L1038 349 L1044 366 L1041 385 M788 162 Q890 189 946 182 L919 188 M1046 652 L1028 593 L1038 536']){
    line(d,'#21172b',5);c.save();c.translate(-2,1);line(d,'#e59958',1.5);c.restore();
  }
  finish('plum');
}
function snowBank(x,y,w,h){
  glow(x,y+7,w*1.35,h*1.45,'#16254098');
  oval(x,y+3,w,h,'#28324f');oval(x,y,w,h,wash(y-h,y+h,'#cae5eb','#94b1ca','#546f99'));
  for(let i=0;i<45;i++){
    let t=r(-.91,.91),Y=y-h*Math.sqrt(1-t*t);oval(x+t*w,Y+r(0,5),r(5,w/6),r(3,h*.29),'#c8e3eed1');
  }
  for(let i=0;i<13;i++){
    let t=r(-1,1),dy=Math.sqrt(1-t*t)*h;
    oval(x+t*w,y+dy*.81,r(w*.08,w*.32),r(.9,h*.22),'#8097b6c4',r(-.12,.12));
    scumble(x+t*w,y+dy+2,r(11,47),3,'#b4c9df48',6);
  }
  for(let i=0;i<19;i++)scumble(x+r(-.8,.8)*w,y+r(0,h*.9),r(3,w*.27),r(1,h*.18),'#eaf0fb25',12);
}
function lightPost(x,y,k){local(x,y,k,()=>{
  glow(0,10,278,80,'#ffc05c85');oval(0,0,79,20,'#18203abc');
  for(let [Y,w,h] of [[-32,68,30],[-62,50,32],[-103,33,44],[-124,62,24],[-137,71,13]]){
    box(-w,Y,w*2,h,wash(Y,Y+h,'#938a88','#383749','#272941'));
    box(-w,Y,w*2,3,'#db8662');box(-w,Y+3,w*.4,h-3,'#27334c99');
    dash(-w,Y,w,Y,dark,2);
  }
  ink('M-68 -32 L-50 -42 L50 -42 L68 -32Z M-51 -62 L-33 -71 L33 -71 L50 -62Z','#8c7b78');
  for(let i of [-1,1]){
    ink(`M${i*52} -103 Q${i*42} -103 ${i*30} -84 L${i*30} -102 Z`,'#583d45');
    dash(30*i,-102,30*i,-67,'#b17152',2);dash(48*i,-60,48*i,-40,'#d08352',2);
    dash(64*i,-29,64*i,-4,'#755755',3);
  }
  for(let [Y,W,H] of [[-82,15,14],[-49,24,10],[-16,44,11]]){
    ink(`M${-W} ${Y}q${W} ${-H} ${W*2} 0 q${-W} ${H} ${-W*2} 0`,'#2d2738','#ae7250',1.4);
    oval(0,Y,W*.3,2,'#ad7653');
  }
  glow(0,-200,248,248,'#ffb22cad','#ff6c2038');
  ink('M-48 -138H48L60 -253H-60Z',wash(-245,-136,'#e36324','#fff683','#fffec4','#ffbe48'),dark,6);
  for(let i of [-1,1]){
    dash(i*48,-138,i*60,-251,'#633135',12);dash(i*33,-138,i*40,-253,'#953d21',4);
    dash(i*41,-138,i*52,-251,'#ffbf49',2);dash(i*38,-196,0,-245,'#ae4d26',3);dash(i*36,-196,0,-148,'#ae4d26',3);
    for(let y=-226;y<=-158;y+=17)dash(i*34,y,i*48,y,'#933821',4);
  }
  for(let j=0;j<5;j++)oval(11*sin(j*1.257),-196+11*cos(j*1.257),6,8,'#ee692b',-j*1.257);
  oval(0,-196,6,6,'#ffb131');
  ink('M-91 -265 Q-37 -276 0 -305 Q35 -275 92 -265 L62 -243 L-63 -243Z','#35354a',dark,4);
  line('M-72 -251 Q0 -242 72 -251','#dc7522',5);
  ink('M-102 -274 C-66 -269 -19 -313 0 -302 C20 -310 64 -270 101 -277 L89 -262 Q54 -254 21 -261 Q-48 -247 -91 -261Z',wash(-308,-258,'#fff5cd','#e1e0d6','#7885a0'));
  oval(0,-306,16,13,'#464156');oval(0,-314,16,7,snow);glow(1,-177,161,152,'#ffed8877','#ff982922');
})}
function court(){
  paper(1080,1920);
  box(0,1230,1080,750,wash(1230,1920,'#5b7493','#425374','#202942'));
  const edge=[1224,1251,1289,1339,1407,1494,1606,1748,1934];
  for(let j=0;j<edge.length-1;j++){
    let y=edge[j],Y=edge[j+1],d=Y-y,W=160+j*42;
    for(let i=-5;i<=5;i++){
      let X=(i-(j%2)*.5)*W,x=540+X,b=540+X*(1+d/(y-800)),a=b+W*(1+d/(y-800));
      let top=y+r(-3,2),bot=Y+r(-3,1);
      poly([x,top,x+W-5,top+1,a-8,bot-3,b+4,bot-3],pick(['#334867','#425576','#3e5475','#3c4f70','#465b80']),dark,2);
      dash(x+6,top+4,x+W-16,top+5,'#acbfceaa',2.6);
      dash(x,top,b+3,bot-3,'#7588a577',3);
    }
    dash(0,y,1080,y,'#132242bb',2.7);
  }
  for(let j=0;j<600;j++)scumble(r(-20,1100),r(1227,1920),r(8,160),r(3,26),pick(['#a7cce70a','#0c1a350e','#f4c6980b']));
  for(let d of ['M150 1750 L244 1715 L286 1713 L321 1682 L347 1674 M286 1713 L335 1714 L351 1703','M908 1492 L933 1513 L901 1531 L925 1536 M901 1531 L863 1541 L824 1577','M243 1294 L332 1310 L346 1325 L400 1338'])line(d,'#141f398b',2.2);
  glow(538,1497,610,350,'#aacce378','#7ab3de22');
  for(let [x,y,w,h] of [[21,1222,238,39],[303,1227,115,12],[534,1220,180,17],[860,1221,240,18],[980,1259,200,37],[88,1329,173,44],[23,1510,112,67],[1065,1537,135,38]])snowBank(x,y,w,h);
  for(let [x,y,k] of [[946,1366,1.08],[92,1485,.76]]){
    glow(x,y+24,350,170,'#ffbd5ac9','#ff913233');
    for(let j=0;j<125;j++)scumble(x+r(-110,110),y+r(8,226),r(12,101),r(1,6),'#ffad4821',6);
    lightPost(x,y,k);
  }
  for(let i=0;i<80;i++){
    let x=r(-50,1130),y=r(1430,1940);if(x>211&&x<880&&y<1580)continue;
    let w=r(3,11);oval(x,y+2,w,3,'#18132caf');oval(x,y,w,w*.54,pick(['#a81b49','#ed6377','#ff9394','#f6003f']),r(-1,1));
    dash(x-w*.44,y-1,x,y-3,'#ffd091a6',1.6);
  }
  for(let a of [[1063,1367,82,20],[1002,1376,43,11],[28,1505,57,12],[1095,1793,154,83],[-30,1839,266,119],[255,1923,168,52],[852,1928,154,52],[1004,1852,110,32]])snowBank(...a);
  twig(-51,1937,-1.24,156,27,4);twig(1124,1887,-2.03,124,26,4);
  for(let i=0;i<96;i++){
    let x=pick([r(12,183),r(948,1110)]),y=r(1320,1880);
    oval(x,y,r(.8,3.2),r(.5,1.6),'#fff5cf94');
  }
  box(0,1690,1080,230,wash(1690,1920,'#10173300','#10173391'));
  finish('court');
}
plum();court();paper(304,304);lantern(152,152,1);finish('light');
