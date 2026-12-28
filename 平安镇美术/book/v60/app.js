'use strict'
;(() => {
const $ = id => document.getElementById(id)
const phone = $('phone'), page = $('page'), stage = $('stage'), sheet = $('sheet')
const S = window.TownStore
// 跨版复用素材时 base 指向素材目录，页内路由始终归当前文档。
const setRoute = path => history.replaceState(null,'',new URL('#'+path,location.href))
const esc = text => String(text).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const btn = (go, label, css='sub', more='') => `<button type="button" data-go="${go}" class="${css}" ${more}>${label}</button>`
const main = (go, label) => btn(go, label, 'primary' + (label.length>6?' long':''))
const mark = k => `<img class="mark" alt="平安镇" src="../v57/marks/${k}.svg">`
const settings = btn('settings', '<svg viewBox="0 0 32 32" aria-hidden="true" fill="currentColor"><circle cx="6" cy="16" r="2.2"/><circle cx="16" cy="16" r="2.2"/><circle cx="26" cy="16" r="2.2"/></svg>', 'top', 'aria-label="切换身份与节令"')
const back = go => btn(go,symbol('back'),'top left','aria-label="返回"')
const cue = text => `<p class="cue">${text}</p>`
const touch = text => cue(`<span data-touch="${text}" aria-live="polite">${text}</span>`)
const foot = (...items) => `<footer>${items.join('')}</footer>`
let player, view, hintTimer, touchTimer
document.body.insertAdjacentHTML('afterbegin', paints())
function say(text){
  clearTimeout(hintTimer)
  $('hint').textContent=text
  hintTimer=setTimeout(()=>$('hint').textContent='',3000)
}
function scene(theme,html,actor,mode='home',onEnd){
  player?.destroy()
  player=null
  stage.classList.remove('cord')
  stage.replaceChildren()
  stage.hidden=!actor
  phone.className=theme
  phone.dataset.view=view
  $('scene').src='../v57/'+theme+'/scene.webp'
  page.innerHTML=html
  page.querySelectorAll('.portrait img').forEach(img=>{img.onerror=()=>{img.hidden=true}})
  page.focus({preventScroll:true})
  if(!actor)return
  if(!LionFilms.has(actor.lion,'idle')){
    const f=Family[actor.lion]
    stage.tabIndex=-1
    stage.setAttribute('role','img')
    stage.setAttribute('aria-label',f.title)
    stage.innerHTML=`<figure class="standin"><img src="${f.art}" alt="${f.name}"><figcaption>${f.name} · 画稿待齐</figcaption></figure>`
    stage.firstElementChild.firstElementChild.onerror=e=>e.target.hidden=true
    return
  }
  const active=mode==='home'||mode==='trial'
  stage.tabIndex=active?0:-1
  stage.setAttribute('role',active?'button':'img')
  stage.setAttribute('aria-label',active?'轻点醒狮，或在头顶轻抚':Family[actor.lion].title)
  const hand=page.querySelector('[data-touch]')
  const onTouch=action=>{
    if(!hand)return
    clearTimeout(touchTimer)
    const prompt=hand.dataset.touch
    hand.textContent=action
    touchTimer=setTimeout(()=>hand.textContent=prompt,2900)
  }
  player=LionPlayer.mount(stage,{lion:actor.lion,scene:theme,wear:actor.wear,mode,muted:mode!=='greet'||muted,onEnd,onTouch})
}
const O=window.Ornaments
const phases={before:'春节前',eve:'除夕',lantern:'元宵',next:'春节前',nextEve:'除夕',nextLantern:'元宵'}
const stamp=year=>year===2027?'丁未':'戊申'
const person=id=>S.people[id]
const people=me=>Object.keys(S.people).filter(id=>id!==me)
const line=(...buttons)=>`<div class="line">${buttons.join('')}</div>`
const title=(k,text,sub='')=>`<header>${mark(k)}<h1>${text}</h1>${sub?'<p>'+sub+'</p>':''}</header>`
const heading=(text,sub='')=>`<header class="small"><h1>${text}</h1>${sub?'<p>'+sub+'</p>':''}</header>`
const named=(name)=>`<span class="${[...name].length>7?'longname':'name'}">${esc(name)}</span>`
const count=text=>Array.from(text).length
const price=k=>'¥'+(S.prices[k]/100).toFixed(2)
const yearText=s=>s.year+' · '+stamp(s.year)+'新春'
let state,trial='red',cardId='',letterId='',year,to,offer,playing,answer,preview
let muted=true,selected=0,resumeLetter=false
function popup(head,html){
  sheet.innerHTML=btn('close',symbol('close'),'close','aria-label="关闭"')+
    `<h2 id="sheetHead">${head}</h2>`+html+'<p class="error" role="alert"></p>'
  if(!sheet.open)sheet.showModal()
  sheet.scrollTop=0
}
function warning(error){
  if(error.code==='DRAFT_CHANGED'){
    popup('草稿有变动','<p>另一页改过或收起了这封信。本页文字还在，没有覆盖那边的记录。载入后将替换本页文字。</p>'+
      main('reloadDraft','载入最新草稿')+btn('close','暂留本页文字'))
    return
  }
  if(sheet.open)sheet.querySelector('.error').textContent=error.message
  else say(error.message)
}
function reset(s){
  state=s
  to=preview=answer=draftBase=null
  year=s.year
  letterId=cardId=''
  trial='red'
  resumeLetter=false
}
function switchTo(me){reset(S.as(me))}
function menu(){
  const s=S.state()
  popup('平安镇 · 本机演示',
    `<p>选择一位虚拟人物，查看各自的小院和年信。</p>`+
    line(...Object.keys(S.people).map(id=>btn('as:'+id,person(id),'choice',`aria-pressed="${id===s.me}"`)))+
    '<h3>转一转节令</h3>'+
    [2027,2028].map((n,i)=>line(n+'年',...Object.keys(phases).slice(3*i,3*i+3).map(id=>btn('time:'+id,phases[id],'choice',`aria-pressed="${id===s.phase}"`)))).join('')+
    `<p>除夕可拆密语，元宵留一幅百福图。下一年仍可翻看亲手留下的记录。</p>`+
    line(btn('start','回到'+person(s.me)+'家'),btn('album','我的年册'))+
    `<small>${s.local?'记录仅存在此浏览器':'当前无法存储，刷新后记录会消失'}。请用虚构内容。没有真实账号、支付或投递。</small>`)
}
function welcome(){
  const unread=state.inbox.find(l=>!l.opened)
  const given=state.given
  const mail=unread||state.inbox[0]
  const visits=mail||given.length?'<div class="guests">'+line(
    mail?btn('receive:'+mail.id,symbol('letter')+(unread?'新年信':'我的来信')):'',
    given.length?btn('given',symbol('plum')+'我系的礼物'):'')+'</div>':''
  scene('A',settings+visits+`<header>${mark('A')}<div class="festival">六狮迎春<small>${stamp(state.year)}</small></div></header>`+
    touch('灯火都亮了，摸摸金绣的头')+
    foot(main('choose','进镇迎狮'),line(btn('free','免费请金绣回家'),state.years.length?btn('album',person(state.me)+'的年册'):'' )),S.trial('red'),'trial')
}
function choose(){
  const f=Family[trial],owned=state.owned.includes(trial),ready=LionFilms.has(trial,'idle')
  const strip=Object.values(Family).map(k=>btn('try:'+k.id,
    `<span class="${k.id}"><img src="${k.thumb}" alt=""></span>${k.name}`,
    'portrait',`aria-pressed="${trial===k.id}" aria-label="${k.name} · ${k.title}"`)).join('')
  scene('A',back(resumeLetter?'write':'start')+settings+
    `<header class="choose"><p>${f.title}</p><h1>${f.name}</h1><p>${f.trait}</p></header>
    <div class="faces">${strip}</div>`+
    foot(line(LionFilms.has(trial,'greet')?btn('audition','看演出','watch'):'<span class="watch waiting">待开演</span>',ready?main('adopt',trial==='red'?'免费请金绣':owned?'带它回家':'试选 '+price('single')):main('free','先请金绣')),
    owned?'<p class="fine">'+(trial==='red'?'金绣免费 · 可反复派狮拜年':'已拥有 · 本届反复派狮不再付费')+'</p>':`<p class="fine">金绣免费 · 单款 ${price('single')} / 全集 ${price('all')} · 试选不扣款</p>`),S.trial(trial),'trial')
}
function adopt(){
  if(state.owned.includes(trial))return naming('owned')
  popup('请'+Family[trial].name+'过年',
    `<p>${state.year} 年春节典藏，试选不扣款。春节里可以反复派狮，节后连同亲友心意留在这一年。</p>`+
    btn('name:single','只选'+Family[trial].name+'　'+price('single'),'plan')+
    btn('name:all','六狮全集　'+price('all'),'plan')+
    btn('free','用金绣拜年 · 免费','plan free')+
    '<small>拜年、系带、拆密语和回看年册都免费。换狮保留原来的信、草稿和挂饰。</small>')
}
function naming(plan){
  offer=plan
  const rename=plan==='rename'
  const alias=state.names[trial]
  popup(rename?'给它改个小名':'以后，叫它什么？',
    `<label class="field">小名 · 最多十二个字<input id="nickname" value="${esc(alias)}" autocomplete="off"></label>
     <p>${plan==='all'||plan==='single'?state.year+' 春节 · '+(plan==='all'?'六狮全集':'单款')+' '+price(plan)+' · 试选不扣款':'节日里，朋友也会看到这个名字。'}</p>`+
     main('confirmName',rename?'记住新名字':resumeLetter?'继续写年信':'一起回家')+btn('close','再想想'))
}
function confirmName(s){
  if(offer==='rename'&&s.lion!==trial){
    go('home')
    return say('醒狮已切换，请重新确认。')
  }
  const name=$('nickname').value.trim()
  if(!name.replace(/[\s\u200b-\u200f]/g,'')||count(name)>12||/[\u0000-\u001f\u007f\u2028\u2029\u202a-\u202e\u2066-\u2069]/.test(name))throw new Error('请写一到十二个字的小名。')
  if(offer!=='rename')S.choose(trial,offer)
  S.rename(name)
  go(resumeLetter?'write':'home')
  if(offer==='single'||offer==='all')say('已拥有'+(offer==='all'?'六狮全集':name)+'，本届派狮不再付费。')
}
function giftAction(gifts){
  const fresh=gifts.find(g=>!g.hidden&&!g.seen)
  const text=fresh?'有一份新心意':gifts.some(g=>g.hidden)?'有密语待拆':'挂饰与心意'
  return btn(fresh?'gift:'+fresh.id:'wardrobe',symbol('plum')+text)
}
function home(){
  const {gifts,inbox,me,name,drafts}=state
  const mail=inbox.find(l=>!l.opened)
  const pendants=gifts.slice(0,4).map((g,i)=>btn('gift:'+g.id,'','pendant',`data-index="${g.index}" aria-label="第${gifts.length-i}份 · ${O.names[g.index]}"`)).join('')
  scene('C',settings+btn('choose','换狮','top left')+
    `<header class="house">${mark('C')}${btn('rename',named(name),'rename','aria-label="修改小名"')}<p>${person(me)}的小院</p></header>
    <div class="pendants">${pendants}</div>`+
    (mail?cue(btn('receive:'+mail.id,symbol('letter')+' '+esc(person(mail.sender))+'捎了封年信来','mail')):touch('轻点鼻尖，或在头顶慢慢抚过'))+
    foot(main('invite','邀朋友系彩带'),line(
      giftAction(gifts),
      btn('write',symbol('letter')+(Object.keys(drafts).length?'续年信':'写年信')),
      btn('album',symbol('album')+'年册'))),state)
  page.querySelectorAll('.pendant').forEach(b=>b.append(O.thumb(+b.dataset.index)))
  if(!state.local)say('无法使用本机存储，刷新后记录会消失。')
}
function invitation(){
  const c=S.invite()
  cardId=c.id
  cardScreen(c,'invite')
}
function cardScreen(c,type){
  const invite=type==='invite'
  const opts={type,lion:c.lion,name:c.name,from:invite?person(c.owner):c.from,wear:c.wear}
  if(!invite)opts.to=c.address
  const help=invite?'一张卡邀多位朋友，不带私信':'仅'+person(c.to)+'能拆开，卡面不露正文'
  scene('B',back(invite?'home':'preview')+heading(invite?'来给它系条彩带':'派狮送年信',help)+
    '<div id="card"></div>'+
    foot(main(invite?'friends':'send',invite?'邀请亲友':'确认派狮'),btn(invite?'home':'preview','取消，先不送'),
    '<p class="fine">本机模拟，消息不会发到外部</p>'))
  O.card($('card'),opts).catch(warning)
}
function friends(){
  const c=S.visit(cardId)
  popup('谁来赴约？',
    '<p>在这台设备上扮演受邀的朋友。无需先请狮，也能直接来系彩带。</p>'+
    line(...people(c.owner).map(id=>btn('visitAs:'+id,person(id)+'来访','choice')))+
    btn('close','先不邀请'))
}
function visit(){
  const c=S.visit(cardId)
  if(c.owner===state.me){
    if(c.year!==state.year){year=c.year;return go('album')}
    invitation()
    return friends()
  }
  const current=c.year===state.year
  scene('C',settings+
    title('C',named(c.name),person(c.owner)+'家的小醒狮'+(current?'':' · '+c.year))+
    touch('摸摸它的头，和它打个招呼')+
    foot(current?main('give',c.mine.length?'再系一件':'免费系彩带'):'<p>这一年的邀请已结束</p>',
      line(c.mine.length?btn('mine','我系的心意 · '+c.mine.length):'',btn('start','先告辞'))),c)
}
function mine(){
  const c=S.visit(cardId)
  popup('我系的心意',c.mine.map(g=>`<div class="slip"><h3>${O.names[g.index]}</h3><p>${esc(g.msg||'只系挂饰')}</p><small>${esc(g.from)}${g.sealed?' · 除夕密语':''}</small></div>`).join('')+btn('close','回去看看它'))
}
function offerGift(reply){
  const c=reply?S.letter(letterId):S.visit(cardId)
  const owner=reply?c.sender:c.owner
  selected=0
  answer={reply,owner,token:S.token()}
  const seal=!reply&&state.season==='before'
  scene('B',back(reply?'read':'visit')+heading('给'+person(owner)+'系一份心意','八款任选，送出和收藏都免费')+
    `<div class="paper giving scroll"><div class="picker" id="picker"></div>
      <label class="field">署名<input id="signature" autocomplete="off" value="${person(state.me)}"></label>
      <div class="giftHead"><label for="message">捎句话 <small id="giftCount">0/100</small></label>
      ${seal?'<label class="seal"><input type="checkbox" id="sealed"> 除夕再拆</label>':''}</div>
      <textarea rows="2" id="message" placeholder="可留空 · 只给${person(owner)}看"></textarea>
      <p id="when" class="fine" aria-live="polite"></p></div>`+
      foot(main('tie','系上彩带')))
  O.picker($('picker'),selected,i=>{selected=i})
  function update(){
    const msg=$('message').value.trim()
    $('giftCount').textContent=count(msg)+'/100'
    $('when').textContent=!msg?'空白只送挂饰，不留文字。':
      ($('sealed')?.checked?'当下系好，除夕仅'+person(owner)+'可读。':'送出后仅'+person(owner)+'可读。')
  }
  $('message').oninput=update
  $('message').onfocus=()=>$('message').scrollIntoView({block:'nearest',inline:'nearest',container:'nearest'})
  if(seal)$('sealed').onchange=update
  update()
}
function tie(){
  const {reply,owner,token}=answer
  const c=reply?S.letter(letterId):S.visit(cardId)
  const msg=$('message').value.trim()
  const data={token,index:selected,from:$('signature').value,msg,sealed:Boolean(msg&&$('sealed')?.checked)}
  const gift=reply?S.reply(letterId,data):S.give(cardId,data)
  answer={reply,owner,c,gift}
  go('thanks')
}
function thanks(){
  const {reply,c,owner,gift}=answer
  scene('C',settings+heading(O.names[gift.index]+'，系好啦',person(owner)+(gift.sealed?'会在除夕读到你的话':'收到一份新心意'))+
    cue('先试戴给你看，回家由主人挑着戴')+
    foot(main(state.lion?'start':'choose',state.lion?'回我的小院':'我也想请一只'),
      line(btn(reply?'read':'visit',reply?'再读年信':'再陪它一会'),btn('owner','切回'+person(owner)+'家'))),
    {...c,wear:[gift.index,c.wear[1],c.wear[2]]},'gift')
}

// 预览始终取当前狮，只有确认派狮时才把狮名与三件佩戴一起定下。
let draftToken,draftBase,verse=-1
function write(){
  const recipients=people(state.me)
  if(!recipients.includes(to))to=recipients.find(id=>state.drafts[id])||recipients[0]
  resumeLetter=false
  // 保留未裁空白的原稿，写入、清空和派出都须匹配同一版。
  draftBase=state.drafts[to]??null
  const d=draftBase||{from:person(state.me),body:'',address:person(to)}
  draftToken=d.token||S.token()
  scene('B',back('leaveWrite')+heading('一封私人年信','由'+named(state.name)+'带去，只给收信人看')+
    `<div class="paper scroll letter">
      <div class="recipients">送给 ${recipients.map(id=>btn('to:'+id,person(id),'choice',`aria-pressed="${id===to}"`)).join('')}</div>
      <label class="field">称呼<input id="address" value="${esc(d.address)}" autocomplete="off"></label>
      <label class="message"><textarea id="body" rows="5" aria-label="年信正文" placeholder="今年，有哪句话想亲口对你说？">${esc(d.body)}</textarea></label>
      <div class="helper">${btn('verse','帮我拟一句','sub')}<small id="length"></small></div>
      <label class="field">落款<input id="signature" value="${esc(d.from)}" autocomplete="off"></label>
      <p class="fine" id="saved" role="status"></p></div>`+
    foot(main('preview','先看一遍'),line(btn('change','换一头狮'),btn('leaveWrite','留好草稿'))))
  updateLength()
  for(const field of ['body','address','signature'])$(field).oninput=()=>{
    updateLength()
    try{saveDraft()}catch(e){
      $('saved').textContent=e.message
      if(e.code==='DRAFT_CHANGED')warning(e)
    }
  }
}
function updateLength(){
  $('length').textContent=count($('body').value)+' / 300 字'
}
function saveDraft(){
  const input={year:state.year,sender:state.me,address:$('address').value,from:$('signature').value,body:$('body').value,token:draftToken}
  if(!input.body.trim()&&input.address===person(to)&&input.from===person(state.me)){
    draftBase=S.draft(to,null,draftBase)
    $('saved').textContent=''
    return input
  }
  draftBase=S.draft(to,input,draftBase)
  $('saved').textContent=state.local?'草稿已留在本机':'草稿仅在本页，刷新后消失'
  return draftBase
}
function suggest(){
  const lines=['初三的早班车，记得带上围巾。家里给你留了一碗热粥。','桥边的梅花又开了。今年一起去看灯吧。','愿你这一年，夜里睡得香，早起有盼头。']
  const el=$('body')
  let line=lines[++verse%lines.length]
  const i=lines.indexOf(el.value)
  if(el.value&&i<0)line=el.value+'\n'+line
  if(count(line)>300)throw new Error('再添这句就超过三百字了。')
  el.value=line
  updateLength()
  saveDraft()
}
function previewDraft(){
  const draft=saveDraft()
  const first={address:'称呼',body:'正文',from:'落款'}
  for(const [id,label] of Object.entries(first))if(!draft[id].trim())throw new Error('请填写'+label)
  preview={...draft,from:draft.from.trim(),address:draft.address.trim(),body:draft.body.trim(),
    lion:state.lion,name:state.name,wear:state.wear,slots:[...state.slots]}
  go('preview')
}
function letterPaper(l,caption){
  return `<article class="paper open"><div class="letterhead">${caption}</div>
    <div class="letterText scroll" role="region" tabindex="0" aria-label="年信全文">
      <h2>${esc(l.address)}，</h2><p class="body">${esc(l.body)}</p>
      <p class="sign">${esc(l.from)}<i aria-hidden="true">福</i></p>
    </div></article>`
}
function proof(){
  scene('B',back('write')+heading('见字如面','这封信只送给'+person(preview.to))+
    letterPaper(preview,esc(preview.name)+' · 捎来的年信')+
    foot(main('letterCard','看送信卡片'),line(btn('write','再改改'),LionFilms.has(preview.lion,'greet')?btn('rehearse','预演拜年'):'')))
}
function send(){
  const s=S.state()
  if(s.lion!==preview.lion||s.name!==preview.name||s.wear.join()!==preview.wear.join()||
    s.slots.some((id,i)=>id!==preview.slots[i])){
    go('write')
    throw new Error('醒狮或装扮变了，请再确认一遍。')
  }
  letterId=S.send(preview,draftBase).id
  preview=draftBase=null
  go('sent')
}
function sent(){
  const l=S.letter(letterId)
  if(l.sender!==state.me)throw new Error('只能查看自己发出的年信。')
  scene('A',settings+heading('年信交给它了',person(l.to)+'随时可以迎狮、读信')+
    cue('本机模拟，未向外发送')+
    foot(main('openAs','切到'+person(l.to)+'收信'),line(btn('home','回小院'),btn('album','查看年册'))),l,'still')
}
const soundText=()=>muted?'开锣鼓':'关锣鼓'
const soundButton=css=>btn('sound',soundText(),css,`id="sound" aria-label="锣鼓" aria-pressed="${!muted}"`)
function setMuted(value){
  muted=value
  if(view==='show')player?.mute(muted)
  const button=$('sound')
  if(button){
    button.textContent=soundText()
    button.setAttribute('aria-pressed',String(!muted))
  }
}
function receive(){
  const l=S.letter(letterId)
  year=l.year
  if(l.to!==state.me)return sent()
  scene('A',settings+back('album')+`<header class="arrival"><h1>${named(l.address)}，见信好</h1>
      <p>${esc(l.from)}请${esc(l.name)}来拜年</p></header>`+
    cue('有一封只写给你的年信')+
    foot(...(LionFilms.has(l.lion,'greet')?
      [main('perform','迎狮入门'),line(soundButton('sub'),btn('read',l.opened?'再读年信':'直接读信'))]:
      [main('read',l.opened?'再读年信':'直接读信'),'<p class="fine">这场演出还在准备中</p>'])),l,'still')
}
function show(){
  const trialRun=playing==='choose'
  const a=trialRun?S.trial(trial):playing==='preview'?preview:S.letter(letterId)
  const rec=playing==='receive'
  const leave=rec?'read':playing
  const end=()=>{
    if(view!=='show')return
    $('showNext').textContent=rec?'展开年信':trialRun?'选这头狮':'回到信笺'
    if(trialRun){
      $('showNext').dataset.go='adopt'
      $('trialBack').hidden=false
    }
  }
  scene('A',soundButton('top left')+
    `<header class="showTitle"><h1>${rec?named(a.address)+'，新春好':named(a.name)+'来拜年'}</h1>
    <p>${rec?esc(a.from)+' 捎来的年信':'先睹为快 · '+Family[a.lion].title}</p></header>`+
    foot(btn(leave,rec?'直接读信':trialRun?'回到选狮':'回到信笺','primary','id="showNext"'),line(btn('replay','重播'),rec?btn(playing,'返回'):trialRun?btn('choose','回到选狮','sub','id="trialBack" hidden'):'')),a,'greet',end)
  player?.mute(muted)
}
function read(){
  let l=S.letter(letterId)
  const mine=l.sender===state.me
  year=l.year
  if(!mine&&!l.opened)l=S.open(letterId)
  const active=l.year===state.year
  const replay=LionFilms.has(l.lion,'greet')?btn('perform','重看演出'):''
  const action=mine?replay:l.reply?btn('replyView','看我的回礼'):active?main('reply','免费系带回礼'):''
  const who=mine?'送给'+person(l.to):'来自'+person(l.sender)
  scene('B',back('album')+heading('福随信至',who+' · '+l.year+' 新春')+
    letterPaper(l,esc(l.name)+' · 捎来的年信')+
    foot(action,line(!mine?replay:l.reply?btn('detail:'+l.reply.id,'看收到的回礼'):'',
      btn('start',state.lion?'回小院':'我也想请狮'),btn('album','收进年册'))))
}
function replyView(){
  const gift=S.letter(letterId).reply
  popup(O.names[gift.index],`<div class="slip"><p>${esc(gift.msg||'只系了挂饰，没有留言')}</p><small>${esc(gift.from)}</small></div>`+btn('close','回到信笺'))
}

function giftRows(gifts,onlySealed=false){
  return gifts.map((g,i)=>onlySealed&&!g.sealed?'':btn('detail:'+g.id,
    `<b>${String(gifts.length-i).padStart(3,'0')}</b><span>${esc(g.from)}<small>${O.names[g.index]}${g.letter?' · 年信回礼':''}</small></span>
    <em>${g.hidden?'除夕启封':g.sealed?(g.seen?'再读密语':'拆密语'):!g.msg?'只系挂饰':g.seen?'再读':'新留言'}</em>`,
    'record',`data-seen="${g.seen}"`)).join('')
}
function detail(id){
  const s=S.state(year)
  const g=s.gifts.find(it=>it.id===id)
  if(!g)throw new Error('请用收到这份心意的身份打开。')
  const gift=g.hidden?g:S.seen(g.id)
  const note=gift.hidden?'密语封好了，除夕再来打开。':gift.msg||'只系上这件挂饰，没有留言。'
  popup(O.names[gift.index],`<div id="keepsake"></div><div class="slip${g.sealed&&!g.hidden?' unsealed':''}"><p>${esc(note)}</p>
    <small>${esc(g.from)} · ${yearText(gift)}</small></div>`+
    (!s.archived?main('gift:'+id,'看看怎么戴'):'')+btn('refresh','收好'))
  $('keepsake').append(O.thumb(gift.index))
}
function sentGifts(){
  const s=S.state(year)
  popup('我系的礼物 · '+year,
    s.given.map(g=>`<div class="slip sentGift"><span data-gift="${g.index}"></span><h3>给${person(g.owner)} · ${O.names[g.index]}</h3>
      <p>${esc(g.msg||'只系了挂饰')}</p><small>${esc(g.from)} · ${g.letter?'年信回礼':g.sealed?'除夕密语':'拜访小院'}</small>
      ${g.letter?btn('receive:'+g.letter,'重看年信'):btn('revisit:'+g.card,s.archived?'回看当年小院':'再去看看它')}</div>`).join(''))
  sheet.querySelectorAll('[data-gift]').forEach(el=>el.append(O.thumb(+el.dataset.gift)))
}
function album(){
  const s=S.state(year)
  const years=[...new Set([...state.years,state.year])]
  const yearsUi=years.length>1?line(...years.map(n=>btn('year:'+n,n+'年','choice',`aria-pressed="${n===s.year}"`))):''
  const records=[...s.inbox,...s.sent].sort((a,b)=>b.id.localeCompare(a.id)).map(l=>{
    const mine=l.sender===state.me
    return btn((mine?'letter:':'receive:')+l.id,
      symbol('letter')+`<span>${mine?'给'+esc(l.address):esc(l.from)+'的来信'}
      <small>${esc(l.name)} · ${l.year}</small></span><em>${l.reply?'已回礼':l.opened?'已读':mine?'已派狮':'待拆'}</em>`,'record')
  }).join('')
  const drafts=Object.keys(s.drafts).map(id=>btn('draft:'+id,symbol('letter')+
    `<span>给${person(id)}的草稿</span><em>${s.archived?'回看':'接着写'}</em>`,'record')).join('')
  scene('B',back('start')+settings+heading(person(state.me)+'的年册',yearText(s)+' · 仅自己可见')+
    `<article class="paper scroll album">${yearsUi}
    ${s.lion?`<div class="albumLion"><img src="${Family[s.lion].thumb}" alt=""><span>${esc(s.name)}<small>${Family[s.lion].title}</small></span></div>
    ${btn('collection',s.all?'六狮全集  〉':'收藏的醒狮 · '+s.owned.length+'  〉')}`:''}
    ${s.given.length?btn('given',symbol('plum')+' 我系的礼物 · '+s.given.length+' 〉','record'):''}
    ${records||drafts?'<h2>往来年信</h2>'+records+drafts:''}
    ${s.gifts.length?'<h2>亲友心意 · '+s.gifts.length+'</h2>'+giftRows(s.gifts):''}
    ${!s.lion&&!records&&!drafts&&!s.given.length?'<p>新岁初开，等第一封信。</p>':''}
    </article>`+
    foot(s.lion?line(btn('eve',symbol('letter')+' 除夕密语'),btn('lantern',symbol('scroll')+' 元宵百福图')):main('start','进镇迎狮')))
}
function collection(){
  const s=S.state(year)
  popup(s.year+' · 迎春狮',s.owned.map(id=>btn('portrait:'+id,
    `<img src="${Family[id].thumb}" alt=""><span>${esc(s.names[id])}<small>${Family[id].title}</small></span>`,'albumLion')).join(''))
}
function eve(){
  const s=S.state(year),sealed=s.gifts.filter(g=>g.sealed),ready=sealed.filter(g=>!g.hidden&&!g.seen)
  const text=!sealed.length?'灯火可亲，愿你岁岁平安。':sealed.some(g=>g.hidden)?
    '有 '+sealed.length+' 份密语，等除夕亲手启封。':ready.length?'还有 '+ready.length+' 份密语等你来拆。':'都读过了，想念时再来看。'
  scene('B',back('album')+settings+heading('除夕 · 开福笺',yearText(s))+
    `<article class="paper scroll eve">${symbol('lamp')}<p>${text}</p>${giftRows(s.gifts,true)}</article>`+
    foot(ready.length?main('detail:'+ready[0].id,'拆一封密语'):btn('album','回到年册')))
}
// 净图只取公开投影。无效地址、未请狮及跨年收回均停在无名画面。
function publicPage(){
  const keepHidden=view==='public'&&phone.classList.contains('clean')
  leavePage()
  view='public'
  const match=/^#public(?:\/(2027|2028))?$/.exec(location.hash)
  let pub
  if(match){
    try{pub=S.publicView(match[1]?Number(match[1]):undefined)}catch{}
  }
  if(pub?.lion){
    year=pub.year
    lantern(true,pub)
    if(!match[1])setRoute('public/'+year)
  }else{
    scene('B',title('B','百福图','这幅画暂时无法打开')+foot(btn('start','离开净图')))
  }
  if(keepHidden)phone.classList.add('clean')
}
function lantern(clean=false,pub=S.publicView(year)){
  if(!pub.lion)return go('album')
  const personal=clean?null:S.state(year)
  const n=pub.items.length
  const sentiment=n? n===1?'一份牵挂，灯下长明':n+' 份心意，岁岁常相见':'山河入岁，灯火相亲'
  const label=personal?named(personal.name):'平安镇'
  const released=!clean&&(year<state.year||state.season==='lantern')
  scene('B',(clean?'':back('album'))+
    `<header class="painting"><p>${stamp(pub.year)}年 · ${label}</p><h1>百福图</h1></header>
    <div id="garland" class="garland" aria-hidden="true"></div>
    <div class="inscription">${sentiment}<i>平安</i></div>`+
    (clean?btn('lantern','返回','top left','aria-label="返回私人百福图"')+btn('hide','轻触留净图','cleanAct'):
    foot(main('public','预览无名净图'),line(btn('album','回看原话'),'<span class="fine">'+(released?'元宵留念':'元宵前预览')+'</span>'))),
    pub,clean?'still':'home')
  const row=$('garland')
  const cols=Math.min(10,n)
  const rows=Math.min(2,Math.ceil(n/10))
  // 图上只绣款式。密集时按真实件数分串，逐份详情始终留在私人年册。
  const per=n?Math.ceil(n/(cols*rows)):1
  const strings=[]
  for(let j=0;j<rows;j++){
    const lift=12+j*47
    strings.push(`<path d="M0 ${lift-5} Q50 ${lift+58} 100 ${lift-5}" vector-effect="non-scaling-stroke"/>`)
  }
  if(strings.length)row.innerHTML=`<svg viewBox="0 0 100 100" preserveAspectRatio="none"><g fill="none" stroke="#854025" stroke-width="2">${strings.join('')}</g><g fill="none" stroke="#f8c875" stroke-width="1">${strings.join('')}</g></svg>`
  for(let i=0;i<n;i+=per){
    const item=document.createElement('span')
    const j=i/per,m=Math.min(cols,Math.ceil(n/per)-Math.floor(j/cols)*cols)
    const x=(j%cols+.5)/m
    item.style.left=(6+x*88)+'%'
    const offset=0.06+0.88*x
    item.style.top=(7+Math.floor(j/cols)*47+126*offset*(1-offset))+'%'
    item.style.width=Math.min(15,83/cols)+'%'
    item.append(O.thumb(pub.items[i]))
    const num=Math.min(per,n-i)
    if(num>1)item.insertAdjacentHTML('beforeend','<small>'+num+'</small>')
    row.append(item)
  }
}
function dispatch(action){
  const [key,id]=action.split(':')
  if(key==='close')return sheet.close()
  if(view==='public'){
    if(key==='hide')phone.classList.add('clean')
    if(key==='start'||key==='lantern')return go(key)
    return
  }
  const s=S.state()
  if(s.me!==state.me||s.year!==state.year||s.phase!==state.phase){
    reset(s)
    go('start')
    return say('节令或身份已变，请重新确认。')
  }
  switch(key){
    case 'settings':return menu()
    case 'as':switchTo(id);return go('start')
    case 'time':reset(S.calendar(id));return go('album')
    case 'year':year=Number(id);return go('album')
    case 'try':trial=id;return go('choose')
    case 'choose':
      if(view!=='show'){trial=s.lion||'red';resumeLetter=false}
      return go('choose')
    case 'rename':trial=state.lion;resumeLetter=false;return naming('rename')
    case 'adopt':return adopt()
    case 'name':return naming(id)
    case 'free':trial='red';go('choose');return naming('owned')
    case 'confirmName':return confirmName(s)
    case 'wardrobe':case 'gift':sheet.close();return O.open(id)
    case 'friends':return friends()
    case 'visitAs':{const card=cardId;switchTo(id);cardId=card;return go('visit')}
    case 'revisit':cardId=id;return go('visit')
    case 'mine':return mine()
    case 'tie':return tie()
    case 'owner':switchTo(answer.owner);return go('home')
    case 'reloadDraft':return go('write')
    case 'write':
      if(view==='home'&&!s.drafts[to])to=Object.keys(s.drafts)[0]
      return go('write')
    case 'verse':return suggest()
    case 'given':return sentGifts()
    case 'to':saveDraft();to=id;return go('write')
    case 'leaveWrite':saveDraft();return go('home')
    case 'change':saveDraft();resumeLetter=true;trial=s.lion;return go('choose')
    case 'draft':{
      const y=S.state(year)
      if(y.archived){
        const d=y.drafts[id]
        return popup('给'+person(id)+'的草稿',`<div class="slip"><h3>${esc(d.address)}</h3><p>${esc(d.body)}</p><small>${esc(d.from)}</small></div>`)
      }
      to=id;return go('write')
    }
    case 'preview':if(view==='write')return previewDraft();return go('preview')
    case 'send':return send()
    case 'openAs':{const l=S.letter(letterId);switchTo(l.to);letterId=l.id;year=l.year;return go('receive')}
    case 'letter':letterId=id;return go('read')
    case 'receive':if(id)letterId=id;return go(key)
    case 'replyView':return replyView()
    case 'audition':case 'perform':case 'rehearse':playing=view;return go('show')
    case 'replay':return go('show')
    case 'sound':return setMuted(!muted)
    case 'public':setRoute('public/'+year);return publicPage()
    case 'collection':return collection()
    case 'portrait':{
      const s=S.state(year)
      popup(esc(s.names[id]),`<img class="kept" src="${Family[id].art}" alt="${Family[id].title}"><p>${s.year} · ${Family[id].title}</p>`+btn('collection','返回收藏'))
      return
    }
    case 'detail':return detail(id)
    case 'refresh':return sheet.close()
    default:return go(key)
  }
}
const views={welcome,choose,home,invite:invitation,visit,give:()=>offerGift(false),thanks,write,
  preview:proof,letterCard:()=>cardScreen(preview,'letter'),sent,receive,show,read,reply:()=>offerGift(true),
  album,eve,lantern}
function leavePage(){
  clearTimeout(touchTimer)
  sheet.close()
  sheet.replaceChildren()
  if($('wardrobe').open)$('wardrobe').close()
  $('hint').textContent=''
}
function go(key){
  leavePage()
  state=S.state()
  if(!year||key==='start'||key==='home')year=state.year
  if(['start','home','welcome'].includes(key))resumeLetter=false
  if(key==='start')key=state.lion?'home':'welcome'
  if(!state.lion&&['home','invite','write'].includes(key))key='welcome'
  view=key
  views[key]()
  if(key!==view)return
  const route=key==='visit'?'visit/'+cardId:['receive','read','sent'].includes(key)?key+'/'+letterId:
    ['album','eve','lantern'].includes(key)?key+'/'+year:
    ['welcome','home','choose','write','invite'].includes(key)?key:''
  setRoute(route)
}
function start(){
  const [key,id]=location.hash.slice(1).split('/')
  if(key.startsWith('public'))return publicPage()
  if(key==='visit')cardId=id
  if(['receive','read','sent'].includes(key))letterId=id
  const valid=['welcome','choose','home','write','invite','visit','receive','read','sent','album','eve','lantern']
  if(view==='public'&&!valid.includes(key))return publicPage()
  try{
    state=S.state()
    if(['album','eve','lantern'].includes(key))year=id==='2027'?2027:state.year
    if(key==='read'){
      const l=S.letter(id)
      if(!l.opened&&l.to===S.state().me)return go('receive')
    }
    go(valid.includes(key)?key:'start')
  }catch(error){
    if(view==='public')return publicPage()
    if(!state){
      page.innerHTML=heading('年册暂时打不开',esc(error.message))
      return
    }
    go('start')
    warning(error)
  }
}
document.addEventListener('click',event=>{
  if(phone.classList.contains('clean')){phone.classList.remove('clean');return}
  const button=event.target.closest('[data-go]')
  if(!button||!page.contains(button)&&!sheet.contains(button))return
  try{dispatch(button.dataset.go)}catch(error){warning(error)}
})
window.addEventListener('dress',e=>player?.dress(e.detail.wear))
let bookChanged=false
function refreshBook(){
  if(!['album','eve'].includes(view)||$('wardrobe').open||sheet.open||document.hidden)return
  bookChanged=false
  const scroll=page.querySelector('.scroll').scrollTop
  go(view)
  page.querySelector('.scroll').scrollTop=scroll
}
function refreshHome(){
  if(document.hidden||sheet.open||$('wardrobe').open||!['home','welcome'].includes(view))return
  const next=S.state()
  if(next.lion!==state.lion||next.name!==state.name||next.gifts.length!==state.gifts.length||
    next.inbox.length!==state.inbox.length||next.given.length!==state.given.length||
    next.inbox.some((l,i)=>l.opened!==state.inbox[i].opened))return go('start')
  if(view==='home'){
    if(next.wear.join()!==state.wear.join())player?.dress(next.wear)
    page.querySelector('footer .line button').outerHTML=giftAction(next.gifts)
    page.querySelector('[data-go="write"]').innerHTML=symbol('letter')+(Object.keys(next.drafts).length?'续年信':'写年信')
  }
  state=next
}
$('wardrobe').addEventListener('close',()=>view==='home'?refreshHome():refreshBook())
stage.addEventListener('lionmissing',e=>{
  if(['greet','gift','poster'].includes(e.detail.key))say(Family[e.detail.lion].name+'的画稿还在准备中')
})
stage.addEventListener('lionmuted',()=>setMuted(true))
window.addEventListener('storage',e=>{
  if(view==='public'){
    if(e.key===null||e.key==='pingan.v60:phase')publicPage()
    return
  }
  if(e.key==='pingan.v60:phase'){
    reset(S.state())
    go('start')
    say('节令已切换，已回到当年小院。')
  }else if(e.key?.startsWith('pingan.v60:')){
    if(['album','eve'].includes(view)){bookChanged=true;refreshBook()}
    else refreshHome()
  }
})
window.addEventListener('hashchange',start)
function visibility(){
  if(document.hidden||sheet.open||$('wardrobe').open)player?.pause()
  else player?.play()
}
sheet.addEventListener('close',()=>{
  if(sheet.open)return
  const readGift=sheet.querySelector('#keepsake')
  sheet.replaceChildren()
  if(readGift||bookChanged)refreshBook()
  refreshHome()
})
sheet.addEventListener('keydown',e=>{
  if(e.target.id==='nickname'&&e.key==='Enter'&&!e.isComposing){
    e.preventDefault()
    try{dispatch('confirmName')}catch(error){warning(error)}
  }
})
const cord=new MutationObserver(()=>{
  if(view!=='show')return
  const f=Number(stage.dataset.frame)
  stage.classList.toggle('cord',stage.dataset.clip==='greet'&&f>=171&&f<339)
})
cord.observe(stage,{attributes:true,attributeFilter:['data-frame']})
const dialogs=new MutationObserver(visibility)
for(const dialog of [sheet,$('wardrobe')])dialogs.observe(dialog,{attributes:true,attributeFilter:['open']})
document.addEventListener('visibilitychange',()=>{
  if(bookChanged)refreshBook()
  refreshHome()
  visibility()
})
start()
})()
