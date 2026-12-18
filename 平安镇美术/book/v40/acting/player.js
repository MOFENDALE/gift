(() => {
  'use strict';
  const {clips,fps,total,at}=LionActs;
  const el=id=>document.getElementById(id);
  const pad=(n,w=2)=>String(n).padStart(w,'0');
  const canvas=document.querySelector('canvas'), g=canvas.getContext('2d');
  const params=new URLSearchParams(location.search);
  const requested=clips[Number(params.get('clip'))-1];
  let frame=(requested?.start||0)+Math.min((requested?.frames||total)-1,Math.max(0,Math.trunc(Number(params.get('frame'))||0)));
  let playing=false, visible=false, all=!requested, rate=1, current=-1, lastMode;
  let last=0, fraction=0, handle=0, zoom=1, focus=null, center;

  function build() {
    clips.forEach((clip,i)=>{
      const button=document.createElement('button'), index=document.createElement('span');
      index.textContent=pad(i+1);
      button.append(index,clip.title);
      button.onclick=()=>{
        mode(false);
        seek(clip.start);
        play(el('error').hidden);
      };
      el('list').append(button);
    });
  }
  function update(p) {
    const clip=clips[p.index];
    if (current!==p.index) focus=null;
    if (current!==p.index || all!==lastMode) {
      current=p.index;
      lastMode=all;
      el('caption').hidden=current===8;
      el('count').textContent=pad(current+1);
      el('title').textContent=clip.title;
      el('note').textContent=clip.note;
      [...el('list').children].forEach((b,i)=>b.setAttribute('aria-current',i===current));
      el('marks').replaceChildren();
      const ticks=all?clips.slice(1).map(c=>c.start):clip.marks;
      el('frame').max=(all?total:clip.frames)-1;
      for(const value of ticks){
        const i=document.createElement('i');
        i.style.left=`${value*100/el('frame').max}%`;
        el('marks').append(i);
      }
    }
    el('frame').value=all?frame:p.frame;
    el('frame').setAttribute('aria-valuetext',`${clip.title} 第 ${p.frame} 帧`);
    const seconds=(all?frame:p.frame)/fps;
    el('time').textContent=`${seconds.toFixed(2)} s · F${pad(p.frame,3)}`;
  }
  function show() {
    const p=at(frame);
    update(p);
    try {
      center=LionStage.render(g,p,zoom,focus);
      el('error').hidden=true;
    } catch (error) {
      el('error').textContent='画稿未就绪：'+error.message;
      el('error').hidden=false;
      play(false);
    }
  }
  function seek(n) {
    frame=n;
    last=0;
    fraction=0;
    show();
  }
  function advance(delta) {
    const clip=clips[current], start=all?0:clip.start, length=all?total:clip.frames;
    const previous=frame;
    frame=start+((frame-start+delta)%length+length)%length;
    if (playing && !start && frame<previous && !params.has('seed')) {
      LionActs.randomize(Math.floor(Math.random()*4294967296));
    }
    show();
  }
  function clock(now) {
    if (last) {
      // 首次绘制或系统长卡时只认两格时间；不把余下的卡顿补播到后面。
      fraction+=Math.min(2,(now-last)*fps/1000)*rate;
      const count=Math.floor(fraction+1e-9);
      if (count) {
        fraction-=count;
        advance(count);
      }
    }
    last=now;
    if (playing) handle=requestAnimationFrame(clock);
  }
  function sync() {
    cancelAnimationFrame(handle);
    last=0;
    if (playing && visible && !document.hidden) handle=requestAnimationFrame(clock);
  }
  function play(value) {
    playing=value;
    el('play').setAttribute('aria-label',value?'暂停':'播放');
    el('symbol').setAttribute('d',value?'M6 4H10V20H6ZM14 4H18V20H14Z':'M6 4 20 12 6 20Z');
    sync();
  }
  function mode(value) {
    all=value;
    el('all').textContent=all?'连播':'单段';
    el('all').setAttribute('aria-pressed',all);
    el('all').setAttribute('aria-label',all?'当前连播，切换单段循环':'当前单段，切换十二段连播');
  }
  function step(d) {play(false);advance(d)}
  function magnify(point=null) {
    zoom=zoom===1?2:1;
    focus=zoom===1?null:point;
    el('zoom').textContent=zoom===1?'放大':'还原';
    el('zoom').setAttribute('aria-pressed',zoom!==1);
    canvas.classList.toggle('enlarged',zoom!==1);
    show();
  }
  let press=null;
  function canvasPoint(e) {
    const rect=canvas.getBoundingClientRect();
    return {x:(e.clientX-rect.left)*1600/rect.width, y:(e.clientY-rect.top)*1000/rect.height};
  }
  canvas.onpointerdown=e=>{
    if (!e.isPrimary || e.button) return;
    press={point:canvasPoint(e),center,dragging:false};
    canvas.setPointerCapture(e.pointerId);
  };
  canvas.onpointermove=e=>{
    if (!e.isPrimary || !press) return;
    const pos=canvasPoint(e), dx=press.point.x-pos.x, dy=press.point.y-pos.y;
    if (Math.hypot(dx,dy)>8) press.dragging=true;
    if (press.dragging && zoom!==1) {
      focus={x:Math.max(0,Math.min(1600,press.center.x+dx/zoom)),y:Math.max(0,Math.min(1000,press.center.y+dy/zoom))};
      show();
    }
  };
  canvas.onpointerup=e=>{
    if (e.isPrimary && press && !press.dragging) magnify(press.point);
    if (e.isPrimary) press=null;
  };
  canvas.onpointercancel=()=>{press=null};
  el('frame').oninput=e=>{play(false);seek(+e.target.value+(all?0:clips[current].start))};
  el('rate').onchange=e=>{rate=+e.target.value;last=0};
  el('zoom').onclick=()=>magnify();
  el('play').onclick=()=>play(!playing);
  el('back').onclick=()=>step(-1);
  el('next').onclick=()=>step(1);
  el('all').onclick=()=>{mode(!all);show()};
  document.addEventListener('keydown',e=>{
    if (e.altKey||e.ctrlKey||e.metaKey||e.target.matches('select,input')) return;
    if (e.key==='ArrowRight') step(1);
    else if (e.key==='ArrowLeft') step(-1);
    else if (e.key===' ' && !e.target.matches('button')) play(!playing);
    else if (e.key==='Escape' && zoom!==1) magnify();
    else return;
    e.preventDefault();
  });
  if (params.has('seed')) LionActs.randomize(+params.get('seed'));
  build();
  mode(all);
  show();
  play(el('error').hidden && (params.get('play')==='1'||(params.get('play')!=='0'&&!matchMedia('(prefers-reduced-motion: reduce)').matches)));
  new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;sync()}).observe(canvas);
  document.addEventListener('visibilitychange',sync);
})();
