// 复建时保持 book/v41、v45、v46 与 v47 并列。将同名 11 段、art/ 八组穿脱图、layers.jpg、close.jpg 放回 v47。
// 用 Edge 直开 index.html。仓根载入 V45/start.ps1 后重设 TEMP、TMP，再运行 node 平安镇美术/book/v47/check.cjs [临时画册目录]。
const assert = require('node:assert/strict');
const {resolve} = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');
const url=pathToFileURL(resolve(process.argv[2] || __dirname,'index.html')).href;

async function test(browser) {
  let p=await browser.newPage({viewport:{width:1366,height:768},hasTouch:true,reducedMotion:'reduce'});
  const errors=[];
  function monitor() {
    p.setDefaultTimeout(12000);
    p.on('pageerror',e=>errors.push(e.message));
    p.on('requestfailed',r=>{if (r.failure().errorText!=='net::ERR_ABORTED') errors.push(r.url())});
  }
  monitor();
  const at=s=>p.locator(s), click=s=>at(s).click(), wait=(fn,x)=>p.waitForFunction(fn,x);
  const film=name=>click(`[data-film="${name}"]`), view=name=>click(`[data-view="${name}"]`);
  const seek=f=>at('#seek').evaluate((s,f)=>{s.value=f;s.dispatchEvent(new Event('input'))},f);
  const visible='#pictures figure:not([hidden]) video';
  const playing=()=>wait(sel=>[...document.querySelectorAll(sel)].every(v=>!v.paused&&!v.seeking&&v.currentTime>.08),visible);
  // Observe actual presented media times, not just values assigned to currentTime.
  await p.addInitScript(()=>document.addEventListener('DOMContentLoaded',()=>{
    for(const v of document.querySelectorAll('#pictures video')) {
      function frame(_,meta) {v.presented=Math.round(meta.mediaTime*30);v.requestVideoFrameCallback(frame)}
      v.requestVideoFrameCallback(frame);
    }
  }));
  async function verify(f) {
    assert.equal(await at('#frame').textContent(),'F'+String(f).padStart(3,'0'));
    try {
      await wait(([sel,f])=>[...document.querySelectorAll(sel)].every(v=>v.paused&&!v.seeking&&v.readyState>=2&&v.presented===f),[visible,f]);
    } catch(e) {
      console.error('wanted',f,await at(visible).evaluateAll(vs=>vs.map(v=>[v.src,v.currentTime,v.presented,v.readyState])));
      throw e;
    }
    assert.equal(await at('#notice').isVisible(),false);
  }
  async function drag(selector) {
    const b=await at(selector).boundingBox();
    await p.mouse.move(b.x+40,b.y+40);await p.mouse.down();
    await p.mouse.move(b.x+110,b.y+75,{steps:4});await p.mouse.up();
  }
  await p.goto(url);
  await wait(()=>document.querySelector('#rest').readyState>=2);
  assert.deepEqual(await at('#rest').evaluate(v=>[v.paused,v.loop,v.videoWidth,v.videoHeight]),[true,true,1920,1080]);
  await click('#quiet');await wait(()=>document.querySelector('#rest').currentTime>.1);
  await click('#quiet');
  const idleFrame=await at('#rest').evaluate(v=>Math.floor(v.currentTime*30));
  await click('#inspect');await verify(idleFrame);
  await film('home');await playing();await click('#play');await seek(140);await verify(140);
  await click('#play');await playing();await view('old');await playing();
  await click('#play');
  const switched=Number(await at('#seek').inputValue());
  assert(switched>=140,'首次播放中切换未加载的旧片后丢失帧位');
  await verify(switched);
  await view('new');await verify(switched);await seek(140);await verify(140);
  await click('#compare');await verify(140);
  assert.equal(await at(visible).count(),2);
  assert.equal(await at('#direct').getAttribute('href'),'home.mp4');
  await seek(375);await verify(375);
  await view('old');await verify(375);
  assert.equal(await at('#direct').getAttribute('href'),'../v45/home.mp4');
  await view('pair');await verify(375);
  assert.equal(await at('#polished video').getAttribute('src'),'home.mp4');
  for (const f of [0,60,93,209,210,374,375,539]) {await seek(f);await verify(f)}
  await click('#prev');await verify(538);await p.keyboard.press('ArrowRight');await verify(539);
  for (const rate of [1,.5,.25]) {
    await click(`[data-speed="${rate}"]`);await click('#replay');await playing();
    const drift=await at(visible).evaluateAll(async ([a,b])=>{
      const samples=[];
      for(let i=0;i<30;i++) {
        await new Promise(requestAnimationFrame);
        if(!a.seeking&&!b.seeking) samples.push(Math.abs(a.currentTime-b.currentTime)*30);
      }
      samples.sort((x,y)=>x-y);
      return [a.playbackRate,b.playbackRate,samples.length,samples[samples.length>>1]];
    });
    assert.deepEqual(drift.slice(0,2),[rate,rate]);
    assert(drift[2]>10&&drift[3]<1,JSON.stringify(drift));
    await click('#play');await verify(Number(await at('#seek').inputValue()));
    console.log(rate+'x median drift (frames)',drift[3].toFixed(3));
  }
  await click('#phone');assert.equal(await at('#polished .screen').evaluate(e=>e.clientWidth),390);await click('#phone');
  await click('#review [data-zoom="4"]');await drag('#previous .screen');
  const crops=await at(visible).evaluateAll(vs=>vs.map(v=>getComputedStyle(v).transform));
  assert.equal(crops[0],crops[1]);assert.match(crops[0],/matrix\(4, 0, 0, 4, 70, 35\)/);
  await click('#review [data-zoom="1"]');
  await click('#review [data-belly]');
  const transforms=()=>at(visible).evaluateAll(vs=>vs.map(v=>v.style.transform));
  const before=await transforms();
  await seek(0);await verify(0);
  const after=await transforms();
  assert.equal(after[0],after[1]);assert.match(after[0],/scale\(4\)/);assert.notEqual(before[0],after[0]);
  await drag('#polished .screen');
  const held=await transforms();
  await seek(375);await verify(375);assert.deepEqual(await transforms(),held);
  await click('#review [data-zoom="1"]');
  for (const width of [320,390,660,768,960,961,1024,1366]) {
    await p.setViewportSize({width,height:844});
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),width);
    if (width>960) assert(await p.evaluate(()=>document.querySelector('.rates').getBoundingClientRect().right<=document.querySelector('.optics').getBoundingClientRect().left));
    const boxes=await at('#pictures .screen').evaluateAll(vs=>vs.map(v=>v.getBoundingClientRect()));
    assert(width<=700?boxes[1].top>boxes[0].bottom:boxes[1].left>boxes[0].right);
  }
  await click('[data-speed="1"]');
  for (const name of ['idle','listen','home','01','02','03','04','05','06','07','08']) {
    await film(name);await playing();await click('#play');
    const info=await at(visible).evaluateAll(vs=>vs.map(v=>[v.getAttribute('src'),v.videoWidth,v.videoHeight,Math.round(v.duration*30)]));
    const n=info[0][3];
    assert.deepEqual(info,[[`../v45/${name}.mp4`,1920,1080,n],[name+'.mp4',1920,1080,n]]);
    assert.equal(n,Number(await at('#seek').getAttribute('max'))+1);
    if(name==='home'||name==='listen') assert.equal(n,name==='home'?540:210);
    await seek(0);await verify(0);await click('#next');await verify(1);
    await seek(n>>1);await verify(n>>1);
    await seek(n-3);await click('#play');await wait(()=>document.querySelector('#play').ariaLabel==='播放');await verify(n-1);
    console.log(name,n,'frames');
  }
  await p.setViewportSize({width:390,height:844});
  await at('#prev').tap();await verify(Number(await at('#seek').inputValue()));
  await at('#review [data-zoom="2"]').tap();await at('#polished .screen').tap();
  await wait(()=>document.querySelector('#play').ariaLabel==='播放');
  assert.equal(await at('.gallery img').count(),18);
  for (const img of await at('.gallery img').all()) {
    await img.scrollIntoViewIfNeeded();await img.evaluate(i=>i.decode());
    if(await img.evaluate(i=>!!i.closest('#poses'))) assert.deepEqual(await img.evaluate(i=>[i.naturalWidth,i.naturalHeight]),[2160,1620]);
  }
  await at('#poses button').first().tap();
  await at('#reference').evaluate(i=>i.decode());await click('#paper [data-zoom="2"]');
  await drag('#sheets .screen:first-child');
  const art=await at('#sheets img').evaluateAll(imgs=>imgs.map(i=>getComputedStyle(i).transform));
  assert.equal(art[0],art[1]);assert.match(art[0],/matrix\(2, 0, 0, 2, 70, 35\)/);
  await p.keyboard.press('Escape');assert(!await at('#paper').isVisible());
  for (const key of ['rest','stand','front','side','rear','back','flank','up']) {
    await at(`#poses img[src="art/${key}-on.png"]`).tap();
    assert.equal(await at('#against').inputValue(),`art/${key}-off.png`);
    assert.equal(await at('#sheet').getAttribute('src'),`art/${key}-on.png`);
    if (['rest','stand','side','up'].includes(key)) {
      await p.selectOption('#against',`../v46/art/${key}-B.png`);
      await at('#reference').evaluate(i=>i.decode());
    }
    await click('#paper [data-belly]');
    const focus=await at('#sheets img').evaluateAll(imgs=>imgs.map(i=>i.style.transform));
    assert.equal(focus[0],focus[1]);assert.match(focus[0],/scale\(4\)/);
    await p.selectOption('#against','../v41/art/C.png');
    await at('#reference').evaluate(i=>i.decode());
    await click('#close');
  }
  console.log('Independent controls, decoded frames, original artwork and shared drag OK');

  await p.close();
  p=await browser.newPage({viewport:{width:390,height:844},isMobile:true,deviceScaleFactor:2,hasTouch:true});
  monitor();await p.goto(url);
  assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),390);
  const active=id=>wait(id=>{
    const v=document.querySelector(id==='idle'?'#rest':'#reply');
    return document.querySelector('#visit').dataset.action===id&&v.getAttribute('src')===id+'.mp4'&&
      !v.hidden&&!v.paused&&!v.ended&&v.readyState>=2;
  },id);
  async function tap(x,y) {
    const r=await at('#visit').boundingBox();
    await p.touchscreen.tap(r.x+x*r.width/1920,r.y+y*r.height/1080);
  }
  const end=()=>at('#reply').evaluate(v=>{v.currentTime=v.duration-.12});
  await active('idle');await click('#hint');
  for (const [x,y] of [[110,120],[1600,810],[965,1001],[680,298],[1354,891],[394,814],[728,902],[643,844],[726,792],[966,870],[1131,931]]) await tap(x,y);
  await active('idle');assert.equal(await at('#reply').getAttribute('src'),null);
  for (const [id,x,y] of [['02',760,318],['04',1354,816],['05',849,838],['07',1108,561],['08']]) {
    await wait(()=>!document.querySelector('#gift-button').disabled);
    if (id==='04') {
      await tap(760,318);assert.match(await at('#status').textContent(),/刚玩过/);
    }
    if (x) await tap(x,y);else await at('#gift-button').tap();
    await active(id);
    assert.equal(await at('#reply').getAttribute('src'),id+'.mp4');
    assert(await at('#zones').isHidden()&&await at('#gift-button').isDisabled());
    await tap(1108,561);await active(id);
    await end();
    if(id!=='02') {await active('01');await end()}
    await active('idle');assert(await at('#gift-button').isDisabled());
    console.log('idle ->',id,id==='02'?'-> idle':'-> 01 -> idle');
  }
  assert.deepEqual(errors,[]);
  console.log('File album: touch targets, rest, transitions, cooldown, layouts OK');
}
(async()=>{
  const browser=await chromium.launch({channel:'msedge'});
  try {await test(browser)} finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
