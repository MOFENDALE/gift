'use strict'
const $ = id => document.getElementById(id)
const page = $('page')
let warning, draft, template = 0, revision = 0
function report(message) {
  clearTimeout(warning)
  $('toast').hidden = false
  $('toast').textContent = message
  warning = setTimeout(() => { $('toast').hidden = true }, 4800)
}
const stage = lionStage($('lion'), () => go('ribbons'), report)
$('paper').onclick = () => {
  const paper = $('yard').classList.toggle('paper')
  $('paper').textContent = paper ? '回庭院' : '看纸景'
  $('paper').setAttribute('aria-pressed', paper)
}
function esc(value) {
  const span = document.createElement('span')
  span.textContent = value
  return span.innerHTML.replaceAll('"','&quot;')
}
function button(id, label, style='main') {
  return '<button type="button" class="'+style+'" data-act="'+id+'">'+label+'</button>'
}
function field(id,label,value='',limit=12,optional=false) {
  const attrs=' id="'+id+'" maxlength="'+limit+'" '+(optional?'':'required')
  return '<label for="'+id+'">'+label+'</label>' + (limit===12
    ? '<input'+attrs+' value="'+esc(value)+'">'
    : '<textarea rows="4"'+attrs+'>'+esc(value)+'</textarea>')
}
const back = button('home','回到我的醒狮','link')
const owner = button('home','切回主人','link')
function identity(role,cue,small=false) {
  $('role').textContent=role
  $('cue').textContent=cue
  document.body.toggleAttribute('data-read',small)
  window.scrollTo(0,0)
}
function go(route) {
  if (location.hash==='#'+route) render()
  else location.hash=route
}
function envelope(l) {
  return '<h2>给'+esc(l.to)+'</h2><div class="letter">'+esc(l.body)+'</div><div class="sign">'+esc(l.from)+'　敬上</div>'
}
function home(state, gifts) {
  const news = gifts.filter(l=>!l.reply.seen)
  const name = esc(state.name)
  const greeting = news.length ? name+'回来啦' : '一头狮的年信'
  identity('主人 · '+state.name,news.length ? '轻点梅花扣，读读回信' : '点点我，也可以轻轻摸摸头')
  page.innerHTML = '<h1>'+greeting+'</h1><p class="intro">'+(news.length
    ? '它带回了'+esc(news[0].reply.from)+'的心意。'
    : '今夜，让'+name+'替你跑一趟，<br>把惦记送到那个人门前。')+'</p>'+
    (gifts.length ? button('ribbons','<b>❀</b><span>梅开如意 · '+gifts.length+' 份心意</span>'+(news.length?'有新回礼':'查看')+' ›','ribbon'):'')+
    button('new','写年信，派狮拜年')+
    (window.EveShow ? button('show','看演出 · 金狮迎岁','alt') : '')+
    '<div class="row">'+button('name','给醒狮改名','link')+button('outbox','我的年信'+(state.letters.length?' · '+state.letters.length:''),'link')+'</div>'
  stage.show(news.length?'return':'idle',!!gifts.length,true)
}
function compose() {
  identity('主人 · 写信','',true)
  page.innerHTML='<h2>除夕，见字如面</h2><form id="write"><div class="pair"><div>'+
    field('to','写给谁',draft.to)+'</div><div>'+field('from','我的落款',draft.from)+'</div></div>'+
    '<div class="row"><label for="body">祝福 · 可编辑</label>'+button('swap','换一封草稿','link')+'</div>'+
    '<textarea rows="5" id="body" maxlength="180" required>'+esc(draft.body)+'</textarea>'+
    '<small>按称呼拟一封本地草稿，最多 180 字。</small><button class="main">预览年信</button></form>'+back
  $('to').oninput = () => {
    if (!draft.edited) $('body').value = Letters.suggest($('to').value,template)
  }
  $('body').oninput = () => {draft.edited=true}
}
function visitor(l, view, version) {
  const name=esc(l.name), title=esc(l.to)+'，新年好'
  const address=esc(l.from)+'派'+name+'给你送来一封除夕年信。'
  const id=l.id
  const on=!!l.reply || l.worn
  const guest='模拟亲友 · '+l.to
  if (view==='card') {
    identity(guest,'除夕 · 有客到')
    page.innerHTML='<h1>'+title+'</h1><p class="intro">'+address+'</p>'+
      button('play-'+id,'迎狮拜年')+'<div class="row">'+button('read-'+id,'直接读信','link')+owner+'</div>'
    stage.show('card',on,false)
  } else if (view==='play') {
    identity(guest,'给你拜个早年')
    page.innerHTML='<h2>'+title+'</h2><p>'+address+'</p>'+button('read-'+id,'跳过演出，读年信','alt')+owner
    stage.show('greet',on,false,()=>{
      if (revision===version) location.replace('#read-'+id)
    })
  } else if (view==='read') {
    Letters.open(id)
    identity(guest,'',true)
    stage.show('idle',on,false)
    page.innerHTML=envelope(l)+(l.reply?'<p>你的梅开如意已系好。</p>'+button('home','送它回家'):
      button('give-'+id,'免费系上「梅开如意」')+button('home','这次只收信，送它回家','alt'))+
      button('card-'+id,'再看拜年卡','link')
  } else if (view==='give'&&!l.reply&&l.opened) {
    identity(guest,'',true)
    stage.show('idle',l.worn,false)
    page.innerHTML='<h2>一条梅开如意</h2><p>把心意系在它的耳钱下，带给'+esc(l.from)+'。</p><form id="reply">'+
      field('sender','回礼署名',l.to)+field('message','给主人的留言 · 可留空','',100,true)+
      '<button class="main">系好彩带，送回祝福</button></form>'+button('read-'+id,'返回年信','link')
  } else if (l.reply && view==='thanks') {
    identity(guest,'一朵梅花，一份心意')
    page.innerHTML='<h2>谢谢你，'+esc(l.reply.from)+'</h2><p class="intro">'+name+'会把你的祝福带回家。</p>'+
      button('home','送它回家，切回主人')+button('read-'+id,'重读年信','link')
    stage.show('gift',l.worn,false)
  } else go('card-'+id)
}
function render() {
  const version=++revision
  const [,view,id]=location.hash.match(/^#([a-z]+)(?:-(.+))?$/)||[]
  try {
    if (window.EveShow) {
      window.EveShow.route(view)
      if (view==='show') {
        identity('除夕 · 平安镇','金狮迎岁')
        page.innerHTML='<h2>金狮迎岁，衔福入门</h2><p>一声鼓响，看看金绣怎样取下檐前的年信。</p>'+button('new','写一封年信')+back
        stage.show('greet',Letters.state().letters.some(l=>l.reply),false,()=>{
          if (revision===version) {
            $('cue').textContent='接福啦'
            page.insertAdjacentHTML('beforeend',button('show','再看一次','alt'))
          }
        })
        return
      }
    }
    if (['card','play','read','give','thanks'].includes(view)) {
      visitor(Letters.get(id),view,version)
      return
    }
    const state=Letters.state()
    const gifts=state.letters.filter(l=>l.reply)
    if (!['name','write','preview','outbox','ribbons'].includes(view)) return home(state,gifts)
    identity('主人 · '+state.name,'',true)
    stage.show('idle',!!gifts.length,false)
    if (view==='name') {
      page.innerHTML='<h2>你想叫它什么？</h2><form id="rename">'+field('name','醒狮名字',state.name)+
        '<button class="main">就叫这个名字</button></form>'+back
    } else if (view==='outbox') {
      page.innerHTML='<h2>我的年信</h2><p class="small">仅本机可见。点选一封信，模拟这位亲友打开。</p><div class="list">'+
        (state.letters.map(l=>button('card-'+l.id,'<strong>给'+esc(l.to)+'</strong> · '+(l.reply?'已回礼':l.opened?'已读':'待拆')+
        '<small>'+esc(l.body.slice(0,32))+'…</small>','entry')).join('')||'第一封年信还在等你落笔。')+
        '</div>'+button('new','写一封年信')+back
    } else if (view==='ribbons') {
      page.innerHTML='<h2>梅开如意</h2><p class="small">同款彩带合佩，心意一份份收好。</p><div class="list">'+
        (gifts.map(l=>'<article class="entry"><strong>'+esc(l.reply.from)+'</strong> · 回赠给'+esc(l.name)+
        '<p>'+esc(l.reply.body||'送来一条梅开如意')+'</p></article>').join('')||'还没有收到彩带。')+'</div>'+back
      for(const l of gifts) if(!l.reply.seen) Letters.seen(l.id)
    } else if (!draft) go('home')
    else if(view==='write') compose()
    else {
      identity('主人 · 预览',state.name+'准备好啦')
      page.innerHTML=envelope(draft)+button('send','确认派出'+esc(state.name))+button('write','回去修改','link')
    }
  } catch(e) {
    identity('平安镇','')
    stage.show('idle',false,false)
    page.innerHTML='<h2>年信未能打开</h2><p>'+esc(e.message)+'</p>'+back
  }
}
page.onclick = e => {
  const btn=e.target.closest('[data-act]')
  if (!btn) return
  const act=btn.dataset.act
  try {
    if (act==='new') {
      template=0
      draft={to:'',from:Letters.state().letters[0]?.from||'',body:Letters.suggest()}
      go('write')
    } else if (act==='swap') {
      $('body').value=Letters.suggest($('to').value,++template)
      draft.edited=false
    } else if (act==='send') {
      if (!draft) return
      const letter=Letters.send({to:draft.to,from:draft.from,body:draft.body})
      btn.disabled=true
      draft=null
      location.replace('#card-'+letter.id)
    } else go(act)
  } catch(err) {report(err.message)}
}
page.onsubmit = e => {
  e.preventDefault()
  const form=e.target
  try {
    if(form.id==='write'){
      for(const key of ['to','from','body']) {
        draft[key]=$(key).value.trim()
        if(!draft[key]) throw new Error('请填好称呼、落款和祝福。')
      }
      go('preview')
    } else if(form.id==='rename'){
      Letters.rename($('name').value)
      go('home')
    } else if(form.id==='reply'){
      const l=Letters.reply(location.hash.slice(6),{from:$('sender').value,body:$('message').value})
      form.querySelector('button').disabled=true
      location.replace('#thanks-'+l.id)
    }
  } catch(err) {report(err.message)}
}
addEventListener('hashchange',render)
addEventListener('storage',e=>{
  if ((!location.hash || ['#home','#outbox'].includes(location.hash)) && e.key?.startsWith('pingan.eve.v54:')) render()
})
render()
