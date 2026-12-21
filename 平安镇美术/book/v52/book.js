'use strict'
const $ = id => document.getElementById(id)
const all = selector => Array.from(document.querySelectorAll(selector))
const poses = {
  '01':'自然站立','02':'正面趴卧','03':'侧面站立','04':'回头看尾巴',
  '05':'弯身蓄势','06':'扑了个空','07':'侧卧依偎','08':'仰卧露腹'
}
const directions = [
  ['front','正面'],['reverse','左斜前'],['left','左正侧'],['rearL','左斜后'],
  ['back','正背面'],['rearR','右斜后'],['03','右正侧'],['01','右斜前']
]
const wear = ['01','02','07','08']
const shared = ['01','05','07']
const bare = key => 'off'+Number(key)
const names = {...Object.fromEntries(directions),...poses}
for (const key of wear) names[bare(key)] = poses[key]+' · 卸衣'
const items = Object.keys(names).sort((a,b)=>Number(b in poses)-Number(a in poses))
const picture = key => (shared.includes(key)?'../v51/':'')+'art/'+key+'.png'
const version = key => shared.includes(key)?'V5.1 沿用':'V5.2'
const title = key => (key in poses ? key+'　':'') + names[key]
const gallery = $('plates'), dialog = $('zoom'), big = $('big'), scrollBox = $('scroll')
let mode, current='01', focusAt=[.5,.5]

function mark(attr,value) {
  for (const btn of all(`[data-${attr}]`)) btn.setAttribute('aria-pressed',btn.dataset[attr]===String(value))
}
function size(ratio) {
  big.classList.toggle('fit',!ratio)
  big.style.width = ratio ? big.naturalWidth*ratio+'px' : ''
  mark('size',ratio)
  scrollBox.scrollTo(focusAt[0]*big.width-scrollBox.clientWidth/2,focusAt[1]*big.height-scrollBox.clientHeight/2)
}
for (const btn of all('[data-size]')) btn.onclick = () => {
  if (!big.classList.contains('fit')) {
    const r=big.getBoundingClientRect(), box=scrollBox.getBoundingClientRect()
    focusAt=[(box.x+scrollBox.clientWidth/2-r.x)/r.width,(box.y+scrollBox.clientHeight/2-r.y)/r.height]
  }
  size(+btn.dataset.size)
}
$('close').onclick=()=>dialog.close()
scrollBox.onpointerdown=e=>{
  if (e.pointerType!=='mouse'||e.button) return
  const x=e.clientX+scrollBox.scrollLeft, y=e.clientY+scrollBox.scrollTop
  scrollBox.setPointerCapture(e.pointerId)
  scrollBox.onpointermove=m=>scrollBox.scrollTo(x-m.clientX,y-m.clientY)
}
scrollBox.onlostpointercapture=()=>scrollBox.onpointermove=null

function plate(src,label,key='') {
  const el=document.createElement('figure')
  const name=key ? `<a href="#print-${key}" title="单看${names[key]}">${label}</a>` : `<span>${label}</span>`
  el.innerHTML=`<button class="crop" aria-label="放大${label}"><img src="${src}" alt="${label}"></button>
    <figcaption>${name}<a href="${src}" target="_blank" rel="noopener">原图 ↗</a></figcaption>`
  const img=el.querySelector('img')
  el.querySelector('button').onclick=e=>{
    if (!img.naturalWidth) return
    const r=img.getBoundingClientRect()
    focusAt=e.detail ? [(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height] : [.5,.5]
    $('caption').textContent=big.alt=label
    $('file').href=big.src=src
    dialog.showModal()
    size(1)
  }
  gallery.append(el)
}
function choose(key) {
  location.hash=mode+'-'+key
}
function move(by) {
  const list=mode==='wear'?wear:items
  choose(list[(list.indexOf(current)+by+list.length)%list.length])
}
$('which').onchange=e=>choose(e.target.value)
$('prev').onclick=()=>move(-1)
$('next').onclick=()=>move(1)
$('ref').onchange=render

function render() {
  if (dialog.open) dialog.close()
  const [,tab,key]=location.hash.match(/^#([a-z]+)(?:-(\w+))?$/)||[]
  const links=all('nav a')
  mode=links.some(a=>a.hash==='#'+tab)?tab:'poses'
  for (const a of links) {
    if (a.hash==='#'+mode) a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  }
  if (items.includes(key)) current=key
  if (mode==='wear'&&!wear.includes(current)) current=wear.find(k=>bare(k)===current)||'01'
  $('art').hidden=mode==='chase'
  $('film').hidden=!$('art').hidden
  gallery.replaceChildren()
  if (mode==='chase') { selectView(view);return }
  halt()
  gallery.className=mode
  $('tools').hidden=!['print','wear','phone','pair'].includes(mode)
  $('which').replaceChildren(...(mode==='wear'?wear:items).map(k=>new Option(title(k),k)))
  $('which').value=current
  $('reference').hidden=mode!=='pair'||shared.includes(current)
  $('actions').innerHTML=Object.entries({print:'单看',pair:'版本对照',phone:'手机宽'})
    .filter(([k])=>k!==mode).map(([k,label])=>`<a href="#${k}-${current}">${label}</a>`).join('')
  let hint='点画面看原尺寸，点题签单看。01、05、07 沿用 V5.1 原画。'
  if (mode==='poses') {
    for (const k in poses) plate(picture(k),title(k),k)
  } else if (mode==='turn') {
    for (const [k,label] of directions) plate(picture(k),label,k)
    hint='从正面向左绕行一周。右正侧与右斜前分别取自 03 和 01。'
  } else if (mode==='keys') {
    plate('turn.jpg','八向')
    plate('wear.jpg','穿脱')
    plate('keys.jpg','追尾关键姿')
    hint='点图板放大，拖动画面细看。'
  } else if (mode==='wear') {
    plate(picture(bare(current)),'卸下绣衣',bare(current))
    plate(picture(current),'穿上绣衣　'+version(current),current)
    hint='对照肘下、腹侧和后膝，看看衣摆落在哪里。'
  } else if (mode==='pair') {
    plate('../v50/art/'+current+'.png','V5.0　'+names[current])
    const ref=$('ref').value
    if (!$('reference').hidden&&ref) {
      gallery.classList.add('trio')
      plate(picture(ref),'V5.1 参照　'+title(ref))
    }
    plate(picture(current),version(current)+'　'+names[current])
    hint=shared.includes(current)?'本卷沿用这幅 V5.1 原画，两版同姿并看。':'V5.0 与本卷为同姿。可另选 V5.1 站姿、蓄势或侧卧作参照。'
  } else {
    plate(picture(current),version(current)+'　'+title(current))
    hint=mode==='phone'?'按 390 像素宽预览，窄屏随窗口缩小。':'点选细节看原尺寸，拖动查看相邻笔触。'
  }
  $('hint').textContent=hint
}
// One timeline per view. In split view the new clip sets the duration.
const videos=all('#reels video'), [old,latest]=videos, seek=$('seek')
const fps=30
let master=latest, active=[], view='new', speed=1, frame=0, running=false, tick=0
let scale=1, dx=0, dy=0
const label=f=>'F'+String(f).padStart(3,'0')
const mapped=(v,f)=>Math.min(v.count-1,Math.floor((f+.5)*v.count/master.count))
const position=()=>Math.min(master.count-1,Math.floor(master.currentTime*fps))
function display(f) {
  frame=f
  seek.value=f
  $('frame').textContent=label(f)
  $('time').textContent=`${(f/fps).toFixed(2)} / ${(master.count/fps).toFixed(2)} 秒`
  for (const v of active) {
    const shown=running ? Math.min(v.count-1,Math.floor(v.currentTime*fps)) : mapped(v,f)
    v.tag.textContent=label(shown)
  }
  $('stepBack').disabled=!f
  $('step').disabled=f===master.count-1
}
function halt() {
  cancelAnimationFrame(tick)
  running=false
  for (const v of active) v.pause()
  $('play').textContent='播放'
}
function freeze(f) {
  halt()
  display(Math.max(0,Math.min(master.count-1,f)))
  for (const v of active) if (v.readyState) seekTo(v)
}
function seekTo(v) {
  // Sample at frame centres, including when the previous version runs at 5/3 speed.
  v.currentTime=frame?(frame+.5)*v.count/master.count/fps:0
}
function fail(v) {
  halt()
  $('error').hidden=false
  $('error').textContent='无法播放 '+v.getAttribute('src')+'，请核对文件与片长。'
}
videos.forEach((v,i)=>{
  v.count=i?162:270
  v.tag=v.closest('figure').querySelector('span')
  v.onloadedmetadata=()=>{
    if (!active.includes(v)) return
    if (Math.round(v.duration*fps)!==v.count) fail(v)
    else seekTo(v)
  }
  v.onerror=()=>{if(active.includes(v))fail(v)}
})
function selectView(next) {
  halt()
  const target=next==='old'?old:latest
  const f=mapped(target,frame)
  master=target
  view=next
  active=view==='both'?videos:[master]
  mark('view',view)
  $('error').hidden=true
  $('reels').classList.toggle('both',view==='both')
  for (const v of videos) {
    const show=active.includes(v)
    const fig=v.closest('figure')
    fig.hidden=!show
    if (show&&!v.src) {
      v.preload='auto'
      v.src=fig.querySelector('a').href
    }
  }
  seek.max=master.count-1
  freeze(f)
  setRate()
  for (const v of active) if(v.error)fail(v)
  const note=view==='both' ? '按时长对齐，V4.9 以所选速度的 5/3 倍播放。进度条跟随 V5.2，两窗动作落点各有不同。'
    : '30 帧 / 秒，按 ← → 逐帧，空格播放或暂停。'
  $('sync').textContent=note+'放大后可拖动。'
}
function setRate() {
  for (const v of active) v.playbackRate=speed*v.count/master.count
}
function follow() {
  if (!master.seeking&&master.ended) { freeze(master.count-1);return }
  if (!master.seeking&&master.readyState>=2) {
    display(position())
    if (active.length===2&&!old.seeking&&!old.ended) {
      const t=master.currentTime*old.count/master.count
      if (Math.abs(old.currentTime-t)*fps>1.5) old.currentTime=t
    }
  }
  tick=requestAnimationFrame(follow)
}
function start(replay=false) {
  if (!$('error').hidden) return
  if (replay||frame===master.count-1) freeze(0)
  running=true
  $('play').textContent='暂停'
  const until=performance.now()+1500
  function launch() {
    if (performance.now()<until&&active.some(v=>v.seeking||v.readyState<3)) {
      tick=requestAnimationFrame(launch)
      return
    }
    setRate()
    for(const v of active) v.play().catch(e=>{
      if (running&&active.includes(v)&&e.name!=='AbortError') fail(v)
    })
    tick=requestAnimationFrame(follow)
  }
  tick=requestAnimationFrame(launch)
}
$('play').onclick=()=>running?freeze(master.seeking?frame:position()):start()
$('again').onclick=()=>start(true)
$('step').onclick=()=>freeze(frame+1)
$('stepBack').onclick=()=>freeze(frame-1)
seek.oninput=()=>freeze(seek.valueAsNumber)
for (const b of all('[data-view]')) b.onclick=()=>selectView(b.dataset.view)
for (const b of all('[data-rate]')) b.onclick=()=>{
  speed=+b.dataset.rate
  mark('rate',b.dataset.rate)
  setRate()
}
function pan(x,y) {
  const limit=t=>Math.min((scale-1)/2,Math.max((1-scale)/2,t))
  dx=limit(x);dy=limit(y)
  for (const v of videos) {
    v.parentElement.classList.toggle('pan',scale>1)
    v.style.transform=`translate(${100*dx}%,${100*dy}%) scale(${scale})`
  }
}
for (const b of all('[data-zoom]')) b.onclick=()=>{
  scale=+b.dataset.zoom
  mark('zoom',scale)
  pan(0,0)
}
for (const box of all('.screen')) {
  box.onpointerdown=e=>{
    if (scale===1||e.button) return
    box.setPointerCapture(e.pointerId)
    const x=dx, y=dy
    box.onpointermove=m=>pan(x+(m.clientX-e.clientX)/box.clientWidth,y+(m.clientY-e.clientY)/box.clientHeight)
  }
  box.onlostpointercapture=()=>box.onpointermove=null
}
document.onkeydown=e=>{
  if (dialog.open||e.ctrlKey||e.metaKey||e.altKey||e.target.matches('select')) return
  if (e.key===' '&&mode==='chase'&&!e.target.matches('button,a')) {
    e.preventDefault()
    $('play').click()
  }
  if (!['ArrowLeft','ArrowRight'].includes(e.key)) return
  const by=e.key==='ArrowLeft'?-1:1
  if (mode==='chase') {
    e.preventDefault()
    freeze(frame+by)
  } else if (!$('tools').hidden) move(by)
}
window.onhashchange=()=>{
  render()
  window.scrollTo(0,0)
}
render()
