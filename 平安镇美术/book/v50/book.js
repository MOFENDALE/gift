const $ = id => document.getElementById(id)
const master = '../v41/art/C.png'
const groups = Object.keys(volumes)
let group, index, mode, focus
const img = src => src.includes('/') ? src : 'art/' + src + '.png'
function button(parent, name, click, on) {
  const el = document.createElement('button')
  el.textContent = name
  el.onclick = click
  el.setAttribute('aria-pressed', on)
  parent.append(el)
  return el
}
function layout() {
  const [g, i] = location.hash.slice(1).split('-')
  group = groups.includes(g) ? g : 'poses'
  const { rows, pair } = volumes[group]
  index = rows[Number(i)-1] ? Number(i)-1 : 0
  mode = pair ? 'pair' : 'one'
  draw()
}
function go(g) {
  if(location.hash === '#' + g + '-1') layout()
  else location.hash = g + '-1'
}
function move(d) {
  const count = volumes[group].rows.length
  index = (index+d+count)%count
  history.replaceState(null, '', '#' + group + '-' + (index+1))
  if(mode === 'all') mode = 'one'
  draw()
}
function plate(source, label, center) {
  const figure = document.createElement('figure')
  const pic = new Image()
  const link = document.createElement('a')
  const cap = document.createElement('figcaption')
  cap.textContent = label
  link.href = pic.src = img(source)
  link.textContent = '原图 ↗'
  link.target = '_blank'
  pic.alt = label
  pic.onload = () => {
    const kind=img(source).startsWith('art/')?'超分校样 · ':''
    link.textContent = kind + pic.naturalWidth + ' px ↗'
  }
  const b = button(figure,'',()=>inspect(source,center,label), false)
  b.removeAttribute('aria-pressed')
  b.append(pic)
  cap.append(link)
  figure.append(cap)
  $('viewer').append(figure)
}
function draw(){
  const {rows,name,pair} = volumes[group]
  const [src,label,note,other,center] = rows[index]
  for (const id of ['groups','viewer','strip','modes']) $(id).replaceChildren()
  $('folio').textContent = 'V5.0　 /　' + name + '　' + String(index+1).padStart(2,'0') + ' / ' + rows.length
  $('title').textContent = label
  $('caption').textContent = note
  groups.forEach(g=>button($('groups'),volumes[g].name,()=>go(g),group===g))
  const modes={one:'单幅',pair:pair || '对母版',phone:'手机宽',all:'整组'}
  if(group==='poses') modes.wall='竖屏壁纸'
  if(group==='master') delete modes.pair
  if(rows.length===1) delete modes.all
  for(const [m,t] of Object.entries(modes))button($('modes'),t,()=>{mode=m;draw()},mode===m)
  $('viewer').className=mode==='all'?'grid':mode
  const file=mode==='wall'?'wall/'+src+'.png':src
  if(mode==='all') rows.forEach(([path,title])=>plate(path,title))
  else if(mode==='wall') plate(file,'壁纸 · '+label)
  else {
    if(mode==='pair')plate(other||master,volumes[group].left || 'V4.1 · C 母版')
    plate(src,mode==='phone'?'手机预览 · 最宽 390 CSS px':label,center)
  }
  rows.forEach(([path,title],j)=>{
    const el=button($('strip'),'',()=>move(j-index),j===index)
    const small=new Image()
    small.alt=el.title=title
    small.src=img(path)
    el.append(small)
  })
  $('zoom').onclick=()=>inspect(file, center)
}
const dialog=document.querySelector('dialog'), full=$('full'), scrollbox=$('scroll')
function zoom(k) {
  full.className=k ? '' : 'fit'
  full.style.width=k ? full.naturalWidth*k+'px' : ''
  requestAnimationFrame(()=>{
    scrollbox.scrollLeft=full.width*focus[0]-scrollbox.clientWidth/2
    scrollbox.scrollTop=full.height*focus[1]-scrollbox.clientHeight/2
  })
}
async function inspect(src, point=[.5,.5], label=$('title').textContent){
  focus=point
  $('file').href=full.src=img(src)
  full.alt=label
  await full.decode()
  dialog.showModal()
  zoom(1)
}
let drag
scrollbox.onpointerdown=e=>{
  if(e.pointerType==='touch')return
  scrollbox.setPointerCapture(e.pointerId)
  drag=[scrollbox.scrollLeft+e.clientX,scrollbox.scrollTop+e.clientY]
}
scrollbox.onpointermove=e=>{
  if(drag)scrollbox.scrollTo(drag[0]-e.clientX,drag[1]-e.clientY)
}
scrollbox.onlostpointercapture=()=>{drag=null}
document.querySelectorAll('[data-scale]').forEach(el=>el.onclick=()=>zoom(Number(el.dataset.scale)))
$('close').onclick=()=>dialog.close()
$('prev').onclick=()=>move(-1)
$('next').onclick=()=>move(1)
window.onkeydown=e=>{
  if(dialog.open)return
  if(e.key==='ArrowLeft')move(-1)
  if(e.key==='ArrowRight')move(1)
}
window.onhashchange=layout
layout()
