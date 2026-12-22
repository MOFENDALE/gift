// 灯火平安镇 · 雪落长桥。所有曲线与笔触均以 1170 × 2532 为坐标。
const { createCanvas, Path2D } = require('@napi-rs/canvas');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const W = 1170, H = 2532, S = 2;
const paper = createCanvas(S*W,S*H), c = paper.getContext('2d');
c.scale(S,S);
c.lineCap = c.lineJoin = 'round';
const {PI, sin, cos, abs, floor, sqrt} = Math;
let seed;
function rand(lo=0,hi=1) {
  seed = (Math.imul(seed,1664525)+1013904223)>>>0;
  return lo+(hi-lo)*seed/4294967296;
}

const pick = a=>a[floor(rand(0,a.length))];
const tau=PI*2;
function wash(g,cols) {
  cols.forEach((k,i)=>g.addColorStop(i/(cols.length-1),k));
  return g;
}
const linear = (x,y,a,b,...cols)=>wash(c.createLinearGradient(x,y,a,b),cols);
const v = (y,a,...cols)=>linear(0,y,0,a,...cols);
const h = (x,a,...cols)=>linear(x,0,a,0,...cols);
const rad = (x,y,r,...cols)=>wash(c.createRadialGradient(x,y,0,x,y,r),cols);
function dab(x,y,w,h,col,tilt=0) {
  c.beginPath(); c.ellipse(x,y,w,h,tilt,0,tau); c.fillStyle=col;c.fill();
}
function box(x,y,w,h,col) {
  c.fillStyle=col; c.fillRect(x,y,w,h);
}
function pen(d,col,ink,w=1) {
  const p=typeof d==='string'?new Path2D(d):d;
  if(col){c.fillStyle=col;c.fill(p)}
  if(ink){c.strokeStyle=ink;c.lineWidth=w;c.stroke(p)}
  return p;
}
const stroke=(d,col,w)=>pen(d,null,col,w);
function dash(x,y,x1,y1,col,w=1) {
  c.beginPath(); c.moveTo(x,y); c.lineTo(x1,y1); c.lineWidth=w; c.strokeStyle=col;c.stroke();
}
function pathOf(pts) {
  const p=new Path2D(); p.moveTo(...pts[0]);
  for(let i=1;i<pts.length;i++)p.lineTo(...pts[i]);
  return p;
}
function inside(p,f) {
  c.save(); c.clip(p); f();c.restore();
}
function at(x,y,s,r,f) {
  c.save(); c.translate(x,y); c.rotate(r);c.scale(s,s);f();c.restore();
}
function glow(x,y,w,b,tint,mid=tint.slice(0,7)+'22',rot=0) {
  c.save(); c.translate(x,y); c.rotate(rot); c.scale(w,b);
  box(-1,-1,2,2,rad(0,0,1,tint,mid,tint.slice(0,7)+'00'));
  c.restore();
}
function star(x,y,r,col) {
  glow(x,y,3*r,3*r,col.slice(0,7)+'66');
  at(x,y,r,.14,()=>pen('M0 -1Q.05 -.07 .65 0Q.04 .06 0 1Q-.04 .05 -.65 0Q-.05 -.07 0 -1',col));
}
function speck(x,y,w,b,cols,n,r,tilt=0) {
  for(let i=0;i<n;i++) {
    const a=rand(0,tau),t=sqrt(rand()),d=t*w*cos(a),s=rand(.14,1)*r;
    dab(x+d,y+t*b*sin(a)+d*tilt,s,s*rand(.10,.47),pick(cols),tilt+rand(-.25,.25));
  }
}
const chalk=['#c5e5ffe0','#e9f5ff','#f7f6fe','#b7d7ffb0'];
const honey=['#ffcc62','#fff1aa','#ffa344','#ffdb85'];
const gold='#ffda83';
function sky() {
  seed=733;
  box(0,0,W,1060,v(0,950,'#0c1837','#112550','#1c3b70','#27629c','#5295b9','#a5c5cc','#ffc493'));
  glow(420,662,442,252,'#f7c7cb52','#eda6da12',-.16);
  glow(1022,403,270,360,'#9065a05f');
  // Long banks of broken cloud with narrow washes along the lit edges.
  for(let k=0;k<45;k++) {
    const x=rand(-200,1300),y=rand(280,764);
    if(x>185&&x<906&&y<471)continue;
    const sign=pick([-1,1]),t=rand(-.1,.05);
    for(let i=0;i<9;i++){
      const u=x+i*sign*24,b=y+(u-x)*t+8*sin(i*.8);
      glow(u,b,rand(58,120),rand(8,28),'#fcd1dc11','#f2cad00c');
      speck(u,b,56,11,['#faf0ca09','#afd5ed09'],9,27,t);
    }
  }
  for(let i=0;i<316;i++) {
    const x=rand(0,W), y=rand(0,708), s=rand()**7;
    dab(x,y,.45+s*1.6,.5+s*1.5,pick(['#fff6de80','#e1f7ffad','#b5e4ff73']));
    if(s>.76)glow(x,y,12,12,'#b7dbff51');
  }
  for(const a of [[352,260,7],[796,83,9],[552,486,6],[881,318,5],[272,523,8]])star(...a,'#ffedc2');
  // A sliver of light above the ridge.
  glow(759,541,164,154,'#ffe0aebd','#efe4ca41');
  pen('M786 485 C696 510 735 622 812 567 C749 639 668 510 786 485Z',
    linear(725,510,794,558,'#fffddc','#fff9c2','#ffc77f'));
  for(let i=0;i<6;i++)speck(794+i*14,568+i*1.1,91,8,['#82b1d32c','#ffeeb523'],15,44,.054);
  for(const [x,y,s] of [[274,545,.76],[377,592,.56],[421,531,.6],[511,561,.97],
    [565,617,.56],[342,670,.4],[647,510,.59],[659,706,.42],[848,469,.42],[873,586,.5],[1114,535,.62]]){
    at(x,y,s,rand(-.17,.17),()=>{
      glow(0,0,26,36,'#ffae6a76');
      pen('M-5 -7Q0 -10 6 -7L4 6Q0 8 -3 6Z',v(-9,7,'#ed633e','#ffd581','#fffac5'));
      dab(0,6,2.8,.8,'#ff9144');
    });
  }
}
function mountains(y,pts,base,light,shade,n) {
  const points=[];let z=0;
  for(let i=1;i<pts.length;i++){
    const [a,b]=pts[i-1],[x1,y1]=pts[i];
    for(let x=a;x<x1;x+=2) {
      z=z*.86+rand(-2,2);
      points.push([x,y+b+(y1-b)*(x-a)/(x1-a)+z+sin(x*.06)*2+5*sin(.025*x)]);
    }
  }
  const outline=pen(pathOf([...points,[W,992],[0,992]]),v(y-10,950,base,shade));
  inside(outline,()=>{
    for(let i=0;i<n;i++) {
      const [x,b]=pick(points);
      dash(x,b-5,x+rand(-1,41),b+rand(21,142),pick([shade+'1c',base+'21',light+'0e']),rand(2,32));
      if(i%7===1) speck(x,b+10,24,12,[light+'60',light+'40'],10,10,rand(-.9,-.2));
    }
  });
  stroke(pathOf(points),light+'78',1.8);
  for(let i=0;i<30;i++)glow(rand(0,W),rand(y+120,899),rand(120,360),rand(12,60),'#f7dadd3a');
}
function pine(x,y,s,tone,frost) {
  at(x,y,s,rand(-.18,.18),()=>{
    dash(0,0,0,-66,tone,1.5);
    for(let j=0;j<24;j++){
      const a=rand(0,53),k=pick([-1,1]),b=(3+a*.21)*k*rand(.58,1.25);
      dash(0,a-64,b,a-57,tone,rand(1,4));
      speck(b*.7,a-60,abs(b)*.66,5,[tone],7,4,.6*k);
      if(rand()>.6)dab(b*.83,a-63,abs(b)*.42,1.3,frost,k*.45);
    }
  });
}
function ridges() {
  seed=2642347;
  mountains(556,[[0,122],[74,67],[120,81],[202,13],[236,55],[260,39],[377,138],[438,99],[468,115],[538,62],[566,81],[580,74],[675,146],[752,124],[842,29],[910,80],[1035,-6],[1109,49],[1172,20]],'#5991bb','#ffe1cd','#f2ccbd',530);
  mountains(648,[[0,59],[158,-22],[215,35],[268,22],[347,112],[439,47],[515,114],[640,87],[683,117],[812,10],[877,42],[908,28],[968,63],[1130,-35],[1172,13]],'#305b8c','#bad3ed','#91acc4',660);
  mountains(735,[[0,49],[92,-11],[274,88],[325,59],[372,66],[441,27],[501,61],[520,44],[668,134],[750,56],[856,94],[999,-16],[1172,-60]],'#254574','#78b6d2','#668cae',440);
  for(let i=0;i<540;i++){
    const x=rand(0,W),y=834+25*cos(x*.024)-.083*abs(x-560)+rand(0,65);
    pine(x,y,rand(.16,.58),'#34578095','#9cc2ea99');
  }
  glow(590,833,635,109,'#ffbb8688','#fdbe9677');
}

// 拱桥那一岸。长窗逐扇分亮暗，檐角高，积雪在瓦垄两边存住。
function lamp(x,y,r) {
  glow(x,y,r*3.8,r*4,'#ff8f35b3','#ff813036');
  dash(x,y-r*1.7,x,y+r*1.88,'#7c392d',r*.24);
  dab(x,y,r,r*1.16,rad(x-r*.16,y+r*.1,r*1.3,'#fff7b1','#ffb735','#fc5128','#7a2432'));
  dash(x-r*.47,y-r*1.09,x+r*.47,y-r*1.09,'#ffbc52',r*.26);
  dash(x-r*.39,y+r*1.09,x+r*.39,y+r*1.09,'#ffcd64',r*.24);
  dash(x,y+r*1.4,x,y+r*1.89,'#fb712e',r*.2);
}
function windowPane(x,y,w,b,sun) {
  const a=pick(sun?['#ffae53','#ff8e36','#ffe487','#f69544']:['#8e615e','#ce805d','#503d59','#855563']);
  if(sun)glow(x+w*.5,y+b*.85,w*1.7,b*1.32,'#ff7f1b91','#ff45201c');
  box(x-1,y-1,w+2,b+3,'#241832');
  box(x,y,w,b,v(y,y+b,sun?'#b24223':'#573449',a,sun?'#ffeb97':a));
  const ink=sun?'#842f1fbe':'#241b33c2';
  for(let k=1;k<5;k++)box(x+k*w/5,y,w*.046,b,ink);
  for(const q of [.18,.73,.82])box(x,y+b*q,w,1,ink);
  box(x,y+b,w,1.6,sun?'#ffb44a':'#854349');
}
function roof(x,y,w,t,peak=0) {
  at(x,y,1,0,()=>{
    const d=w*.5, ridge=peak?0:w*.22;
    const under='M'+(-d)+' -8Q0 13 '+d+' -8';
    // 拱眼、檐枋和瓦当
    box(-w*.4,-3,w*.8,19,v(0,16,'#ed8045','#792b29','#331a2a','#763533'));
    for(let a=-d+9;a<d-7;a+=7){
      let b=2-11*(a/d)**2;
      box(a-1,b,6,8,'#4e2532'); box(a,b+4,4,3,'#bd5930');box(a+1,b+7,2.4,1.4,'#ffd673');
    }
    stroke(under,'#281c31',7);
    stroke(under,'#dc7132',2.3);
    const down=a=>t*(1-.68*a*a), lip=a=>-t*.43*a**4-2*a*a;
    const edge=[],top=[];
    for(let j=-32;j<=32;j++){
      const a=j/32;edge.push([d*a,lip(a)]);
      top.push([ridge*a,peak?-t:-t*(1+.18*a*a)]);
    }
    const l=pathOf([...top,...edge.slice().reverse()]);
    pen(l,v(-t,0,'#0e1b38','#193357','#335373','#20314d'),'#21192e',3);
    inside(l,()=>{
      glow(0,-t*.4,w*.4,t,'#4387a6a4');
      for(let j=-d;j<d;j+=6){
        const f=j/d,b=lip(f);
        stroke(`M${j} ${b}Q${j*.76} ${b-down(f)*.34} ${ridge*f} ${-t*1.23}`,'#111932',2);
        stroke(`M${j-1.4} ${b}Q${j*.76-2} ${b-down(f)*.34} ${ridge*f-1} ${-t*1.23}`,'#8bafcd88',1.25);
      }
    });
    if(!peak){
      stroke(pathOf(top),'#212447',8);stroke(pathOf(top),'#96bada',4);
      for(let i=0;i<w/3;i++){
        const a=rand(-1,1);
        dab(ridge*a,-t*(1+.18*a*a)-2,rand(1,6),rand(1,3),pick(chalk),-.12*a);
      }
    }
    stroke(pathOf(edge),'#11182f',6);
    for(let a=-d;a<d;a+=6)dab(a,lip(a/d),2.6,2.7,'#a04c33');
    for(const side of [-1,1]){
      const x=side*d,r=side*ridge;
      stroke(`M${r} ${-t}Q${x*.78} ${-t*.36} ${x} ${lip(1)}q${side*5} -2 ${side*6} -8`,'#102040',6);
      stroke(`M${r} ${-t-2}Q${x*.78} ${-t*.36-3} ${x} ${lip(1)-3}l${side*5} -5`,'#9dbcdc',3.5);
      dash(x,lip(1),x,lip(1)+10,'#804336',1);
      dab(x,lip(1)+11,2,3,gold);
    }
    for(let a=-d;a<d;a+=3.2){
      const q=a/d,b=lip(q)-4;
      dab(a,b,4,rand(1.2,4.2),'#92b9d6',-.5*q**3);
      if(rand()>.15)dab(a,b-2,4,rand(.75,2.7),pick(chalk),-.45*q**3);
    }
  });
}
function storey(w,y,b,lights,side=1) {
  const e=w*.5;
  box(-e,y,w,b,v(y,y+b,'#231628','#914032','#542435','#251e3a'));
  const n=Math.max(2,Math.round(w/29)),a=w/n;
  for(let i=0;i<n;i++){
    const x=-e+i*a;
    windowPane(x+3,y+11,a-6,b-18,rand()<lights);
    box(x-2,y,4.5,b,'#4a1a27');box(x,y,1,b,'#ff9634aa');
  }
  box(e-2,y,5,b,'#472531');
  // 雀替
  for(let i=0;i<=n;i++){
    let x=-e+i*a;
    pen(`M${x-9} ${y+6}l9 11 10 -11`,'#9a482e','#e78d44',1.3);
  }
  if(side){
    box(-e-5,y+b-18,w+10,4,'#472139');
    for(let i=-e-5;i<e+8;i+=10){
      box(i,y+b-16,3.4,16,'#481d28');box(i,y+b-14,1.4,10,'#ed8330');
    }
    for(let k=0;k<2;k++){
      const a=y+b-18+15*k;
      box(-e-6,a,w+12,4,'#271b31');box(-e-8,a-1,w+16,2,k?'#bd643f':'#fcad65');
    }
  }
}
function spire(x,y,s,levels) {
  at(x,y,s,0,()=>{
    const top=-(levels-1)*52-54;
    dash(0,top,0,top-43,'#472037',4);dash(1,top,1,top-42,'#ffc066',1.5);
    for(let i=0;i<5;i++)dab(0,top-6*i,10-i,2.5,gold);
    dab(0,top-34,4,6,'#ffe299');star(0,top-38,10,'#ffee9a');
    for(let i=0;i<levels;i++){
      const y=-52*i,a=170-i*13;
      storey(a*.66,y,i?49:91,.98);
      roof(0,y+3,a+13,i===levels-1?57:37,i===levels-1);
      for(const m of [-1,1])lamp(m*(a*.4+1),y+18,i%2?4:5);
      glow(0,y+30,87,29,'#ffa22d68');
    }
  });
}
function shop(x,y,s,w,tall,light) {
  at(x,y,s,0,()=>{
    const a=w*.72,e=a*.5;
    box(-e,-75,a,79,linear(-e,-22,e,4,'#383650','#985c4d','#3f3043'));
    for(const k of [-1,1]){
      box(k*e-8,-72,16,69,'#49364d');box(k*e-6,-54,10,46,'#926357');
    }
    const n=Math.floor(a/32);
    for(let i=0;i<n;i++)windowPane(-e+13+i*(a-22)/n,-54,(a-22)/n-6,43,rand()<light);
    if(tall){
      storey(a,-127,62,light);
      roof(-3,-128,w,rand(36,57));
    }
    roof(0,-66,w+5,tall?21:42);
    for(let j=-e+26;j<e-6;j+=47)lamp(j,-43,rand(6,10));
    for(let j=-e;j<e;j+=w*.17){
      box(j,-60,6,61,'#4b1b29');box(j+1,-59,1,58,'#bf5939');
    }
    box(-e-8,-8,a+16,11,'#252439');box(-e-11,-10,a+22,4,'#985e4e');
    glow(0,-28,w*.56,43,'#ff812937');
  });
}
// 乌篷船，留一线舱光
function boat(x,y,s) {
  at(x,y,s,0,()=>{
    pen('M-85 -17Q-19 -2 75 -14L104 -25L88 -3Q57 9 -66 2Z','#251e31','#18203d',2);
    stroke('M-80 -13Q25 8 101 -20','#da8045',2.6);
    pen('M-54 -15Q-54 -57 -28 -54L19 -54Q50 -54 49 -13Z',h(-55,53,'#132442','#48527d','#1d2744','#170f23'));
    for(let j=0;j<4;j++)stroke(`M${-47+j*17} -13q1 -34 20 -40`,'#99827f',1.6);
    pen('M9 -13C6 -65 47 -62 47 -13Z',v(-50,-12,'#b1462a','#ffcb62'),'#201930',4);
    stroke('M26 -47V-13M13 -24H44M12 -31H42','#85312c',3);
    dash(69,-14,69,-66,'#2d2238',2);dash(64,-62,92,-62,'#231f36',3);
    lamp(84,-46,9);
    glow(29,-18,55,40,'#ff9b277e');
  });
}
function banks(){
  seed=931;
  glow(258,820,259,184,'#ffe8b5b3');
  spire(464,828,.59,4);
  for(let j=0;j<3;j++){
    gables(j);
    const s=.23+.14*j;
    for(let x=-22;x<W+50;){
      const w=rand(95,227);
      shop(x,852+56*j+rand(-29,18),s*rand(.81,1.3),w,rand()>.41,.74);
      x+=w*s*.74;
    }
    box(0,700,W,320,v(700,970,'#427bb300','#7199bf38','#ffc78d69'));
  }
  glow(445,882,370,154,'#f4cda994');
  spire(930,837,1.04,5);
  for(let i=0;i<26;i++)pine(rand(778,1062),935,rand(.53,1.67),'#292c48','#97b3cf');
  box(0,941,W,84,v(941,1020,'#48465c','#51465d','#6f6772'));
  for(let x=-45;x<1250;x+=rand(80,122))shop(x,976+rand(-7,3),rand(.51,.88),rand(116,208),rand()>.4,.86);
  for(let x=60;x<W;x+=36){
    const y=980;
    box(x,y,3,22,'#272136');dash(x,y,x+37,y,'#feb365',1.6);
    if(rand()>.5)lamp(x,y-3,3);
  }
  for(let i=0;i<155;i++)dab(rand(0,W),rand(985,1006),rand(2,27),rand(1,2),'#23274044');
  glow(591,936,447,207,'#7599b8b9','#89a0b973');
  glow(563,920,271,140,'#b3b0b060');
  for(let j=0;j<21;j++)pine(rand(-30,126),941,rand(.92,2.76),'#192239','#7094c3');
  shop(42,966,1.3,144,true,.85);
  boat(251,1016,.67);
}

// 身后拱桥只在左畔。拱券和栏柱沿不同半径排布，水底比天际略亮。
function festoon(a,b,lift,n,r) {
  const pos=t=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t+4*lift*t*(1-t)];
  stroke(pathOf(Array.from({length:50},(_,i)=>pos(i/49))),'#482e3c',r*.31);
  for(let i=0;i<n;i++){
    const t=(i+.5)/n, [x,y]=pos(t);
    lamp(x,y+1.53*r,r*(1+.09*cos(3*i)));
    if(i<n-1)dab(...pos(t+.5/n),r*.27,r*.3,'#ffe098');
  }
}
function post(x,y,s,lit) {
  at(x,y,s,0,()=>{
    box(-6,-44,12,50,h(-6,7,'#3e3851','#906769','#47354b'));
    box(-7,-47,14,6,'#38263b');
    box(-9,-50,18,4,'#ae8273');
    dab(0,-51,9,3,'#cce3f2');
    if(lit){
      glow(0,-66,61,85,'#ff802ab3','#ff792323');
      pen('M-11 -78H11L9 -52H-8Z',rad(-1,-61,18,'#fffcc4','#ffca50','#fd6a26'),'#7a3226',2.3);
      for(const a of [-6,5])dash(a,-78,a*.75,-52,'#ad481e',1.6);
      pen('M-17 -76Q-8 -77 0 -87Q8 -77 17 -76L13 -73H-14Z','#673744','#211f37',2);
      stroke('M-14 -78Q-7 -79 0 -86Q8 -79 14 -78','#fbf4df',3.5);
      dab(0,-89,3,4,gold);
      glow(0,-62,28,28,'#ffd1578a');
    }else{
      dab(0,-57,6,6,'#766781');dab(-1,-60,6,3,'#eefaff');
    }
  });
}
function stoneBridge() {
  seed=9483;
  const upper=x=>786+(x<241?168:198)*(1-cos((x-241)*.00421))+.021*(x-241);
  const edge=b=>pathOf(Array.from({length:82},(_,i)=>[-72+i*8,upper(-72+i*8)+b]));
  for(let a of [-9,0,19,33])stroke(edge(a-46),'#313a59',4);
  const face=edge(-4);
  face.lineTo(585,1018);face.lineTo(423,1018);
  face.bezierCurveTo(406,771,84,762,67,1018);
  face.lineTo(-86,1018);face.closePath();
  // The near and far rims of the opening meet only at the capstone.
  pen('M52 1016C74 727 433 774 444 1017L377 1016C357 821 100 843 72 1017Z',
    h(54,426,'#292336','#131834','#45243a','#924030','#25192a'));
  pen(face,v(795,1020,'#74546a','#605572','#40476a','#172848'),'#202038',4);
  inside(face,()=>{
    glow(30,960,205,325,'#ee7626ca','#fe6d3120');
    for(let j=0;j<18;j++){
      const y=774+j*15;
      for(let x=-60-rand(0,38);x<555;){
        const k=rand(25,74);
        box(x,y,k-1,14,pick(['#ab847540','#38254445','#8f857c17','#261e3832']));
        dash(x+1,y+2,x+k-3,y+2,'#ffe0b431',1.6);
        dash(x,y+14,x+k-1,y+14,'#161938a3',1.6);
        x+=k;
      }
    }
    for(let i=0;i<1400;i++)dab(rand(-50,560),rand(778,1018),rand(.5,6),rand(.3,1.8),'#a29bb329');
  });
  const arc='M67 1016C84 762 406 771 423 1016';
  stroke(arc,'#232037',46);
  stroke(arc,v(799,1021,'#e5c19d','#b88c7e','#605275'),39);
  const a=(t,r)=>[245+r*sin(t),1016-1.05*r*cos(t)+2.6*sin(t)];
  for(let i=-10;i<=10;i++){
    const t=i*PI/21;
    dash(...a(t,161),...a(t,196),'#563549',2.2);
    dash(...a(t+.012,163),...a(t+.012,195),'#ffe1a266',1.4);
    dab(...a(t+.06,179),rand(4,8),6,'#ffe1a61e',t);
  }
  stroke(arc,'#593545',2);stroke(arc,'#ffcb735a',1.1);
  stroke(arc.replace('67 1016','47 1016').replace('84 762 406 771 423','66 734 425 748 443'),'#ffb652',3);
  // Warm relief on the single stone locking the arch.
  pen('M227 808L263 808L258 849Q245 855 232 849Z',v(809,852,'#ffc277','#cc8360','#914f47'),'#653947',2);
  dab(245,829,13,13.8,'#ffdf91');
  dab(245,828,12.7,13,'#754141');
  coin(245,828,14,'#ffdb89');
  for(const [q,b,col] of [[11,10,'#231d32'],[6,6,'#c3896a'],[-1,6,'#362c43'],
    [-7,6,'#463047'],[-19,4,'#9b6b62'],[-34,8,'#2e2339'],[-37,4,'#d8946d'],[-41,4,'#a2c6e1']])stroke(edge(q),col,b);
  for(let x=-46;x<567;x+=13)dash(x,upper(x)-34,x,upper(x)-6,'#362440',3.5);
  for(let i=-3;i<=4;i++){
    let x=i*82+234,y=upper(x);
    post(x,y,1.05,i%2===0);
    if(i<4) {
      festoon([x,y+4],[x+82,upper(x+82)+4],14,3,4);
      glow(x,y-3,68,32,'#ee862055');
    }
  }
  for(let i=0;i<180;i++){
    let x=rand(-20,570);
    dab(x,upper(x)-42,rand(1.3,5),rand(.7,2.1),pick(chalk),Math.atan2(upper(x+5)-upper(x),5));
  }
  for(const [x,y,w] of [[13,1019,139],[488,1017,183]]){
    box(x-w*.5,y-10,w,13,'#1b203c');
    box(x-w*.5,y-13,w,3,'#907177');speck(x,y-14,w*.51,3,chalk,55,8);
  }
  glow(465,927,186,156,'#7688a35c','#627fa444');
  // 桥头有一方压雪的小亭挑出岸线。
  at(615,1006,.69,0,()=>{
    for(let x of [-72,72]){
      box(x-6,-114,12,118,'#532e37');box(x+1,-110,2,110,'#ae624c');
      box(x-10,-13,20,15,'#423f56');
    }
    box(-83,-110,166,13,'#40263e');
    for(let i=-2;i<=2;i++)lamp(i*31,-84,7.6);
    roof(0,-115,225,62,1);
    jewel(0,-185,6);
    box(-110,-8,213,9,'#55364b');box(-110,-10,213,2,'#d58857');
    glow(0,-66,122,74,'#ffa63757');
  });
  glow(629,993,218,140,'#808fa475');
  for(let i=0;i<120;i++){
    const t=rand(-1.48,1.48);
    dash(...a(t,rand(166,188)),...a(t+rand(-.035,.035),rand(166,187)),pick(['#fcd68639','#34223e20']),rand(.3,1.7));
  }
  for(const x of [103,382]){
    glow(x,994,90,33,'#ff8f2e36');
    speck(x,1010,45,4,chalk,16,4);
  }
}
function gables(row) {
  const items = [
    [[661,849,.51],[751,851,.34],[426,861,.55]],
    [[520,902,.62],[711,942,.85],[798,895,.72]],
    [[617,953,.55],[380,959,.73],[102,962,.88]]
  ];
  for(const [x,y,s] of items[row]){
    at(x,y,s,0,()=>{
      pen('M-103 0V-75L-45 -116H44L92 -69V0Z',h(-90,96,'#224162','#857279','#614953'));
      pen('M-34 -5L-34 -80L12 -129L70 -75L70 0Z',v(-96,0,'#537b9f','#c7997f','#e6a163'));
      stroke('M-107 -77L-44 -121L14 -125L81 -65M-48 -67L12 -125','#293350',11);
      stroke('M-107 -81L-44 -126L14 -130L81 -70M-48 -72L12 -130','#bad5e1',5);
      windowPane(4,-78,27,26,true); windowPane(10,-40,27,36,true);
      lamp(-47,-45,7);box(52,-100,10,34,'#78546b');
    });
  }
  for(let i=0;i<20;i++){
    const [x,y]=pick(items[row]);
    pine(x+rand(-43,43),y+15,rand(.5,1.16),'#355376','#92afc9');
  }
}
function farWharf(){
  seed=784;
  glow(547,862,303,141,'#93a4c09a');
  // Closer waterside gallery to the right.
  pen('M895 1021L1174 1096V934L912 950Z','#201b33');
  for(let j=0;j<3;j++){
    const x=965+j*127,y=1008+j*26;
    at(x,y,1.09+j*.2,0,()=>{
      c.transform(1,.136,0,1,0,0);
      storey(102,-108,89,.96);
      if(j)storey(102,-183,75,.89);
      roof(0,j?-180:-105,149,38);
      for(let a of [-47,46]){
        dash(a,-83,a,29,'#3b2031',9);
        dash(a-3,-55,a-3,8,'#964930',2);
      }
      box(-67,-36,133,6,'#251931');
      box(-66,-41,132,3.5,'#ffd398');
    });
  }
  at(1130,812,1.48,.04,()=>roof(0,-17,226,58,true));
  festoon([828,882],[1190,856],68,12,8);
  festoon([899,943],[1208,986],56,10,9.5);
  glow(1054,973,246,114,'#ff8a2543');
  for(let i=0;i<40;i++){
    const x=rand(901,1180);
    dash(x,1013+(x-908)*.236,x+rand(1,49),1016+(x-908)*.236+6,'#e9a0596e',rand(.5,3));
  }
}
function reflection(){
  seed=210;
  const water=pen('M0 1018H520L825 998L925 1018L1170 1075V1580H0Z',
    v(1005,1550,'#304668','#365e85','#245d86','#144367','#0b274a'));
  inside(water,()=>{
    // 每行水波有自己的间距、相位和离岸距离。
    const snap=createCanvas(W,520),g=snap.getContext('2d');
    g.drawImage(paper,0,575*S,W*S,520*S,0,0,W,520);
    c.save();
    for(let y=1013;y<1464;y+=2){
      const step=y-999;
      c.globalAlpha=.58-.00122*step;
      const off=rand(-1,1)*(5+.097*step)+sin(step*.17)*8;
      const k=step*(.84+rand(-.068,.068));
      const u=rand(448,629),p=rand(839,983);
      for(const [x,w,b] of [[-60,u+60,443],[u,p-u,423],[p,W+60-p,452]]){
        c.drawImage(snap,Math.max(0,x+off),Math.max(1,b-k),Math.min(w,W-Math.max(0,x+off)),2.4,x,y,w,2.2);
      }
    }
    c.restore();
    glow(530,1151,512,200,'#6195aa6b','#3d799033');
    glow(875,1223,250,325,'#33599358');
    for(const [x,n,y,w] of [[68,150,1040,40],[222,119,1024,28],[309,135,1024,25],[447,124,1015,64],[621,57,1005,59],[789,102,1025,66],[939,173,1040,30],[1018,132,1038,42],[1137,270,1068,63]]){
      glow(x,y+33,w*1.8,296,'#ffbe4f82','#fb754135');
      for(let j=0;j<n;j++){
        const t=rand()**1.75,xx=x+rand(-1,1)*(w+51*t)*rand(),yy=y+t*377;
        const len=rand(2,17)*(1+t*.8);
        dab(xx,yy,len,rand(.45,2.7),pick(honey)+pick(['74','ac','4b','bb']),rand(-.09,.09));
        if(j%5===1)glow(xx,yy,len,8,'#ffc55958');
      }
    }
    for(let i=0;i<2400;i++){
      const x=rand(-10,1190),y=rand(1001,1550),k=(y-1000)/410,b=rand(1,31)*(k+.48);
      dab(x,y,b,rand(.45,2.4),pick(['#12285063','#17325286','#5cc8ec4b','#97d4eb46','#c0e8ff50']),rand(-.055,.055));
    }
    for(let i=0;i<112;i++){
    const x=rand(0,W), y=rand(1066,1500);
      glow(x,y,21,5,'#8bbdeed0');dash(x-6,y,x+9,y-.4,'#cde9fdb9',1.6);
    }
    glow(660,1307,470,380,'#396e8b87','#37649b58');
    glow(614,1096,358,133,'#2e5b865e','#3988a636');
  });
}
function lotus(x,y,s) {
  at(x,y,s,0,()=>{
    glow(0,27,99,70,'#ffbd4484');
    for(let j=0;j<44;j++){
      const yy=rand(5,89);
      dab(rand(-1,1)*rand(4,55),yy,rand(2,25),rand(.5,2.3),pick(honey)+'ae',rand(-.14,.14));
    }
    for(let j=0;j<3;j++){
      c.beginPath(); c.ellipse(0,1,54+21*j,10+5*j,0,j*.23,PI*1.47+j*.74);
      c.lineWidth=1.5;c.strokeStyle=j?'#ffcd814a':'#ffe990aa';c.stroke();
    }
    glow(0,-23,108,88,'#ffc35aaf','#ff963747');
    dab(0,1,43,7,'#371f45');
    for(let i=0;i<2;i++){
      for(let j=-2;j<=2;j++) {
        at(j*10,-i*2,i?.82:1,j*.57,()=>{
          pen('M0 3Q-26 -13 0 -39Q26 -13 0 3Z',v(-37,3,'#fff595','#ff9850','#dd3850','#941b40'),'#ffcf64',1.6);
          stroke('M0 -36Q-7 -13 -1 -3','#ffe777b2',1.8);
        });
      }
      if(!i){
        glow(0,-32,52,44,'#ffffb0');
        pen('M0 -26Q-12 -32 3 -59Q1 -53 8 -43Q13 -25 0 -26','#fffdd6');
      }
    }
    glow(0,-28,36,36,'#fff4af8c');
  });
}
function town() {
  sky();ridges();banks(); farWharf();stoneBridge();reflection();
  for(const p of [[193,1081,.35],[117,1123,.51],[293,1141,.4],[72,1207,.97],[394,1093,.23],[1090,1138,.32],[1010,1185,.48],[1092,1264,1.05]])lotus(...p);
}

// 河埠石台。光落在一块块青石上，左近右远，岸口不拦中间的水色。
function frost(x,y,w,r,t=0) {
  at(x,y,1,t,()=>{
    dab(0,3,w,r+3,'#20376060');
    dab(0,0,w,r,v(-r,r,'#f9f7fd','#c4dcfb','#7e96c8'));
    for(let i=0;i<w*.38;i++) {
      const a=rand(-1,1),d=sqrt(1-a*a)*r;
      dab(a*w,-d*.61,rand(1,w*.15+1),rand(.4,d*.32+.8),pick(chalk));
    }
  });
}
function coin(x,y,r,col) {
  at(x,y,r,0,()=>{
    for(let i=0;i<5;i++){
      c.rotate(tau/5);
      pen('M0 -.16C-.98 -.98 .98 -.98 0 -.16',col);
      dab(0,-.39,.057,.097,'#753d4460');
    }
    dab(0,0,.16,.16,col);
  });
}
function lotusFloor(){
  c.save(); c.translate(572,1810);c.scale(1,.381);
  for(const [r,w,col] of [[533,4,'#9150394c'],[526,5,'#ffd2857a'],[506,2,'#91503975'],[453,3,'#ffc66a87'],[448,3,'#91503960']]){
    c.beginPath();c.ellipse(0,0,r,r,0,0,tau);c.strokeStyle=col;c.lineWidth=w;c.stroke();
  }
  for(let i=0;i<24;i++){
    c.rotate(tau/24);
    for(const dx of [-1,1]) {
      c.save();c.scale(dx,1);
      stroke('M0 462C23 457 21 485 34 482C49 477 49 491 43 494C34 496 34 487 40 486 M5 496Q16 477 28 498','#995e4863',4);
      stroke('M0 465C23 460 21 488 34 485C49 480 49 494 43 497 M5 499Q16 480 28 501','#ffd57b96',3.3);
      c.restore();
    }
    dab(0,472,4,9,'#ffe49680');
    coin(62,474,19,'#ffdd86b0');
  }
  c.restore();
}
function terrace(){
  seed=138;
  const floor=pen('M-36 1530C84 1439 283 1422 556 1417Q934 1410 1200 1505V2580H-36Z',
    v(1415,2532,'#405178','#a48b8c','#b78671','#845961','#463953','#22253d'));
  inside(floor,()=>{
    glow(476,1810,788,559,'#ffe19c','#f5b769bd');
    glow(538,1791,628,282,'#ffe8acdc','#ffd4898c');
    glow(1002,1600,294,236,'#ff9a524e');
    const joints=[1412,1458,1516,1599,1726,1910,2198,2548];
    for(let i=0;i<joints.length-1;i++){
      const y=joints[i],b=joints[i+1];
      const w=207+i*44;
      const vanish=yy=>1+(yy-y)/(y-1110);
      const seam=(a,yy)=>a+(a-591)*(vanish(yy)-1);
      for(let x=-w+(i%2)*.56*w;x<1280;x+=w){
        const a=seam(x,b);
        const p=pathOf([[x,y],[x+w,y],[seam(x+w,b),b],[a,b]]);
        pen(p,pick(['#ffe6b409','#9a514414','#fff2da0c','#41275018']));
        inside(p,()=>{
          for(let j=0;j<55;j++){
            const g=rand(1,w*.13);
            dab(rand(x-62,x+w+51),rand(y,b),g,rand(.3,3),pick(['#55264112','#fffded1b','#2c244311']),rand(-.18,.18));
          }
          if(rand()<.54){
            const edgeY=y+rand(.15,.89)*(b-y);
            at(seam(x,edgeY),edgeY,rand(.33,1.3),0,()=>{
              pen('M0 -5L11 -3 25 -5 50 1 24 -3 6 0 0 4Z','#643f5248');
              stroke('M25 -3L52 2 88 2','#663d4747',1);
            });
          }
        });
        dash(x,y,a,b,'#2c28465f',2.8);
        dash(x+3,y,a+4,b,'#ffe2a865',2.8);
      }
      dash(-10,b,1180,b,'#3923416e',3);
      dash(-10,b+3,1180,b+3,'#ffe1ac5c',3.6);
    }
    lotusFloor();
    glow(513,1749,627,254,'#ffe2a2c4','#ffcd8391');
    glow(252,1450,147,530,'#ffc46654','#fff1d534',.63);
    for(let j=0;j<360;j++){
      const x=rand(0,W),y=rand(1460,H);
      speck(x,y,rand(4,125),rand(1,18),['#ffc68715','#28447112','#ffe9ae17'],8,18,rand(-.15,.15));
    }
    for(let j=0;j<11700;j++){
      const x=rand(0,W),y=rand(1420,H);
      dab(x,y,rand(.35,3.2),rand(.25,1.24),pick(['#36153326','#ffe2af38','#4d263a23','#ffd8b51f']),rand(-.3,.3));
    }
    // Raised edging on the water side.
    const curb='M-36 1540C84 1449 283 1432 556 1427Q934 1420 1200 1515';
    stroke(curb,'#22283f',48);stroke(curb,'#51506a',37);
    stroke(curb,'#98a6c0',21);
    stroke('M-36 1551C84 1460 283 1443 556 1438Q934 1431 1200 1526','#e5bd9f',4);
    for(let i=0;i<87;i++){
      const x=rand(0,W),y=1423+.000212*(x-609)**2;
      frost(x,y,rand(10,51),rand(4,11),.000477*(x-600));
    }
    for(let i=0;i<113;i++){
      const x=rand(0,W);
      speck(x,1448+.00022*(x-604)**2,71,26,['#ffe8bf5e','#c8d8f749'],30,6,.00036*(x-600));
    }
    box(0,1420,W,1190,h(0,W,'#162757a9','#34548616','#21316400','#52457816','#262951bf'));
    box(0,1860,W,700,v(1860,2520,'#492d5800','#3023417d','#17172fde'));
  });
}
function baluster(x,y,s,lit) {
  at(x,y,s,0,()=>{
    const slab=(b,w,height)=>{
      pen(`M${-w} ${b}l${w*.75} -10L${w} ${b-3}v${height}l${-w*1.06} 8L${-w} ${b+height}Z`,h(-w,w,'#28335b','#535881','#323355','#503953','#94595a'),'#101a36',3);
      stroke(`M${-w} ${b}l${.9*w} 6L${w} ${b-2}`,'#b08e92',3);
    };
    slab(-45,85,39);slab(-67,72,24);slab(-215,55,159);
    pen('M-4 -188L42 -192V-79L-4 -73Z','#3e304e78','#af7e72',2);
    stroke('M19 -157Q8 -166 19 -177Q30 -166 19 -157Z M19 -115Q9 -108 19 -97Q29 -108 19 -115Z','#a4786a',2);
    dab(19,-136,18,18,'#774845');
    dab(19,-135,16,16,'#563646');
    coin(19,-136,17,'#d49970');
    slab(-231,65,26);slab(-253,75,25);
    frost(0,-250,80,13);
    if(!lit) {
      dab(0,-287,46,44,rad(32,-295,74,'#ab8c91','#5c5b82','#242746'));
      stroke('M-28 -302Q-51 -265 -12 -253M23 -300Q41 -274 11 -254','#a78685',2.6);
      frost(-5,-318,50,16);
      frost(-51,-42,55,19,.15);
      return;
    }
    glow(0,-290,235,217,'#ff7d38bd','#fc6f295c');
    box(-53,-389,106,134,'#491d34');
    box(-48,-383,97,124,rad(2,-313,85,'#fffcd3','#ffdb75','#ffa135','#d45920'));
    for(const i of [-1,1]){
      box(i*40,-378,5,119,'#b14421');
      for(let j=0;j<4;j++)dash(i*48,-378+j*32,i*36,-363+j*32,'#b14421',2.2);
      dash(i*42,-281,i*25,-260,'#b14421',3);
    }
    coin(2,-319,34,'#ffb52c77');
    for(const j of [-377,-365,-278,-267])box(-49,j,99,4,'#b14b21');
    glow(0,-304,120,180,'#ffd15b81');
    for(let j=0;j<30;j++)dab(rand(-45,45),rand(-382,-264),1,rand(1,3),'#f8733157');
    pen('M-87 -379Q-40 -397 0 -454Q38 -404 89 -379L67 -368H-71Z',v(-438,-364,'#59688f','#333355','#4b2731','#fe7b28'),'#362037',4);
    for(const q of [-1,1]){
      for(let i=0;i<4;i++)dash(i*20*q,-382,0,-442,'#141832',3);
      stroke(`M0 -451Q${q*28} -404 ${q*81} -389`,'#aec8e3',18);
      frost(40*q,-410,51,10,.58*q);
    }
    dab(0,-453,18,23,'#403351');frost(-4,-471,21,9);
    frost(-51,-259,25,7);
    glow(69,-319,171,229,'#ffbc4c69');
    glow(23,-204,96,53,'#ff944e6f');
  });
}
function quay(){
  terrace();
  for(const side of [-1,1]){
    c.save();
    if(side===1){c.translate(W,0);c.scale(-1,1);}
    const y=side>0?1543:1574;
    pen(`M-40 ${y-156}L140 ${y-187}V${y-22}L-40 ${y+22}Z`,v(y-170,y,'#262443','#272640','#172949','#141831'));
    for(let i=0;i<2;i++){
      const b=y-128+i*95;
      dash(-10,b,141,b-30,'#514465',16);dash(-10,b-6,142,b-37,'#918399',5);
    }
    frost(44,y-151,96,13,-.22);
    baluster(112,y,.67,false);
    if(side>0) {
      frost(47,1552,92,25,.14);
      baluster(-24,1724,.93,false);
      frost(46,1734,105,29,.16);
    } else {
      glow(84,1729,287,99,'#ffc667a9');
      baluster(18,1770,.95,true);
      frost(24,1773,98,31,-.21);
    }
    c.restore();
  }
}

// 檐下漆木、瓦当、雪和鎏金雀替
function porch(){
  seed=330;
  pen('M-40 289L81 183L268 87L416 -16H-40Z',linear(23,44,118,222,'#16162b','#552236','#822527','#241730'));
  pen('M-31 240Q116 210 223 84L-50 -31Z','#381522','#200f1c',12);
  pen('M-19 253Q13 254 46 212L71 181L170 162L204 106H-60Z',v(114,240,'#60202a','#a04a31','#4e1c2b'),'#2a1627',5);
  for(const [x,y] of [[26,200],[64,159],[103,134],[146,100]]){
    at(x,y,1.23,-.28,()=>{
      pen('M-4 18V-24H59L49 0L29 -2L23 21Z',v(-8,14,'#471829','#b74a27','#77232a'),'#24112b',4);
      pen('M4 -8H50V-2H18Q8 16 3 13Z','#f19841');
      stroke('M26 -3Q17 9 10 12','#ffe482',1);
    });
  }
  for(let i=0;i<16;i++){
    const x=-21+i*26,y=151-.17*x-.00069*x*x;
    at(x,y,1,Math.atan(-.17-.00138*x),()=>{
      pen('M-11 0L-52 51L-30 58L14 0Z',v(0,58,'#211123','#7c2e2f'),'#241526',3);
      pen('M-52 51L-29 53L-30 66L-52 63Z','#84462e','#2d1723',3);
      dash(-51,62,-31,64,'#ffc265',1.8);
    });
  }
  const arc='M-15 163Q240 132 425 -23';
  stroke(arc,'#22152c',25);stroke(arc,'#963327',13);stroke(arc,'#f79f4d',3);
  pen('M-30 152Q243 111 413 -36H-27Z',v(-20,150,'#102b52','#324566','#151d37'));
  for(let i=0;i<17;i++){
    const a=i/17,x=-18+468*a-40*a*a,y=145-62*a-144*a*a;
    const d=`M${x-128} -51Q${x-60} ${y-8} ${x} ${y}`;
    stroke(d,'#0d192e',22); stroke(d,'#28436b',17);stroke(d,'#6887a3',7);
    at(x,y,1.02,-.1-.55*a,()=>{
      dab(0,0,15,15,'#121328'); dab(-1,1,12,12,'#4a4053');
      dab(0,-1,9,10,'#19223f');coin(0,0,8,'#956151');
      stroke('M-12 6Q0 20 12 6','#ec7a3f',1.8);
    });
  }
  for(let i=0;i<24;i++){
    const t=i/21,x=-18+468*t-40*t*t,y=133-62*t-144*t*t;
    frost(x,y-rand(3,8),rand(23,51),rand(9,18),-.14-.54*t);
  }
  glow(87,286,262,216,'#ff6e276d','#ff853229');
}
function jewel(x,y,r) {
  dab(x,y,r,r,rad(x-.3*r,y-.55*r,r*1.55,'#ffe9a5','#ffe67d','#ca5a20','#66252d'));
  dab(x-r*.32,y-r*.56,r*.34,r*.17,'#fffbd5',-.46);
}
function silk(x,y,r,angle=0) {
  at(x,y,r,angle,()=>{
    dash(0,-8,0,20,'#73202b',5);dash(-1,-6,-1,20,'#f99748',1);
    jewel(0,1,6);
    dab(0,11,8,8,rad(-2,8,12,'#a7f3cf','#368489','#143b59'));
    jewel(0,20,8);
    pen('M-7 25C-8 47 8 90 -14 135Q0 128 16 135Q27 102 12 65L7 25Z',
      v(25,132,'#8b1120','#f45626','#d5222e','#951334'));
    for(let i=-9;i<=9;i++){
      let a=i*.83;
      stroke(`M${a} 25C${a} 62 ${2*a+25} 89 ${a*1.7+rand(-8,3)} ${rand(115,143)}`,
        pick(['#ff682a','#ffb03c','#b31d2b','#791934','#ff6c23']),rand(.65,1.7));
    }
    for(let j=0;j<4;j++)dash(-7,25+j*2,7,25+j*2,[gold,'#8c382e','#ff9d25','#ffca4b'][j],2);
  });
}
function lampCap(low) {
  at(0,low?95:-95,1,0,()=>{
    if(low)c.scale(1,-1);
    pen('M-62 -5L-54 -21Q0 -10 54 -21L62 -5Q0 14 -62 -5Z',
      h(-60,60,'#6b2128','#b06228','#f8b440','#a24320','#6c2124'),'#5c2327',3);
    pen('M-57 -8L-52 -17Q0 -6 52 -17L57 -8Q0 9 -57 -8Z','#163c50');
    for(let x=-50;x<=50;x+=10) {
      const y=-5-.0023*x*x;
      if(x%20===0)coin(x,y,5.6,'#fdbc48');else jewel(x,y,2.5);
    }
    stroke('M-54 -21Q0 -12 54 -21M-60 -4Q0 14 60 -4','#ffd575',3.4);
  });
}
function redLamp(){
  seed=545;
  at(113,350,.824,-.042,()=>{
    dash(0,-207,0,-92,'#491424',8);
    dash(-1,-207,-1,-100,'#ed6a2e',3);
    glow(0,5,274,279,'#ff7520cb','#ff852840');
    for(let i=0;i<3;i++)jewel(0,-131-12*i,7-i*1.7);
    for(let s of [-1,1]){
      stroke(`M${s*73} 50L${s*68} 146`,'#fea647',3);
      silk(68*s,142,.53,s*.15);
    }
    silk(0,111,.97,.088);
    const p=pen('M-52 -95C-155 -75 -153 66 -54 95Q-1 110 54 95C154 63 154 -72 52 -95Q0 -107 -52 -95Z',
      rad(0,15,142,'#ffffa5','#ffad29','#ff4420','#be1122','#681738'),'#8a1624',4);
    inside(p,()=>{
      for(let j=-5;j<=5;j++){
        const d=`M${j*9.6} -98C${j*27.2} -73 ${j*27.5} 69 ${j*10} 100`;
        stroke(d,'#8a091c30',13);
        stroke(d,'#bf271d85',5.5);
        stroke(d,'#ffbc4599',2.7);
      }
      for(let k=-1;k<=1;k+=2){
        c.save();c.scale(1,k);
        pen('M-135 28Q-74 103 0 69Q75 99 137 26L121 110H-145Z','#a30c23b0');
        stroke('M-140 17Q-101 98 0 66Q100 98 137 18M-140 23Q-101 104 0 72Q100 104 137 24','#ffb23d',2.35);
        for(let i=-19;i<20;i++){
          const t=i/20;
          dab(120*t,81-27*t**4,1.24,1.5,'#ffcf54');
        }
        c.restore();
        at(82*k,0,k,0,()=>{
          c.scale(1,k);
          stroke('M-18 17Q13 33 19 6C25 -13 8 -22 0 -11Q-10 -1 2 4Q13 7 10 -2M-15 10Q-24 -12 -11 -24Q4 -40 26 -36Q7 -31 6 -24 M9 30Q20 24 29 8','#ffb533',3);
          for(let i=0;i<10;i++)dab(1+i*2.2,38-i*.78-i*i*.13,1.2,1.4,'#ffe373');
        });
      }
      for(let i=0;i<620;i++)dab(rand(-115,115),rand(-90,90),rand(.35,1.1),rand(.3,1.4),'#ffe07346');
      glow(0,3,89,80,'#fff095bf','#ffce458f');
      dab(0,0,63,63,rad(5,7,64,'#fff2a8','#ffb92c','#ff7d13','#e44817'));
      for(let i=0;i<74;i++)dab(58*cos(i*tau/74),58*sin(i*tau/74),1.4,1.4,'#ffe369');
      for(let i=0;i<5;i++){
        at(0,0,1,i*tau/5,()=>{
          pen('M-2 -5C-11 -6 -33 -28 -19 -43Q-9 -55 0 -49Q11 -55 18 -44C34 -28 13 -8 3 -5',
            v(-50,-10,'#ffe366','#ff9d22','#fff08c'),'#fff698',2.6);
          for(let t=-2;t<=2;t++){
            const a=t*.187,x=32*sin(a),y=-32*cos(a);
            dash(0,0,x,y,'#d44913',1.4);
            dab(x,y,2.5,2.5,'#eb5311');
            dab(x*1.27,y*1.27,1.28,1.28,'#fffcb9');
          }
        });
      }
      jewel(0,0,10);
    });
    lampCap(false);lampCap(true);
    glow(-24,-14,196,185,'#ffdc6935','#ff661220');
  });
}

// 玲珑鱼灯。竹篾分片，背脊处双线系住，鳞片里点出透光针眼。
function fish(){
  seed=11;
  stroke('M1063 171L1063 283L1020 363M1063 283L1106 364','#763237',5);
  stroke('M1062 171L1062 283L1019 363M1062 283L1105 364','#ffb453',1.55);
  jewel(1063,283,7);
  jewel(1063,264,4);
  at(1063,389,.766,-.135,()=>{
    glow(0,7,181,163,'#ff9b33a9','#ff922f40');
    silk(-31,53,.56,-.13);
    const fin=v(-40,73,'#b71427','#ffbe36','#ed3921','#9e1537');
    pen('M-60 -41C-35 -96 12 -51 70 -87C57 -46 30 -32 36 -20Z',fin,gold,3);
    pen('M34 31Q56 51 96 27Q67 80 4 40',fin,gold,3);
    pen('M58 3Q64 -55 122 -54Q117 -34 105 -18Q98 -4 89 -4Q117 4 122 45Q84 36 58 3Z',
      h(61,135,'#ffaf23','#fa5318','#b31731'),'#ffd06b',3);
    for(let i=0;i<5;i++) {
      stroke(`M69 1 Q${75+i*5} ${-32+i*7} ${114-i*4} ${-48+i*8}M69 3Q${85+i*5} ${6+i*4} 114 ${24+i*4}`,'#ffcb589e',1.4);
      dash(-54+i*18,-34,-31+i*20,-63-i*.5,'#ffbd5b',2);
    }
    const body=pen('M-103 -8C-80 -73 4 -71 69 2C27 60 -64 74 -102 12L-99 2Z',
      rad(-32,-8,105,'#fff592','#ffbb41','#ff5717','#b10f23'),'#ffcf60',4);
    inside(body,()=>{
      pen('M-95 19Q-39 65 76 4L23 82H-90Z','#fff698a0');
      for(let i=0;i<6;i++){
        for(let j=-3;j<=3;j++){
          const x=-32+i*17, y=j*20+(i%2)*10;
          at(x,y,1,.02,()=>{
            pen('M0 -10Q27 0 0 10Q-11 0 0 -10',h(-9,13,'#ee311300','#f04d145c','#b6242777'));
            stroke('M0 -10Q27 0 0 10','#fff8a8',2);
            dab(5,0,1.9,2.1,'#fff7a1');
          });
        }
      }
      stroke('M-66 -53C-27 -39 -23 25 -51 46','#dc4518',6);
      stroke('M-65 -55C-23 -39 -18 25 -48 46','#fff886',2.5);
    });
    dab(-73,-10,22,22,'#c92f13');
    dab(-72,-10,18,18,'#fff296');
    dab(-75,-9,13,13,'#551227');dab(-78,-11,9,9,'#231830');
    dab(-81,-16,4,4,'#fffdda');
    stroke('M-105 6Q-92 14 -83 10Q-98 25 -116 12T-128 18','#ffcf63',3);
    pen('M-38 9Q-17 4 6 40C-26 37 -32 34 -38 9Z',fin,'#fff495',2);
    stroke('M-36 14Q-22 21 -7 34M-36 17Q-30 32 -17 32','#ffb548',2);
    glow(-20,0,114,95,'#ffe67349');
  });
}
function bough(d,w,tone='#28314c') {
  stroke(d,'#1c1830',w+3);stroke(d,tone,w);
  c.save();c.translate(-.08*w,.24*w);
  stroke(d,'#40192bb0',w*.44);
  c.translate(0,-.42*w);
  stroke(d,'#ba646246',w*.23);
  c.restore();
}
function flower(x,y,r,t,bud=false,cool=0) {
  at(x,y,r/22,t,()=>{
    const col=pick(cool?['#b12243','#ba2840','#de3d52']:['#eb3943','#ff6a55','#f76560','#fb9b82']);
    if(bud){
      pen('M-9 2Q-13 -11 0 -15C14 -11 9 0 6 5Q-1 12 -9 2Z',rad(-3,-8,18,'#ffb77a',col,'#6d152a'),'#4e2035',1.45);
      pen('M-11 0Q-3 5 -1 0Q3 6 9 -1L3 9L-2 11Z','#6e2634');
      dash(-1,7,-1,12,'#3b1626',3);
      return;
    }
    c.scale(1,rand(.73,1));
    dab(0,0,16,16,'#542334');
    for(let i=0;i<5;i++){
      c.rotate(tau/5);
      const r=rand(.91,1.16);
      at(0,0,r,rand(-.14,.14),()=>{
        pen('M-2 2Q-16 -10 -9 -19Q-6 -23 -1 -22Q10 -24 11 -14Q12 -6 0 1',
          linear(-6,-24,3,0,cool?'#ff9a8b':'#ffd4aa',col,'#bd1839','#871d38'),'#912436',1.1);
        stroke('M-9 -18Q-4 -24 3 -21','#ffc998',1.3);
        for(let j=-2;j<=2;j++)dash(0,-5,3*j,-17+abs(j),'#ffb97952',.75);
      });
    }
    for(let i=0;i<11;i++){
      const y=rand(-11,-5);
      c.rotate(tau/11);dash(0,0,0,y,'#ff9e38',.77);
      dab(0,y,1.15,1.25,'#ffe587');
    }
    dab(0,0,2,2,'#fff69e');
  });
}
function sprig(x,y,a,b,s=1,cool=0) {
  const r=Math.atan2(b-y,a-x),len=Math.hypot(x-a,y-b);
  at(x,y,1,r,()=>{
    bough(`M0 0Q${len*.41} -8 ${len} 0`,s*2.3);
    for(let j=0;j<4;j++){
      const z=len*(.24+j*.21),k=j%2?1:-1;
      bough(`M${z} -3l10 ${17*k}`,1.6);
      flower(z+11,15*k,rand(10,19)*s,rand(-.5,.5)+k*1.3,j===3||rand()<.45,cool);
    }
    flower(len,-2,12*s,1.4,true);
  });
}
function plumTop(){
  seed=346;
  glow(1124,176,254,309,'#8e2c5757');
  pen('M1220 -42L1141 34L1076 55L1002 110L923 114L868 82L780 80L861 92L922 135L1016 137L1112 82L1105 122L1067 160L953 188L916 247L914 281L952 211L1075 188L1132 158L1164 101L1197 102Z',
    v(0,223,'#21162a','#442238','#361c30','#713136'),'#21162e',5);
  for(const [d,w] of [
    ['M1187 67Q1121 23 1114 -2L1020 -23',13],
    ['M1197 177L1150 213L1135 281L1100 332',14],
    ['M1160 119L1162 187L1143 221',16],
    ['M1175 4L1099 48L1011 53L960 22',13],
    ['M1049 169L960 166L913 145L846 170L795 159',9],
    ['M926 118L867 80L794 84L752 53L673 60',8],
    ['M848 82L831 43L775 27',6],
    ['M947 195L923 262L891 291L873 354',5],
    ['M914 147L866 140L850 122',4],
    ['M987 178L998 225L964 263L960 291',4]
  ])bough(d,w);
  for(const p of [[1157,34,74,26,-.48],[1068,67,60,14,-.53],[998,106,58,14,-.21],[924,106,46,11,.36],
    [1083,152,49,18,-.63],[994,176,65,10,-.06],[834,76,40,9,-.11],[753,58,41,6,.42]])frost(...p);
  for(const p of [[1101,45,969,-8,1.33],[902,99,825,-3,.96],[825,83,696,97,.97],[756,57,642,12,.85],
    [1158,79,1190,219,1.6],[1142,212,1085,318,1.15],[1098,164,1005,221,1.23],[985,173,893,149,.91],
    [940,204,843,245,1.04],[921,263,862,346,.92],[1001,224,924,294,.69],[859,151,759,134,.79]])sprig(...p);
  for(const [x,y,r] of [[1155,88,39],[1103,76,28],[1147,171,34],[1103,201,24],[1094,2,31],[1000,64,25],
    [910,128,29],[868,161,20],[838,77,19],[782,83,21],[943,201,29],[893,270,23],[966,233,20],
    [1147,286,24],[1170,321,31],[1000,152,19],[969,109,16],[849,96,11]]){
    flower(x,y,r,rand(0,tau));flower(x+r*.9,y-r*.66,r*.72,.4,true);
  }
  for(const [x,y] of [[775,27],[795,159],[873,354],[960,291],[1100,332],[673,60]])flower(x,y,12,-.9,true);
  for(const a of [[1154,65,29,10],[948,183,24,6],[1046,152,25,8],[910,108,34,7],[1149,154,21,7]])frost(...a);
}
function ornaments(){
  porch();redLamp();fish();at(30,-10,1,0,plumTop);
}

// 暖色通过石桥内壁与河面传到前景，拆散近岸窄亮带。
function glints(){
  seed=554;
  for(const [x,y,w] of [[256,1019,67],[324,1023,41],[22,1029,31],[419,1023,49],[560,1024,51],[930,1046,25]]){
    speck(x,y,w,5,['#ffe7adae','#cbe6ff96','#234976be'],36,14);
    glow(x,y+6,w*1.33,18,'#febe634f');
  }
  for(let i=0;i<71;i++) {
    const x=rand(300,834);
    dab(x,1010+sin(x/45)*5+rand(-4,6),rand(.5,8),rand(.35,1.45),pick(['#ffb757','#ffda95','#ff934d','#ffe9ce54']));
  }
  for(let i=0;i<98;i++){
    const x=rand(8,W), y=rand(1020,1426);
    if(x<845&&x>337)continue;
    dash(x,y,x+rand(2,24),y-.8,pick(['#ffdb93aa','#ffce61','#e6dcd3ae']),1.7);
    if(i%6===0)star(x,y,rand(4,9),'#fffbc7');
  }
  glow(938,769,273,253,'#f3a0513a','#ed915416');
  glow(218,795,283,121,'#fca35e35','#ff914119');
  glow(537,926,335,143,'#dfb0a83a');
  glow(518,801,176,82,'#f0b8ab47');
  for(let j=0;j<190;j++){
    const x=rand(0,W),y=rand(763,988);
    if((x<575&&y>741+(x-270)**2*.00246)||(x>850&&y>835))continue;
    const d=rand(0,3.5);
    if(j%6===0)glow(x,y,16,18,'#ffb84265');
    dab(x,y,d,d*.72,pick(honey)+'9b');
  }
}
function leaf(x,y,a,w,l) {
  at(x,y,1,a,()=>{
    pen(`M0 0 Q${w*1.9} ${-l*.38} 0 ${-l} Q${-w*1.56} ${-l*.67} 0 0Z`,linear(-w,0,w,-l,'#181e3a','#0e324b','#246073','#4b8d9a'),'#171733',1.6);
    stroke(`M0 -4Q${w*.3} ${-l*.3} 0 ${-l*.94}`,'#b3c9bf6b',1.7);
    if(rand()>.43)stroke(`M${w*.72} ${-l*.39}Q${w*.64} ${-l*.72} 1 ${-l}`,'#b0d2ecd9',rand(1.5,5));
  });
}
function berry(x,y,r){
  dab(x+2,y+2,r+1,r+2,'#321931');
  dab(x,y,r,r,rad(x-r*.36,y-r*.52,r*1.5,'#ffb478','#e4472f','#aa162d','#571531'));
  dab(x-r*.32,y-r*.59,r*.24,r*.13,'#ffecb6',-.54);
  dab(x+r*.42,y+r*.6,r*.15,r*.13,'#5f1125');
}
function drift(x,y,w,b,theta){
  at(x,y,1,theta,()=>{
    glow(0,b*.52,w*1.19,b,'#16203cbd');
    const ts=[];
    for(let i=0;i<31;i++){
      const d=rand(-.94,.97),x=d*w,y=b*sqrt(1-d*d);
      ts.push([x,y*rand(-.6,.57),w*rand(.09,.29),y*.53]);
    }
    for(const [x,y,r,l] of ts){
      dab(x,y+6,r,l,'#40588a');
      dab(x,y,r,l,v(y-l,y+l,'#cfe6ff','#afcdf0','#657eb0'));
    }
    for(const [x,y,r,l] of ts){
      const p=y*.32-l*.46;
      dab(x,p,r,l*.72,v(p-l*.63,p+l*.75,'#f4f6ff','#cbdcff','#a2bce99e'));
    }
    for(let i=0;i<36;i++){
      const a=rand(-1,1),d=sqrt(1-a*a)*b;
      speck(w*a,-d*.4,22,12,['#fff5f2a5','#a9c7f299'],9,4);
    }
  });
}
function scatter(){
  seed=10123;
  for(let i=0;i<125;i++){
    const x=rand(0,W),y=rand(1500,2420),d=abs(x-565)/574;
    if(rand()>d**2.2||(y<1760&&(x<189||x>975)))continue;
    at(x,y,rand(.26,1.07),rand(-.9,.9),()=>{
      dab(-6,6,19,5,'#422f4c42');
      pen('M-12 1Q-10 -8 1 -5Q8 -3 12 4Q-1 6 -6 5Q-12 4 -12 1',v(-5,7,'#ffb088','#f05846','#a82947'));
      stroke('M-11 -1Q-6 -6 3 -3','#ffcba2',1.6);
    });
  }
  for(let i=0;i<188;i++) {
    const x=rand(0,W), y=rand(1510,2300);
    if(abs(x-570)<340||x<120||x>1040)continue;
    dab(x,y,rand(1,4),rand(.45,1.65),pick(['#ffce89a8','#ffda9278','#ff69425c']));
  }
  glow(17,1899,227,310,'#5e698d44');
  glow(1137,1839,220,349,'#32427665');
  drift(14,1774,98,26,-.24);
  drift(1168,1748,113,27,.15);
  drift(1158,1557,84,22,.11);
  drift(0,2159,143,72,.32);
  drift(W,2090,154,47,-.3);
}
function nandina(){
  seed=271;
  for(const [x,y,d,k] of [[43,1986,.53,.65],[0,1816,-.55,.55],[91,1900,1,.57],[155,2027,1,.56],
    [38,2082,.56,.99],[42,2250,.6,.96],[58,2427,.4,1.3],[169,2517,1.13,.9],[329,2571,1.15,.88]]){
    at(x,y,k,d,()=>{
      stroke('M-26 244Q-5 133 -7 45','#2b2129',7);
      for(let j=0;j<17;j++){
        const a=(j%2?1:-1)*rand(.4,1.59);
        leaf(-8,rand(53,164),a,rand(14,29),rand(60,165));
      }
      for(let j=0;j<18;j++){
        const x=rand(-55,61),y=rand(-14,92)+abs(x)*.3;
        dash(-8,123,x,y,'#672c2c',4);
        berry(x,y,rand(10,17));
      }
    });
  }
  drift(34,2042,89,30,.36);
  drift(41,2484,171,52,.27);
}
function plumLower(){
  seed=657;
  glow(1160,2016,189,296,'#b342496b');
  for(let i=0;i<12;i++){
    const x=rand(919,1220),y=rand(1894,2558);
    glow(x,y,rand(17,57),rand(27,66),pick(['#ffab5d3e','#f7512b58','#9d254dbd']));
  }
  bough('M1228 2448Q1203 2313 1129 2221L1108 2053 1017 1934L962 1908',24);
  bough('M1123 2159Q1245 1911 1121 1797L1117 1774',12);
  bough('M1164 2072L1141 1940L1064 1869L1051 1805',9);
  bough('M1103 2042L1011 2048L927 1974L854 1960',9);
  bough('M1188 2520L1084 2452L986 2456L923 2416L796 2401',21);
  flower(1117,1774,19,-.19,true);
  flower(1051,1803,25,-.3,true);
  flower(854,1960,24,-.79,true);
  for(let x=0;x<8;x++)leaf(rand(1118,1199),rand(2041,2173),rand(-2,2),rand(12,33),rand(94,227));
  for(const p of [[1127,2117,1077,1991,1.5],[1140,2043,1107,1886,1.13],[1130,1878,1042,1818,1.6],
    [1146,1921,1144,1802,1.14],[1028,1944,889,1853,1.03],[997,2042,903,1937,1.58],
    [945,1983,819,1980,1.1],[1168,2291,1085,2190,1.38],[1108,2442,977,2392,2.3],
    [981,2446,802,2489,1.92],[808,2398,712,2357,1.56]])sprig(...p,1);
  for(const [x,y,r] of [[1150,1978,53],[1068,1897,44],[1076,1953,31],[1126,2097,55],[1040,2034,49],[975,1990,28],
    [928,1979,39],[990,1920,21],[1112,2222,48],[1165,2355,63],[1010,2440,62],[870,2410,40],[936,2419,44],
    [812,2487,29],[1132,1825,41],[1178,2187,58]]){
    flower(x,y,r,rand(.1,tau),false,1);
    flower(x-r*.88,y+r*.62,r*.58,rand(.1,tau),true,1);
  }
  drift(1152,2066,46,14,-.12);
  drift(1082,2431,91,21,.05);
  glow(1019,2005,178,169,'#ff9b5b4b');
}
function flurry(){
  seed=2872;
  for(let i=0;i<610;i++){
    const x=rand(0,W),y=rand(0,H);
    if(x>211&&x<927&&y>1461)continue;
    const size=.55+rand()**4*(x<312||x>874?3.2:1.82);
    dab(x,y,size,size*1.12,pick(['#f6faff83','#fff5e78f','#fff4d199','#cee4f89d']),-.5);
    if(size>2.1)glow(x,y,4*size,4*size,'#ffefcb55');
  }
  for(const [x,y,r] of [[359,622,7],[684,588,4],[117,839,4],[194,1043,6],[919,1022,5],[187,1339,4],[958,1276,7],[41,563,5],[850,270,4],[220,754,5],[478,677,4],[1128,1370,6],[28,1988,7],[926,1806,7]]) {
    glow(x,y,r*2.9,r*2.9,'#ffe9ac8c');
    dab(x,y,r*.82,r*.86,'#fff5e3b3');
  }
  glow(91,351,205,225,'#ffaf3d31');
  glow(587,599,399,147,'#f6d4981f');
}
function compose(){
  town();glints();quay();ornaments();
  scatter();nandina();at(63,22,.973,0,plumLower);flurry();
}

// 纸纹和颜料分开处理。先在二倍原稿上收住线条，再按亮面局部返光。
function noise() {
  const g = Float32Array.from({length: 256*256},()=>rand(-1,1));
  const key=(x,y)=>g[((y&255)<<8)+(x&255)];
  return (x,y)=>{
    const ix=floor(x), iy=floor(y), a=x-ix, b=y-iy;
    return (key(ix,iy)*(1-a)+key(ix+1,iy)*a)*(1-b)
      +(key(ix,iy+1)*(1-a)+key(ix+1,iy+1)*a)*b;
  };
}
function finish(){
  const out=createCanvas(W,H),ctx=out.getContext('2d');
  const high=paper.getContext('2d').getImageData(0,0,W*S,H*S).data;
  const ink=ctx.createImageData(W,H);
  const texture=noise(),water=noise();
  // Wind and the tooth of the paper break up long edges just slightly.
  for(let y=0,i=0;y<H;y++){
    for(let x=0;x<W;x++,i+=4){
      const t=texture(x/5,y/4),f=water(x/13,y/17);
      const rough=.46*t+.59*f+rand(-.16,.16);
      const tide=y>1019&&y<1410?(y-1019)*(1410-y)/36000:0;
      const u=Math.max(0,Math.min(W*S-2,floor(S*x+.5+rough+.67*tide*texture(x/11,y/1.8))));
      const v=Math.max(0,Math.min(H*S-2,floor(S*y+.5+.41*water(x/3,y/4)+.63*texture(x/24,y/18)+rand(-.16,.16))));
      const p=(u+W*S*v)*4, q=p+W*S*4;
      for(let j=0;j<3;j++)ink.data[i+j]=(high[p+j]+high[p+4+j]+high[q+j]+high[q+4+j])/4;
      ink.data[i+3]=255;
    }
  }
  ctx.putImageData(ink,0,0);
  const small=createCanvas(390,844),g=small.getContext('2d');
  g.filter='blur(3px)';g.drawImage(out,0,0,390,844);
  ctx.drawImage(small,0,0,W,H);
  const veil=ctx.getImageData(0,0,W,H).data;
  const data=ink.data;
  for(let y=0,i=0;y<H;y++){
    for(let x=0;x<W;x++,i+=4){
      const tooth=(rand()+rand()+rand()-1.5)*10+texture(x/2.7,y/1.4)*5.2
        +water(x/14,y/5)*3+texture(x/40,y/20)*3.1+texture(x/173,y/85)*4.8;
      const mist=Math.min(1,Math.max(0,(veil[i]-134)*.013));
      const burn=1-.09*((x-W/2)/(W/2))**4;
      for(let j=0;j<3;j++){
        const tint=veil[i+j], pigment=data[i+j];
        const edge= (tint-pigment)*.039;
        const light=(1-pigment/255)*mist*[25,12,4][j];
        data[i+j]=(pigment+edge+light)*burn+tooth*.8+rand(-1.3,1.3);
      }
    }
  }
  ctx.putImageData(ink,0,0);
  return out;
}
compose();
const image=finish();
const dest=process.argv[2] || __dirname;
fs.mkdirSync(dest,{recursive:true});
const pixels=image.getContext('2d').getImageData(0,0,W,H).data;
for(let i=3;i<pixels.length;i+=4) assert.equal(pixels[i],255);
assert(pixels[(320*W+588)*4+2] > pixels[(320*W+588)*4]);
assert(pixels[(1734*W+605)*4] > pixels[(1734*W+605)*4+2]);
fs.writeFileSync(path.join(dest,'scene.webp'),image.toBuffer('image/webp',95));
