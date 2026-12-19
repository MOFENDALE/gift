'use strict';
(() => {
  const $ = selector => document.querySelector(selector);
  const all = selector => [...document.querySelectorAll(selector)];
  const stage = $('#stage'), main = $('#polished video'), draft = $('#rough video');
  const old = $('.gallery video'), slider = $('#seek'), play = $('#play');
  const fps = 30;
  // Inclusive boundaries. The standalone shots start at zero; draft always starts at F000.
  const cuts = {home:[0,539], rise:[0,209], steps:[210,374], hello:[375,539]};
  const frameLabel = f => 'F' + String(f).padStart(3,'0');
  const seconds = f => (f/fps).toFixed(2).padStart(5,'0');
  let shot = 'home', mode = 'final', first = 0, last = 539;
  let index = 0, speed = 1, playing = false, run = 0, tick = 0;
  const active = () => mode === 'pair' ? [main,draft] : [mode === 'final' ? main : draft];
  const origin = v => v === draft ? 0 : first;
  const target = (v,f) => (f-origin(v)+(f===first?0:0.5))/fps;
  const current = v => Math.max(first,Math.min(last,origin(v)+Math.floor(v.currentTime*fps)));

  function mark(attr, value) {
    for (const b of all(`[data-${attr}]`)) {
      if (b.tagName === 'BUTTON') b.setAttribute('aria-pressed',String(b.dataset[attr] === String(value)));
    }
  }
  function display(f, ended=false) {
    index=f;
    $('#frame').textContent=frameLabel(f);
    $('#time').textContent=`${seconds((ended ? last+1 : f)-first)} / ${seconds(last+1-first)} 秒`;
    slider.value=f;
    slider.setAttribute('aria-valuetext',`${frameLabel(f)}，全片第 ${seconds(f)} 秒`);
    slider.style.setProperty('--at',`${(f-first)/(last-first)*100}%`);
    $('#prev').disabled=f===first;
    $('#next').disabled=f===last;
  }
  function button(on) {
    playing=on;
    const name=on?'暂停':'播放';
    play.setAttribute('aria-label',name);
    play.title=name+'（空格）';
    play.querySelector('use').setAttribute('href',on?'#pause-icon':'#play-icon');
  }
  function halt() {
    ++run;
    cancelAnimationFrame(tick);
    main.pause(); draft.pause(); button(false);
  }
  function warn(v) {
    halt();
    $('#notice').textContent=`${v===draft?'初排':'正片'}未能播放，请检查本地文件或打开原片。`;
    $('#notice').hidden=false;
  }
  function position(v, f) {
    // Even a paused, not-yet-loaded comparison pane must eventually land on the selected frame.
    if (v.readyState===0) {
      v.onloadedmetadata=()=>{v.onloadedmetadata=null; v.currentTime=target(v,index)};
      if (v.networkState===v.NETWORK_EMPTY || v.preload==='none') {v.preload='auto';v.load()}
    } else v.currentTime=target(v,f);
  }
  function freeze(f, ended=false) {
    halt();
    display(Math.max(first,Math.min(last,f)),ended);
    for (const v of active()) position(v,index);
  }
  function follow() {
    if (!playing) return;
    const [master,second]=active();
    const t=master.currentTime+origin(master)/fps;
    if (master.ended || t>=(last+1)/fps) {freeze(last,true);return}
    if (!master.seeking && master.readyState>=2) {
      const f=current(master);
      if (f!==index) display(f);
      if (second && !second.seeking && Math.abs(second.currentTime-t)>1/fps) second.currentTime=t;
    }
    tick=requestAnimationFrame(follow);
  }
  function start(rewind=false) {
    if (rewind || index===last) freeze(first);
    old.pause();
    const id=++run;
    $('#notice').hidden=true;
    button(true);
    cancelAnimationFrame(tick);
    // Some mobile browsers defer decoding until play() even with preload=auto.
    const timeout=performance.now()+1200;
    function launch() {
      if (id!==run) return;
      const group=active();
      const failed=group.find(v=>v.error);
      if (failed) {warn(failed);return}
      // Never give the lower-resolution draft a head start on cold seeks.
      if (group.length===2 && performance.now()<timeout && group.some(v=>v.seeking||v.readyState<2)) {
        tick=requestAnimationFrame(launch);
        return;
      }
      for (const v of group) {
        v.playbackRate=speed;
        v.play().catch(e=>{
          if (id!==run) return;
          if (e.name==='NotAllowedError'||e.name==='AbortError') halt();
          else warn(v);
        });
      }
      tick=requestAnimationFrame(follow);
    }
    launch();
  }
  function toggle() {
    if (!playing) start();
    else {
      const master=active()[0];
      freeze(master.seeking || master.readyState<2 ? index : current(master));
    }
  }
  function select(name, view, f, resume) {
    halt();
    $('#notice').hidden=true;
    shot=name; mode=view;
    [first,last]=cuts[name];
    slider.min=first;slider.max=last;
    main.onloadedmetadata=draft.onloadedmetadata=null;
    const url=name+'.mp4';
    if (main.getAttribute('src')!==url) main.src=url;
    $('#direct').href=mode==='draft'?'draft.mp4':url;
    $('#polished').hidden=mode==='draft';
    $('#rough').hidden=mode==='final';
    stage.dataset.view=mode;
    mark('view',view);mark('film',name);
    freeze(f);
    if (resume) start();
    else if (active().some(v=>v.error)) warn(active().find(v=>v.error));
  }
  for (const v of [main,draft]) {
    v.addEventListener('error',()=>{if (active().includes(v)) warn(v)});
    v.addEventListener('ended',()=>{if (playing && active()[0]===v) freeze(last,true)});
  }
  old.onplay=()=>{if(playing) toggle()};
  play.onclick=toggle;
  $('#replay').onclick=()=>start(true);
  $('#prev').onclick=()=>freeze(index-1);
  $('#next').onclick=()=>freeze(index+1);
  slider.oninput=()=>freeze(slider.valueAsNumber);
  for (const b of all('button[data-view]')) b.onclick=()=>{
    if (mode!==b.dataset.view) select(shot,b.dataset.view,index,playing);
  };
  for (const b of all('[data-film]')) b.onclick=()=>{
    const name=b.dataset.film;
    select(name,mode,cuts[name][0],true);
  };
  for (const b of all('[data-speed]')) b.onclick=()=>{
    speed=Number(b.dataset.speed);
    main.playbackRate=draft.playbackRate=speed;
    mark('speed',speed);
  };
  document.addEventListener('keydown',e=>{
    if (e.ctrlKey || e.metaKey || e.altKey || e.target===old) return;
    if (e.key==='ArrowLeft'||e.key==='ArrowRight') {
      e.preventDefault();freeze(index+(e.key==='ArrowRight'?1:-1));
    } else if (e.code==='Space' && !e.target.closest('button, a')) {
      e.preventDefault();if(!e.repeat)toggle();
    }
  });
  document.addEventListener('visibilitychange',()=>{if(document.hidden && playing)toggle()});

  // Shared crop in relative coordinates, so compare, phone and orientation changes stay aligned.
  let zoom=1, x=0, y=0;
  function pan(X,Y) {
    const bound=(zoom-1)/2;
    x=Math.min(bound,Math.max(-bound,X));y=Math.min(bound,Math.max(-bound,Y));
    main.style.transform=draft.style.transform=`translate(${100*x}%,${100*y}%) scale(${zoom})`;
  }
  for (const b of all('[data-zoom]')) b.onclick=()=>{
    const ratio=Number(b.dataset.zoom)/zoom;
    zoom=Number(b.dataset.zoom);
    mark('zoom',zoom);pan(x*ratio,y*ratio);
    stage.classList.toggle('enlarged',zoom>1);
    $('#hint').textContent=zoom>1?'拖动画面　·　点 1× 还原':'30 帧 / 秒　·　放大后可拖动';
  };
  $('#phone').onclick=()=>{
    const on=stage.classList.toggle('phone');
    $('#phone').setAttribute('aria-pressed',String(on));
  };
  for (const screen of all('.screen')) {
    let drag;
    screen.onpointerdown=e=>{
      if (!e.isPrimary || e.button!==0) return;
      drag={id:e.pointerId,X:e.clientX,Y:e.clientY,x,y,moved:false,rect:screen.getBoundingClientRect()};
      screen.setPointerCapture(e.pointerId);
    };
    screen.onpointermove=e=>{
      if (!drag || e.pointerId!==drag.id) return;
      const dx=e.clientX-drag.X,dy=e.clientY-drag.Y;
      if (Math.hypot(dx,dy)>5) drag.moved=true;
      if (drag.moved && zoom>1) pan(drag.x+dx/drag.rect.width,drag.y+dy/drag.rect.height);
    };
    screen.onpointerup=e=>{
      if (drag?.id!==e.pointerId) return;
      if (!drag.moved) toggle();
      drag=null;
    };
    screen.onpointercancel=()=>{drag=null};
  }

  // Read cuts from the actual assembled film, never by moving the visible player.
  const seams=all('[data-frame]');
  for (const b of seams) b.onclick=()=>{
    select('home',mode==='pair'?'pair':'final',Number(b.dataset.frame),false);
    stage.scrollIntoView({block:'center'});
  };
  const observer=new IntersectionObserver(entries=>{
    if (!entries[0].isIntersecting) return;
    observer.disconnect();
    const reel=document.createElement('video');
    reel.muted=true;reel.playsInline=true;
    let cursor=0;
    const seek=()=>{reel.currentTime=(Number(seams[cursor].dataset.frame)+.5)/fps};
    reel.onloadedmetadata=seek;
    reel.onseeked=()=>{
      const canvas=seams[cursor++].querySelector('canvas');
      canvas.getContext('2d').drawImage(reel,0,0,canvas.width,canvas.height);
      if (cursor<seams.length) seek();
      else {reel.removeAttribute('src');reel.load()}
    };
    reel.src='home.mp4';
  },{rootMargin:'160px'});
  observer.observe($('#seams'));
  display(0);
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) start();
})();
