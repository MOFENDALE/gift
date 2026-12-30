// 两版实际页面的挂签与落位函数，固定相机和时间步。仅渲染树冠局部，不作为设备帧率。
const {execFileSync}=require('node:child_process')
const {readFileSync}=require('node:fs')
const vm=require('node:vm')
const {createCanvas,loadImage}=require('@napi-rs/canvas')
const sharp=require('sharp')
const path=require('node:path')
const root=path.resolve(__dirname,'..')
const spots=require('../app/spots')
function page(old){
 const source=f=>old?execFileSync('git',['show','4b4fe4a:年桔百福小程序/app/'+f+'.js'],{cwd:root,encoding:'utf8'}):readFileSync(path.join(root,'app',f+'.js'),'utf8')
 const brush={module:{}}
 vm.runInNewContext(source('paint'),brush)
 const ctx=createCanvas(750,1333).getContext('2d')
 let p,clock=0,tick
 vm.runInNewContext(source('pages/yard'),{
  Page:v=>p=v,Date:{now:()=>clock},setTimeout:f=>{tick=f},clearTimeout:()=>{tick=null},
  require:k=>k==='../paint'?brush.module.exports:k==='../spots'?spots:{online:false},wx:{createOffscreenCanvas:({width,height})=>createCanvas(width,height)}
 })
 p.ctx=ctx;p.tiles=new Map()
 p.gifts=[0,1].map((slot,i)=>({slot,frame:i?0:1,preset:true}))
 p.render()
 return time=>{
  clock=time
  if(time===0)p.swing(p.gifts[0])
  else if(tick)tick()
  return ctx.canvas
 }
}
async function compare(){
 const pages=[page(true),page(false)],w=720,h=320,frames=53
 const scene=await loadImage(path.join(root,'app/tree.jpg'))
 const out=createCanvas(w,h),c=out.getContext('2d'),raw=[]
 for(let i=0;i<frames;i++){
  for(let j=0;j<2;j++){
   c.save();c.beginPath();c.rect(j*360,0,360,h);c.clip()
   c.translate(j*360,-60)
   c.drawImage(scene,0,0,360,640)
   c.drawImage(pages[j](i*33),0,0,360,640)
   c.fillStyle='#421a0add';c.fillRect(0,60,360,32)
   c.fillStyle='#fff3d5';c.font='18px serif';c.fillText(j?'V8.2':'V8.1',14,83);c.restore()
  }
  raw.push(Buffer.from(c.getImageData(0,0,w,h).data))
 }
 const file=path.join(root,'evidence','swing82.webp')
 await sharp(Buffer.concat(raw),{raw:{width:w,height:h*frames,channels:4,pageHeight:h}}).webp({quality:89,delay:33,loop:0}).toFile(file)
 const info=await sharp(file,{animated:true}).metadata()
 if(info.pages<2)throw Error('missing frames')
 console.log(info.pages,'animated frames',info.width,info.pageHeight)
}
compare()
