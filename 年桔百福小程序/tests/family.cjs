const assert=require('node:assert/strict')
const {createCanvas,loadImage,GlobalFonts}=require('@napi-rs/canvas')
const fs=require('node:fs')
const path=require('node:path')
const root=path.resolve(__dirname,'..')
const compose=require(path.join(root,'app/family'))
const vm=require('node:vm')
const source=fs.readFileSync(path.resolve(root,'../平安镇美术/book/v74/ink.js'),'utf8')
const ink=vm.runInNewContext(source+';Ink')
function example(i){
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
  const boxes=compose(geometry,all.slice(0,n),design,1,1,scene)
  assert.equal(boxes.length,n)
  for(const [i,b] of boxes.entries()){
   assert(b.x>=0&&b.y>=0&&b.x+b.size<1000&&b.y+b.size<4000/3)
   for(const a of boxes.slice(0,i))assert(a.x+a.size<=b.x||b.x+b.size<=a.x||a.y+a.size<=b.y||b.y+b.size<=a.y,design+n)
  }
 }
 for(const design of ['A','B','C'])for(const n of [1,2,5,10,20,30,50,100,200]){
  const seen=[],pages=Math.ceil(n/25)
  for(let i=0;i<pages;i++){
   const group=all.slice(i*25,Math.min(n,(i+1)*25))
   const save=output&&(design==='C'||n===5)
   const boxes=compose(save||n===5?c:geometry,group,design,i+1,pages,scene)
   assert.equal(boxes.length,group.length)
   seen.push(...group.map(g=>g.id))
   if(save){
    fs.mkdirSync(output,{recursive:true})
    c.fillStyle=design==='B'?'#642212':'#ffedbd'
    c.font='bold 24px KaiTi,serif';c.textAlign='center'
    c.fillText('程序样字 · '+n+' 份 · 排版试样',768,1959)
    fs.writeFileSync(path.join(output,design+'-'+n+(i?'-p'+(i+1):'')+'.jpg'),canvas.toBuffer('image/jpeg',89))
   }
  }
  assert.deepEqual(seen,Array.from({length:n},(_,i)=>i))
 }
 console.log('A/B/C: 78 layouts, 27 series including 200 marks, pagination and bounding boxes OK')
}
run()
