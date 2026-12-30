const assert=require('node:assert/strict')
const {createCanvas,loadImage,GlobalFonts}=require('@napi-rs/canvas')
const fs=require('node:fs')
const path=require('node:path')
const root=path.resolve(__dirname,'..')
const compose=require(path.join(root,'app/family'))
const vm=require('node:vm')
const source=fs.readFileSync(path.resolve(root,'../平安镇美术/book/v74/ink.js'),'utf8')
const ink=vm.runInNewContext(source+';Ink')
const studies=require('./studies.cjs')
function example(i){
 if(i>=1&&i<=3)return {id:i,strokes:studies[i-1].map(line=>{
  const points=[]
  for(let k=0;k<line.length;k+=2)points.push([line[k],line[k+1],Math.round(11+25*Math.sin((k+1)/line.length*Math.PI))])
  return points
 })}
 const strokes=ink.sample(i).strokes.map((line,j)=>{
  const points=[]
  for(let k=0;k<line.length;k+=3)points.push([line[k],line[k+1],Math.round(19+12*Math.sin(k/line.length*Math.PI)+4*Math.cos(i+j+k/23))])
  return points
 })
 return {id:i,strokes}
}
async function run(){
 const scene=await loadImage(path.join(root,'app/tree.jpg'))
 const canvas=createCanvas(1536,2048),c=canvas.getContext('2d')
 const output=process.env.FAMILY_PROOFS
 const font='C:/Windows/Fonts/simkai.ttf'
 if(fs.existsSync(font))GlobalFonts.registerFromPath(font,'KaiTi')
 const all=Array.from({length:200},(_,i)=>example(i))
 // 只验证画框时省去实际栅格化。下方保存画稿时再使用高清软件画布。
 const geometry=new Proxy({createLinearGradient:()=>({addColorStop(){}})},{get:(target,key)=>target[key]||(()=>{})})
 for(const design of ['A','B','C'])for(let n=0;n<=25;n++){
  const group=all.slice(0,n).map(g=>({...g,from:'不显示',text:'不显示'}))
  geometry.fillText=s=>assert(!s.includes('不显示'))
  const boxes=compose(geometry,group,design,1,1,scene)
  assert.equal(boxes.length,n)
  const signed=compose(geometry,group.map(g=>({...g,signature:'十二个字的试样署名很长很长'})),design,1,1,scene)
  for(const [i,b] of boxes.entries()){
   assert(!b.signature)
   const t=signed[i].signature
   assert(t.x>=b.x&&t.y>=b.y&&t.x+t.width<=b.x+b.size+.001&&t.y+t.height<=b.y+b.size+.001)
   assert(b.x>=0&&b.y>=0&&b.x+b.size<1000&&b.y+b.size<4000/3)
   for(const a of boxes.slice(0,i))assert(a.x+a.size<=b.x||b.x+b.size<=a.x||a.y+a.size<=b.y||b.y+b.size<=a.y,design+n)
  }
 }
 for(const design of ['A','B','C'])for(const n of [1,2,3,4,5,6,7,8,9,10,20,30,50,100,200]){
  const seen=[],pages=Math.ceil(n/25)
  for(let i=0;i<pages;i++){
   const group=all.slice(i*25,Math.min(n,(i+1)*25))
   const save=output&&(design==='C'&&n<=10||n===5)
   if(n===5)group.forEach((g,j)=>{group[j]={...g,signature:['小宝','爷爷','妈妈','爸爸','奶奶'][j]}})
   const boxes=compose(save||n===5?c:geometry,group,design,i+1,pages,scene)
   assert.equal(boxes.length,group.length)
   seen.push(...group.map(g=>g.id))
   if(save){
    fs.mkdirSync(output,{recursive:true})
    const proof=(suffix,caption)=>{
     c.fillStyle=design==='B'?'#642212':'#ffedbd'
     c.font='bold 24px KaiTi,serif';c.textAlign='center'
     c.fillText('试样 · '+n+' 份 · '+caption,768,1959)
     fs.writeFileSync(path.join(output,design+'-'+n+suffix+'.jpg'),canvas.toBuffer('image/jpeg',92))
    }
    proof('',n===5?'临写与署名示例':'排版示例')
    if(n===5&&design==='C'){
     compose(c,all.slice(0,5),design,1,1,scene)
     proof('-plain','不题名')
    }
   }
  }
  assert.deepEqual(seen,Array.from({length:n},(_,i)=>i))
 }
 if(output){
  const sheet=createCanvas(1044,1856),ctx=sheet.getContext('2d')
  ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high'
  for(const [i,key] of ['A-5','B-5','C-5','C-1','C-2','C-3','C-4','C-6','C-7','C-8','C-9','C-10'].entries()){
   ctx.drawImage(await loadImage(path.join(output,key+'.jpg')),i%3*348,Math.floor(i/3)*464,348,464)
  }
  fs.writeFileSync(path.join(output,'check.jpg'),sheet.toBuffer('image/jpeg',91))
 }
 if(process.argv.includes('--bench')){
  const {execFileSync}=require('node:child_process')
  const before=execFileSync('git',['show','4b4fe4a:年桔百福小程序/app/family.js'],{cwd:root,encoding:'utf8'})
  const after=fs.readFileSync(path.join(root,'app/family.js'),'utf8')
  const group=Array.from({length:25},()=>({strokes:[Array.from({length:291},(_,i)=>[40+3*i,500,19])]}))
  for(const [version,src] of Object.entries({before,after})){
   const draw=vm.runInNewContext(src+';module.exports',{module:{},require:()=>require('../app/paint'),Math})
   const sheet=createCanvas(1536,2048),ctx=sheet.getContext('2d')
   for(let i=0;i<3;i++){
    const t=performance.now()
    draw(ctx,group,'C',8,8)
    const elapsed=performance.now()-t
    sheet.toBuffer('image/png')
    console.log(version,'draw ms',Math.round(elapsed),'including PNG ms',Math.round(performance.now()-t))
   }
  }
 }
 console.log('A/B/C: 78 layouts with/without signatures, 45 series including 200 marks, pagination and bounding boxes OK')
}
run()
