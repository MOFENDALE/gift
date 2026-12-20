'use strict';
(() => {
  const $ = s => document.querySelector(s);
  const all = (s, root=document) => [...root.querySelectorAll(s)];
  const pictures=$('#pictures'), notice=$('#notice'), paper=$('#paper');
  const slider=$('#seek'), play=$('#play'), sheets=$('#sheets'), pose=$('#pose'), style=$('#style');
  const designs={A:'延展金绣', B:'中式绣花肚兜', C:'绣被与肚兜一体'};
  const poses={
    rest:['趴卧',.395,.79], stand:['斜前站姿',.42,.726], side:['侧面站姿',.4,.68],
    flank:['侧卧',.41,.61], mid:['翻身',.414,.55], up:['仰卧',.40,.46]
  };
  const frames={'06':210, rest:120, roll:165};
  const fps=30, reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let shot, group=[], last=0, index=0, speed=1, playing=false, tick=0;

  function row(area,tag) {
    // Keep decoded media when switching between a single view and the comparison.
    const items=[];
    for (let i=0;i<3;i++) {
      const figure=document.createElement('figure');
      const screen=document.createElement('div'), item=document.createElement(tag);
      screen.className='screen';
      if (tag==='video') {item.muted=true;item.playsInline=true;item.preload='auto'}
      screen.append(item);
      figure.append(screen,document.createElement('figcaption'));
      area.append(figure);
      items.push(item);
    }
    return items;
  }
  const videos=row(pictures,'video'), images=row(sheets,'img');
  function caption(item,name,src) {
    const link=document.createElement('a');
    link.href=src;link.target='_blank';link.rel='noopener';
    link.textContent=name+' ↗';
    link.title=item.tagName==='VIDEO'?'打开原片':'打开原图';
    item.closest('figure').querySelector('figcaption').replaceChildren(link);
  }
  function choice(root,key,value,name,fn) {
    const b=document.createElement('button');
    b.dataset[key]=value;b.textContent=name;b.onclick=fn;root.append(b);
  }
  function mark(attr,value,root) {
    for (const b of all(`button[data-${attr}]`,root)) b.setAttribute('aria-pressed',b.dataset[attr]===String(value));
  }

  function warn(v) {
    halt();
    notice.textContent=v.error ? '无法播放 '+v.getAttribute('src')+'，请检查文件是否齐全。'
      : v.getAttribute('src')+' 时长与本段不符。';
    notice.hidden=false;
  }
  const seconds=f=>(f/fps).toFixed(2).padStart(5,'0');
  const current=v=>Math.min(last,Math.floor(v.currentTime*fps));
  function display(f,ended=false) {
    index=f;
    movieOptics.track();
    const label='F'+String(f).padStart(3,'0');
    $('#frame').textContent=label;
    $('#time').textContent=last?`${seconds(ended?last+1:f)} / ${seconds(last+1)} 秒`:'读取中';
    slider.value=f;
    slider.setAttribute('aria-valuetext',`${label}，第 ${seconds(f)} 秒`);
    slider.style.setProperty('--at',`${last?100*f/last:0}%`);
    $('#prev').disabled=f===0;
    $('#next').disabled=f===last;
  }
  function button(on) {
    playing=on;
    play.title=on?'暂停':'播放';
    play.setAttribute('aria-label',play.title);
    play.querySelector('use').setAttribute('href',on?'#pause-icon':'#play-icon');
  }
  function halt() {
    cancelAnimationFrame(tick);
    group.forEach(v=>v.pause());button(false);
  }
  function position(v) {
    if (v.readyState) v.currentTime=index===0?0:(index+.5)/fps;
  }
  function freeze(f,ended=false) {
    halt();
    display(Math.max(0,Math.min(last,f)),ended);
    group.forEach(position);
  }
  function follow() {
    const [master,...others]=group;
    if (master.ended) {freeze(last,true);return}
    if (!master.seeking && master.readyState>=2) {
      const f=current(master);
      if (f!==index) display(f);
      for (const v of others) {
        if (!v.seeking && Math.abs(v.currentTime-master.currentTime)>1/fps) v.currentTime=master.currentTime;
      }
    }
    tick=requestAnimationFrame(follow);
  }
  function valid(v) {
    return !v.error && (!v.readyState || Math.round(v.duration*fps)===last+1);
  }
  function start(rewind=false) {
    const bad=group.find(v=>!valid(v));
    if (bad) {warn(bad);return}
    if (rewind) freeze(0);
    button(true);
    // Start together once all first frames are available. Some mobile browsers need play() to decode.
    const deadline=performance.now()+3000;
    // Give a cold compositor time to present F000 before the media clocks start.
    const warmup=group.some(v=>v.awaitingPaint)?3:0;
    let readyTicks=0;
    function launch() {
      if (group.every(v=>!v.awaitingPaint&&!v.seeking&&v.readyState>=3)) readyTicks++;
      if (performance.now()<deadline && readyTicks<=warmup) {
        tick=requestAnimationFrame(launch);return;
      }
      for (const v of group) {
        v.playbackRate=speed;
        v.play().catch(e=>{
          if (e.name==='AbortError'||!group.includes(v)) return;
          if (e.name==='NotAllowedError') halt();else warn(v);
        });
      }
      tick=requestAnimationFrame(follow);
    }
    tick=requestAnimationFrame(launch);
  }
  function toggle() {
    const v=group[0];
    if (playing) freeze(v.seeking||v.readyState<2?index:current(v));else start(index===last);
  }
  for (const v of videos) {
    v.onloadedmetadata=()=>{
      if (!group.includes(v)) return;
      if (valid(v)) position(v);else warn(v);
    };
    v.onerror=()=>{if (group.includes(v)) warn(v)};
    v.onended=()=>{if (playing&&group[0]===v) freeze(last,true)};
  }
  function view(key,resume) {
    halt();notice.hidden=true;
    mark('view',key);
    group=videos.filter(v=>{
      const show=v.dataset.key && (key==='all'||key===v.dataset.key);
      v.closest('figure').hidden=!show;
      return show;
    });
    pictures.dataset.count=group.length;
    freeze(index);
    const bad=group.find(v=>!valid(v));
    if (bad) warn(bad);else if (resume) start();
  }
  function select(name) {
    halt();
    shot=name;index=0;last=frames[name]-1;
    slider.max=last;
    mark('film',name);
    movieOptics.reset();
    const views=$('#views'), chase=shot==='06';
    const labels=chase?{'V4.7':'旧版','V4.8':'新版'}:designs;
    views.replaceChildren();
    choice(views,'view','all',chase?'双屏同步':'三屏同步',()=>view('all',playing));
    videos.forEach((v,i)=>{
      const key=Object.keys(labels)[i];
      v.dataset.key=key||'';
      if (!key) return;
      const src=chase?(i?'06.mp4':'../v47/06.mp4'):`${shot}-${key}.mp4`;
      const label=key+'　'+labels[key];
      caption(v,label,src);
      choice(views,'view',key,key,()=>view(key,playing));
      v.setAttribute('aria-label',label+' · '+$('[data-film="'+name+'"]').firstChild.textContent);
      if (!v.hasAttribute('src')&&v.requestVideoFrameCallback) {
        v.awaitingPaint=true;
        v.requestVideoFrameCallback(()=>{v.awaitingPaint=false});
      }
      if (v.getAttribute('src')!==src||v.error) v.src=src;
    });
    view('all',!reduced.matches);
  }
  play.onclick=toggle;
  $('#replay').onclick=()=>start(true);
  $('#prev').onclick=()=>freeze(index-1);
  $('#next').onclick=()=>freeze(index+1);
  slider.oninput=()=>freeze(slider.valueAsNumber);
  for (const b of all('[data-film]')) b.onclick=()=>select(b.dataset.film);
  for (const b of all('[data-speed]')) b.onclick=()=>{
    speed=Number(b.dataset.speed);for(const v of group) v.playbackRate=speed;
    mark('speed',speed);
  };
  $('#phone').onclick=()=>$('#phone').setAttribute('aria-pressed',pictures.classList.toggle('phone'));
  document.addEventListener('keydown',e=>{
    if (paper.open||e.ctrlKey||e.metaKey||e.altKey) return;
    if (e.key==='ArrowLeft'||e.key==='ArrowRight') {
      e.preventDefault();freeze(index+(e.key==='ArrowRight'?1:-1));
    } else if (e.code==='Space'&&!e.target.closest('button,a')) {
      e.preventDefault();if(!e.repeat)toggle();
    }
  });

  // Panning uses fractions of the common window, including after rotation or a phone-width resize.
  function optics(area,tools,focus,tap) {
    let zoom=1,x=0,y=0,following=false;
    const items=all('video,img',area);
    const belly=tools.querySelector('[data-belly]');
    function pan(X,Y) {
      const bound=(zoom-1)/2;
      x=Math.min(bound,Math.max(-bound,X));y=Math.min(bound,Math.max(-bound,Y));
      for (const item of items) item.style.transform=`translate(${100*x}%,${100*y}%) scale(${zoom})`;
    }
    function track() {
      if (!following) return;
      const [cx,cy]=focus();
      pan((.5-cx)*zoom,(.5-cy)*zoom);
    }
    function scale(n,follow=false) {
      following=follow;
      belly.setAttribute('aria-pressed',following);
      const ratio=n/zoom;
      zoom=n;
      if (following) track();else pan(x*ratio,y*ratio);
      mark('zoom',zoom,tools);area.classList.toggle('enlarged',zoom>1);
    }
    belly.onclick=()=>scale(following?1:4,!following);
    for (const b of all('[data-zoom]',tools)) b.onclick=()=>scale(Number(b.dataset.zoom));
    for (const screen of all('.screen',area)) {
      let drag;
      screen.onpointerdown=e=>{
        if (!e.isPrimary||e.button!==0) return;
        drag={id:e.pointerId,X:e.clientX,Y:e.clientY,x,y,moved:false,rect:screen.firstElementChild.getBoundingClientRect(),scale:zoom};
        screen.setPointerCapture(e.pointerId);
      };
      screen.onpointermove=e=>{
        if (!drag||e.pointerId!==drag.id) return;
        const dx=e.clientX-drag.X,dy=e.clientY-drag.Y;
        if (Math.hypot(dx,dy)>5) drag.moved=true;
        if (drag.moved&&zoom>1) {
          if (following) scale(zoom);
          pan(drag.x+dx*drag.scale/drag.rect.width,drag.y+dy*drag.scale/drag.rect.height);
        }
      };
      screen.onpointerup=e=>{
        if (drag?.id!==e.pointerId) return;
        if (!drag.moved) tap?.();
        drag=null;
      };
      screen.onpointercancel=()=>{drag=null};
    }
    return {reset:()=>scale(1),track};
  }
  // Crop centres measured on the 320×180 chase and 400×225 fitting previews.
  const paths={
    '06':[[0,198,98],[31,198,98],[50,161,102],[85,152,101],[90,146,108],
      [110,150,102],[130,139,106],[141,139,126],[158,144,122],[176,158,106],[195,176,96]],
    rest:[[0,110,144]],
    roll:[[0,165,139],[46,165,139],[70,172,111]]
  };
  const movieOptics=optics(pictures,$('#review'),()=>{
    const path=paths[shot];
    let [t,x,y]=path[0];
    for (const [end,X,Y] of path.slice(1)) {
      const u=Math.min(1,(index-t)/(end-t));
      x+=(X-x)*u;y+=(Y-y)*u;t=end;
      if (index<=end) break;
    }
    return shot==='06'?[x/320,y/180]:[x/400,y/225];
  },toggle);
  const paperOptics=optics(sheets,paper,()=>poses[pose.value].slice(1));
  document.onvisibilitychange=()=>{if (document.hidden&&playing) toggle()};

  const styles={...designs,off:'卸衣本体'};
  let sample='A', mode='all';
  const label=k=>k==='off'?styles[k]:k+'　'+styles[k];
  const src=(p,k)=>`art/${p}-${k}.png`;
  function renderSheets(board) {
    const keys=board?['']:mode==='all'?Object.keys(designs):mode==='pair'?['off',style.value]:[style.value];
    const single=keys.length===1;
    $('#sheet-title').textContent=board?board.alt:'穿戴对照';
    $('#compare').hidden=pose.hidden=$('#paper [data-belly]').hidden=!!board;
    style.hidden=!!board||mode==='all';
    $('#source').hidden=!single;
    mark('mode',mode);
    sheets.dataset.count=keys.length;
    images.forEach((img,i)=>{
      const k=keys[i];
      img.closest('figure').hidden=k===undefined;
      if (k===undefined) return;
      const path=board?board.src:src(pose.value,k);
      img.alt=board?board.alt:poses[pose.value][0]+' · '+label(k);
      img.src=path;
      if (single) $('#source').href=path;
      else caption(img,label(k),path);
    });
  }
  function changeMode(value) {
    mode=value;
    if (mode==='pair'&&style.value==='off') style.value='A';
    style.querySelector('[value=off]').disabled=mode==='pair';
    renderSheets();
  }
  pose.onchange=()=>{paperOptics.reset();renderSheets()};
  style.onchange=()=>renderSheets();
  for (const b of all('[data-mode]')) b.onclick=()=>changeMode(b.dataset.mode);
  function setStyle(k) {
    sample=k;
    mark('style',k);
    for(const img of all('#poses img')) img.src=src(img.dataset.pose,k);
  }
  function plate(name,key,url) {
    const b=document.createElement('button'), img=new Image();
    img.loading='lazy';img.decoding='async';img.fetchPriority='low';img.alt=name;
    if (key) img.dataset.pose=key;
    else img.src=url;
    b.append(img,name);
    b.setAttribute('aria-label','放大查看'+name);
    b.onclick=()=>{
      if (playing) toggle();
      paperOptics.reset();
      if (key) {
        pose.value=key;
        style.value=sample;
        changeMode(sample==='off'?'pair':'all');
      } else renderSheets(img);
      paper.showModal();
    };
    $(key?'#poses':'#details').append(b);
  }
  for (const [k,[name]] of Object.entries(poses)) {
    pose.add(new Option(name,k));plate(name,k);
  }
  for (const k of Object.keys(styles)) {
    choice($('#styles'),'style',k,label(k),()=>setStyle(k));
    style.add(new Option(label(k),k));
  }
  setStyle(sample);
  for (const [k,name] of Object.entries({faces:'面部五向',mouth:'追尾同窗',panels:'平展衣片',join:'连接结构',detail:'身体局部新旧细节'})) {
    plate(name,null,k+'.jpg');
  }
  $('#close').onclick=()=>paper.close();
  select('06');
})();
