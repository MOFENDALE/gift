'use strict';
(() => {
  const $ = selector => document.querySelector(selector);
  const canvas = $('canvas'), ctx = canvas.getContext('2d', {alpha:false});
  const {sin,cos,PI} = Math;
  const raw = new URLSearchParams(location.search).get('count');
  const count = raw && /^\d+$/.test(raw) ? Math.min(100,Number(raw)) : 5;
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const choose = $('#position'), card = $('dialog'), note = $('textarea');
  let shown = -1, hover = -1, ready = false;

  // Each cord is a quadratic hanging from two forks, with twenty permanent knots.
  const cords = [
    [114,119,932,124,157,874,261,'梅梢'],
    [116,207,952,220,157,897,367,'花间'],
    [99,307,1001,305,164,906,474,'灯下'],
    [88,402,1014,406,234,936,569,'云边'],
    [83,492,1041,511,213,951,681,'桥头']
  ];
  function point(row,j){
    const [x,y,u,v,a,b,h,name] = cords[row];
    const X=a+(b-a)*j/19, t=(X-x)/(u-x);
    return {x:X,y:(1-t)**2*y+2*t*(1-t)*h+t*t*v,row,j,name};
  }
  const order=[49,7,14,44,55,10,46,52,2,18];
  for(let i=0;i<20;i++) order.push([20,80,60][i%3]+(i+8)%20);
  // The stride is coprime to 100. Adding new wishes never moves old ones.
  const places=[...new Set([...order,...Array.from({length:100},(_,i)=>i*37%100)])]
    .slice(0,count).map(n=>point(Math.floor(n/20),n%20));
  const rows=[...new Set(places.map(p=>p.row))];
  // Fictional replies for the album. No network or contact list is involved.
  const samples=[
    ['阿梅','初三的早班车，记得带上围巾。'],['阿舟','船票买好了。老地方，桥头见！'],
    ['婆婆','小林，桂花糕还热着，等你回家。'],['阿桃','今年也要一起看烟花。'],
    ['小满','等河面化了冰，我们再去划船。'],['阿衡','你寄来的茶收到了，谢谢！'],
    ['云姨','给阿穗留的糖，藏在第二个抽屉。'],['宁宁','我学会了剪窗花，给你剪了一对鱼。'],
    ['小桐','等开春，再来我家看满院桃花。'],['阿松','元宵一起逛灯会吧。']
  ];
  const colors=['朱砂','杏黄','湖青','绯桃','柿红'];
  const sample=i=>i===0?samples[0]:samples[1+(i-1)%(samples.length-1)];
  const sender=i=>sample(i)[0];
  const label=i=>`第 ${String(i+1).padStart(3,'0')} 条`;
  const key=i=>`pingan.v40.wish.${i+1}`;
  const memory=new Map(), drafts=new Map();
  function read(i){
    if(!memory.has(i)){
      let text;try{text=localStorage.getItem(key(i))}catch{}
      memory.set(i,text??sample(i)[1]);
    }
    return memory.get(i);
  }
  function open(i){
    shown=(i+count)%count;
    const p=places[shown];
    choose.value=shown;
    const day=['除夕','初一','初二','初三','初四','初五','初六','初七','初八','初九'][Math.floor(shown/10)];
    $('#reply').textContent=`${day} · ${shown===0?'紫藤':colors[shown%5]}梅纹带`;
    $('#location').textContent=`${p.name} · 西起第 ${p.j+1} 结`;
    note.value=drafts.get(shown)??read(shown);
    $('#status').textContent=drafts.has(shown)?'草稿未保存':'模拟留言 · 不会发送';
    if(!card.open)card.showModal();
    redraw();
  }
  places.forEach(({x,y,name,j},i)=>{
    const b=document.createElement('button');
    b.setAttribute('aria-label',`${label(i)} · ${name}西起第 ${j+1} 结`);
    // Use the space between neighbours for touch. A separate picker remains usable at 100.
    const gap=Math.min(count<=10?118:85,...places.filter(p=>p.row===places[i].row && p.j!==j).map(p=>Math.abs(p.x-x)));
    Object.assign(b.style,{left:`${(x+3)/10.8}%`,top:`${(y+(count===1?51:36))/19.2}%`,width:`${gap/10.8}%`,height:count===1?'7.1%':'4.55%'});
    b.onclick=()=>open(i);
    b.onpointerenter=b.onfocus=()=>{hover=i;redraw()};
    b.onpointerleave=b.onblur=()=>{hover=-1;redraw()};
    $('#knots').append(b);choose.add(new Option(`${label(i)} · ${sender(i)}`,i));
  });
  if(count){
    $('#find').hidden=false;$('#find').textContent=`寻愿笺 · ${count} 条`;
    $('#find').onclick=()=>open(0);
    $('#prev').hidden=$('#next').hidden=count===1;
  }
  $('#prev').onclick=()=>open(shown-1);$('#next').onclick=()=>open(shown+1);
  choose.onchange=()=>open(+choose.value);
  $('#close').onclick=()=>card.close();
  card.onclose=()=>{shown=hover=-1;redraw()};
  card.onclick=e=>{
    const a=card.getBoundingClientRect();
    if(e.target===card&&(e.clientX<a.left||e.clientX>a.right||e.clientY<a.top||e.clientY>a.bottom))card.close();
  };
  note.oninput=()=>{drafts.set(shown,note.value);$('#status').textContent='草稿未保存'};
  $('#save').onclick=()=>{
    const text=note.value.trim();
    if(!text){$('#status').textContent='请先写一句祝福';note.focus();return}
    memory.set(shown,text);drafts.delete(shown);note.value=text;
    try{localStorage.setItem(key(shown),text);$('#status').textContent='已保存在本机'}
    catch{$('#status').textContent='仅本次打开可见'}
  };

  function spot(x,y,w,h,color){
    ctx.save();ctx.translate(x,y);ctx.scale(w,h);
    const g=ctx.createRadialGradient(0,0,0,0,0,1);
    g.addColorStop(0,color);g.addColorStop(1,color.slice(0,7)+'00');
    ctx.fillStyle=g;ctx.fillRect(-1,-1,2,2);ctx.restore();
  }
  function stroke(x,y,X,Y,col,w){ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(X,Y);ctx.strokeStyle=col;ctx.lineWidth=w;ctx.stroke()}
  const silk=[['#801532','#df2038','#ff9271'],['#b4361b','#f4671c','#ffd273'],['#10525c','#159193','#89eccd'],['#94243d','#eb5163','#ffb999'],['#b03624','#ed2726','#ffb232']];
  const front=new Path2D('M-7 1 C-22 25 -3 36 -12 70 L-4 60 L5 73 C15 36 0 33 6 1Z');
  const back=new Path2D('M-5 0 C-7 34 21 35 12 81 L19 73 L26 80 C33 34 5 30 6 1Z');
  const knot=new Path2D('M0 -11 L8 -2 L0 9 L-8 -2 Z');
  function ribbon(p,i,t){
    const hot=(shown>=0?shown:hover)===i;
    const [deep,base,bright]=i===0?['#482058','#ac51cf','#f5b3ff']:silk[i%5];
    ctx.save();ctx.translate(p.x,p.y);
    if(count===1){spot(0,42,92,135,'#ffe2a97a');ctx.scale(1.52,1.52)}
    if(hot){spot(0,32,52,89,'#fff5a8');ctx.strokeStyle='#fff8bf';ctx.lineWidth=3;
      ctx.beginPath();ctx.ellipse(0,36,20,56,0,0,2*PI);ctx.stroke()}
    ctx.rotate(.085*sin(t*1.9+p.x*.008+p.row)+.042*sin(3*t+i)-.03);
    ctx.scale(count>30 ? .74 : 1.02, .84+.14*sin(i*7));
    ctx.fillStyle=deep;ctx.fill(back);ctx.strokeStyle=bright;ctx.lineWidth=1.1;ctx.stroke(back);
    const fill=ctx.createLinearGradient(0,0,0,72);
    [deep,base,bright,base,deep,base].forEach((col,k)=>fill.addColorStop(k/5,col));
    ctx.fillStyle=fill;ctx.fill(front);ctx.strokeStyle='#ffd880';ctx.stroke(front);
    ctx.fillStyle=base;ctx.fill(knot);ctx.strokeStyle='#ffdf91';ctx.lineWidth=2;ctx.stroke(knot);
    ctx.fillStyle='#fff09b';ctx.fillRect(-2,-4,4,4);
    for(let j=0;j<5;j++){
      ctx.beginPath();ctx.arc(-5+4*cos(j*1.257),20+4*sin(j*1.257),1.8,0,2*PI);ctx.fill();
    }
    stroke(-6,51,3,54,'#ffde84',2);stroke(-6,47,3,50,'#ffe898',1);
    ctx.restore();
  }
  const img={};
  const lanterns=[[104,500,1.28,342],[181,420,.51,302],[986,313,.97,218],[1049,391,.54,244]];
  let dx=0,dy=0,aimX=0,aimY=0;
  $('main').addEventListener('pointermove',e=>{
    const b=canvas.getBoundingClientRect();aimX=(e.clientX-b.left)/b.width-.5;aimY=(e.clientY-b.top)/b.height-.5;
  });
  $('main').onpointerleave=()=>{aimX=aimY=0};
  function paint(t,still){
    dx+=(aimX-dx)*.07;dy+=(aimY-dy)*.07;
    const x=still?0:dx*13+3*sin(.57*t),y=still?0:dy*8+2*sin(.44*t);
    ctx.save();ctx.translate(x,y);ctx.translate(-18,-12);ctx.scale(1.034,1.022);
    ctx.drawImage(img.river,0,0);
    for(let j=0;j<290;j+=4){
      const u=(sin(j*.156+t*2)+.7*sin(j*.057-t*1.71))*(1+j*.012);
      ctx.drawImage(img.river,0,966+j,1080,4,u,966+j,1080,4);
    }
    for(let i=0;i<34;i++){
      ctx.globalAlpha=.48+.45*sin(t*2.55+i);
      let a=[188,264,490,705,897,1008][i%6]+26*cos(i*14)+6*sin(t*.8+i),b=982+227*(i*.618%1);
      spot(a,b,17+12*sin(i),2.8,'#fff3bc');
    }
    for(let [a,b] of [[190,705],[375,764],[523,764],[792,677],[923,871],[185,873]]){
      ctx.globalAlpha=.33+.18*sin(t*2+a);spot(a,b,67,64,'#ffb729');
    }
    ctx.restore();
    ctx.save();ctx.translate(-x*.42-6,-y*.42-5);ctx.scale(1.011,1.011);ctx.drawImage(img.plum,0,0);
    ctx.restore();
    for(let row of rows){
      const [l,u,v,w,,,h]=cords[row];ctx.beginPath();ctx.moveTo(l,u);ctx.quadraticCurveTo((l+v)/2,h,v,w);
      ctx.strokeStyle='#5c2027';ctx.lineWidth=4;ctx.stroke();ctx.strokeStyle='#f4bf65';ctx.lineWidth=1.8;ctx.stroke();
      for(const [a,b] of [[l,u],[v,w]]){ctx.fillStyle='#af2133';ctx.beginPath();ctx.arc(a,b,5,0,PI*2);ctx.fill();ctx.stroke()}
    }
    ctx.save();ctx.translate(-x*.42-6,-y*.42-5);ctx.scale(1.011,1.011);
    for(let [a,b,k,end] of lanterns){
      ctx.save();ctx.translate(a,end);ctx.rotate(.047*sin(t*1.46+a)+.016*sin(t*2.5+k));
      stroke(0,0,0,b-end,'#5e2b2b',3*k);stroke(1,0,1,b-end,'#efa649',1*k);
      ctx.translate(0,b-end);ctx.scale(k,k);ctx.drawImage(img.light,-152,-152);
      ctx.globalAlpha=.32+.11*sin(t*2+a);spot(0,0,101,97,'#ffcc53');ctx.restore();
    }
    ctx.restore();ctx.drawImage(img.court,0,0);
    for(let [a,b] of [[92,1336],[946,1155]]){
      ctx.save();ctx.globalAlpha=.23+.13*sin(t*3.1+a)+.05*sin(t*6.1+b);spot(a,b,126,144,'#ffd357');ctx.restore();
    }
    places.forEach((p,i)=>ribbon(p,i,t));
    if(img.lion){
      // Transparent margins in B put the toes above the box edge, on four separate planes.
      spot(552,1468,325,54,'#0c1026cb');
      for(const [a,b,w] of [[372,1460,46],[510,1487,49],[615,1449,43],[721,1479,48]]){
        spot(a,b-1,w*1.7,15,'#101529db');spot(a,b-2,w,7,'#090823ff');
      }
      ctx.drawImage(img.lion,210,880,660,660);
    }
    for(let j=0;j<91;j++){
      let a=(j*431.61+sin(t*.71+j)*23)%1100,b=(j*173.17+t*(23+j%9*5))%1940-10;
      ctx.fillStyle=j%3?'#fffce18a':'#fffce1c5';ctx.beginPath();ctx.arc(a,b,.85+j%4*.81,0,2*PI);ctx.fill();
    }
  }
  let raf=0, last=-100, visible=true;
  function frame(ms){
    raf=0;
    if(document.hidden||!visible||!ready)return;
    if(ms-last>=1000/30-1||motion.matches){last=ms;paint(motion.matches?0:ms/1000,motion.matches)}
    if(!motion.matches)raf=requestAnimationFrame(frame);
  }
  function redraw(){if(visible&&ready&&!raf)raf=requestAnimationFrame(frame)}
  new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;redraw()}).observe(canvas);
  motion.addEventListener('change',redraw);document.addEventListener('visibilitychange',redraw);
  function load(key,url){return new Promise((ok,fail)=>{
    const image=new Image();
    image.onload=()=>{
      if(key==='lion'){
        // Downsample the entire transparent square only once, not on every ripple.
        const stamp=document.createElement('canvas');stamp.width=stamp.height=660;
        const pen=stamp.getContext('2d');pen.imageSmoothingQuality='high';
        pen.drawImage(image,0,0,660,660);img[key]=stamp;
      }else img[key]=image;
      ok();
    };
    image.onerror=fail;image.src=url;
  })}
  load('lion','../art/B.png').then(redraw,()=>{});
  Promise.all(['river','plum','court','light'].map(n=>load(n,n+'.webp'))).then(()=>{ready=true;redraw()});
})();
