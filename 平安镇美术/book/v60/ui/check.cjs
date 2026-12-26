// . E:/礼临时工作区/V44/start.ps1 后在仓根运行 node 平安镇美术/book/v60/ui/check.cjs [390 ...]
// 逐个宽度用隔离的本地测试记录。PRODUCT_SHOTS 指定库外截图目录，PRODUCT_SHELL 可选低内存 Chromium headless shell 可执行文件。
const assert = require('node:assert/strict')
const { resolve } = require('node:path')
const { pathToFileURL } = require('node:url')
const { mkdirSync } = require('node:fs')
const { chromium } = require('playwright')
const url = pathToFileURL(resolve(__dirname,'../index.html')).href
const heights = {320:568,375:667,390:844,430:932,1366:768}
const all = process.argv.slice(2).map(Number)
const shots = process.env.PRODUCT_SHOTS
const secret = '等除夕再读，巷尾第三盏灯下见。'
const alias = '住在平安桥边的阿梅和小满'
const author = '住在长街巷尾的阿宁和阿月'
const letter = '只给阿梅看。\n<雪夜>\n' + '年'.repeat(286) + '喜乐'
const themes = ['red','black','gold','white','jade','pink']
const extended=process.env.PRODUCT_EXTENDED==='1'
const flow=process.env.PRODUCT_FLOW||'full'
assert.ok(['full','invite','letter','festival','privacy'].includes(flow))

// 同一个临时浏览器会话的两个真实文件页，信件与装扮均使用产品的数据接口。
async function privacy(p,width) {
  const other=await p.context().newPage()
  other.setDefaultTimeout(6000)
  const go=async (page,path)=>{
    await page.goto(url+'#'+path)
    await page.locator('#phone[data-view="'+path.split('/')[0]+'"]').waitFor()
    await page.waitForFunction(()=>document.readyState==='complete')
  }
  const press=(page,key)=>page.locator('[data-go="'+key+'"]:visible').first().click()
  const hidden=async()=>{
    const content=await p.locator('body').textContent()
    for(const word of ['阿宁','阿梅','小夏','阿福',secret,alias,author,'我的年册'])assert.ok(!content.includes(word),'净图泄露 '+word)
    assert.equal(await p.locator('#phone').getAttribute('data-view'),'public')
  }
  await go(p,'album')
  await p.evaluate(()=>TownStore.choose('red'))
  await go(other,'album')
  await go(p,'home')
  await press(p,'rename')
  await p.fill('#nickname','旧页误名')
  const names=await other.evaluate(()=>TownStore.choose('pink','single').names)
  await press(p,'confirmName')
  assert.match(await p.locator('#hint').innerText(),/醒狮已切换/)
  assert.equal(await p.evaluate(()=>TownStore.state().lion),'pink')
  assert.deepEqual(await p.evaluate(()=>TownStore.state().names),names)
  await other.evaluate(()=>TownStore.choose('red'))
  await go(p,'write')
  await p.fill('#body','第一页原稿')
  await go(other,'write')
  await other.fill('#body','第二页更新')
  await press(p,'preview')
  await p.waitForSelector('#sheet [data-go=reloadDraft]')
  const saved=page=>page.evaluate(()=>TownStore.state().drafts.mei?.body)
  assert.equal(await saved(p),'第二页更新')
  await press(p,'reloadDraft')
  await other.fill('#body','第二页再改')
  await p.fill('#body','')
  await p.waitForSelector('#sheet [data-go=reloadDraft]')
  assert.equal(await saved(p),'第二页再改')
  await press(p,'reloadDraft')
  await other.fill('#body','')
  await p.fill('#body','旧页输入')
  await p.waitForSelector('#sheet [data-go=reloadDraft]')
  assert.equal(await saved(p),undefined)
  await press(p,'reloadDraft')
  await p.fill('#body','旧页待寄')
  await press(p,'preview')
  await press(p,'letterCard')
  await other.reload()
  await other.fill('#body','保留这一份')
  await press(p,'send')
  await p.waitForSelector('#sheet [data-go=reloadDraft]')
  assert.equal(await saved(p),'保留这一份')
  assert.equal(await p.evaluate(()=>TownStore.state().sent.length),0)
  // 两位亲友送同款挂饰，第三槽只变赠礼 ID。
  const pair=await other.evaluate(()=>{
    const S=TownStore,card=S.invite().id
    S.as('mei')
    const a=S.give(card,{index:0,from:'阿梅'})
    S.as('xia')
    const b=S.give(card,{index:0,from:'小夏'})
    S.as('ning')
    return {before:S.wear(2,a.id),next:b.id}
  })
  await press(p,'reloadDraft')
  await press(p,'preview')
  await press(p,'letterCard')
  const after=await other.evaluate(id=>TownStore.wear(2,id),pair.next)
  assert.deepEqual(after.wear,pair.before.wear)
  assert.notEqual(after.slots[2],pair.before.slots[2])
  await press(p,'send')
  assert.match(await p.locator('#hint').innerText(),/装扮变了/)
  assert.equal(await p.locator('#phone').getAttribute('data-view'),'write')
  assert.equal(await p.locator('#body').inputValue(),'保留这一份')
  assert.deepEqual(await p.evaluate(()=>TownStore.state().drafts.mei),pair.before.drafts.mei)
  assert.equal(await p.evaluate(()=>TownStore.state().sent.length),0)
  await p.evaluate(({alias,author,secret})=>{
    const S=TownStore
    S.send({to:'mei',address:alias,from:author,body:secret})
    S.as('mei')
  },{alias,author,secret})
  await go(p,'public/2027')
  await hidden()
  assert.equal(await p.locator('#stage:visible').count(),0)
  await p.evaluate(()=>TownStore.as('ning'))
  await go(p,'public/2028')
  await hidden()
  assert.equal(await p.locator('#stage:visible').count(),0)
  await go(p,'public/invalid')
  await hidden()
  await other.evaluate(()=>TownStore.calendar('next'))
  await p.waitForFunction(()=>TownStore.state().year===2028)
  await p.evaluate(()=>{TownStore.choose('red');TownStore.rename('阿福')})
  await go(p,'public/2028')
  await press(p,'hide')
  await other.evaluate(()=>TownStore.calendar('before'))
  await p.waitForSelector('#stage[hidden]',{state:'attached'})
  await hidden()
  assert.equal(await p.locator('#phone.clean').count(),1)
  await other.close()
}
async function visit(p,width) {
  const height=heights[width]
  assert(height,'未设置此宽度的验收高度')
  const touch=width<700
  const errors=[]
  const onError=e=>errors.push(e.message)
  p.on('pageerror',onError)
  await p.route(/^https?:/,route=>{errors.push('外部请求 '+route.request().url());return route.abort()})
  await p.setViewportSize({width,height})
  const $=s=>p.locator(s)
  const hit=el=>touch?el.tap():el.click()
  const act=name=>hit($('[data-go="'+name+'"]:visible').first())
  const screen=async (name,tag=name)=>{
    await $('#phone[data-view="'+name+'"]').waitFor()
    const dims=await p.evaluate(()=>{
      const root=document.querySelector('#phone').getBoundingClientRect()
      const overflow=[...document.querySelectorAll('#page button,#page input,#page textarea')].filter(b=>{
        const r=b.getBoundingClientRect()
        return r.width && (r.left<root.left-1||r.right>root.right+1)
      })
      const phone=document.getElementById('phone')
      return [document.documentElement.scrollWidth,phone.scrollLeft,phone.scrollTop,overflow.map(b=>b.dataset.go||b.id)]
    })
    if(dims[0]!==width||dims[1]||dims[2]||dims[3].length)errors.push([tag,'越界',dims])
    if(!shots||process.env.PRODUCT_ONLY&&!process.env.PRODUCT_ONLY.split(',').includes(tag))return
    await p.evaluate(()=>Promise.all([document.fonts.ready,document.getElementById('scene').decode()]))
    if(name==='thanks')await p.waitForFunction(()=>Number(document.getElementById('stage').dataset.frame)>=39)
    else await p.waitForTimeout(540)
    await p.screenshot({path:resolve(shots,width+'-'+tag+'.jpg'),quality:91})
  }
  const state=()=>p.evaluate(()=>TownStore.state())
  const text=()=>p.locator('body').innerText()
  const assertsPrivate=async (...words)=>{
    const content=await p.locator('body').textContent()
    for(const word of words)assert.ok(!content.includes(word),'不应出现 '+word.slice(0,12))
  }
  const time=async name=>{await act('settings');await act('time:'+name)}
  const as=async who=>{await act('settings');await act('as:'+who)}
  const stage=async (lion,clip)=>$('#stage[data-lion="'+lion+'"][data-clip="'+clip+'"]').waitFor()

  async function hands(){
    await stage('red','idle')
    const session=await p.context().newCDPSession(p)
    try{
      for(const hold of [false,true]){
        const point=await $('#stage').evaluate(el=>{
          const r=el.getBoundingClientRect()
          const [x,y]=LionFilms.get('red',el.dataset.clip).track[+el.dataset.frame]
          return {x:r.left+x*r.width/1280,y:r.top+y*r.height/720}
        })
        await session.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[point]})
        if(hold)await p.waitForTimeout(490)
        await session.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})
        await p.waitForFunction(()=>{
          const el=document.querySelector('[data-touch]')
          return el.textContent!==el.dataset.touch
        })
        await act('album')
        await act('start')
        await stage('red','idle')
      }
    }finally{await session.detach()}
  }
  async function give(who,index,locked,msg=''){
    await act('invite')
    await $('#card .og-card canvas[width="1000"]').waitFor()
    const tag=name=>name+(who==='xia'?'-xia':msg?'-2028':'')
    await screen('invite',tag('invite'))
    await assertsPrivate(secret,letter)
    await act('friends')
    await act('visitAs:'+who)
    await screen('visit',tag('visit'))
    assert.equal((await state()).lion,null)
    await act('give')
    assert.equal(await $('.og-designs button').count(),8)
    await hit($('.og-designs button').nth(index))
    await screen('give',tag('give'))
    const visible=await p.evaluate(()=>{
      const r=document.querySelector('.giving').getBoundingClientRect()
      return ['sealed','giftCount'].every(id=>{
        const el=document.getElementById(id), rect=el.getBoundingClientRect()
        return rect.top>=r.top && rect.bottom<=r.bottom && document.elementFromPoint(rect.left+rect.width/2,rect.top+rect.height/2)===el
      })
    })
    if(!visible)errors.push('密语与计数须在首屏可见')
    if(locked)await hit($('#sealed'))
    if(msg)await $('#message').fill(msg)
    await act('tie')
    await screen('thanks',tag('thanks'))
    const s=await state()
    assert.equal(s.given[0].msg,msg)
    assert.equal(s.given[0].sealed,locked&&!!msg)
    await act('owner')
    await screen('home','back-'+who)
    return s.given[0]
  }

  async function inviteFlow(){
    await screen('welcome')
    await act('free')
    await act('close')
    await screen('choose')
    const faces=await $('.faces img').evaluateAll(async images=>Promise.all(images.map(async img=>{
      await img.decode()
      return [img.getAttribute('src'),img.naturalWidth]
    })))
    assert.deepEqual(faces,themes.map(id=>['art/thumb/'+id+'.webp',320]))
    const available=await p.evaluate(()=>Object.keys(Family).filter(id=>LionFilms.has(id,'greet')))
    console.log(width+' 演出到位 '+available.join(','))
    for(const lion of themes){
      const ready=await p.evaluate(lion=>LionFilms.has(lion,'idle'),lion)
      if(!ready&&!extended)continue
      await act('try:'+lion)
      if(ready){
        assert.equal(await $('#stage').getAttribute('data-lion'),lion)
        if(lion==='pink')await screen('choose','pink')
        if(extended&&available.includes(lion)){
          await act('audition')
          await stage(lion,'greet')
          await p.waitForFunction(()=>Number(document.getElementById('stage').dataset.frame)>4)
          await act('choose')
        }
      }else assert.equal(await $('.standin img').getAttribute('src'),await p.evaluate(id=>Family[id].art,lion))
    }
    await act('try:red')
    await act('adopt')
    await $('#nickname').fill(width===320?author:'阿福')
    await act('confirmName')
    await screen('home')
    assert.equal((await state()).lion,'red')
    if(extended&&touch)await hands()
    await act('album')
    await act('lantern')
    await screen('lantern','zero')
    assert.equal(await $('#garland span').count(),0)
    await act('album')
    await act('start')
    const first=await give('mei',0,true)
    const card=await p.evaluate(()=>TownStore.invite().id)
    assert.equal(first.card,card)
    const second=await give('xia',0,true,secret)
    assert.equal(second.card,card)
    assert.notEqual(first.id,second.id)
    assert.equal((await state()).gifts[0].hidden,true)
    assert.equal((await state()).gifts[0].msg,'')
    await assertsPrivate(secret)
    await act('gift:'+first.id)
    await $('#wardrobe[open] .og-actions .og-main').waitFor()
    await hit($('.og-actions .og-main'))
    await hit($('.og-slot').first())
    await hit($('.og-actions button').filter({hasText:'固定'}))
    await hit($('.og-close'))
    let s=await state()
    assert.equal(s.locks[0],true)
    assert.equal(s.slots[0],first.id)
    assert.deepEqual(s.gifts.map(g=>g.seen),[false,true])
    await act('album')
    await act('eve')
    await screen('eve','sealed')
    await assertsPrivate(secret)
    await act('album')
    await act('start')
    return {first,second,card}
  }
  async function letterFlow({first,second,card}){
    async function scrollPaper(view,field){
      for(const [i,tag] of ['top','mid','bottom'].entries()){
        const clear=await $(field).evaluate((el,i)=>{
          const max=el.scrollHeight-el.clientHeight
          el.scrollTop=max*i/2
          return max>0&&Math.abs(el.scrollTop-max*i/2)<=1&&getComputedStyle(el).backgroundImage==='none'
        },i)
        assert.ok(clear,field+' 长文须可滚动，输入区不画横线')
        if(shots)await screen(view,view+'-'+tag)
      }
    }
    async function drums(on,playing=false){
      assert.equal(await $('#sound').innerText(),on?'关锣鼓':'开锣鼓')
      assert.equal(await $('#sound').getAttribute('aria-pressed'),String(on))
      if(playing){
        await p.waitForFunction(()=>document.querySelector('#stage video')?.paused===false)
        assert.equal(await $('#stage video').evaluate(v=>v.muted),!on)
      }
    }
    await act('write')
    await $('#address').fill(alias)
    await $('#signature').fill(author)
    await $('#body').fill(letter)
    const fits=await $('.paper.letter').evaluate(paper=>{
      const r=paper.getBoundingClientRect(),inset=r.height*15/480 // paper.svg 内框
      const saved=paper.querySelector('#saved')
      return saved.textContent.trim()&&paper.querySelector('.recipients').getBoundingClientRect().top>=r.top+inset&&
        saved.getBoundingClientRect().bottom<=r.bottom-inset
    })
    assert.ok(fits,'写信时从收信人到保存提示应同时留在纸张金线内')
    await screen('write')
    await scrollPaper('write','#body')
    await act('change')
    await act('try:pink')
    if(await p.evaluate(()=>LionFilms.has('pink','idle'))){
      await act('adopt')
      await act('name:single')
      await act('close')
      assert.deepEqual((await state()).owned,['red'])
    }
    await act('try:red')
    await act('adopt')
    await act('confirmName')
    assert.equal(await $('#body').inputValue(),letter)
    await act('preview')
    await screen('preview')
    await act('letterCard')
    await $('#card .og-card canvas[width="1000"]').waitFor()
    await screen('letterCard')
    await assertsPrivate(letter,secret)
    await act('preview')
    assert.equal((await state()).sent.length,0)
    await act('letterCard')
    await act('send')
    await screen('sent')
    const sent=(await state()).sent[0]
    assert.deepEqual(sent.wear,[0,-1,-1])
    assert.equal(sent.body,letter)
    await act('openAs')
    await screen('receive')
    await assertsPrivate(letter,secret)
    await drums(false)
    await act('sound')
    await drums(true)
    await screen('receive','receive-on')
    await act('perform')
    await stage('red','greet')
    await drums(true,true)
    await screen('show')
    await act('sound')
    await drums(false,true)
    await act('replay')
    await stage('red','greet')
    await drums(false,true)
    if(extended){
      await p.waitForFunction(()=>document.querySelector('#showNext').textContent==='展开年信',null,{timeout:35000})
      assert.equal(await $('#stage').getAttribute('data-frame'),'599')
    }
    await act('read')
    await screen('read')
    assert.equal(await $('#page .body').textContent(),letter)
    const measured=await $('.letterText').evaluate(async text=>{
      await Promise.all([document.fonts.ready,...text.parentElement.getAnimations().map(a=>a.finished)])
      const box=text.getBoundingClientRect(),paper=text.parentElement.getBoundingClientRect()
      const top=text.previousElementSibling.getBoundingClientRect().bottom
      const first=text.firstElementChild.getBoundingClientRect().top
      text.scrollTop=text.scrollHeight
      const last=text.lastElementChild.getBoundingClientRect().bottom
      return box.top>top&&first>=box.top-1&&last<=box.bottom+1&&box.bottom<=paper.bottom-15&&text.scrollTop>0
    })
    assert.ok(measured,'长信首末行必须留在纸框内')
    await screen('read','last')
    await act('reply')
    await hit($('.og-designs button').nth(7))
    const reply='初三见，记得穿暖。\n'+'新年见喜，平安团圆。'.repeat(9)
    await $('#message').fill(reply)
    await scrollPaper('reply','#message')
    await act('tie')
    assert.equal((await state()).given[0].msg,reply)
    assert.equal((await state()).given[0].letter,sent.id)
    await act('read')
    assert.equal(await $('[data-go="reply"]').count(),0)
    await act('start')
    await screen('welcome','returnGuest')
    if(extended){
      await act('choose')
      await screen('choose','guestChoice')
      await act('start')
    }
    await act('given')
    assert.equal(await $('#sheet .sentGift').count(),2)
    await act('close')
    await act('receive:'+sent.id)
    await act('read')
    await act('replyView')
    assert.match(await text(),/初三见/)
    await act('close')
    await act('start')
    await as('xia')
    await assertsPrivate('初三见',letter,author,alias)
    await act('given')
    assert.match(await text(),/等除夕再读/)
    await act('close')
    await as('ning')
    const s=await state()
    assert.equal(s.gifts.length,3)
    assert.deepEqual(s.wear,[0,-1,-1])
    assert.equal(s.slots[0],first.id)
    assert.equal(s.locks[0],true)
    if(extended&&await p.evaluate(()=>LionFilms.has('pink','idle'))){
      await act('choose')
      await act('try:pink')
      await act('adopt')
      assert.match(await text(),/6\.88/)
      await act('name:single')
      await act('confirmName')
      const current=await state()
      assert.deepEqual(current.owned,['red','pink'])
      assert.equal(current.lion,'pink')
      assert.equal(current.sent[0].lion,'red')
      assert.equal(current.slots[0],first.id)
      assert.equal(current.locks[0],true)
      assert.equal(await p.evaluate(()=>TownStore.invite().id),card)
      await act('write')
      await act('to:xia')
      assert.deepEqual((await state()).drafts,{})
      await act('to:mei')
      await $('#body').fill('给阿梅留一份新草稿。')
      await act('to:xia')
      assert.equal(await $('#body').inputValue(),'')
      await $('#body').fill('小夏，元宵一起猜灯谜。')
      await act('preview')
      await act('letterCard')
      await $('#card .og-card canvas[width="1000"]').waitFor()
      await assertsPrivate('只给阿梅看','初三见',secret)
      await act('send')
      const newest=(await state()).sent[0]
      await act('home')
      await act('write')
      assert.equal(await $('#body').inputValue(),'给阿梅留一份新草稿。')
      await act('leaveWrite')
      await as('xia')
      await act('receive:'+newest.id)
      await act('read')
      assert.equal(await $('#page .body').textContent(),'小夏，元宵一起猜灯谜。')
      await assertsPrivate('只给阿梅看','初三见',author,alias)
      await act('start')
      await as('ning')
      const letters=(await state()).sent
      assert.deepEqual(letters.map(l=>[l.to,l.lion]),[['xia','pink'],['mei','red']])
      assert.equal(letters[1].body,letter)
      await act('choose')
      await act('try:red')
      await act('adopt')
      await act('confirmName')
      assert.equal((await state()).lion,'red')
    }
    return {first,second,card,sent}
  }
  async function festivalFlow({second,card,sent}){
    await time('eve')
    await act('eve')
    await screen('eve')
    await act('detail:'+second.id)
    assert.ok((await text()).includes(secret))
    await act('gift:'+second.id)
    await $('#wardrobe[open] .og-actions').waitFor()
    await hit($('.og-close'))
    assert.equal((await state()).gifts.find(it=>it.id===second.id).seen,true)
    await time('lantern')
    await screen('album')
    await act('lantern')
    await screen('lantern')
    await act('public')
    await act('hide')
    await screen('public')
    await assertsPrivate('阿宁','阿梅','小夏','初三见',letter,secret,'阿福',author)
    await p.mouse.click(75,240)
    await act('lantern')
    await act('album')
    await time('next')
    assert.equal((await state()).year,2028)
    assert.equal((await state()).lion,null)
    await act('year:2027')
    await act('letter:'+sent.id)
    await screen('read','archived')
    assert.equal(await $('#page .body').textContent(),letter)
    assert.equal(await $('[data-go="reply"]').count(),0)
    await act('album')
    await act('detail:'+second.id)
    assert.ok((await text()).includes(secret))
    assert.equal(await $('#sheet [data-go^="gift:"]').count(),0)
    await act('refresh')
    await act('start')
    await act('free');await act('confirmName')
    const next=await give('mei',4,true,'第二年见')
    assert.notEqual(next.card,card)
    await assertsPrivate(secret,'第二年见')
    await time('nextEve')
    await act('eve')
    await act('detail:'+next.id)
    assert.match(await text(),/第二年见/)
    await act('refresh')
    await time('nextLantern')
    await act('lantern')
    await screen('lantern','one')
    assert.equal(await $('#garland span').count(),1)
    if(extended&&await p.evaluate(()=>LionFilms.has('pink','idle'))){
      await act('album')
      await act('start')
      await act('choose')
      await act('try:pink')
      await act('adopt')
      assert.match(await text(),/19\.88/)
      await act('name:all')
      await act('confirmName')
      assert.deepEqual((await state()).owned,themes)
      await act('album')
      await act('collection')
      assert.equal(await $('#sheet .albumLion img').count(),6)
      await act('portrait:red')
      assert.equal(await $('#sheet .kept').getAttribute('src'),'../v51/art/01.png')
    }
  }
  async function fixture(withLetter){
    await p.goto(url+'#album')
    const records=await p.evaluate(({secret,alias,author,letter,withLetter})=>{
      const S=TownStore
      S.choose('red')
      S.rename('阿福')
      const card=S.invite().id
      S.as('mei')
      const first=S.give(card,{index:0,from:'阿梅'})
      S.as('xia')
      const second=S.give(card,{index:0,from:'小夏',msg:secret,sealed:true})
      S.as('ning')
      S.seen(first.id); S.wear(0,first.id); S.lock(0,true)
      if(!withLetter)return {first,second,card}
      const sent=S.send({to:'mei',address:alias,from:author,body:letter})
      S.as('mei')
      S.open(sent.id); S.reply(sent.id,{index:7,from:'阿梅',msg:'初三见'})
      S.as('ning')
      return {first,second,card,sent}
    },{secret,alias,author,letter,withLetter})
    await act('start')
    return records
  }
  try{
    if(flow==='privacy')await privacy(p,width)
    else{
      let data
      if(flow==='full'||flow==='invite'){
        await p.goto(url)
        data=await inviteFlow()
      }else data=await fixture(flow==='festival')
      if(flow==='letter'||flow==='full')data=await letterFlow(data)
      if(flow==='festival'||flow==='full')await festivalFlow(data)
    }
    assert.deepEqual(errors,[])
    console.log(width+'×'+height+' '+flow+' 通过')
  }catch(error){
    console.error(width,await p.locator('#phone').getAttribute('data-view').catch(()=>null),errors)
    if(shots)await p.screenshot({path:resolve(shots,width+'-failure.jpg'),timeout:3000}).catch(()=>{})
    throw error
  }finally{
    p.off('pageerror',onError)
    if(!p.isClosed())await p.unrouteAll().catch(()=>{})
  }
}

;(async()=>{
  if(shots)mkdirSync(shots,{recursive:true})
  const executablePath=process.env.PRODUCT_SHELL
  const options=executablePath?{executablePath,headless:true,args:[
    '--single-process','--disable-gpu','--disable-dev-shm-usage','--disable-extensions',
    '--disable-breakpad','--disable-gpu-compositing','--renderer-process-limit=1'
  ]}:{channel:'msedge',args:['--disable-background-networking']}
  const widths=all.length?all:[390,320,375,430,1366]
  // 手机宽度共用一个进程、一个页面。桌面需要原生鼠标模式，另开后续会话。
  for(const touch of [true,false]){
    const group=widths.filter(w=>(w<700)===touch)
    if(!group.length)continue
    const browser=await chromium.launch(options)
    try{
      const context=await browser.newContext({hasTouch:touch,isMobile:touch,
        reducedMotion:process.env.PRODUCT_CALM==='1'?'reduce':'no-preference'})
      const p=await context.newPage()
      p.setDefaultTimeout(8500)
      for(const width of group){
        if(p.url()!=='about:blank'){
          // 仅清理本次无痕会话中新建的测试数据。
          await p.evaluate(()=>{
            for(const store of [localStorage,sessionStorage]){
              for(const k of Object.keys(store))if(k.startsWith('pingan.v60:'))store.removeItem(k)
            }
          })
          await p.goto('about:blank')
        }
        try{await visit(p,width)}catch(error){
          console.error(error)
          process.exitCode=1
          if(p.isClosed())break
        }
      }
    }finally{await browser.close()}
  }
})().catch(error=>{console.error(error);process.exitCode=1})
