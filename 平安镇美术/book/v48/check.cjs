// 保持相邻的 v47/06.mp4。载入 V45/start.ps1、重设 TEMP 与 TMP 后运行 node 平安镇美术/book/v48/check.cjs [临时画册目录]。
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
  async function sync(rate) {
    await click(`[data-speed="${rate}"]`);await click('#replay');await playing();
    const drift=await at(visible).evaluateAll(async vs=>{
      const samples=[];
      for(let i=0;i<36;i++) {
        await new Promise(requestAnimationFrame);
        if(vs.some(v=>v.seeking)) continue;
        const times=vs.map(v=>v.currentTime*30);
        samples.push(Math.max(...times)-Math.min(...times));
      }
      return [vs.map(v=>v.playbackRate),samples.sort((a,b)=>a-b)];
    });
    const [rates,samples]=drift, median=samples[samples.length>>1];
    assert(rates.every(x=>x===rate));
    assert(samples.length>10&&median<1,JSON.stringify(drift));
    await click('#play');await verify(Number(await at('#seek').inputValue()));
    console.log(rates.length+' screens',rate+'x median drift (frames)',median.toFixed(3));
  }
  async function checkDrag(sel,items) {
    await drag(sel);
    const crops=await at(items).evaluateAll(list=>list.map(v=>v.style.transform));
    assert(crops.length>=2&&crops.every(x=>x===crops[0]),JSON.stringify(crops));
    const [x,y]=await at(items).first().evaluate(v=>{
      const m=new DOMMatrix(getComputedStyle(v).transform);
      return [m.e,m.f];
    });
    assert(Math.abs(x-70)<.1&&Math.abs(y-35)<.1,JSON.stringify([x,y]));
  }
  await p.goto(url);
  await verify(0);
  for (const [name,count,views] of [['06',210,['V4.7','V4.8']],['rest',120,['A','B','C']],['roll',165,['A','B','C']]]) {
    if(name!=='06') await film(name);
    const urls=name==='06'?['../v47/06.mp4','06.mp4']:views.map(k=>name+'-'+k+'.mp4');
    await verify(0);
    assert.deepEqual(await at(visible).evaluateAll(list=>list.map(v=>[v.getAttribute('src'),v.videoWidth,v.videoHeight,Math.round(v.duration*30)])),urls.map(url=>[url,1920,1080,count]));
    assert.equal(Number(await at('#seek').getAttribute('max')),count-1);
    await click('#next');await verify(1);
    for(const f of [count>>1,count-1,39]) {await seek(f);await verify(f)}
    await click('#prev');await verify(38);await p.keyboard.press('ArrowRight');await verify(39);
    for (const [i,key] of views.entries()) {
      await view(key);await verify(39);
      assert.equal(await at(visible).getAttribute('src'),urls[i]);
    }
    await view('all');await verify(39);
    for (const rate of [1,.5,.25]) await sync(rate);
    await click('[data-speed="1"]');
    await seek(count-4);await click('#play');await wait(()=>document.querySelector('#play').ariaLabel==='播放');await verify(count-1);
    await click('#review [data-zoom="4"]');
    await checkDrag('#pictures figure:first-child .screen',visible);
    await click('#review [data-zoom="1"]');
    await click('#review [data-belly]');
    const transforms=()=>at(visible).evaluateAll(list=>list.map(v=>v.style.transform));
    const crops=await transforms();
    assert(crops.every(x=>x===crops[0]&&x.endsWith('scale(4)')));
    await view(views[0]);await view('all');await verify(count-1);
    assert.deepEqual(await transforms(),crops);
    await click('#review [data-zoom="1"]');
    await click('#phone');
    const widths=await at('#pictures figure:not([hidden]) .screen').evaluateAll(list=>list.map(v=>v.clientWidth));
    assert(widths.every(x=>x<=390));
    if(name==='06') assert.equal(widths[0],390);
    await click('#phone');
    for (const width of [320,390,660,701,768,781,960,961,1024,1366]) {
      await p.setViewportSize({width,height:844});
      assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),width);
      const boxes=await at('#pictures figure:not([hidden]) .screen').evaluateAll(list=>list.map(v=>v.getBoundingClientRect()));
      assert(width<=700?boxes[1].top>boxes[0].bottom:boxes[1].left>boxes[0].right);
    }
    console.log(name,count,'frames');
  }
  await p.setViewportSize({width:390,height:844});
  await film('06');await seek(90);await verify(90);
  await at('#next').tap();await verify(91);
  await at('#review [data-zoom="2"]').tap();
  await at('#pictures .screen').first().tap();await playing();
  await view('V4.8');await playing();await click('#play');
  assert(Number(await at('#seek').inputValue())>=91);
  const shown='#sheets figure:not([hidden]) img';
  const decode=sel=>at(sel).evaluateAll(list=>Promise.all(list.map(async img=>{await img.decode();return img.getAttribute('src')})));
  for (const key of ['A','B','C','off']) {
    await at(`[data-style="${key}"]`).tap();
    for(const el of await at('#poses img').all()) await el.scrollIntoViewIfNeeded();
    assert.deepEqual(await decode('#poses img'),['rest','stand','side','flank','mid','up'].map(k=>'art/'+k+'-'+key+'.png'));
  }
  await at('#poses button').first().tap();
  assert.deepEqual(await decode(shown),['art/rest-off.png','art/rest-A.png']);
  await click('#paper [data-zoom="2"]');
  await checkDrag('#sheets figure:first-child .screen',shown);
  for (const key of ['rest','stand','side','flank','mid','up']) {
    await p.selectOption('#pose',key);
    const src=k=>'art/'+key+'-'+k+'.png';
    await click('[data-mode=all]');
    assert.deepEqual(await decode(shown),['A','B','C'].map(src));
    await click('[data-mode=pair]');await p.selectOption('#style','C');
    assert.deepEqual(await decode(shown),['off','C'].map(src));
    await click('[data-mode=one]');
    assert.deepEqual(await decode(shown),[src('C')]);
  }
  await p.keyboard.press('Escape');assert(!await at('#paper').isVisible());
  for (const name of ['faces','mouth','panels','join','detail']) {
    await at(`#details img[src="${name}.jpg"]`).tap();
    await decode(shown);
    assert((await at('#source').getAttribute('href')).endsWith('/'+name+'.jpg'));
    await click('#close');
  }
  assert.deepEqual(errors,[]);
  console.log('File album, 24 originals, 5 plates, touch and linked drag OK');
}
(async()=>{
  const browser=await chromium.launch({channel:'msedge'});
  try {await test(browser)} finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
