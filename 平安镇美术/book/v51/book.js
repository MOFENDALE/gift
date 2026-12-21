const $ = id => document.getElementById(id)
const poses = [
  ['05','弯身蓄势','眼睛先追上尾尖，前掌已经按住地面。看两腕下的绒边、趾缝和回卷的尾焰。',832,
    [[486,335,176],[490,253,169],[508,443,174],[621,548,212],[280,557,319],[292,352,168]]],
  ['01','自然站立','抬头看你，四只爪子稳稳着地。看白眉下的睫根、耳钱反光和披面上翻过来的金边。',864,
    [[429,318,166],[411,241,213],[586,469,248],[498,745,173],[134,451,212],[244,568,214]]],
  ['07','侧卧依偎','脸颊贴着腕绒，抬着眼睛等你。看弯下来的后腿、压扁的小爪和云纹下的褶影。',816,
    [[581,444,144],[578,366,166],[617,535,174],[482,555,189],[157,551,276],[283,373,236]]]
]
const parts = ['眼睛','眉睫','嘴与须','爪掌','尾巴','金绣']
const palette = [
  ['朱红短绒','从耳尖到尾焰，跟着毛束转向。高光只落在几束迎光的尖部。','821113 AA2923 DE5A3D E46241 ED7A50'],
  ['绛红绣面','大片亮面让给丝绸，褶底压暗，肩背与腰侧的裁片互相覆压。','420B0C 811B18 B92B1D DC4024 DE492B'],
  ['云纹金线','卷云顺着衣片走，转入下摆就减亮，留出红底。','9B431B CD8120 E2A247 FFC659 FFE087'],
  ['鎏金与镜座','硬边短反光，镜心更亮。耳钱转到侧面时只留一截亮弧。','962312 D89330 FACF72 FFE087 FFF3B9'],
  ['眉须与腕绒','奶白里分出桃色背光，睫根藏在眉下，腕绒向趾背投影。','D58D65 EBBD97 F7D3B6 FEF8E2 FEFAEE'],
  ['轮廓与虹膜','外缘用深棕，内侧收笔转细。瞳底留暖色反光，主光点分大小。','2E0C0D 470A0B 821113 C83C14 FDD049']
]
let current = 0, part = 0, mode = 'print'
function group(id, labels, change) {
  labels.forEach((label,i) => {
    const el = document.createElement('button')
    el.innerHTML = label
    el.onclick = () => { change(i); render() }
    $(id).append(el)
  })
}
group('thumbs', poses.map(([n,t]) => `<img src="art/${n}.png" alt="${n} ${t}">`),i=>current=i)
group('parts', parts, i=>part=i)
$('swatches').innerHTML = palette.map(([label,note,codes])=>
  `<article><h3>${label}</h3><div>${codes.split(' ').map(c=>`<span><i style="--c:#${c}"></i>#${c}</span>`).join('')}</div><p>${note}</p></article>`).join('')

const viewer = $('zoom'), big = $('big'), scroller = $('scroll')
let focus = [0.5,0.5]
function size(ratio) {
  big.classList.toggle('fit', !ratio)
  big.style.width = ratio ? big.naturalWidth*ratio+'px' : ''
  for (const id of ['fit','px','twice']) $(id).setAttribute('aria-pressed', id===['fit','px','twice'][ratio])
  scroller.scrollTo(focus[0]*big.width-scroller.clientWidth/2,focus[1]*big.height-scroller.clientHeight/2)
}
$('fit').onclick=()=>size(0)
$('px').onclick=()=>size(1)
$('twice').onclick=()=>size(2)
$('close').onclick=()=>viewer.close()
scroller.onpointerdown=e=>{
  if(e.pointerType!=='mouse') return
  scroller.setPointerCapture(e.pointerId)
  const x=e.clientX+scroller.scrollLeft, y=e.clientY+scroller.scrollTop
  scroller.onpointermove=m=>scroller.scrollTo(x-m.clientX,y-m.clientY)
}
scroller.onlostpointercapture=()=>scroller.onpointermove=null

function plate(i,label,kind='new') {
  const [n,t,,s,boxes]=poses[i]
  const wall=kind==='wall', old=kind==='old', detail=mode==='detail'
  const src=(old?'../v50/art/':'art/')+n+(wall?'-wall':'')+'.png'
  const el=document.createElement('figure')
  if(wall) el.className='lock'
  el.innerHTML=`<button class="crop" aria-label="放大${label} ${t}"><img alt="${label} ${t}" src="${src}"></button>
    <figcaption>${label}<a href="${src}" target="_blank" rel="noopener">原图 ↗</a></figcaption>`
  const img=el.querySelector('img')
  const [x,y,w]=detail ? boxes[part] : [s/2,s/2,s]
  const left=Math.max(0,Math.min(s-w,x-w/2)),top=Math.max(0,Math.min(s-w,y-w/2))
  Object.assign(img.style,{width:s*100/w+'%',left:-left*100/w+'%',top:-top*100/w+'%'})
  el.querySelector('button').onclick=async e=>{
    const r=img.getBoundingClientRect()
    focus=e.detail && !detail ? [(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height] : [x/s,y/s]
    $('caption').textContent=label
    big.alt=img.alt
    big.src=src
    await big.decode()
    viewer.showModal()
    size(1)
  }
  $('plates').append(el)
}
function render() {
  const links=Array.from(document.querySelectorAll('nav a'))
  mode=links.find(a=>a.hash===location.hash)?.hash.slice(1)||'print'
  for(const link of links) {
    if(link.hash==='#'+mode) link.setAttribute('aria-current','page')
    else link.removeAttribute('aria-current')
  }
  $('colors').hidden=mode!=='palette'
  $('work').hidden=mode==='palette'
  if(mode==='palette')return
  $('work').className=mode
  $('parts').hidden=mode!=='detail'
  for(const [id,k] of [['thumbs',current],['parts',part]]) {
    Array.from($(id).children).forEach((btn,j)=>btn.setAttribute('aria-pressed',j===k))
  }
  const [n,t,text]=poses[current]
  $('name').textContent=n+'　'+t
  $('copy').textContent=text
  $('png').href='art/'+n+'.png'
  $('plates').replaceChildren()
  if(mode==='three') poses.forEach(([num,title],i)=>plate(i,num+' '+title))
  else if(mode==='phone') {
    plate(current,'方图 · 手机宽度')
    plate(current,'壁纸 · 1440 × 3120','wall')
  } else if(mode==='print') plate(current,'V5.1　/　'+n)
  else {
    plate(current,'V5.0　原版','old')
    plate(current,'V5.1　精修')
  }
  $('hint').textContent=({
    three:'三幅使用相同比例的完整画纸。点图可看原尺寸。',
    pair:'两幅使用同一底稿和画幅。点选画面可从该处放大。',
    phone:'方图按 390 像素宽预览，窄屏自适应。壁纸文件不含时钟。点原图后右键或长按保存。',
    detail:'两窗取自同一位置。点图看原尺寸，拖动查看邻近笔触。'
  })[mode]||'点图放大。打开原图后，右键或长按图片保存。'
}
window.onhashchange=render
render()
