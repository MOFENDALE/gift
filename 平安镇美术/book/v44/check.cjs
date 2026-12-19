// node check.cjs [directory containing the offline album]. Only checks the player, not animation quality.
const assert = require('node:assert/strict');
const {resolve} = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');
const url = pathToFileURL(resolve(process.argv[2] || __dirname, 'index.html')).href;

async function test(browser) {
  const page = await browser.newPage({viewport:{width:1366,height:768},reducedMotion:'reduce',hasTouch:true});
  page.setDefaultTimeout(6000);
  const errors=[];
  page.on('pageerror',err=>errors.push(err.message));
  page.on('requestfailed',req=>{if(req.failure().errorText!=='net::ERR_ABORTED') errors.push(req.url())});
  // A file: canvas cannot be read back across files. Observe media times at the four draws instead.
  await page.addInitScript(()=>{
    const draw=CanvasRenderingContext2D.prototype.drawImage;
    window.seams=[];
    CanvasRenderingContext2D.prototype.drawImage=function (src,...args) {
      if(this.canvas.closest('#seams')) window.seams.push(Math.floor(src.currentTime*30));
      return draw.call(this,src,...args);
    };
  });
  const wait=(fn,x)=>page.waitForFunction(fn,x);
  const click=s=>page.locator(s).click();
  const film=name=>click(`[data-film=${name}]`);
  const view=name=>click(`button[data-view=${name}]`);
  const seek=f=>page.locator('#seek').evaluate((s,v)=>{s.value=v;s.dispatchEvent(new Event('input'))},f);
  async function verify(f,offset=0) {
    await wait(()=>[...document.querySelectorAll('#stage figure:not([hidden]) video')].every(v=>!v.seeking && v.readyState>=2 && v.paused));
    assert.equal(await page.textContent('#frame'),'F'+String(f).padStart(3,'0'));
    const times=await page.locator('#stage figure:not([hidden]) video').evaluateAll(vs=>vs.map(v=>[v.parentElement.parentElement.id,v.currentTime]));
    for(const [id,t] of times) assert.equal(Math.floor(t*30)+(id==='rough'?0:offset),f,JSON.stringify(times));
    assert.equal(await page.locator('#notice').isVisible(),false);
  }
  await page.goto(url);
  await verify(0);
  assert.deepEqual(await page.locator('#polished video').evaluate(v=>[v.videoWidth,v.videoHeight,v.duration]),[1920,1080,18]);
  await page.locator('#seams').scrollIntoViewIfNeeded();
  await wait(()=>window.seams.length===4);
  assert.deepEqual(await page.evaluate(()=>window.seams),[209,210,374,375]);
  await page.locator('.gallery').scrollIntoViewIfNeeded();
  await wait(()=>[...document.images].every(i=>i.naturalWidth>0));
  await page.locator('.gallery video').evaluate(v=>v.play());
  await wait(()=>document.querySelector('.gallery video').currentTime>0);
  await page.locator('.gallery video').evaluate(v=>v.pause());
  await view('pair');
  await verify(0);
  for(const f of [0,209,210,374,375,539]) {await seek(f);await verify(f)}
  await click('#prev');await verify(538);
  await page.keyboard.press('ArrowRight');await verify(539);
  await click('#replay');await wait(()=>document.querySelector('#polished video').currentTime>.1);
  await click('#play');
  await verify(Number(await page.locator('#seek').inputValue()));
  await view('draft');await seek(375);await verify(375);
  await view('final');await verify(375);
  console.log('Home / draft / seams / gallery OK');

  for(const [name,start,length,rate] of [['rise',0,210,1],['steps',210,165,.5],['hello',375,165,.25]]) {
    await click(`[data-speed="${rate}"]`);
    await film(name);
    await wait(()=>document.querySelector('#polished video').currentTime>.1);
    await view('pair');
    await wait(()=>[...document.querySelectorAll('#stage video')].every(v=>!v.paused && !v.seeking && v.readyState>=2));
    const drift=await page.evaluate(async offset=>{
      const [a,b]=document.querySelectorAll('#stage video');
      let values=[];
      for(let i=0;i<30;i++) {
        await new Promise(requestAnimationFrame);
        if(!a.seeking&&!b.seeking) values.push(Math.abs((a.currentTime-b.currentTime)*30+offset));
      }
      return [a.currentSrc,a.duration,a.playbackRate,b.playbackRate,values];
    },start);
    assert(drift[0].endsWith('/'+name+'.mp4'));
    assert.equal(Math.round(drift[1]*30),length);
    assert.deepEqual(drift.slice(2,4),[rate,rate]);
    const q=drift[4].sort((a,b)=>a-b);
    console.log(name,'sync samples',q.length,'median frames',q[q.length>>1],'max',q.at(-1));
    assert(q.length>10&&q[q.length>>1]<1);
    await click('#play');
    await verify(Number(await page.locator('#seek').inputValue()),start);
    await seek(start);await verify(start,start);
    await click('#next');await verify(start+1,start);
    await seek(start+length-3);await click('#play');
    await wait(()=>document.querySelector('#play').ariaLabel==='播放');
    await verify(start+length-1,start);
    await view('final');
  }
  await view('pair');
  for(const f of [209,210,374,375]) {
    await click(`[data-frame="${f}"]`);await verify(f);
  }
  await click('#phone');
  assert.equal(await page.locator('#polished .screen').evaluate(e=>e.clientWidth),390);
  await click('#phone');
  await click('[data-zoom="4"]');
  const box=await page.locator('#rough .screen').boundingBox();
  await page.mouse.move(box.x+45,box.y+45);await page.mouse.down();
  await page.mouse.move(box.x+115,box.y+80,{steps:4});await page.mouse.up();
  const crops=await page.locator('#stage video').evaluateAll(vs=>vs.map(v=>getComputedStyle(v).transform));
  assert.equal(crops[0],crops[1]);assert.match(crops[0],/matrix\(4, 0, 0, 4, 70, 35\)/);
  await verify(375);
  await click('[data-zoom="1"]');
  for(const width of [320,390,660,768,980,1366]) {
    await page.setViewportSize({width,height:844});
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
    const rect=await page.locator('#stage .screen').evaluateAll(vs=>vs.map(v=>v.getBoundingClientRect()));
    assert(width<=660 ? rect[1].top>rect[0].bottom : rect[1].left>rect[0].right);
  }
  await page.setViewportSize({width:390,height:844});
  await page.locator('#prev').tap();await verify(374);
  await page.locator('#next').tap();await verify(375);
  await page.locator('[data-zoom="2"]').tap();
  await page.locator('#polished .screen').tap();
  await wait(()=>document.querySelector('#polished video').currentTime>12.7);
  await page.locator('#polished .screen').tap();
  await verify(Number(await page.locator('#seek').inputValue()));
  assert.deepEqual(errors,[]);
  console.log('Playback, frame stepping, shared crop, touch and responsive layouts OK');
}
(async()=>{
  const browser=await chromium.launch({channel:'msedge'});
  try {await test(browser)} finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
