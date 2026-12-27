// node 平安镇美术/book/v61/ui/check.cjs 390 320
const assert = require('node:assert/strict')
const { existsSync } = require('node:fs')
const { resolve } = require('node:path')
const run = require('./browser.cjs')
async function visit(p,{hit,check,partial}){
  const $ = s => p.locator(s)
  const act = name => hit($('[data-go="'+name+'"]:visible').first())
  const screen = view => $('#phone[data-view="'+view+'"]').waitFor()
  const state = () => p.evaluate(()=>TownStore.state())
  const dailyOnly=process.argv.includes('--daily')
  async function tether(id){
    const gap=await p.evaluate(id=>{
      const v=document.querySelector('#stage video').getBoundingClientRect()
      const s=document.querySelector('#tether').getBoundingClientRect()
      const lamp=document.querySelector('#phone').getBoundingClientRect()
      const pin={red:1012,black:1068,gold:1080,white:1081,jade:1040,pink:1050}[id]
      const rightmost={white:900,gold:894}[id]
      if(rightmost && v.left+v.width*rightmost/960>lamp.right-2) throw Error(id+' 信封或灯缘超出屏幕')
      return Math.max(Math.abs(s.bottom-v.top),Math.abs(s.left-v.left-v.width*pin/1280),
        Math.abs(s.right-lamp.left-lamp.width*.906),Math.abs(s.top-lamp.top-lamp.height*.19))
    },id)
    assert(gap<1,id+' 接绳偏差 '+gap)
    assert.equal(await $('#stage').getAttribute('data-line'),'on')
    assert.equal(await $('#tether').evaluate(el=>getComputedStyle(el).opacity),'1')
  }
  async function source(id){
    const current=await $('#stage').evaluate((el,id)=>{
      const v=[...el.querySelectorAll('video')].find(v=>v.style.visibility==='visible')
      return {url:v?.currentSrc,expected:new URL(LionFilms.get(id,'tap').src,location.href).href,n:Math.round(v?.duration*30)}
    },id)
    assert.equal(current.url,current.expected)
    assert.equal(current.n,await p.evaluate(id=>LionFilms.get(id,'tap').n,id))
    console.log(id,current.url.slice(current.url.lastIndexOf('/book/')+6),current.n)
  }
  const stage = (lion,clip,after) => p.waitForFunction(([lion,clip,after])=>{
    const s=document.querySelector('#stage').dataset
    return s.lion===lion && (!clip||s.clip===clip) && +s.frame>=after
  },[lion,clip,after])
  await screen('welcome')
  await act('choose')
  const faces=await $('.faces img').evaluateAll(imgs=>Promise.all(imgs.map(async img=>{
    await img.decode()
    return img.naturalWidth
  })))
  assert.deepEqual(faces,Array(6).fill(320))
  for(const id of ['black','gold','white','jade','pink','red']){
    await act('try:'+id)
    await stage(id,'',3)
    const key=await $('#stage').getAttribute('data-clip')
    assert.equal(key,'tap',id+' 试养首段')
    if(!partial)assert(await p.evaluate(id=>!!window.Daily61?.[id]?.tap,id))
    await source(id)
    await check('trial-'+id,id==='pink')
    if(process.argv.includes('--shows')&&(!partial||existsSync(resolve(__dirname,'../films',id,'greet.webm')))){
      await act('audition')
      await screen('show')
      const opacity=await $('#tether').evaluate(el=>Number(getComputedStyle(el).opacity))
      assert(opacity>0&&opacity<1/255,id+' 显绳前应预绘且不可见')
      const film=await p.evaluate(id=>{
        const {src,n,catch:catchFrame}=LionFilms.get(id,'greet')
        return {src,n,catchFrame}
      },id)
      await stage(id,'greet',film.catchFrame)
      await tether(id)
      const actual=await $('#stage video').evaluate(v=>[v.getAttribute('src'),Math.round(v.duration*30)])
      assert.deepEqual(actual,[film.src,film.n])
      assert.equal(await $('#stage').evaluate(s=>getComputedStyle(s,'::after').content),'none')
      await check('show-'+id,true)
      console.log('专场',id,film.n)
      await act('choose')
    }
  }
  await act('adopt')
  await $('#nickname').fill('阿福')
  await act('confirmName')
  await stage('red','idle',4)
  await check('home')
  await act('invite')
  await $('#card .og-card canvas[width="1000"]').waitFor()
  assert(await p.evaluate(()=>[...document.scripts].some(s=>s.src.endsWith('/v60/gifts/plates.js'))))
  await check('invite',true)
  await act('friends')
  await act('visitAs:mei')
  assert.equal((await state()).lion,null)
  await stage('red','idle',4)
  await check('visit',true)
  await act('give')
  await hit($('.og-designs button').nth(4))
  await act('tie')
  await stage('red','gift',28)
  const first=(await state()).given[0]
  assert.equal(first.msg,'')
  await act('owner')
  await act('gift:'+first.id)
  await hit($('.og-actions .og-main'))
  await hit($('.og-slot').first())
  await hit($('.og-close'))
  assert.deepEqual((await state()).wear,[4,-1,-1])
  await act('write')
  const body='初三早些来，一起看金绣拜年。'
  await $('#body').fill(body)
  await act('preview')
  await act('letterCard')
  await $('#card .og-card canvas[width="1000"]').waitFor()
  assert(!(await $('#page').innerText()).includes(body))
  await check('letter-card',true)
  await act('send')
  const sent=(await state()).sent[0]
  assert.equal(sent.body,body)
  assert.deepEqual(sent.wear,[4,-1,-1])
  await act('openAs')
  await screen('receive')
  assert.equal(await $('#sound').getAttribute('aria-pressed'),'false')
  await check('receive',true)
  if(!dailyOnly){
    await p.evaluate(()=>{
      const create=document.createElement.bind(document)
      document.createElement=(tag,...args)=>{
        const node=create(tag,...args)
        if(tag==='audio')window.testVoice=node
        return node
      }
    })
    await act('sound')
    await act('perform')
    await stage('red','greet',5)
    assert(!(await $('#stage video').evaluate(v=>v.muted)))
    await act('sound')
    assert(await $('#stage video').evaluate(v=>v.muted))
    await act('replay')
    await stage('red','greet',181)
    await tether('red')
    assert(await p.evaluate(()=>!window.testVoice),'预开声与静音起播均无需另读声音')
    const playing=()=>p.waitForFunction(()=>{
      const a=window.testVoice, v=document.querySelector('#stage video')
      return v.muted && a && a.src.endsWith('/red/voice.webm') &&
        !a.paused && !a.muted && a.readyState>=2 && Math.abs(a.currentTime-v.currentTime)<.075
    })
    await act('sound')
    await playing()
    await act('sound')
    assert(await p.evaluate(()=>testVoice.paused&&testVoice.muted))
    await act('sound')
    await playing()
    assert.equal(await $('#stage').evaluate(s=>getComputedStyle(s,'::after').content),'none','旧绳不能叠入新片')
    await check('welcome-show',true)
    if(process.argv.includes('--full')){
      await p.waitForFunction(()=>document.querySelector('#showNext').textContent==='展开年信',null,{timeout:35000})
      assert.equal(+await $('#stage').getAttribute('data-frame'),await p.evaluate(()=>LionFilms.get('red','greet').n-1))
      assert.equal(await $('#stage').getAttribute('data-line'),null)
    }
  }
  await act('read')
  if(!dailyOnly)assert(await p.evaluate(()=>testVoice.paused&&testVoice.muted&&!testVoice.hasAttribute('src')),'展开或跳读应卸载音轨')
  assert.equal(await $('#page .body').textContent(),body)
  assert.equal(await $('#stage video').count(),0)
  await act('reply')
  await hit($('.og-designs button').nth(1))
  await $('#message').fill('好，早上见。')
  await act('tie')
  assert.equal((await state()).given[0].letter,sent.id)
  await act('read')
  assert.equal(await $('[data-go=reply]').count(),0)
  await check('reply')
}
run('index.html',visit).catch(e=>{console.error(e);process.exitCode=1})
