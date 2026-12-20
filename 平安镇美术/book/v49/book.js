'use strict';
(() => {
  const $ = s => document.querySelector(s);
  const all = (s, root=document) => [...root.querySelectorAll(s)];
  const pictures=$('#pictures'), notice=$('#notice'), paper=$('#paper');
  const slider=$('#seek'), play=$('#play'), sheets=$('#sheets');
  const hold=$('#hold'), sync=$('#sync'), jump=$('#key'), turn=$('#turn');
  const films={
    head:{count:240,keys:[
      ['斜前',0],['初眨',20],['正面',33],['向左',56],['左侧',67],['正背',93],
      ['右后',115],['回正',144],['闭眼偏头',183],['笑开',220],['收势',239]
    ]},
    '06':{count:270,old:210,source:'06', keys:[
      ['起势',0,0,'起势'],['看尾',18,22,'察觉'],['越正',40,41,'正脸'],['朝左',70,55,'左望'],
      ['转背',101,90,'盯尾'],['向右',136,110,'蓄力'],['扑',166,127,'探掌'],['扑空',178,137,'闭眼'],
      ['再找',207,164,'回找'],['释然',245,193,'眯笑'],['收势',269,209,'收势']
    ]},
    roll:{count:270,old:165,source:'roll-C',bare:'bare',keys:[
      ['侧卧',0],['抬腕',60],['翻身',70],['仰卧',164],['回到侧卧',269]
    ]},
    rest:{count:120,old:120,source:'rest-C',bare:'free',keys:[['趴卧',0],['看腹绣',52],['抬头',95],['收势',119]]}
  };
  const fps=30, reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let shot, group=[], last=0, index=0, speed=1, playing=false, tick=0;

  const videos=['old','new','bare'].map(key=>{
    const figure=document.createElement('figure'), screen=document.createElement('div');
    const video=document.createElement('video');
    video.dataset.key=key;video.muted=true;video.playsInline=true;video.preload='auto';
    screen.className='screen';screen.append(video);
    figure.append(screen,document.createElement('figcaption'));
    pictures.append(figure);
    return video;
  });
  const [old,main,bare]=videos;
  let master, aligned=false;
  const frame=f=>'F'+String(f).padStart(3,'0');
  function caption(v,name,src) {
    const link=document.createElement('a');
    link.href=src;link.target='_blank';link.rel='noopener';link.textContent=name+' ↗';
    link.title='打开原片';
    v.label=document.createElement('span');
    v.closest('figure').querySelector('figcaption').replaceChildren(link,v.label);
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
    for (const v of group) v.label.textContent=frame(mapped(v,f));
    const key=films[shot].keys?.find(k=>keyIndex(k)===f);
    jump.value=key ? f : '';
    const label=frame(f);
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

  // Old footage changes speed only in pose mode. Bare footage always uses the new clock.
  function segment(f,axis=1) {
    const keys=films[shot].keys;
    let j=0;
    while (j<keys.length-2 && keys[j+1][axis]<=f) j++;
    const [,a,b]=keys[j], [,c,d]=keys[j+1];
    return {a,b,slope:(d-b)/(c-a)};
  }
  function mapped(v,f) {
    if (v!==old || !aligned) return Math.min(v.endFrame,f);
    const {a,b,slope}=segment(f);
    return Math.round(b+(f-a)*slope);
  }
  function rate(v,f) {
    return speed*(v===old && aligned ? segment(f).slope : 1);
  }
  function position(v) {
    const f=mapped(v,index);
    if (v.readyState) v.currentTime=f?(f+.5)/fps:0;
  }
  function freeze(f,ended=false) {
    halt();
    display(Math.max(0,Math.min(last,f)),ended);
    group.forEach(position);
  }
  function follow() {
    if (!master.seeking && (master.ended || master.currentTime*fps>=last+1)) {freeze(last,true);return}
    if (!master.seeking && master.readyState>=2) {
      const f=current(master);
      if (f!==index) display(f);
      for (const v of group) {
        if (v===master||v.seeking||v.ended) continue;
        if (v===old && !aligned && f>=v.endFrame) {
          if (!v.paused || current(v)!==v.endFrame) {v.pause();position(v)}
          continue;
        }
        const r=rate(v,f);
        if (Math.abs(v.playbackRate-r)>.0001) v.playbackRate=r;
        let expected=master.currentTime*fps;
        if (v===old&&aligned) {
          const {a,b,slope}=segment(f);
          expected=b+(expected-a)*slope;
        }
        if (Math.abs(v.currentTime*fps-expected)>1) v.currentTime=expected/fps;
      }
    }
    tick=requestAnimationFrame(follow);
  }
  function valid(v) {
    return !v.error && (!v.readyState || Math.round(v.duration*fps)===v.endFrame+1);
  }
  function start(rewind=false) {
    const bad=group.find(v=>!valid(v));
    if (bad) {warn(bad);return}
    if (rewind) freeze(0);
    button(true);
    // Start together once all first frames are available. Some mobile browsers need play() to decode.
    const deadline=performance.now()+3000;
    // Give a cold compositor time to present F000 before the media clocks start.
    const warmup=pictures.classList.contains('ink')?5:group.some(v=>v.awaitingPaint)?3:0;
    let readyTicks=0;
    function launch() {
      if (group.every(v=>!v.awaitingPaint&&!v.seeking&&v.readyState>=3)) readyTicks++;
      if (performance.now()<deadline && readyTicks<=warmup) {
        tick=requestAnimationFrame(launch);return;
      }
      for (const v of group) {
        if (v!==master&&mapped(v,index)===v.endFrame) continue;
        v.playbackRate=rate(v,index);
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
    if (playing) freeze(master.seeking||master.readyState<2?index:current(master));
    else start(index===last);
  }
  for (const v of videos) {
    v.onloadedmetadata=()=>{
      if (!group.includes(v)) return;
      if (valid(v)) position(v);else warn(v);
    };
    v.onerror=()=>{if (group.includes(v)) warn(v)};
  }

  const keyIndex=k=>master===old ? (k[2]??k[1]) : k[1];
  function layout(resume) {
    const film=films[shot], pair=group.includes(old)&&group.includes(main);
    master=group.includes(main)?main:group[0];
    $('#link').hidden=!(pair && shot==='06');
    aligned=!$('#link').hidden&&sync.value==='pose';
    $('#poses').hidden=!aligned;
    $('#limit').hidden=!pair || aligned || film.old===film.count;
    last=!$('#limit').hidden&&!hold.checked ? old.endFrame : master.endFrame;
    slider.max=last;
    jump.replaceChildren(new Option('关键姿',''));
    jump.options[0].disabled=true;
    for(const k of film.keys||[]) {
      const f=keyIndex(k);
      if (f>last) continue;
      const label=aligned ? '旧 '+frame(k[2])+' '+k[3]+' ／ 新 '+frame(f)+' '+k[0]
        : frame(f)+'　'+(master===old && k[3] ? k[3] : k[0]);
      jump.add(new Option(label,f));
    }
    $('#jump').hidden=!film.keys;
    freeze(index);
    const bad=group.find(v=>!valid(v));
    if (bad) warn(bad);else if (resume&&index<last) start();
  }
  hold.onchange=sync.onchange=()=>layout(playing);
  jump.onchange=()=>{if(jump.value) freeze(Number(jump.value))};
  function view(key,resume) {
    halt();notice.hidden=true;
    if (shot==='06' && sync.value==='pose') {
      if (key==='old' && master!==old) {
        const {a,b,slope}=segment(index);
        index=Math.round(b+(index-a)*slope);
      } else if (key!=='old' && master===old) {
        const {a,b,slope}=segment(index,2);
        index=Math.round(a+(index-b)/slope);
      }
    }
    mark('view',key);
    group=videos.filter(v=>{
      const show=v.endFrame!==undefined && (key==='all'||key===v.dataset.key||key==='pair'&&v!==old);
      v.closest('figure').hidden=!show;
      return show;
    });
    pictures.dataset.count=group.length;
    layout(resume);
  }
  function select(name) {
    halt();shot=name;index=0;
    mark('film',name);
    turn.hidden=shot!=='roll';
    turn.setAttribute('aria-pressed','false');pictures.classList.remove('upright');
    movieOptics.reset();
    const views=$('#views'), film=films[shot];
    views.replaceChildren();
    const add=(k,label)=>choice(views,'view',k,label,()=>view(k,playing));
    if (film.old) add('all',film.bare?'旧／新／裸':'旧／新');
    if (film.bare) add('pair','新／裸');
    for (const [v,label,src,count] of [
      [old,'旧版','../v48/'+film.source+'.mp4',film.old],
      [main,'新版',shot+'.mp4',film.count],
      [bare,'裸身',film.bare+'.mp4',film.bare&&film.count]
    ]) {
      v.endFrame=count?count-1:undefined;
      if (!count) continue;
      if (film.old) add(v.dataset.key,label);
      const title=v===old?'V4.8 旧版':v===main?'V4.9 '+(film.old?'新版':'转面'):label;
      caption(v,title,src);
      v.setAttribute('aria-label',title+' · '+document.querySelector('[data-film="'+name+'"]').textContent);
      if (v.getAttribute('src')!==src||v.error) {
        v.src=src;
        if (v.requestVideoFrameCallback) {
          v.awaitingPaint=true;
          v.requestVideoFrameCallback(()=>{v.awaitingPaint=false});
        }
      }
    }
    view('all',!reduced.matches);
  }
  play.onclick=toggle;
  $('#replay').onclick=()=>start(true);
  $('#prev').onclick=()=>freeze(index-1);
  $('#next').onclick=()=>freeze(index+1);
  slider.oninput=()=>freeze(slider.valueAsNumber);
  for (const b of all('[data-film]')) b.onclick=()=>select(b.dataset.film);
  for (const b of all('[data-speed]')) b.onclick=()=>{
    speed=Number(b.dataset.speed);for(const v of group) v.playbackRate=rate(v,index);
    mark('speed',speed);
  };
  $('#phone').onclick=()=>$('#phone').setAttribute('aria-pressed',pictures.classList.toggle('phone'));
  document.addEventListener('keydown',e=>{
    if (paper.open||e.target.closest('select,summary,input[type=checkbox]')||e.ctrlKey||e.metaKey||e.altKey) return;
    if (e.key==='ArrowLeft'||e.key==='ArrowRight') {
      e.preventDefault();freeze(index+(e.key==='ArrowRight'?1:-1));
    } else if (e.code==='Space'&&!e.target.closest('button,a')) {
      e.preventDefault();if(!e.repeat)toggle();
    }
  });

  function optics(area,tools,tap) {
    let zoom=1,x=0,y=0;
    const items=all('video,img',area);
    function pan(X,Y) {
      const bound=(zoom-1)/2;
      x=Math.min(bound,Math.max(-bound,X));y=Math.min(bound,Math.max(-bound,Y));
      const rotated=area.classList.contains('upright');
      const dx=100*x*(rotated?9/16:1),dy=100*y*(rotated?16/9:1);
      for (const item of items) item.style.transform='translate('+dx+'%,'+dy+'%) scale('+zoom+')'+(rotated?' rotate(-90deg)':'');
    }
    function scale(n) {
      const ratio=n/zoom;
      zoom=n;
      pan(x*ratio,y*ratio);
      mark('zoom',zoom,tools);area.classList.toggle('enlarged',zoom>1);
    }
    for (const b of all('[data-zoom]',tools)) b.onclick=()=>scale(Number(b.dataset.zoom));
    for (const item of items) {
      const screen=item.closest('.screen');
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

    return {reset:()=>scale(1),rotate:()=>pan(...(area.classList.contains('upright')?[y,-x]:[-y,x]))};
  }
  const movieOptics=optics(pictures,$('#review'),toggle);
  const paperOptics=optics(sheets,paper);
  $('a[href="#guide"]').onclick=()=>{$('#guide').open=true};
  $('#ink').onclick=()=>$('#ink').setAttribute('aria-pressed',pictures.classList.toggle('ink'));
  turn.onclick=()=>{
    turn.setAttribute('aria-pressed',pictures.classList.toggle('upright'));
    movieOptics.rotate();
  };
  document.onvisibilitychange=()=>{if (document.hidden&&playing) toggle()};

  for (const [src,name] of [
    ['faces.jpg','转面'],['chase.jpg','追尾'],['roll.jpg','翻身'],
    ['limbs.jpg','四肢'],['silk.jpg','绣衣'],['../v41/art/C.png','V4.1 C 原画']
  ]) {
    const b=document.createElement('button'), img=new Image();
    img.loading='lazy';img.decoding='async';img.fetchPriority='low';img.alt=name;
    img.src=src;b.append(img,name);
    b.setAttribute('aria-label','放大查看'+name);
    b.onclick=()=>{
      if (playing) toggle();
      paperOptics.reset();
      $('#sheet-title').textContent=name;
      $('#sheets img').alt=name;
      $('#sheets img').src=$('#source').href=src;
      paper.showModal();
    };
    $('#details').append(b);
  }
  $('#close').onclick=()=>paper.close();
  const requested=new URLSearchParams(location.search).get('film');
  select(Object.hasOwn(films,requested)?requested:'head');
})();
