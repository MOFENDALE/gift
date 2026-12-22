'use strict'
const kits={
  A:['灯火平安镇','隔水望见灯火，一盏灯记一位归人。','夜靛 162C58 / 灯心 FDD08A / 漆红 A43224 / 桥石 68505B','折角漆牌 · 灯市门帖','用檐下的金线串起回灯，桥头灯火一点点亮起来。迎狮时开启门帖，回家后点灯重读。','行书灯印','红梅灯','album'],
  B:['东方珍藏绘卷','鹤过青山，把一年托付给一轴绢。','墨青 163E40 / 石绿 28736B / 绢本 FFF0CF / 印朱 AE3925','铜轴青绫 · 月桥印','近岸空出题跋，梅印落在卷边。解开金轴，信纸从封口展开。年册如一张盖过印的岁朝图。','仿刻宋字与桥印','梅花印','scroll'],
  C:['我的神兽小院','坐到窗前，金绣离你只有一只手的距离。','栗棕 69392E / 陶粉 BB6852 / 晴窗 FFF1D3 / 青绫 86BCAD','手缝布签 · 梅扣家书','小铃记下到访，垫角压着家信。摸头时耳尖松下来，收到的回话像一张缝在窗下的布签。','角与双耳藏进「安」','平安铃','letter']
}
const $=s=>document.querySelector(s)
const views={home:'我的神兽',write:'写年信',receive:'迎狮',read:'展信',reply:'回礼',return:'回家',album:'百福图',family:'合家送福'}
const widths={320:568,375:812,390:844,430:932}
const counts=[0,1,5,10,30,100]
let style=innerWidth<810?'A':'all',view='home'
const button=(k,title)=>'<button value="'+k+'">'+title+'</button>'
$('#styles').innerHTML=Object.entries({all:'三案',A:'A',B:'B',C:'C'}).map(([k,v])=>button(k,v)).join('')
$('#pages').innerHTML=Object.entries(views).map(([k,v])=>button(k,v)).join('')
$('#width').innerHTML=Object.entries(widths).map(([w,h])=>'<option value="'+w+'" '+(w==390?'selected':'')+'>'+w+' × '+h+'</option>').join('')
$('#number').innerHTML=counts.map(n=>'<option value="'+n+'" '+(n===1?'selected':'')+'>'+n+' 份</option>').join('')
function resize(){
  const w=Number($('#width').value),h=widths[w],row=$('#frames')
  const boxes=Array.from(row.querySelectorAll('article'))
  if(!boxes.length)return
  const n=innerWidth<810?1:boxes.length
  const floor=innerWidth<810 ? .7 : .53
  const free=innerHeight-row.offsetTop-95
  const scale=Math.min(1,(row.clientWidth-24*(n-1))/n/w,Math.max(floor,free/h))
  for(const b of boxes){
    b.style.width=w*scale+'px'
    b.querySelector('.phone').style.height=h*scale+'px'
    const f=b.querySelector('iframe')
    f.width=w; f.height=h; f.style.transform='scale('+scale+')'
    b.querySelector('small').textContent=Math.round(scale*100)+'%'
  }
}
function render(){
  const mode=['#guide','#editions'].includes(location.hash)?location.hash.slice(1):'compare'
  document.body.dataset.mode=mode
  document.querySelectorAll('nav a').forEach(el=>el.classList.toggle('current',el.hash==='#'+mode))
  $('#frames').innerHTML=''
  if(mode!=='compare')return
  for(const [selector,value] of [['#styles',style],['#pages',view]])
    document.querySelectorAll(selector+' button').forEach(el=>el.setAttribute('aria-pressed',el.value===value))
  $('#frames').innerHTML=(style==='all'?Object.keys(kits):[style]).map(k=>{
    const url='experience.html?style='+k+'&view='+view+'&count='+$('#number').value
    return '<article><div class="caption"><b>'+k+'　'+kits[k][0]+'</b><small></small><button class="full">全屏</button><a href="'+url+'" target="_blank" rel="noopener">单开 ↗</a></div><div class="phone"><iframe allow="fullscreen" title="'+kits[k][0]+'" src="'+url+'"></iframe></div></article>'
  }).join('')
  resize()
}
for(const k of ['styles','pages'])$('#'+k).onclick=e=>{
  if(!e.target.value)return
  if(k==='styles')style=e.target.value
  else view=e.target.value
  render()
}
$('#number').onchange=$('#reset').onclick=render
$('#width').onchange=resize
$('#frames').onclick=async e=>{
  if(!e.target.matches('.full'))return
  const box=e.target.closest('article')
  try{ await box.querySelector('iframe').requestFullscreen() }
  catch{box.querySelector('a').click()}
}
window.onresize=resize
window.onhashchange=render
document.body.insertAdjacentHTML('afterbegin',paints())
function large(url,title){return '<button data-large="'+url+'">'+title+' ↗</button>'}
$('#guide').innerHTML='<h1>一头金绣，三种相遇</h1><p>同一封除夕年信，从打开、回赠到珍藏。字标、器物与场景均为候选。</p><div class="series">'+Object.entries(kits).map(([k,[title,line,palette,kind,story,mark,gift,book]])=>
  '<section><div class="swatch '+k+'"><img src="marks/'+k+'.svg" alt="'+mark+'"></div><h2>'+k+'　'+title+'</h2><p>'+line+'</p><div class="palette">'+palette.split(' / ').map(p=>'<div><i style="background:#'+p.split(' ')[1]+'"></i>'+p.replace(' ','<br>#')+'</div>').join('')+'</div><h3>'+mark+'</h3><p>'+(k==='C'?'霞鹜文楷题签与手缝按钮':'思源宋体同系 Noto Serif SC 题签与按钮')+'，霞鹜文楷信笺。长称呼和落款可换行，其他字回落系统字体。</p><div class="tools">'+[k==='A'?'lamp':k==='B'?'plum':'bell',book,'back','close','ok','next'].map(symbol).join('')+'</div><h3>'+kind+'</h3><p>'+story+'</p><div class="openGift">'+invitationArt(k,['迎狮入门','启封迎福','开窗迎狮']['ABC'.indexOf(k)])+'</div><p>'+large(k+'/scene.webp','原尺寸空景')+'　'+large('marks/'+k+'.svg','字标')+'　<a href="experience.html?style='+k+'&view=reply">看彩带</a></p></section>').join('')+'</div><p>轻触或滑过狮头。点佩带查看原话，点'+['回灯','梅印','小铃'].join('、')+'可按组回看，首页和年册也能按名字或编号查找。完整演出可以静音、跳过或重看。回话在可关闭的私笺中打开，只给读过的那一份去掉「新」字。年册里看无名净图，轻点隐去操作后可以截图。</p><h2>看完三案，再做三次选择</h2><p>第一次打开，哪一屏想留在手机上？给重要的人拜年，你想送哪一封？过了一年，还想在哪一幅画里再读到亲友的话？</p>'
$('#editions').innerHTML='<h1>一人一狮，去时送年信，回时带心意</h1><p>三套实屏按相同顺序排版。点图看原尺寸，所有姓名和留言均为模拟。</p>'+['pages','counts','family'].map((n,i)=>'<h2>'+['从执笔到归家 · 六幕','从一处点缀到百份回忆 · 0 / 1 / 5 / 10 / 30 / 100','全家为妈妈送一幅迎春图 · 概念'][i]+'</h2><div class="series">'+Object.keys(kits).map(k=>{
  const url='proof/'+k+'-'+n+'.jpg'
  return '<section><button data-large="'+url+'"><img loading="lazy" src="'+url+'" alt="'+kits[k][0]+'"></button><a href="'+url+'" target="_blank">'+k+'　'+kits[k][0]+' · 原图 ↗</a></section>'
}).join('')+'</div>').join('')
document.onclick=e=>{
  const target=e.target.closest('[data-large]')
  if(!target)return
  $('#zoom img').src=target.dataset.large
  $('#zoom').showModal()
  $('#zoom').scrollTo(0,0)
}
render()
