// 一院春风。1080 × 1440 原画坐标，二倍落笔。
const {createCanvas, Path2D, GlobalFonts} = require('@napi-rs/canvas');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const S = 2, width = 1080, height = 1440;
const paint = createCanvas(width*S, height*S), c = paint.getContext('2d');
const {PI,sin,cos,abs} = Math;
let seed = 202612;
const rand = (lo=0,hi=1) => lo + (hi-lo) * ((seed = Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
const pick = a => a[Math.floor(rand(0,a.length))];
c.scale(S,S);
c.lineCap = c.lineJoin = 'round';

function brush(d,fill,edge,w=1) {
  const p = typeof d === 'string' ? new Path2D(d) : d;
  if (fill) { c.fillStyle=fill; c.fill(p); }
  if (edge) { c.strokeStyle=edge; c.lineWidth=w; c.stroke(p); }
  return p;
}
const line=(d,col,w)=>brush(d,null,col,w);
function dash(x,y,x1,y1,col,w=1) {
  const d=new Path2D(); d.moveTo(x,y); d.lineTo(x1,y1); line(d,col,w);
}
function shape(a,fill,edge,w) {
  const p=new Path2D();
  for(let i=0;i<a.length;i+=2) p.lineTo(a[i],a[i+1]);
  p.closePath();return brush(p,fill,edge,w);
}
function box(x,y,w,h,col) { c.fillStyle=col;c.fillRect(x,y,w,h); }
function oval(x,y,w,h,col,a=0) {
  c.fillStyle=col;c.beginPath();c.ellipse(x,y,w,h,a,0,2*PI);c.fill();
}
function at(x,y,s,angle,fn) {
  c.save();c.translate(x,y);c.rotate(angle);c.scale(s,s);fn();c.restore();
}
function tint(g,cols) {
  cols.forEach((v,i)=>g.addColorStop(i/(cols.length-1),v));return g;
}
const v=(a,b,...cols)=>tint(c.createLinearGradient(0,a,0,b),cols);
const h=(a,b,...cols)=>tint(c.createLinearGradient(a,0,b,0),cols);
const ring=(x,y,r,...cols)=>tint(c.createRadialGradient(x,y,0,x,y,r),cols);
function glow(x,y,w,b,color,mid,angle=0) {
  c.save();c.translate(x,y);c.rotate(angle);c.scale(w,b);
  box(-1,-1,2,2,ring(0,0,1,color,mid||color.slice(0,7)+'34',color.slice(0,7)+'00'));
  c.restore();
}
function pair(fn) {
  fn(1);c.save();c.translate(width,0);c.scale(-1,1);fn(-1);c.restore();
}
function flecks(x,y,w,b,color,n=25) {
  for(let i=0;i<n;i++) {
    const t=rand(-1,1);
    oval(x+rand(-w,w)*(1-t*t),y+t*b,rand(.05,.57)*w,rand(.025,.24)*b,color,rand(-.08,.05));
  }
}

// 远山与灯市隔着薄雾，正中只留天光。
function night() {
  box(0,0,width,930,v(0,868,'#112448','#183761','#235682','#5088a8','#b8adad','#ffc787'));
  glow(426,691,611,430,'#ffc79196','#ecc1bb32');
  for(let i=0;i<205;i++) flecks(rand(0,1080),rand(60,710),rand(17,168),rand(7,36),pick(['#7684bd0a','#fae4ff08','#ced8f509']),10);
  for(let i=0;i<130;i++) {
    const x=rand(140,980),y=rand(16,554),r=.45+rand()**5*1.7;
    oval(x,y,r,r,'#ffe7cab8');
    if(r>1.7) glow(x,y,9,9,'#ffdc8aa8');
  }
  for(let [x,y,s] of [[315,341,1],[733,447,-.8],[689,289,.54],[404,531,.74]]) {
    at(x,y,abs(s),0,()=>{
      if(s<0) c.scale(-1,1);
      brush('M-240 42L-26 31C2 30 -6 11 26 16Q32 1 49 8C72 -31 124 -16 126 11Q154 4 173 25L322 44Z',v(-13,45,'#b3c3df40','#e6def106'));
      line('M-75 34L-21 31C1 29 4 11 26 16M50 8Q61 -12 80 -12M122 6Q127 -2 141 2','#e0eff841',2);
      flecks(66,36,152,13,'#ffefe70c');
    });
  }
  for(let j=0;j<3;j++) {
    let a=[0,886];
    for(let x=0;x<=1080;x+=4) {
      const y=511+66*j+50*cos(x/114-j*2)+17*sin(x/35+j)+9*sin(x/14)+rand(-4,4);
      a.push(x,y);
    }
    shape(a.concat(1080,885),v(460+j*67,727+j*30,['#45658c','#38597a','#334863'][j],'#e3b7a3'));
  }
  glow(619,533,231,177,'#c1bfd653','#89aed024');
  for(let i=0;i<36;i++){
    const x=rand(70,980), y=rand(620,798);
    box(x,y,rand(20,65),175,'#4b546eb2');
    for(let j=0;j<4;j++) if(rand()<.5) box(x+3+j*5,y+6,2,6,'#ffd29da6');
  }
  tower(304,437,.85);
  for(let [x,y,s] of [[738,615,.99],[576,658,.68],[449,621,.67],[242,600,.934],[910,631,1.08]]) {
    house(x,y,s);
  }
  glow(513,730,566,269,'#ffc79580','#efac9227');
  glow(506,586,354,164,'#6587a16b','#6587a126');
  glow(825,575,192,151,'#5c769880','#6587a12c');
  box(0,752,1080,150,v(755,908,'#7c8095','#906f7d','#d1a28a'));
  for(let i=0;i<900;i++) oval(rand(90,990),rand(754,900),rand(1,34),rand(.3,1.9),pick(['#f8c6a244','#7cb6d144','#51476442']));
  for(let i=0;i<28;i++){
    const x=rand(167,900), y=rand(704,747),r=rand(2.5,6);
    glow(x,y,r*7,r*7,'#ffac50ab');oval(x,y,r*.82,r,'#ffb754');oval(x-1,y,1.4,2.7,'#fff7be');
    for(let j=0;j<26;j++) oval(x+rand(-6,6),rand(755,858),rand(1,8),1,'#ffc77665');
  }
}
function tower(x,y,s) {
  at(x,y,s,0,()=>{
    dash(0,0,0,52,'#273657',3);
    for(let i=0;i<4;i++) oval(0,11+i*7,2+1.2*i,3,'#be885e');
    brush('M0 31Q-14 65 -58 73L0 84L58 73Q14 65 0 31','#2f4565');
    for(let i=0;i<5;i++) {
      const y=68+49*i,w=29+5*i;
      box(-w,y,2*w,76,v(y,y+56,'#423552','#685062'));
      box(-w+3,y+18,2*w-6,16,v(y+18,y+34,'#d57b59','#ffd791'));
      for(let j=-3;j<=3;j++) box(j*w/4-1,y+18,2,18,'#5e3952');
      glow(0,y+26,w*1.7,34,'#ffab4c4a');
      const d=new Path2D();d.moveTo(-w-28,y-6);d.quadraticCurveTo(0,y+14,w+28,y-6);
      d.lineTo(w+13,y+9);d.quadraticCurveTo(0,y+17,-w-13,y+9);d.closePath();
      brush(d,'#253b5b','#7a8ca6',2);
      dash(-w-7,y+39,w+7,y+39,'#343657',6);dash(-w-9,y+38,w+9,y+38,'#ca8a60',1.5);
    }
  });
}
function house(x,y,s) {
  at(x,y,s,0,()=>{
    box(-87,49,174,115,v(43,156,'#2e3452','#754b5b'));
    for(let i=-4;i<5;i++) {
      const k=i*18;box(k-6,76,12,39,v(76,114,'#ca6d50','#ffd387'));
      box(k-6,91,12,2,'#85515b');box(k,76,1.5,39,'#85515b');
    }
    brush('M-112 41Q-81 50 -63 0H64Q75 44 113 41L88 66H-85Z',v(15,66,'#2e415c','#3c5e79','#342942'),'#293554',3);
    line('M-112 41Q-85 63 0 57Q85 63 113 41M-72 -5Q-60 6 71 -3','#a1b0bb',3);
    for(let j=-8;j<9;j++)dash(j*7.6,4,j*10,54-abs(j)*.5,'#8499ac74',1.5);
    box(-91,67,182,6,'#653952');
    for(let k of [-79,79]){oval(k,89,8,12,'#ff8961');glow(k,89,40,38,'#ffbc69bb');}
  });
}


function courtyard() {
  // 临水一重矮槛，栏脚后收，大块石板沿视点铺向画外。
  box(0,874,1080,566,v(874,1439,'#4b3856','#855467','#c17b64','#d09a77','#ce8970','#986462'));
  glow(540,1116,617,310,'#ffdf9b','#ffc88486');
  glow(527,889,354,193,'#e5936cb3','#ffc49948');
  for(let i=0;i<440;i++) flecks(rand(0,1080),rand(880,1440),rand(13,128),rand(3,15),pick(['#a35a540b','#ffecb00e','#4533630c']),8);
  const rows=[870,896,930,981,1055,1163,1287,1552];
  for(let j=1;j<rows.length;j++) {
    const y=rows[j-1],b=rows[j],st=(j%2)*.5;
    for(let i=-4;i<5;i++) {
      const dx=(i+st)*.77, a=540+dx*(y-690),z=540+dx*(b-690),k=(y-690)*.77;
      shape([a+1,y,z+1,b,z+(b-690)*.77-1,b,a+k-1,y],pick(['#ffdc870e','#44224407','#4b34600d','#cb796b12']));
      dash(a,y,z,b,'#532e4945',j*.4+1);
      dash(a+1.6,y+2,z+3,b-3,'#ffdd9e62',j*.28);
    }
    dash(0,y,1080,y,'#56334b55',j*.42+1);
    dash(0,y+2.7,1080,y+2.7,'#ffe2a44d',j*.31+1);
    for(let k=0;k<24;k++) oval(rand(0,1080),y+rand(1.8,6),rand(1,80),rand(.3,1.3),'#ffe49f3e');
  }
  glow(554,1121,474,191,'#ffe9ab80','#ffb77845');
  for(let side of [-1,1]){
    const a=540+side*437;
    glow(a,1044,231,317,'#ffbd69b5','#ffc05d5a');
    for(let i=0;i<160;i++)oval(a+rand(-95,97),rand(973,1263),rand(2,33),rand(.25,1.6),'#ffe5a335',rand(-.06,.06));
  }
  pair(()=>{
    shape([0,886,540,877,540,899,0,919],'#614356');
    for(let x=56;x<540;x+=100){
      box(x-14,815,28,62,'#633c50');box(x-12,825,6,56,'#b56758');
    }
    box(0,860,541,22,'#57324a');box(0,860,541,6,'#bd775f');
    box(0,808,541,15,'#692e42');box(0,808,541,4,'#ce7259');
    for(let x of [204,404]) {
      box(x-19,792,38,94,'#683548');box(x-15,799,13,82,'#ab564c');
      box(x-21,785,42,12,'#5a444e');
      shape([x-25,784,x-19,775,x-9,772,x,759,x+9,772,x+19,775,x+25,784],v(755,784,'#ffc872','#855259'),'#4a394e',1.6);
      box(x-25,782,50,3,'#d39766');
      box(x-23,873,46,13,'#44364f');
    }
    glow(96,929,303,94,'#431c3c93','#54294172');
    shape([0,919,120,965,337,1064,0,1013],'#40274c2a');
  });
}

// 门板与门柱。视点稍低，两扇门向里让出通向水边的过道。
function portal() {
  pair(()=>{
    box(0,260,139,684,h(0,135,'#491b39','#852439','#48172d'));
    for(let x=3;x<135;x+=36) {
      box(x,271,2,662,'#390f28');box(x+2,344,2,602,'#b647376b');
      for(let i=0;i<16;i++) oval(x+rand(2,30),rand(325,865),rand(.3,1.6),rand(7,78),'#57132733');
    }
    for(let y of [466,689,834]){
      box(0,y,82,22,v(y,y+22,'#b84336','#732136','#410f2c'));box(0,y,85,2,'#f47e435c');
      for(let x of [14,54]){
        oval(x,y+15,8,8,'#4e182d');oval(x,y+11,7,7,ring(x+2,y+7,10,'#ffdf85','#d07c3b','#743333'));
      }
    }
    at(26,560,.88,0,()=>{
      for(let i=0;i<8;i++){
        c.rotate(PI/4);
        brush('M-9 -19Q-23 -28 -9 -35L0 -44L10 -34Q20 -25 9 -18Z','#994326','#f78e3b',1.5);
      }
      oval(0,0,27,27,'#432036');oval(0,0,24,24,ring(7,-9,36,'#ffda72','#b25627','#5b2332'));
      const p=new Path2D();p.arc(0,34,24,0,PI*2);line(p,'#461a32',11);line(p,h(-24,24,'#944127','#ffb850','#89301e','#ffbd4c'),7);
      oval(0,6,9,11,'#803127');oval(1,1,8,8,'#ffd171');
    });
    box(68,281,93,600,h(68,161,'#581125','#b72d29','#dc5734','#a12c28','#541e31'));
    box(151,305,6,522,'#fe965182');box(75,342,3,509,'#ed5940');
    for(let x of [70,159])dash(x,270,x,864,'#381635',4);
    box(81,409,65,280,v(406,690,'#f94623','#d61f1c','#af161b','#911622'));
    for(let k=0;k<125;k++)oval(rand(83,143),rand(410,685),rand(.35,1.7),rand(.44,1.5),'#ffcf7a68');
    for(let x of [84,143])dash(x,411,x,686,'#ffb24199',1.5);
    for(let y of [414,684]) {
      dash(85,y,142,y,'#ffc37391',1.5);
      at(113,y,1,0,()=>shape([-6,0,0,-4,6,0,0,4],'#ffc470'));
    }
    // 石鼓承柱。
    for(let [x,y,w,b] of [[69,816,94,22],[61,837,111,22],[55,879,118,38],[43,913,144,38]]){
      box(x,y,w,b,h(x,x+w,'#42243d','#854652','#d07b5e','#795061','#3b2d4b'));
      box(x,y,w,5,'#e29b74');box(x,y+b-4,w,4,'#412340');
    }
    brush('M60 855Q39 875 63 886L168 888Q192 874 169 855Z',h(48,176,'#45283e','#93605d','#cb8360','#69536a','#453349'),'#38253e',2);
    for(let k=0;k<5;k++) line('M'+(65+k*21)+' 859q-6 9 0 21','#703144',3);
    box(0,908,65,55,v(908,966,'#8e4b4d','#48253a'));
    box(0,904,54,8,'#bc7461');
  });
  assert(GlobalFonts.has('KaiTi'),'Install KaiTi (simkai.ttf) to render the couplet.');
  c.textAlign='center'; c.textBaseline='middle'; c.font='bold 46px KaiTi';
  for(let [x,words] of [[113,'灯火照归人'],[967,'春风迎远客']]) {
    Array.from(words).forEach((word,i)=>{
      const y=445+51*i;
      c.fillStyle='#901419';c.fillText(word,x,y+2);
      c.fillStyle=v(y-20,y+25,'#fff0a1','#ffcd60','#ffd77e');c.fillText(word,x,y);
    });
  }
}


function eaves() {
  pair(()=>{
    // 檩枋和挑头。上端留一段空天给题签。
    brush('M-25 143L293 205Q258 257 225 294L164 388H-20Z',v(233,399,'#381e33','#7e2926','#d05329','#7b1b29'),'#321c31',4);
    for(let i=0;i<9;i++)dash(i*34-56,249,i*34-108,372,'#3d18266b',11);
    for(let [x,y,w] of [[17,372,178],[27,346,189],[48,321,163]]){
      box(x,y,w,22,v(y,y+22,'#c9522f','#7c242a','#51132c'));
      box(x+2,y+3,w-4,2,'#ffb5529b');
      for(let i=1;i<=4;i++) {
        const a=x+w*i/5;
        shape([a-8,y+9,a,y+4,a+8,y+9,a,y+16],'#e1934f','#5b2b37',1.3);
      }
    }
    box(0,380,171,22,v(380,401,'#7e2522','#ab452d','#52112e'));
    box(0,386,171,3,'#ff8e3d');
    brush('M-30 197Q137 309 322 178C273 262 200 316 -20 314Z',v(232,324,'#3b2a40','#783038','#3c1f37','#af4a2c'),'#331c36',5);
    line('M-10 291Q202 330 311 203','#e19155',5);
    line('M-10 298Q202 338 311 210','#793345',3);
    for(let i=0;i<14;i++) {
      const x=i*18,y=289-47*(x/250)**3;
      dash(x,y-20,x-3,y-3,'#431b2e',11);dash(x,y-21,x-3,y-6,'#c25232',5);
    }
    const roof=brush('M-68 11C65 63 143 170 291 178Q327 177 341 140Q330 221 237 257Q123 293 -42 263Z',v(33,280,'#162942','#234764','#336289','#375b77','#18314f'),'#111930',3);
    c.save();c.clip(roof);
    for(let i=-8;i<18;i++){
      const x=20*i,y=274-62*(x/300)**4;
      const d='M'+(x-160)+' 44 Q'+(x-104)+' '+(y-75)+' '+x+' '+y;
      line(d,'#0e203c',13);line(d,'#234464',10);
      line('M'+(x-155)+' 44Q'+(x-100)+' '+(y-75)+' '+(x+3)+' '+y,'#7ab3bf89',3);
    }
    for(let y of [194,223,249]) line('M-30 '+y+' Q149 '+(y+33)+' 285 '+(y-38),'#8ebccc5c',2);
    c.restore();
    line('M-44 254Q217 296 311 192L336 156','#6293a4',5);
    for(let i=0;i<15;i++){
      const x=i*20,y=268-36*(x/250)**4;
      oval(x,y,11,12,'#0f1a35');oval(x,y-2,9.7,10.5,v(y-12,y+8,'#5a8499','#19324b','#3d4961'));
      line('M'+(x-6)+' '+y+'a6 6 0 1 0 12 0q-3 4 -6 -4q-3 6 -6 4','#7497a1',1.6);
      oval(x,y+8,5,1.4,'#e6ad79');
    }
    brush('M230 152Q322 201 342 125Q347 183 281 212Q301 191 291 186Z','#274358','#152540',4);
    line('M247 160Q320 191 341 131','#76bac7',4);
  });
}

function tassel() {
  dash(0,74,0,104,'#941832',6);
  dash(-1,74,-1,104,'#ffb844',2);
  for(let j=-11;j<12;j++) {
    const y=151+rand(-6,7)-abs(j)*.4;
    const d='M'+j*.56+' 88Q'+j*.8+' 126 '+(j+rand(.5,3))+' '+y;
    line(d,'#86203a',2.3);line(d,pick(['#b62a2f','#f96327','#ff9236','#c42c1d']),1.3);
  }
  for(let [y,r] of [[101,9],[94,11],[75,8]]){
    oval(0,y,r,r,'#821834');oval(0,y-2,r-1,r-1,ring(-2,y-4,11,'#fff7bb','#ffcf4d','#ce5520'));
  }
  box(-9,102,18,5,h(-9,9,'#be4322','#ffcb59','#e77b23'));
}
function lamp(x,y,k) {
  at(x,y,k,0,()=>{
    glow(0,-8,241,250,'#ff911bca','#ff662f41');
    dash(0,-108,0,-77,'#632336',5);dash(-1,-108,-1,-77,'#e78135',2);
    oval(0,-108,8,4,'#4e1f2f');oval(0,-107,5,2,'#fcb457');
    tassel();
    for(let a of [-1,1]){
      box(-37,a*70-9,74,18,h(-37,37,'#603038','#b24a1c','#ffbc4f','#94201f','#69202a'));
      box(-37,a*70-7,74,3,'#ffcd58');box(-38,a*70+7,76,2,'#ffbd3d');
      for(let j=-3;j<=3;j++)oval(j*10,a*70+1,2,2,'#ffe080');
    }
    const d='M-37 -65C-113 -58 -114 51 -37 65Q0 71 37 65C114 51 113 -58 37 -65Q0 -71 -37 -65Z';
    const p=brush(d,ring(-4,2,102,'#fff4ab','#ffba38','#ff7021','#ed3218','#b91222'),'#84202a',3);
    c.save();c.clip(p);
    for(let i=-4;i<=4;i++){
      let a='M'+i*9+' -68C'+i*26+' -52 '+i*26+' 52 '+i*9+' 68';
      line(a,'#bd231d9c',3);
      line('M'+(i*9+1)+' -68C'+(i*26+2)+' -52 '+(i*26+2)+' 52 '+(i*9+1)+' 68','#ffe2747c',2.5);
    }
    for(let j of [-1,1]){
      for(let [y,w] of [[49,3],[57,1.5]])line('M-87 '+(j*(y-22))+'Q0 '+(j*(y+21))+' 87 '+(j*(y-22)),'#ffdc64',w);
      for(let i=-7;i<=7;i++)oval(i*10,j*(52-abs(i)**2*.004*53),2,2,'#fff682');
    }
    glow(0,0,77,61,'#ffe674ba','#ffb02359');
    for(let i=0;i<5;i++) at(0,0,1,2*i*PI/5,()=>{
      brush('M0 -7 Q-5 -16 -12 -21 Q-14 -28 -7 -31 Q0 -29 4 -35 Q13 -35 13 -26 Q14 -21 0 -7Z','#f88018d2','#ffec7f',2);
      line('M0 -7L-1 -19','#ffe686',1.5);
      oval(0,-15,2,2,'#fff9a2');
    });
    oval(0,0,7,7,'#ff921d');oval(-2,-2,4,4,'#fffca4');
    c.restore();
    glow(0,-1,140,136,'#fff38061','#ff662c24');
  });
}

function blossom(x,y,s,a,far) {
  at(x,y,s,a,()=>{
    for(let i=0;i<5;i++) {
      c.rotate(PI*.4);
      brush('M0 2C-3 -2 -11 -9 -6 -15Q-3 -19 0 -16Q4 -19 7 -14Q10 -9 0 2',v(-17,1,far?'#ffb293':'#ffe1ab',far?'#f87783':'#ff8894','#cf194d'),'#982144',.85);
      line('M-6 -12Q-3 -17 0 -15','#ffdfbe',1.4);
    }
    oval(0,0,4,4,'#bc3140');
    for(let j=0;j<8;j++){
      const t=j*PI/4;
      dash(0,0,sin(t)*6,cos(t)*6,'#ffb651',.74);
      oval(sin(t)*6,cos(t)*6,1.3,1.3,'#fff182');
    }
  });
}
function plum() {
  for(let [d,w] of [
    ['M-27 10Q105 39 186 100Q250 159 329 205',26],
    ['M322 202L388 238L451 256L507 262',11],
    ['M261 169L339 177L378 142L412 136L460 134L493 131L556 98',8],
    ['M314 195Q343 225 352 263L388 290L400 320L403 343L427 368',7],
    ['M350 221L427 222L495 194L554 212L600 200',5],
    ['M387 289L331 312L317 334L310 361',4],
    ['M399 246L448 308L502 336L533 366',5],
    ['M446 308L442 340L465 382',3],
    ['M475 256L527 254L568 274L607 263',5],
    ['M547 265Q574 240 579 219',3],
    ['M401 138L456 179L484 188',4],
    ['M1099 36Q982 63 944 97L879 109L819 168',19],
    ['M825 160L797 227L738 275',10],
    ['M856 130L779 132L732 112Q683 121 634 164',5],
    ['M776 249L728 225L674 237',6],
    ['M792 207L751 192L716 194',4],
    ['M782 241L782 283L735 326L708 373',4],
    ['M741 317L696 314L655 336',3]
  ]) {
    line(d,'#251833',w+2);line(d,'#563044',w);
    c.save();c.translate(0,w*.35);line(d,'#cf684b',Math.min(4,w*.26));c.restore();
  }
  for(const [x,y,s] of [[338,172,1.1],[493,129,.86],[554,97,.62],[407,137,1],[395,239,1.3],[504,261,1],[360,269,.9],[375,303,.92],[405,337,.88],[427,367,.52],[330,313,.69],[313,351,.61],[449,305,.97],[502,337,.8],[528,362,.48],[464,381,.88],[570,270,.88],[603,265,.52],[516,199,.94],[597,203,.71],[451,180,.76],[668,231,.63],[728,225,.94],[730,275,.84],[780,251,1.1],[786,166,.8],[745,313,.89],[705,368,.65],[662,335,.54],[642,160,.68],[719,118,.71]]) {
    for(let i=0;i<4;i++){
      const a=rand(0,6.28);
      const b=x+cos(a)*rand(8,27),z=y+sin(a)*rand(11,25);
      dash(x,y,b,z,'#4a1f35',2);
      if(i===1)blossom(b,z,.72*s,rand(-3,3),true);
      else {
        oval(b,z,6*s,9*s,'#8a173c',a-PI/2);
        oval(b+cos(a)*3,z+sin(a)*3,5*s,7*s,'#ff5a69',a-PI/2);
        oval(b,z-4,2*s,3*s,'#ffb592');
      }
    }
    blossom(x,y,s,rand(0,6),false);
  }
}



// 水阁的灯，不与近处的大红灯笼争亮。
function windows() {
  for(const [x,y,w,b] of [[173,675,144,34],[834,721,115,32]]) {
    for(let a=x;a<x+w;a+=18) {
      dash(a,y-2,a,y+b,'#69435c87',2);
      for(let i=0;i<4;i++) {
        const z=a+4*i;
        dash(z,y,z+4,y+6,'#a65f4f80',1.4);
        dash(z+4,y,z,y+6,'#a65f4f80',1.6);
        dash(z+2,y+4,z+2,y+b,'#814e5652');
      }
    }
  }
  for(const [x,y] of [[184,687],[309,687],[854,717],[904,714]]) {
    dash(x,y-28,x,y,'#4d2945',2);
    glow(x,y,59,55,'#ff9137b3','#fa7d2757');
    oval(x,y,9,13,'#de3926');
    oval(x,y-1,7,11,ring(x,y,11,'#ffef88','#fe9c26','#db3f24'));
    box(x-4,y+11,8,2,'#ffce6d');
    dash(x,y+14,x+.5,y+21,'#df6542',2);
  }
}
function posts(){
  pair(()=>{
    for(let x of [204,404]) {
      dash(x-10,800,x-10,868,'#e99767',1.8);
      box(x-17,854,33,4,'#a94e4c');
      box(x-17,816,34,2,'#63384c');
      shape([x-4,804,x,799,x+5,804,x,811],'#dfa05c');
      oval(x,769,8,9,v(759,778,'#f2ae6a','#7c4651'));
      dash(x-18,782,x+8,782,'#ffc572',1.5);
    }
    for(let i=0;i<3;i++) {
      const x=231+i*100;
      box(x-6,830,4,29,'#f5946352');
      for(let a of [0,48]) {
        const u=x+a;
        line('M'+u+' 826 l9 0 7 9 -7 10 -10 0 -6 -9 7 -10','#86444d',4);
        dash(u+3,844,u+3,860,'#763847',5);
        dash(u+3,820,u+3,826,'#763847',4);
      }
    }
  });
}

// 青盆年桔，叶的两面分别承天光和石庭的反光。
function leaf(x,y,s,a) {
  at(x,y,s,a,()=>{
    brush('M0 0Q-2 -20 16 -25Q25 -30 29 -35C43 -11 21 6 0 0Z',v(-34,2,'#519582','#22605b','#193354'),'#301e39',1.8);
    brush('M1 -1Q13 -15 26 -27Q18 -10 1 -1','#87ae73');
    line('M6 -15Q8 -21 21 -27','#ffc772ac',1.4);
  });
}
function orange(x,y,r) {
  at(x,y,r/18,rand(-.7,.6),()=>{
    brush('M-1 -14C-25 -22 -24 16 -4 18C19 23 26 -18 1 -14Z',ring(-4,-8,29,'#ffe672','#ffb324','#f4661c','#af2923'),'#611a2a',1.8);
    brush('M-10 -6Q-7 -15 2 -9Q-6 -9 -10 -6','#fff8ac');
    shape([-7,-14,-2,-12,1,-8,2,-13,7,-15,2,-15,0,-20,-2,-15],'#4c5533');
    oval(-11,-3,2.5,1.7,'#fff8ac');
    for(let i=0;i<12;i++) oval(rand(-8,9),rand(1,12),rand(.3,1.2),.8,'#b6462570');
  });
}
function citrus() {
  at(1037,941,.96,0,()=>{
    glow(-7,124,186,36,'#321d459d','#542a499c');
    oval(1,116,76,14,'#5320409a');
    brush('M-79 -7L-41 111Q-20 126 42 113L78 -7Z',h(-76,77,'#294052','#518d8c','#266171','#153553','#49263f'),'#4e293a',5);
    line('M-54 80Q0 92 55 80M-50 96Q0 109 51 96','#dd8760',4);
    line('M-53 86Q0 98 54 86','#49293d',3);
    for(let i=-1;i<=1;i++) {
      at(i*34,47-i*i,1,0,()=>{
        line('M-19 0Q-8 -3 0 -23Q6 -5 20 0Q8 4 0 22Q-6 6 -19 0','#db9261',2);
        shape([-7,0,0,-10,7,0,0,10],'#e6a568');
        oval(0,0,3,4,'#743249');
      });
    }
    line('M-85 4Q-11 17 86 4','#1c2746',11);
    line('M-85 1Q-11 15 86 1','#ffbd6e',6);
    oval(0,-5,87,15,'#936051');
    dash(0,-7,-22,-149,'#65213e',8);
    dash(-22,-96,30,-121,'#69233c',7);
    dash(-12,-56,-64,-108,'#672441',5);
    for(let i=0;i<20;i++){
      const x=rand(-70,65),y=rand(-116,-19);
      dash(0,1,x,y,'#50223a',5);
      leaf(x,y,rand(.6,1.1),rand(-3,2));
    }
    for(let [x,y,r] of [[20,-124,21],[-23,-144,16],[-64,-113,20],[-21,-90,21],[46,-86,20],[19,-68,22],[-87,-52,17],[-59,-44,22],[37,-24,19],[-11,-23,19]]){
      leaf(x,y+7,.9,x>0?.8:-1.8);
      orange(x,y,r);
      leaf(x,y-11,.71,rand(-2,1.65));
    }
    leaf(-14,-6,1.24,-2.77);leaf(-65,-20,.92,-2.16);
    leaf(16,-9,1,1.27);
    // 垂一枚小红封。
    line('M-26 -93Q-18 -59 -45 -27','#fdc866',2);
    at(-43,-33,.88,.26,()=>{
      box(-15,1,32,50,'#72314b');
      box(-15,0,30,49,'#c71f22');shape([-15,0,15,0,15,7,0,13,-15,7],'#ff5534');
      oval(0,12,4,4,'#ffce55');shape([-10,29,0,19,10,29,0,39],'#f9ac35');oval(0,29,5,5,'#b93020');
    });
  });
}

function petal(x,y,s,a,ground) {
  at(x,y,s,a,()=>{
    if(ground) oval(2,5,12,3,'#80304e50');
    brush('M-10 0Q-2 -11 7 -6L7 -3Q14 -3 10 0Q3 7 -10 0',v(-6,4,'#ffe4bc','#ff8584','#df4052'),'#a83a4694',1);
    line('M-5 0Q1 -2 5 -2','#ffe9bf',1.5);
  });
}
function gardenFloor() {
  // 花影退到画面下沿，中间保留接地的一圈亮石。
  for(let side of [-1,1]) {
    const x=540+side*514;
    glow(x,1312,481,263,'#31204282','#52305642');
    c.save();c.translate(x,1324);c.scale(-side,1);
    for(let [d,w] of [
      ['M-98 18Q67 -35 170 -69Q239 -70 268 -56L339 -64L371 -85',7],
      ['M120 -48Q194 -79 257 -151',4],
      ['M172 -68L270 -36L326 17',5],
      ['M48 -14L106 -167L142 -188',4]
    ])line(d,'#42245137',w);
    for(let i=0;i<72;i++) {
      const x=rand(0,340),y=rand(-137,29);
      if(x>220&&y<-91)continue;
      for(let j=0;j<5;j++) oval(x+sin(j*1.257)*8,y+cos(j*1.257)*6,8,5,'#42245118',j*.63);
    }
    c.restore();
  }
  // 正中留亮，页脚题句落在光里。
  glow(540,1347,562,181,'#ffdc9edb','#ffd68faf');
  glow(535,1335,427,108,'#ffd89475','#ffdfa23e');
  citrus();
  for(let [x,y,s,a] of [[248,537,.55,1.5],[639,385,.66,-.6],[352,454,.54,1.7],[811,501,.5,-.5],[226,558,.67,2.1],[896,996,.79,.39],[158,1023,.74,-.76],[160,1190,1.1,.1],[204,1180,.8,-.5],[248,1251,1,-.4],[390,1219,.94,-.41],[968,1071,.91,.35],[792,1169,.88,-.67],[862,1202,.81,.25],[837,1207,1.33,-.08],[970,1116,1.12,.85],[618,1242,.96,.13],[722,1231,.53,-.38],[981,1385,1.12,.42],[809,1251,1.1,.4]]) {
    petal(x,y,s,a,y>950);
  }
  // 近处探进画幅的花枝。
  at(-25,1176,.95,.092,()=>{
    for(let [d,w] of [['M-49 -113Q9 -70 55 -21L166 -45L219 -23',7],['M-38 -174L19 -73L33 -21L127 27L251 35L324 87',12],['M54 0L92 -72L74 -134',5],['M119 17L139 -33L182 -75',4]]){
      line(d,'#3c1f35',w+2);line(d,'#71343d',w);
    }
    for(let [x,y,s] of [[19,-63,1.65],[38,-35,1.32],[56,0,1.53],[74,-73,1.41],[99,-86,1.02],[79,-127,.89],[117,20,1.32],[118,-30,1.14],[151,-58,.94],[180,-71,.91],[166,-32,1.32],[176,39,1.17],[221,-21,.87],[236,31,.83],[264,50,1.1],[308,83,.79],[322,86,.52]]) {
      blossom(x,y,s,rand(-3,3),false);
      oval(x+13*s,y-15*s,6*s,9*s,'#f24057',.5);
    }
  });
}


// 瓦当和木雕的金线只落在朝灯的一面。
function detail() {
  pair(()=>{
    line('M0 305Q144 329 236 283M160 373H213L215 359','#ffd0768c',2);
    line('M174 318Q227 317 253 283L238 317Q222 326 177 327','#e47636ab',3);
    for(let x of [18,78]) {
      at(x,334,.8,0,()=>{
        line('M-28 8L-20 10Q-11 12 -8 4Q-7 1 -11 1Q-15 0 -15 4Q-14 10 -4 4L4 -5Q13 -11 21 -2L23 4L34 3','#ed9d53',2);
        oval(8,4,4,2,'#e6a451',-.6);
      });
    }
    for(let [x,y] of [[15,696],[15,478],[55,478],[54,842]]) {
      oval(x+1,y-6,2.3,1.5,'#ffd368');
    }
    line('M57 887H166M61 856H166M47 919H184','#f4bc88',1.5);
    for(let x=66;x<164;x+=24) {
      line('M'+x+' 862q10 11 5 19m-7 -5q-3 -8 2 -12','#db9873',1.7);
    }
    line('M94 895H119L130 903H148L157 898M65 901H82L90 897','#f4bc8887',2);
    for(let i=0;i<70;i++) oval(rand(73,154),rand(711,810),.75,rand(2,22),'#e28a580c');
    for(let i=0;i<17;i++) {
      const u=rand(3,170);
      dash(u,951,u+rand(-8,16),952,'#2f1d3a89',2);
    }
    glow(112,951,140,23,'#39254073','#3e264b56');
    glow(129,369,146,161,'#ff823236','#ed561a14');
    glow(50,571,164,589,'#953c2014','#25124413');
    // 瓦面上的折光。
    for(let i=0;i<90;i++) {
      const x=rand(-3,233),y=rand(139+x*.36,255);
      dash(x,y,x+rand(3,9),y+rand(3,8),pick(['#abc8dd2f','#0e253f17','#cce1dd14']),1.1);
    }
    // 靠里的一排石砖压着水边的软反光。
    for(let x=165;x<540;x+=65) {
      const y=915-x/26;
      dash(x,y,x+7,y-15,'#42243e7a',2);dash(x+1,y,x+9,y-13,'#d081605e',1.5);
    }
  });
  glow(307,543,101,125,'#fcb26c3d','#ffc38724');
  glow(303,680,138,104,'#ffcf9032','#ec835222');
  for(let x of [257,867]) {
    for(let i=0;i<90;i++) {
      let y=rand(758,808);
      oval(x+rand(-80,70),y,rand(1,13),rand(.4,1.6),pick(['#ffdaa641','#d777574c','#71516a46']));
    }
  }
}
function buds() {
  for(const [d,w] of [
    ['M183 95Q237 103 261 169L281 175Q257 99 183 95Z',3],
    ['M425 252Q444 264 445 301L451 305Q451 257 425 252Z',1],
    ['M846 131Q830 160 782 159L820 172Z',1],
    ['M71 38Q108 83 129 136Q142 117 166 126L140 97Z',1]
  ])brush(d,'#583041','#44203a',w);
  line('M261 164Q242 108 201 100M339 218Q349 233 361 235M841 140L821 158L792 161','#ad5848',2);
  for(let [x,y,s] of [[347,222,.72],[281,159,.94],[242,132,.81],[449,258,.8],[503,305,.69],[747,239,.88],[694,225,.72],[898,99,1.07],[802,159,1.35],[131,114,.88]]){
    if(x===503)line('M479 332Q487 314 503 305','#4d253e',2);
    blossom(x,y,s,.2,false);
    line('M'+x+' '+y+'l11 -14','#6a3342',2);
    oval(x+13,y-15,4,6,'#fe8286',.62);oval(x+14,y-18,2,2,'#ffe3b0');
  }
}

function finish() {
  const dst=createCanvas(width,height), g=dst.getContext('2d');
  g.imageSmoothingQuality='high';g.drawImage(paint,0,0,width,height);
  const img=g.getImageData(0,0,width,height), a=img.data;
  for(let i=0;i<a.length;i+=4){
    const t=(rand()+rand()-1)*9;
    for(let j=i;j<i+3;j++) a[j]+=t;
    assert.equal(a[i+3],255);
  }
  g.putImageData(img,0,0);
  fs.writeFileSync(path.join(process.argv[2]||__dirname,'yard.webp'),dst.toBuffer('image/webp',95));
}
night();
windows();
courtyard();
posts();
portal();
eaves();
detail();
plum();
buds();
lamp(210,367,.89);
lamp(869,358,.85);
gardenFloor();
finish();
