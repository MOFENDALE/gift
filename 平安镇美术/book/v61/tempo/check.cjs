// node 平安镇美术/book/v61/tempo/check.cjs 390 1366
// 单个 Edge 依次检查各宽度，每宽遍历六场三版。--data 查表，--files 查齐 18 片，均不开浏览器。
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const read = file => fs.readFileSync(path.resolve(__dirname, file), 'utf8')
const shows = JSON.parse(read('../shows.js').split('=', 2)[1].trim().replace(/;$/, ''))
const points = {
  gold:[63,327], white:[166,367], red:[97,295],
  black:[42,276], jade:[141,329], pink:[80,205]
}
const versions=['before','now','native']
const rateOf=version=>version==='native'?60:30
const src = (id, version) => ({
  before:'before/'+id+'.webm', now:'../films/'+id+'/greet.webm', native:id+'.webm'
})[version]
const html = read('index.html')
assert.equal(html.match(/<video\b/g).length, 1)
assert(!html.includes('<canvas'))
for (const ref of ['../shows.js','../review.html','../index.html?fps=60#choose']) assert(html.includes('"'+ref+'"'))
for (const [id, frames] of Object.entries(points)) {
  const {n,title,track} = shows[id]
  assert(n && title && track.length === n)
  for (const f of frames) assert(f >= 24 && f+1 < n)
}
if (process.argv.includes('--data')) {
  console.log('六场片表、十二个重点的时码范围和单窗入口通过，未打开浏览器')
  process.exit(0)
}
for (const id of Object.keys(points)) for (const version of versions) {
  const file=path.resolve(__dirname,src(id,version))
  const head=Buffer.alloc(4096)
  const fd=fs.openSync(file,'r')
  try { fs.readSync(fd,head) } finally { fs.closeSync(fd) }
  // 本组 WebM 的 VP9 DefaultDuration 在 Opus 轨之前。60 帧用 3 字节，30 帧用 4 字节。
  const codec=head.indexOf('V_VP9')
  const key=head.indexOf(Buffer.from('23e383','hex'),codec)
  assert(codec>=0 && key>codec && [0x83,0x84].includes(head[key+3]),'缺少视频帧时长 '+file)
  const ns=head.readUIntBE(key+4,head[key+3]&127)
  assert.equal(Math.round(1e9/ns),rateOf(version),file+' 帧率')
}
if (process.argv.includes('--files')) {
  console.log('六场三版 18 个成片文件与 VP9 帧率通过，未打开浏览器')
  process.exit(0)
}

async function verify(page,{hit,check,width}) {
  const $ = query => page.locator(query)
  const click = query => hit($(query))
  const movie = $('video')
  const jump = (f,button) => click('[data-f="'+f+'"] .'+button)
  const select = key => click('[data-src="'+key+'"]')
  const seek = tick => $('#scrub').evaluate((range, value) => {
    range.value = value
    range.dispatchEvent(new Event('input'))
  },tick)
  const picture = async (id, version, tick) => {
    const fps = rateOf(version)
    await page.waitForFunction(({source,fps,tick}) => {
      const v = document.querySelector('video')
      const present = window.picture
      return v.paused && !v.seeking && v.readyState >= 2 &&
        v.currentSrc === new URL(source,location.href).href && present?.file === v.currentSrc &&
        Math.round(present.time*fps) === Math.floor(tick*fps/60) &&
        +document.querySelector('#scrub').value === tick
    }, {source:src(id,version),fps,tick})
    const expected = n => 'F'+String(Math.floor(n)).padStart(3,'0')+(n%1?'.5':'')
    assert.equal(await $('#frame').textContent(), expected(tick/2))
    assert.equal(await $('#sourceFrame').textContent(), expected(Math.floor(tick*fps/60)))
    assert.equal(await $('#sources [aria-pressed=true]').getAttribute('data-src'),version)
    assert(await movie.evaluate((v,n)=>v.muted && v.videoWidth>0 && Math.abs(v.duration-n/30)<.04, shows[id].n))
    assert(await $('#notice').isHidden())
  }
  assert(page.url().endsWith('#gold'))
  assert.equal(await movie.count(),1)
  assert.equal(await $('#cast a').count(),6)
  await page.waitForFunction(() => {
    const v=document.querySelector('video')
    return v.readyState >= 2 && v.currentTime>0 && !v.paused && v.playbackRate===1
  })
  await page.evaluate(() => {
    const v=document.querySelector('video')
    const $=id=>document.getElementById(id)
    const stage=$('stage'), scrub=$('scrub'), base=$('frame'), src=$('sourceFrame')
    const stamp=n=>'F'+String(Math.floor(n)).padStart(3,'0')+(n%1?'.5':'')
    window.errors=[]
    window.paints=0
    const present=(_,m)=>{
      window.picture={time:m.mediaTime,file:v.currentSrc}
      if (window.sample) window.sample.push(window.picture)
      v.requestVideoFrameCallback(present)
    }
    v.requestVideoFrameCallback(present)
    v.addEventListener('emptied',()=>{window.picture=null})
    // 独立于播放器逐次比对，包含 seeking、刚暂停和切版后的首个可见画面。
    const checkPaint=()=>{
      requestAnimationFrame(checkPaint)
      if (stage.classList.contains('pending')) {
        if (getComputedStyle(base).visibility!=='hidden') window.errors.push('换片未藏旧签')
        return
      }
      const shown=window.picture
      if (!shown) {
        if (window.paints && window.errors.length<10) window.errors.push('首张画面送显前已露出帧号')
        return
      }
      const fps=v.getAttribute('src').includes('/')?30:60
      const actual=Math.round(shown.time*fps), t=+scrub.value
      window.paints++
      if (shown.file!==v.currentSrc || src.textContent!==stamp(actual) ||
          Math.floor(t*fps/60)!==actual || base.textContent!==stamp(t/2)) {
        if (window.errors.length<10) window.errors.push({
          file:v.getAttribute('src'),actual,t,base:base.textContent,label:src.textContent,
          paused:v.paused,seeking:v.seeking
        })
      }
      if (window.burst && window.burst.at(-1)!==actual) window.burst.push(actual)
    }
    requestAnimationFrame(checkPaint)
  })
  const settle = () => page.evaluate(()=>new Promise(resolve=>
    requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))))
  async function burst(id,version,tick) {
    const stride=version==='native'?1:2
    const moves=[1,1,1,-1,-1,1,-1,-1,-1,1,1,1,1,1]
    const expected=[tick/stride]
    for (const move of moves) expected.push(expected.at(-1)+move)
    const immediate=await page.evaluate(moves=>{
      const $=id=>document.getElementById(id)
      const label=()=>$('sourceFrame').textContent+' '+$('frame').textContent
      const first=label()
      window.burst=[+first.split(' ')[0].slice(1)]
      for (const delta of moves) {
        $(delta>0?'next':'prev').click()
        if (first!==label()) return false
      }
      return true
    },moves)
    assert(immediate,'连点时请求抢先改了画面签')
    await picture(id,version,expected.at(-1)*stride)
    await settle()
    const sequence=await page.evaluate(()=>{
      const frames=window.burst
      window.burst=null
      return frames
    })
    assert.deepEqual(sequence,expected,version+' 连点漏格或乱序')
  }
  async function checkPaused(id,version='native') {
    await settle()
    const tick=+await $('#scrub').inputValue()
    await picture(id,version,tick)
    await settle()
    assert.equal(+await $('#scrub').inputValue(),tick,'暂停后时钟仍在推进')
  }
  const playing = () => page.waitForFunction(() => {
    const v=document.querySelector('video')
    return v.readyState>=2 && !v.paused && !v.seeking
  })
  // 每个跳点都从定格启动，独立取样核对预滚首帧、实际文件与穿过动作后的画面。
  async function watch(id,version,f) {
    const fps=rateOf(version), name=id+' '+version+' F'+f
    await jump(f,'still')
    await picture(id,version,2*f)
    await page.evaluate(()=>{window.sample=[]})
    await jump(f,'watch')
    await playing()
    await page.waitForFunction(f=>window.sample.length>2 && window.picture.time*30>=f+3,f)
    const sample=await movie.evaluate((v,url)=>{
      const file=new URL(url,location.href).href
      const seen=window.sample
      window.sample=null
      return {file:seen.every(s=>s.file===file),muted:v.muted,rate:v.playbackRate,times:seen.map(s=>s.time)}
    },src(id,version))
    const frames=sample.times.map(t=>Math.round(t*fps))
    assert(sample.file && sample.muted && sample.rate===1,name+' 片源或原速静音异常')
    assert.equal(frames[0],(f-24)*fps/30,name+' 预滚首帧')
    assert(frames.every((n,i)=>!i||n>=frames[i-1]),name+' 连看途中倒退')
    assert(frames.at(-1)>(f+1)*fps/30,name+' 未播放至动作之后')
    if (f===points[id][0]) {
      for (const speed of ['.5','.25']) {
        await click('[data-rate="'+speed+'"]')
        const last=await page.evaluate(()=>window.picture.time)
        await page.waitForFunction(t=>window.picture.time>=t,last+3/fps)
        assert.equal(await movie.evaluate(v=>v.playbackRate),+speed)
      }
    }
    await click('#play')
    await checkPaused(id,version)
    return frames.length
  }
  for (const id of Object.keys(points)) {
    if (id!=='gold') await click('#cast [href="#'+id+'"]')
    await page.waitForFunction(id => document.querySelector('#cast [aria-current]')?.hash==='#'+id,id)
    assert.equal(await $('#show').textContent(),shows[id].title)
    assert.equal(await movie.getAttribute('src'),src(id,'native'))
    const [a,b]=points[id]
    assert.deepEqual(await $('.point').evaluateAll(rows=>rows.map(r=>+r.dataset.f)),[a,b,shows[id].catch,shows[id].drop])
    await jump(a,'still')
    await picture(id,'native',a*2)
    if (id==='gold') {
      await burst(id,'native',a*2)
      await jump(a,'still')
      await picture(id,'native',a*2)
    }
    await click('#next')
    await picture(id,'native',a*2+1)
    for (const version of versions) {
      await select(version)
      await picture(id,version,a*2+1)
      if (id==='gold' && (width===390 || width===320)) {
        await check('tempo-gold-F063-half-'+version,true)
      }
    }
    await page.keyboard.press('ArrowRight')
    await picture(id,'native',a*2+2)
    await check('tempo-'+id,id==='gold'||id==='white')
    for (const version of ['native','before','now']) {
      const t=+await $('#scrub').inputValue()
      await select(version)
      await picture(id,version,t)
      if (id==='gold' && version!=='native') {
        await jump(a,'still')
        await picture(id,version,a*2)
        await burst(id,version,a*2)
      }
      const turn=await watch(id,version,a)
      const focus=await watch(id,version,b)
      console.log(id, version, '两窗原速实收回调',turn,focus)
    }
    await click('#play')
    await playing()
    await click('[data-rate=".5"]')
    await page.keyboard.press('3')
    await page.waitForFunction(()=>document.querySelector('video').getAttribute('src').indexOf('/')<0)
    await playing()
    assert(await movie.evaluate((v,b)=>v.currentTime>=b/30-.04 && v.playbackRate===.5,b))
    await click('#play')
    await checkPaused(id)
    assert.deepEqual(await page.evaluate(()=>window.errors),[])
  }
  const endId='pink', end=shows[endId].n*2-1
  await seek(end)
  await picture(endId,'native',end)
  await page.keyboard.press('1')
  await picture(endId,'before',end)
  await seek(0)
  await picture(endId,'before',0)
  await page.evaluate(()=>{
    for(const name of ['now','native','before','native']) document.querySelector('[data-src='+name+']').click()
  })
  await picture(endId,'native',0)
  await click('#restart')
  await playing()
  await click('#stage')
  await checkPaused(endId)
  await click('#play')
  await playing()
  // 正在播放时切版，等不到首帧就暂停，确认新片没有擅自起播。
  const frozen=await page.evaluate(()=>{
    const t=+document.getElementById('scrub').value
    document.querySelector('[data-src=before]').click()
    document.getElementById('play').click()
    return t
  })
  await picture(endId,'before',frozen)
  await select('native')
  await picture(endId,'native',frozen)
  await checkPaused(endId)
  const {errors,paints}=await page.evaluate(()=>({errors:window.errors,paints:window.paints}))
  assert.deepEqual(errors,[])
  assert(paints>0)
  console.log('逐次绘屏对号',paints,'次，三版连点各 14 步')
  await check('tempo-final')
}

require('../ui/browser.cjs')('tempo/index.html',verify,'#gold').catch(error=>{
  console.error(error)
  process.exitCode=1
})
