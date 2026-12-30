// 三件馆藏福字的视觉临写。没有原作者笔序与采样数据，速度仅用于回放测试。
const assert=require('node:assert/strict')
const {createCanvas}=require('@napi-rs/canvas')
const {writeFileSync}=require('node:fs')
const paint=require('../app/paint')
let page
global.Page=p=>page=p
global.wx={hideShareMenu(){}}
global.getApp=()=>({})
require('../app/pages/write')
page.setData=o=>Object.assign(page.data,o)
const paper=createCanvas(1000,1000)
page.ctx=paper.getContext('2d')
page.width=1000
page.rect={left:24,top:92}
page.onLoad({invite:'test'})
const samples=require('./studies.cjs')
const sheet=createCanvas(1230,1110),c=sheet.getContext('2d')
c.fillStyle='#fcf2dc';c.fillRect(0,0,1230,1110)
let tm=0
const point=(x,y)=>({identifier:3,x,y})
const event=(x,y,dt=10)=>({timeStamp:tm+=dt,touches:[point(x,y)]})
for(const [index,lines] of samples.entries()){
 page.clear()
 if(index)page.color()
 for(const line of lines){
  page.start(event(...line.slice(0,2)))
  for(let i=2;i<line.length;i+=2){
   const dx=line[i]-line[i-2],dy=line[i+1]-line[i-1]
   const n=Math.ceil(Math.hypot(dx,dy)/24)
   for(let j=1;j<=n;j++)page.move(event(line[i-2]+dx*j/n,line[i-1]+dy*j/n,11+index*7))
  }
  page.end({changedTouches:[point(...line.slice(-2))]})
 }
 const g=page.gift()
 assert.equal(g.strokes.length,lines.length)
 const x=index*400+35
 c.drawImage(paper,x,40,360,360)
 c.fillStyle='#633220';c.font='26px "Microsoft YaHei"';c.textAlign='center'
 c.fillText(['斜挑 · 临康熙福','圆转 · 临雍正福','纵势 · 临乾隆福'][index],x+180,455)
 paint.charm(c,{...g,frame:index},x+180,495,325)
 for(const line of g.strokes)for(const [x,y,r] of line)assert(r>=1&&r<=40&&x>=40&&x<=960&&y>=40&&y<=960)
 const copy=createCanvas(2000,2000),ctx=copy.getContext('2d')
 paint.draw(ctx,JSON.parse(JSON.stringify(g)),0,0,2000)
 for(const line of g.strokes)for(const [x,y] of line)assert(ctx.getImageData(x*2,y*2,1,1).data[3]>0)
}
c.fillStyle='#733022';c.fillText('三种临写试样   ·   非用户来信',615,1070)
if(process.argv[2])writeFileSync(process.argv[2],sheet.toBuffer('image/png'))
page.clear();page.start(event(500,540))
page.move({touches:[{identifier:2,x:700,y:600}]})
assert.equal(page.line.length,1)
page.move(event(1100,550));page.move(event(860,410))
assert.equal(page.line,null);assert.equal(page.strokes[0].length,2)
assert.equal(page.strokes[0][1][0],960)
page.start({touches:[{identifier:3,clientX:74,clientY:152}]})
assert.deepEqual(page.line[0].slice(0,2),[50,60])
page.end({type:'touchcancel',changedTouches:[]});assert.equal(page.line,null)
page.clear();page.clear();page.undo();assert.equal(page.strokes.length,2)
const original=structuredClone(page.strokes)
page.clear();page.start(event(280,310));page.undo();page.undo()
assert.deepEqual(page.strokes,original,'移除误触后仍能恢复重写前的原稿')
page.preset();page.start(event(-10,120));assert(page.readyFu)
page.clear();page.undo();assert(page.readyFu)
page.undo();assert.deepEqual(page.strokes,original)
page.guide();page.color();page.guide();page.color()
assert.deepEqual(page.gift().strokes,original)
page.clear()
page.start(event(100,200));page.move(event(300,200))
page.onHide();page.move(event(700,500))
page.createSelectorQuery=()=>({select(){return this},boundingClientRect(cb){cb(page.rect);return this},exec(){}})
page.onShow()
assert.equal(page.strokes[0].length,2)
page.start(event(400,400));page.move(event(500,400));page.move(event(500,500))
const bend=page.line[1][2]
page.start(event(400,400));page.move(event(500,400));page.move(event(600,400))
assert(page.line[1][2]<bend,'等速折角略厚于直线')
page.start(event(400,400));page.move(event(500,400,55));page.move(event(600,400,55))
assert(page.line[1][2]>page.strokes.at(-2)[1][2],'慢行略厚于快行')
page.clear();page.start(event(100,160))
const times=[]
for(let i=1;i<=800;i++){
 const now=performance.now()
 page.move(event(100+i,160+i%150,2))
 times.push(performance.now()-now)
}
page.end({changedTouches:[point(930,620)]})
assert.equal(page.strokes[0].length,802)
assert(page.strokes[0].at(-1)[2]<page.strokes[0].at(-2)[2])
console.log('3 studies, 2x replay, edge, multitouch, cancellation, undo, 802 points OK. Node move p95 ms',times.sort((a,b)=>a-b)[759])
