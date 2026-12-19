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
    notice.textContent=`无法播放 ${url}，请检查画册文件是否齐全。`;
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
    const comparing=mode==='pair'||mode==='detail';
    $('#compare').setAttribute('aria-pressed',comparing);
    mark('film',live||comparing?'':shot);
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
    if (rewind || index===last) freeze(0);
    const id=++run;
    notice.hidden=true;
    button(true);
    const timeout=performance.now()+1200;
    function launch() {
      if (id!==run) return;
      const group=active();
      if (group.length===2 && performance.now()<timeout && group.some(v=>v.seeking||v.readyState<2)) {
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
    if (playing) freeze(v.seeking||v.readyState<2?index:current(v));else start();
  }
  function length(v) {
    last=Math.max(0,Math.round(v.duration*fps)-1);
    slider.max=last;slider.disabled=false;
    display(index);
  }
  for (const v of [main,old]) {
    v.onloadedmetadata=()=>{
      if (active().includes(v)) {
        length(v);position(v);v.playbackRate=speed;
      }
    };
    v.onerror=()=>{if (active().includes(v)) {halt();warn(v.getAttribute('src'))}};
    v.onended=()=>{if (playing&&active()[0]===v) freeze(last,true)};
  }
  function select(name,view='new',f=0,resume=true) {
    if (name!==shot || (view==='detail')!==(mode==='detail')) resetMovie();
    shot=name;
    panel(view);
    $('#views').hidden=name!=='home';
    $('#title').textContent=name==='idle'?'安静呼吸':$(`[data-film="${name}"]`).firstChild.textContent;
    $('#previous').hidden=mode!=='old'&&mode!=='pair';
    $('#polished').hidden=mode==='old';
    pictures.classList.toggle('pair',mode==='pair');
    mark('view',mode);
    const url=mode==='detail'?'pair.mp4':name+'.mp4';
    if (main.getAttribute('src')!==url) main.src=url;
    main.setAttribute('aria-label',mode==='detail'?'左为 V4.4，右为 V4.5。上排全身，下排胸腹与四掌。':$('#title').textContent);
    $('#direct').href=mode==='old'?old.getAttribute('src'):url;
    last=name==='home'?539:name==='listen'?209:f;
    slider.max=last;slider.disabled=!last;
    for (const v of active()) {
      if (v.error) {warn(v.getAttribute('src'));return}
      if (v.preload==='none') {v.preload='auto';v.load()}
      if (v.readyState) length(v);
    }
    freeze(f);
    if (resume) start();
  }
  play.onclick=toggle;
  $('#replay').onclick=()=>start(true);
  $('#prev').onclick=()=>freeze(index-1);
  $('#next').onclick=()=>freeze(index+1);
  slider.oninput=()=>freeze(slider.valueAsNumber);
  for (const b of all('[data-film]')) b.onclick=()=>select(b.dataset.film);
  $('#compare').onclick=()=>{
    if (mode!=='live' && shot==='home') select('home','detail',index,playing);
    else select('home','detail');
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
  function optics(area,tools,tap) {
    let zoom=1,x=0,y=0;
    const items=all('video,img',area);
    function pan(X,Y) {
      const bound=(zoom-1)/2;
      x=Math.min(bound,Math.max(-bound,X));y=Math.min(bound,Math.max(-bound,Y));
      for (const item of items) item.style.transform=`translate(${100*x}%,${100*y}%) scale(${zoom})`;
    }
    function scale(n) {
      const ratio=n/zoom;
      zoom=n;pan(x*ratio,y*ratio);
      mark('zoom',zoom,tools);area.classList.toggle('enlarged',zoom>1);
    }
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
        if (drag.moved&&zoom>1) pan(drag.x+dx*drag.scale/drag.rect.width,drag.y+dy*drag.scale/drag.rect.height);
      };
      screen.onpointerup=e=>{
        if (drag?.id!==e.pointerId) return;
        if (!drag.moved) tap?.();
        drag=null;
      };
      screen.onpointercancel=()=>{drag=null};
    }
    return ()=>scale(1);
  }
  const resetMovie=optics(pictures,$('#review'),toggle);
  const resetPaper=optics($('#sheets'),paper);
  const against=$('#against'),reference=$('#reference');
  const art={
    poses:[['front','正面'],['stand','斜前站姿'],['side','侧面'],['rear','斜后'],['back','背面'],
      ['curl','蜷睡'],['flank','侧卧'],['mid','翻身中间姿'],['up','仰卧']],
    bellies:[['rest','短绒暖杏'],['soft','乳白层绒'],['down','金旋云绒']],
    outfits:[['art/wear.jpg','穿上绣被'],['art/free.jpg','脱下绣被']],
    details:[['keys.jpg','关键姿总览'],['art/bones.jpg','关节示意'],['art/close.jpg','六处特写']]
  };
  const url=s=>s.includes('.')?s:`art/${s}.png`;
  const plates=new Map([['../v41/art/C.png','C 母版'],...Object.values(art).flat()]);
  against.onchange=()=>{
    const key=against.value;
    reference.parentElement.hidden=!key;
    $('#sheets').classList.toggle('compare',!!key);
    if (key) {
      reference.src=url(key);reference.alt=plates.get(key);
      reference.parentElement.dataset.caption=reference.alt;
      $('#sheet').parentElement.dataset.caption=$('#sheet').alt;
    }
    resetPaper();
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
  for (const [group,images] of Object.entries(art)) {
    for (const [key,label] of images) {
      const b=document.createElement('button'), img=new Image();
      img.loading='lazy';img.src=url(key);img.alt='';
      b.append(img,label);
      b.onclick=()=>{
        pauseBehind();
        $('#sheet-title').textContent=label;
        $('#source').href=$('#sheet').src=url(key);$('#sheet').alt=label;
        against.replaceChildren(new Option('单张原画',''));
        for (const [k,title] of plates) if (key!==k) against.add(new Option('对照 · '+title,k));
        if (group==='outfits') against.value=art.outfits.find(([k])=>k!==key)[0];
        if (group==='bellies') against.value=key==='soft'?'rest':'soft';
        against.onchange();
        paper.showModal();
      };
      $('#'+group).append(b);
    }
  }
  $('#close').onclick=()=>paper.close();
  paper.onclose=returnToPage;
  if (location.hash==='#pair') select('home','detail',0,!still);
  else {panel('live');settle()}
})();
