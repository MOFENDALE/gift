const $ = s => document.querySelector(s)
const names = {44:'V4.4　纯红原版',45:'V4.5　乳白层绒',A:'A　朱红软绒',B:'B　金绣同源',C:'C　天生瑞纹',D:'D　暖杏幼兽'}
const designs = ['A','B','C','D']
const poses = {
  rest:['穿绣被 · 趴卧',[853,1360],[579,1350],[860,1260]],
  stand:['穿绣被 · 站立',[902,1250],[749,1220],[888,1170]],
  side:['侧面趴卧',[859,1304],[676,1297]],
  up:['仰卧',[818,849],[767,1060]]
}
const details = ['全身','腹部','后腿','绣被下缘']
const src = (p,k) => 'art/'+p+'-'+k+'.png'
const pair = $('#pair')
let pose = 'rest', focusId = 0, zoom = 1, x = .5, y = .5
const choices = ['A','C']
const panels = choices.map((key,i) => {
  const panel=document.createElement('figure')
  panel.innerHTML=`<figcaption><select aria-label="第${i+1}幅腹色"></select>
    <a target="_blank" rel="noopener">高清原图 ↗</a></figcaption>
    <div class="frame" tabindex="0" aria-label="放大后可拖动或用方向键移动两幅画"><img draggable="false" width="2160" height="1620"></div>`
  pair.append(panel)
  const select=panel.querySelector('select')
  const img=panel.querySelector('img')
  const frame=panel.querySelector('.frame')
  select.onchange=()=>{choices[i]=select.value; refresh()}
  let drag
  frame.onpointerdown=e=>{
    if(zoom===1 || !e.isPrimary)return
    drag=[e.clientX,e.clientY,x,y]
    frame.setPointerCapture(e.pointerId)
  }
  frame.onlostpointercapture=()=>{drag=null}
  frame.onpointermove=e=>{
    if(!drag || !e.isPrimary)return
    x=drag[2]-(e.clientX-drag[0])/frame.clientWidth/zoom
    y=drag[3]-(e.clientY-drag[1])/frame.clientHeight/zoom
    focusId=-1
    position()
  }
  frame.onkeydown=e=>{
    const d={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key]
    if(!d || zoom===1)return
    e.preventDefault()
    x+=d[0]*.06/zoom
    y+=d[1]*.06/zoom
    focusId=-1
    position()
  }
  return {select,img,link:panel.querySelector('a')}
})
function position(){
  const edge=.5/zoom
  const clamp=t=>Math.max(edge,Math.min(1-edge,t))
  x=clamp(x)
  y=clamp(y)
  pair.classList.toggle('zoom',zoom>1)
  panels.forEach(({img})=>{
    img.style.transform=`translate(${50-100*x*zoom}%,${50-100*y*zoom}%) scale(${zoom})`
  })
  document.querySelectorAll('#focus button').forEach((b,i)=>b.setAttribute('aria-pressed',i===focusId))
  document.querySelectorAll('[data-z]').forEach(b=>b.setAttribute('aria-pressed',zoom===+b.dataset.z))
}
function focusOn(i){
  focusId=i
  zoom=i?4:1
  const point=i?poses[pose][i]:[1080,810]
  x=point[0]/2160
  y=point[1]/1620
  position()
}
function refresh(){
  const keys=pose==='rest'?Object.keys(names):designs
  panels.forEach(({select,img,link},i)=>{
    const k=choices[i]
    if(select.length!==keys.length)select.replaceChildren(...keys.map(id=>new Option(names[id],id)))
    select.value=k
    img.alt=names[k]+' · '+poses[pose][0]
    link.href=src(pose,k)
    if(img.src!==link.href)img.src=link.href
  })
  $('#hint').textContent=(pair.classList.contains('phone')?'每幅宽 '+panels[0].img.clientWidth+' CSS 像素。':'')+
    (pose==='rest'?'可在图上方切换两版旧稿及四个候选。':'仅趴卧穿戴图提供两版历史对照。')+'放大后拖动任一幅，两幅同步。'
}
for(const [p,[title]] of Object.entries(poses)){
  const b=document.createElement('button')
  b.textContent=title
  b.dataset.pose=p
  b.setAttribute('aria-pressed',p===pose)
  b.onclick=()=>{
    pose=p
    if(p!=='rest')choices.forEach((k,i)=>{
      if(!designs.includes(k))choices[i]=designs.find(d=>!choices.includes(d))
    })
    document.querySelectorAll('[data-pose]').forEach(el=>el.setAttribute('aria-pressed',el===b))
    $('#focus').lastChild.hidden=poses[p].length<4
    refresh()
    focusOn(focusId>=poses[p].length?1:Math.max(focusId,0))
  }
  $('#poses').append(b)
}
details.forEach((label,i)=>{
  const b=document.createElement('button')
  b.textContent=label
  b.onclick=()=>focusOn(i)
  $('#focus').append(b)
})
document.querySelectorAll('[data-z]').forEach(b=>b.onclick=()=>{
  if(zoom===1)focusOn(1)
  zoom=+b.dataset.z
  position()
})
$('#phone').onclick=()=>{
  $('#phone').setAttribute('aria-pressed',pair.classList.toggle('phone'))
  focusOn(0)
  refresh()
}
window.onresize=()=>{if(pair.classList.contains('phone'))refresh()}
for(const k of designs){
  const title=document.createElement('h3')
  title.textContent=names[k]
  const pages=document.createElement('div')
  pages.className='pages'
  for(const [p,[label]] of Object.entries(poses)){
    const a=document.createElement('a')
    a.href=src(p,k)
    a.target='_blank'
    a.rel='noopener'
    a.innerHTML=`<img loading="lazy" width="2160" height="1620" src="${a.href}" alt="${names[k]} · ${label}">${label}`
    pages.append(a)
  }
  $('#plates').append(title,pages)
}
refresh()
focusOn(0)
