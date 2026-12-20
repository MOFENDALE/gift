'use strict';
(() => {
  const $ = s => document.querySelector(s);
  const all = (s, root=document) => [...root.querySelectorAll(s)];
  const pictures=$('#pictures'), notice=$('#notice'), paper=$('#paper');
  const main=$('#polished video'), old=$('#previous video'), slider=$('#seek'), play=$('#play');
  const fps=30, reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let mode='live', shot, last=0, index=0, speed=1, playing=false, run=0, tick=0;

  function mark(attr,value,root) {
    for (const b of all(`button[data-${attr}]`,root)) b.setAttribute('aria-pressed',b.dataset[attr]===String(value));
  }
  function icon(button,on,label) {
    button.title=label;
    button.setAttribute('aria-label',label);
    button.querySelector('use').setAttribute('href',on?'#pause-icon':'#play-icon');
  }
  function warn(url) {
    notice.textContent=url?`无法播放 ${url}，请检查画册文件是否齐全。`:'两版时长不一致，请检查同名原片。';
    notice.hidden=false;
  }
  function panel(view) {
    halt();
    stopVisit();
    mode=view;
    const live=mode==='live';
    $('#visit').hidden=$('#company').hidden=!live;
    pictures.hidden=$('#review').hidden=live;
    $('#together').setAttribute('aria-pressed',live);
    $('#compare').setAttribute('aria-pressed',mode==='pair');
    mark('film',live?'':shot);
    if ($('#stage').getBoundingClientRect().top<0) $('#player').scrollIntoView({block:'start'});
    notice.hidden=true;
  }

  // The resting shot stays decoded beneath the reaction. Only matched poses cut directly.
  const visit=$('#visit'), rest=$('#rest'), reply=$('#reply'), quiet=$('#quiet'), zones=$('#zones');
  const status=$('#status'), gift=$('#gift-button'), hint=$('#hint');
  const cool=new Map();
  const lines={'01':'它又困了，慢慢合上了眼。','02':'耳朵一动，听见你了。','04':'先伸个懒腰。',
    '05':'翻个身，肚皮也给你摸。','07':'靠近些，和你蹭一蹭。','08':'亲友捎来了一条彩带。'};
  let turn, wake, tip, readyAt=0, resumeIdle=false, still=reduced.matches;
  const liveVideo=()=>visit.dataset.action==='idle'?rest:reply;
  function stopVisit() {
    if (mode==='live' && visit.dataset.action && visit.dataset.action!=='idle') readyAt=performance.now()+6000;
    resumeIdle=false;
    clearTimeout(turn);clearTimeout(wake);clearTimeout(tip);
    reply.onloadeddata=null;
    rest.pause();reply.pause();
    visit.classList.remove('turning');
  }
  function enableTouch(on) {
    zones.toggleAttribute('hidden',!on);
    hint.disabled=gift.disabled=!on;
    if (!on) {
      zones.classList.remove('lit');
      hint.setAttribute('aria-pressed',false);
    }
  }
  function idlePrompt() {
    status.textContent=zones.classList.contains('lit')?'轻碰耳朵、脸颊、小爪或肚皮。':'它睡得正香。试着摸摸耳朵。';
  }
  function showQuiet() {
    const paused=liveVideo().paused;
    $('#inspect').hidden=!paused||quiet.disabled||liveVideo().readyState<2||liveVideo().ended;
    icon(quiet,!paused,paused?'继续陪伴':'暂停陪伴');
  }
  function resumeLive() {
    resumeIdle=document.hidden || paper.open;
    if (!resumeIdle) liveVideo().play().catch(showQuiet);
  }
  function settle() {
    clearTimeout(wake);
    reply.hidden=true;
    visit.dataset.action='idle';
    quiet.disabled=false;
    showQuiet();
    if (rest.error) {warn('idle.mp4');enableTouch(false);return}
    if (!still) resumeLive();
    const delay=readyAt-performance.now();
    const open=()=>{
      // The loop seam may briefly have only metadata, without another loadeddata event.
      if (!rest.videoWidth||rest.error) {enableTouch(false);return}
      enableTouch(true);idlePrompt();
    };
    if (delay>0) {
      status.textContent='金绣刚躺好，让它歇一会儿。';
      enableTouch(false);wake=setTimeout(open,delay);
    } else open();
  }
  rest.onloadeddata=()=>{
    if (mode==='live'&&visit.dataset.action==='idle') settle();
  };
  function respond(id) {
    clearTimeout(tip);
    notice.hidden=true;
    enableTouch(false);
    rest.pause();quiet.disabled=true;$('#inspect').hidden=true;
    visit.dataset.action=id;
    reply.setAttribute('aria-label',lines[id]);
    status.textContent=lines[id];
    // Leave a paper-coloured gap when angle or scale changes; do not imply continuous motion.
    const fade=id!=='02';
    visit.classList.toggle('turning',fade);
    function load() {
      reply.onloadeddata=()=>{
        reply.onloadeddata=null;
        reply.hidden=false;rest.currentTime=0;
        visit.classList.remove('turning');
        showQuiet();
      };
      reply.src=id+'.mp4';
      // A mobile browser may not decode even the first frame until play() is called.
      quiet.disabled=false;
      resumeLive();
    }
    if (fade) turn=setTimeout(load,reduced.matches?120:240);else load();
  }
  function trigger(id) {
    if (mode!=='live' || gift.disabled || rest.error) return;
    const now=performance.now();
    if (cool.get(id)>now) {
      status.textContent='刚玩过啦，换个地方摸摸看。';
      clearTimeout(tip);tip=setTimeout(idlePrompt,2100);
      return;
    }
    cool.set(id,now+20000);
    respond(id);
  }
  reply.onended=()=>{
    if (mode!=='live') return;
    const id=visit.dataset.action;
    if (id==='idle') return;
    if (id!=='01' && id!=='02') {respond('01');return}
    readyAt=performance.now()+6000;
    settle();
  };
  for (const v of [rest,reply]) {
    v.onplay=v.onpause=showQuiet;
    v.onerror=()=>{
      if (mode!=='live') return;
      visit.classList.remove('turning');
      if (v===reply) settle();else enableTouch(false);
      warn(v.getAttribute('src'));
    };
  }
  quiet.onclick=()=>{
    const v=liveVideo();
    if (v===rest) still=!v.paused;
    if (v.paused) resumeLive(); else v.pause();
  };
  hint.onclick=()=>{
    hint.setAttribute('aria-pressed',zones.classList.toggle('lit'));
    idlePrompt();
  };
  gift.onclick=()=>trigger(gift.dataset.action);
  for (const el of all('#zones path')) {
    // Touch browsers can redirect a near miss to the closest target. Check the original point.
    let hit=false;
    el.onpointerdown=e=>{hit=document.elementFromPoint(e.clientX,e.clientY)===el};
    el.onclick=e=>{if(!e.detail||hit) trigger(el.dataset.action)};
    el.onkeydown=e=>{
      if (e.key==='Enter'||e.code==='Space') {e.preventDefault();trigger(el.dataset.action)}
    };
  }
  $('#together').onclick=()=>{
    if (rest.error) rest.load();
    if (mode!=='live'||!rest.videoWidth) {panel('live');settle()}
  };
  $('#inspect').onclick=()=>{
    const v=liveVideo();
    select(visit.dataset.action,'new',Math.floor(v.currentTime*fps),false);
  };

  // Independent clips start at F000. Read their exact lengths instead of rounding to seconds.
  const active=()=>mode==='pair'?[main,old]:mode==='live'?[]:[mode==='old'?old:main];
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
    playing=on;icon(play,on,on?'暂停':'播放');
  }
  function halt() {
    ++run;
    cancelAnimationFrame(tick);
    main.pause();old.pause();button(false);
  }
  function position(v) {
    if (v.readyState) v.currentTime=index===0?0:(index+.5)/fps;
  }
  function freeze(f,ended=false) {
    halt();
    display(Math.max(0,Math.min(last,f)),ended);
    active().forEach(position);
  }
  function follow() {
    if (!playing) return;
    const [master,second]=active();
    if (master.ended) {freeze(last,true);return}
    if (!master.seeking && master.readyState>=2) {
      const f=current(master);
      if (f!==index) display(f);
      if (second && !second.seeking && Math.abs(second.currentTime-master.currentTime)>1/fps) second.currentTime=master.currentTime;
    }
    tick=requestAnimationFrame(follow);
  }
  function start(rewind=false) {
    if (rewind) freeze(0);
    const id=++run;
    notice.hidden=true;
    button(true);
    const timeout=performance.now()+1200;
    function launch() {
      if (id!==run) return;
      const group=active();
      if ((group.length===2||index>0) && performance.now()<timeout && group.some(v=>v.seeking||v.readyState<2)) {
        tick=requestAnimationFrame(launch);return;
      }
      for (const v of group) {
        v.playbackRate=speed;
        v.play().catch(e=>{
          if (id!==run) return;
          halt();
          if (e.name!=='NotAllowedError'&&e.name!=='AbortError') warn(v.getAttribute('src'));
        });
      }
      tick=requestAnimationFrame(follow);
    }
    launch();
  }
  function toggle() {
    const v=active()[0];
    if (playing) freeze(v.seeking||v.readyState<2?index:current(v));else start(index===last);
  }
  function length(v) {
    const count=Math.round(v.duration*fps);
    if (mode==='pair' && old.readyState && main.readyState && Math.round(old.duration*fps)!==Math.round(main.duration*fps)) {
      halt();warn();return false;
    }
    last=Math.max(0,count-1);
    slider.max=last;slider.disabled=false;
    display(index);
    return true;
  }
  for (const v of [main,old]) {
    v.onloadedmetadata=()=>{
      if (active().includes(v)&&length(v)) {
        position(v);v.playbackRate=speed;
      }
    };
    v.onerror=()=>{if (active().includes(v)) {halt();warn(v.getAttribute('src'))}};
    v.onended=()=>{if (playing&&active()[0]===v) freeze(last,true)};
  }
  function select(name,view='new',f=0,resume=true) {
    if (name!==shot) {movieOptics.reset();last=f}
    shot=name;
    panel(view);
    const title=$(`[data-film="${name}"]`).firstChild.textContent;
    $('#title').textContent=title;
    $('#previous').hidden=mode!=='old'&&mode!=='pair';
    $('#polished').hidden=mode==='old';
    pictures.classList.toggle('pair',mode==='pair');
    mark('view',mode);
    slider.max=last;slider.disabled=!last;
    for (const v of active()) {
      const url=(v===old?'../v45/':'')+name+'.mp4';
      if (v.getAttribute('src')!==url) {v.src=url;v.load()}
      v.setAttribute('aria-label',(v===old?'V4.5 ':'V4.7 ')+title);
    }
    $('#direct').href=active()[0].getAttribute('src');
    for (const v of active()) {
      if (v.error) {warn(v.getAttribute('src'));return}
      if (v.readyState&&!length(v)) return;
    }
    freeze(f);
    if (resume) start();
  }
  play.onclick=toggle;
  $('#replay').onclick=()=>start(true);
  $('#prev').onclick=()=>freeze(index-1);
  $('#next').onclick=()=>freeze(index+1);
  slider.oninput=()=>freeze(slider.valueAsNumber);
  for (const b of all('[data-film]')) b.onclick=()=>select(b.dataset.film,mode==='live'?'new':mode);
  $('#compare').onclick=()=>{
    if (mode==='live') select('home','pair');
    else select(shot,mode==='pair'?'new':'pair',index,playing);
  };
  for (const b of all('[data-view]')) b.onclick=()=>select(shot,b.dataset.view,index,playing);
  for (const b of all('[data-speed]')) b.onclick=()=>{
    speed=Number(b.dataset.speed);main.playbackRate=old.playbackRate=speed;
    mark('speed',speed);
  };
  $('#phone').onclick=()=>$('#phone').setAttribute('aria-pressed',pictures.classList.toggle('phone'));
  document.addEventListener('keydown',e=>{
    if (mode==='live'||paper.open||e.ctrlKey||e.metaKey||e.altKey) return;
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
  // Shared crop centres measured in the V4.5 contact sheets (240 × 135). At the end of 07 only the coat is visible.
  const windows={
    home:[[0,67,89],[160,69,88],[267,89,83],[390,123,99]],
    '07':[[0,49,81],[60,58,83],[120,94,96],[146,106,100],[178,46,119],[204,42,119],[239,78,119]],
    '03':[[0,104,99]],'04':[[0,85,93],[95,92,101],[135,105,98],[179,85,93]],
    '05':[[0,102,77],[80,98,63]],'06':[[0,111,96],[150,101,97],[209,111,96]],'08':[[0,85,92]]
  };
  function movieCentre() {
    const path=windows[shot];
    if (!path) return [102/240,104/135];
    let [t,x,y]=path[0];
    for (const [end,X,Y] of path.slice(1)) {
      const u=Math.min(1,(index-t)/(end-t));
      x+=(X-x)*u;y+=(Y-y)*u;t=end;
      if (index<=end) break;
    }
    return [x/240,y/135];
  }
  const movieOptics=optics(pictures,$('#review'),movieCentre,toggle);
  const paperOptics=optics($('#sheets'),paper,()=>poses[pose].slice(1));
  const against=$('#against'),reference=$('#reference');
  let pose;
  const poses={
    rest:['趴卧',.395,.82],stand:['斜前站姿',.42,.77],front:['正面',.5,.76],side:['侧趴',.40,.8],
    rear:['斜后',.53,.72],back:['背面',.5,.75],flank:['侧卧',.41,.56],up:['仰卧',.38,.52]
  };
  const studies=new Set(['rest','stand','side','up']);
  against.onchange=()=>{
    const key=against.value;
    reference.parentElement.hidden=!key;
    $('#sheets').classList.toggle('compare',!!key);
    if (key) {
      reference.src=key;reference.alt=against.selectedOptions[0].text;
      reference.parentElement.dataset.caption=reference.alt;
      $('#sheet').parentElement.dataset.caption=$('#sheet').alt;
    }
    paperOptics.reset();
  };
  function pauseBehind() {
    if (playing) toggle();
    if (mode==='live') {
      resumeIdle ||= !liveVideo().paused;
      liveVideo().pause();
    }
  }
  function returnToPage() {
    if (resumeIdle&&mode==='live'&&!paper.open&&!document.hidden) {resumeIdle=false;resumeLive()}
  }
  document.onvisibilitychange=()=>document.hidden?pauseBehind():returnToPage();
  function plate(key,label,src,other) {
    const b=document.createElement('button'), img=new Image();
    img.loading='lazy';img.src=src;img.alt='';
    b.append(img,label);
    b.onclick=()=>{
      pauseBehind();
      pose=key;
      $('#sheet-title').textContent=label;
      $('#source').href=$('#sheet').src=src;$('#sheet').alt=label;
      $('#paper [data-belly]').hidden=!pose;
      against.replaceChildren(new Option('单张原画',''));
      if (pose) {
        against.add(new Option(other==='off'?'本体 · 朱红':'穿戴 · 如意绣被',`art/${pose}-${other}.png`));
        if (studies.has(pose)) against.add(new Option('V4.6 B · 金绣同源',`../v46/art/${pose}-B.png`));
        against.selectedIndex=1;
      }
      against.add(new Option('V4.1 C · 造型母版','../v41/art/C.png'));
      against.onchange();
      paper.showModal();
    };
    $(key?'#poses':'#details').append(b);
  }
  for (const [key,[name]] of Object.entries(poses)) {
    plate(key,name+' · 本体',`art/${key}-off.png`,'on');
    plate(key,name+' · 穿戴',`art/${key}-on.png`,'off');
  }
  plate(null,'绣被分层','layers.jpg');
  plate(null,'局部特写','close.jpg');
  $('#close').onclick=()=>paper.close();
  paper.onclose=returnToPage;
  if (location.hash==='#pair') select('home','pair',0,!still);
  else {panel('live');settle()}
})();
