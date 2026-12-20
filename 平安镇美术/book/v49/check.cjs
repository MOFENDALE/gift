// 画册复建与检查（仓库根目录）
// 无构建步骤。保留 v41/art/C.png、v48 的 06、roll-C、rest-C 原片与 v49 五板、六片同级目录结构。
// 直接打开 index.html。自检使用 Playwright 和 Edge。可传另一份 v49 目录，默认只读当前卷。
// . E:/礼临时工作区/V45/start.ps1
// $z=(Resolve-Path '平安镇美术/book/v49').Path
// $env:TEMP=$env:TMP=(New-Item -Force -ItemType Directory E:/礼临时工作区/V49/page).FullName
// $env:PYTHONPATH="$z;$z/../v48;$z/../v47;$z/../v46;$env:PYTHONPATH"
// node "$z/check.cjs"
const assert = require('node:assert/strict');
const {resolve} = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');
const url=pathToFileURL(resolve(process.argv[2] || __dirname,'index.html')).href;

async function test(browser) {
  const p=await browser.newPage({viewport:{width:1366,height:768},hasTouch:true,reducedMotion:'reduce'});
  const errors=[];

  p.setDefaultTimeout(12000);
  p.on('pageerror',e=>errors.push(e.message));
  p.on('requestfailed',r=>{if (r.failure().errorText!=='net::ERR_ABORTED') errors.push(r.url())});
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
  async function playUntil(target) {
    await click('#play');
    await wait(f=>{
      if (document.querySelector('#seek').valueAsNumber<f) return false;
      const play=document.querySelector('#play');
      if (play.ariaLabel==='暂停') play.click();
      return true;
    },target);
    return Number(await at('#seek').inputValue());
  }
  async function verify(f,old=f) {
    assert.equal(await at('#frame').textContent(),'F'+String(f).padStart(3,'0'));
    try {
      await wait(([sel,f,old])=>[...document.querySelectorAll(sel)].every(v=>v.paused&&!v.seeking&&v.readyState>=2&&v.presented===(v.dataset.key==='old'?old:f)),[visible,f,old]);
    } catch(e) {
      console.error('wanted',f,await at(visible).evaluateAll(vs=>vs.map(v=>[v.src,v.currentTime,v.presented,v.readyState])));
      throw e;
    }
    assert.equal(await at('#notice').isVisible(),false);
  }
  async function drag(selector,touch) {
    const b=await at(selector).first().boundingBox();
    if (touch) {
      const c=await p.context().newCDPSession(p);
      const send=(type,touchPoints)=>c.send('Input.dispatchTouchEvent',{type,touchPoints});
      await send('touchStart',[{x:b.x+40,y:b.y+40}]);
      await send('touchMove',[{x:b.x+110,y:b.y+75}]);
      await send('touchEnd',[]);
      await c.detach();
      return;
    }
    await p.mouse.move(b.x+40,b.y+40);await p.mouse.down();
    await p.mouse.move(b.x+110,b.y+75,{steps:4});await p.mouse.up();
  }
  async function sync(rate) {
    await click(`[data-speed="${rate}"]`);await click('#replay');await playing();
    const drift=await at(visible).evaluateAll(async vs=>{
      const samples=[],presented=[];
      for(let i=0;i<36;i++) {
        await new Promise(requestAnimationFrame);
        if(vs.some(v=>v.seeking)) continue;
        const times=vs.map(v=>v.currentTime*30);
        samples.push(Math.max(...times)-Math.min(...times));
        const frames=vs.map(v=>v.presented);
        presented.push(Math.max(...frames)-Math.min(...frames));
      }
      return [vs.map(v=>v.playbackRate),samples.sort((a,b)=>a-b),presented.sort((a,b)=>a-b)];
    });
    const [rates,samples,frames]=drift, median=samples[samples.length>>1];
    assert(rates.every(x=>x===rate));
    assert(samples.length>10&&median<1&&frames[frames.length>>1]<=1,JSON.stringify(drift));
    await click('#play');await verify(Number(await at('#seek').inputValue()));
    console.log(rates.length+' screens',rate+'x median drift (frames)',median.toFixed(3),'rVFC',frames[frames.length>>1]);
  }
  async function checkDrag(sel,items,touch=false) {
    await drag(sel,touch);
    const crops=await at(items).evaluateAll(list=>list.map(v=>v.style.transform));
    assert(crops.length>=1&&crops.every(x=>x===crops[0]),JSON.stringify(crops));
    const [x,y]=await at(items).first().evaluate(v=>{
      const m=new DOMMatrix(getComputedStyle(v).transform);
      return [m.e,m.f];
    });
    assert(Math.abs(x-70)<.1&&Math.abs(y-35)<.1,JSON.stringify([x,y]));
  }

  await p.goto(url);
  const count=async()=>Number(await at('#seek').getAttribute('max'))+1;
  const screen='#pictures figure:not([hidden]) .screen';
  const zoom=n=>click('#review [data-zoom="'+n+'"]');
  for (const [name,n,urls] of [
    ['head',240,['head.mp4']],
    ['06',270,['../v48/06.mp4','06.mp4']],
    ['roll',270,['../v48/roll-C.mp4','roll.mp4','bare.mp4']],
    ['rest',120,['../v48/rest-C.mp4','rest.mp4','free.mp4']]
  ]) {
    if (name!=='head') await film(name);
    await verify(0);
    assert.equal(await count(),n);
    const prev=name==='06'?210:name==='roll'?165:n;
    const files=await at(visible).evaluateAll(list=>list.map(v=>[v.getAttribute('src'),Math.round(v.duration*30)]));
    assert.deepEqual(files,urls.map((path,i)=>[path,i?n:prev]));
    if(name==='head'||name==='rest') {
      const f=name==='head'?93:52;
      await p.selectOption('#key',String(f));await verify(f);await seek(0);await verify(0);
    }
    await click('#next');await verify(1);
    await seek(39);await click('#prev');await verify(38);
    await p.keyboard.press('ArrowRight');await verify(39);
    await click('#ink');
    assert(await at(visible).evaluateAll(vs=>vs.every(v=>getComputedStyle(v).filter.includes('silhouette'))));
    await click('#ink');
    for(const rate of [1,.5,.25]) await sync(rate);
    await click('[data-speed="1"]');
    await seek(n-8);await verify(n-8,Math.min(n-8,prev-1));await click('#play');await wait(()=>document.querySelector('#play').ariaLabel==='播放');
    await verify(n-1,prev-1);
    if(prev<n){
      await click('#hold');assert.equal(await count(),prev);await verify(prev-1);
      await click('#hold');await seek(prev-14);await verify(prev-14);
      const paused=await playUntil(prev+4);
      assert(paused>prev);await verify(paused,prev-1);
    }
    await seek(70);await verify(70);
    if (name==='06'){
      await p.selectOption('#sync','pose');
      for(const [f,old] of [[18,22],[40,41],[70,55],[101,90],[136,110],[166,127],[178,137],[207,164],[245,193],[269,209]]){
        await p.selectOption('#key',String(f));await verify(f,old);
      }
      await seek(101);await verify(101,90);
      assert.match(await at('#key option:checked').textContent(),/旧 F090 盯尾.*新 F101 转背/);
      await view('old');await verify(90);
      assert.match(await at('#key option:checked').textContent(),/^F090.*盯尾/);
      await view('all');await verify(101,90);
      await seek(172);await verify(172,132);
      const f=await playUntil(182);
      assert(f>=182&&f<=207,'Expected a pause during the search, got '+f);
      await verify(f,137+Math.round((f-178)*27/29));
      await p.selectOption('#sync','time');await verify(f);
    }
    await seek(70);
    if(urls.length>1){
      await view('old');await verify(70);assert.equal(await count(),prev);
      await view('new');await verify(70);
      if(urls.length===3) {
        await view('bare');await verify(70);
        await view('pair');await verify(70);
        assert.equal(await at(visible).count(),2);
      }
      await view('all');await verify(70);
    }
    if(name==='roll') {
      await click('#turn');
      assert(await at(visible).first().evaluate(v=>v.getBoundingClientRect().height>v.getBoundingClientRect().width));
    }
    await zoom(4);await checkDrag(screen,visible);await zoom(1);
    if(name==='roll') await click('#turn');
    await click('#phone');
    assert(await at(screen).evaluateAll(list=>list.every(v=>v.clientWidth<=390)));
    await click('#phone');
    for(const width of [320,390,660,701,768,920,981,1024,1366]) {
      await p.setViewportSize({width,height:width===920?420:844});
      assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),width);
    }
    console.log(name,n,'frames');
  }
  await p.setViewportSize({width:390,height:844});
  await film('roll');
  for(const rate of [1,.5,.25]) await sync(rate);
  await click('[data-speed="1"]');
  await seek(164);await verify(164);
  await at('#next').tap();await verify(165,164);
  await at('[data-view=pair]').tap();await verify(165);
  await at('#turn').tap();await zoom(2);
  await checkDrag(screen,visible,true);
  await at(screen).first().tap();await playing();await click('#play');
  for (const path of ['faces.jpg','chase.jpg','roll.jpg','limbs.jpg','silk.jpg','../v41/art/C.png']) {
    await at('#details img[src="'+path+'"]').tap();
    await at('#sheets img').evaluate(img=>img.decode());
    assert.equal(await at('#source').getAttribute('href'),path);
    assert(await at('#paper').evaluate(el=>el.scrollWidth<=el.clientWidth));
    await click('#paper [data-zoom="2"]');
    await checkDrag('#sheets','#sheets img');
    await click('#close');
  }
  for (const [name,count] of [['06',2],['roll',3],['rest',3],['unknown',1]]) {
    await p.goto(url+'?film='+name);
    assert.equal(await at(visible).count(),count);
    assert.equal(await at('#chapters [aria-pressed=true]').getAttribute('data-film'),count===1?'head':name);
  }
  assert.deepEqual(errors,[]);
  console.log('Local comparison, touch, rotation, 5 boards and V4.1 C OK');
}
(async()=>{
  const browser=await chromium.launch({channel:'msedge'});
  try {await test(browser)} finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
