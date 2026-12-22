// node pack.cjs <新的库外目录> [turn]
const fs = require('node:fs')
const path = require('node:path')
const {spawnSync} = require('node:child_process')
const assert = require('node:assert/strict')
const sharp = require('sharp')
const {Path2D,createCanvas} = require('@napi-rs/canvas')
sharp.concurrency(1)
sharp.cache(false)
const [, , destination, direction] = process.argv
assert(destination && !fs.existsSync(destination), '请指定新的库外目录')
const out = path.resolve(destination)
const root = path.resolve(__dirname,'..')
const repo = path.resolve(root,'../../..')
assert(!out.toLowerCase().startsWith(repo.toLowerCase() + path.sep))
const app = path.join(out,'app')
const artwork = key => path.join(app,'assets',key+'.png')
const w = 352, h = 256, clips = {}
global.window = {}
global.Path2D = Path2D
require('../../v54/tracks.js')
require('../../v56/show.js')
require('../ribbons.js')

// Slots 0/1 are full streamers. Slot 2 is a short clasp.
function stamps(){
  const strip = createCanvas(480,224)
  const c = strip.getContext('2d')
  window.bands(c, [0,1,2].map(i=>[80+i*160,40,0,1,1]), [0,1,2], 0)
  fs.writeFileSync(artwork('bands'),strip.toBuffer('image/png'))
}
function decode(src, ids) {
  const filter = 'select=' + ids.map(f=>'eq(n\\,'+f+')').join('+')
  const r = spawnSync(process.env.FFMPEG || 'ffmpeg', [
    '-v','error','-threads','1','-c:v','libvpx-vp9','-i',src,'-an',
    '-filter_threads','1','-vf',filter,'-fps_mode','passthrough','-frames:v',String(ids.length),
    '-pix_fmt','rgba','-threads','1','-f','rawvideo','-'
  ], {maxBuffer: 40*1024*1024})
  if (r.error) throw r.error
  assert.equal(r.status,0,r.stderr.toString())
  const bytes = 960*540*4
  assert.equal(r.stdout.length,bytes*ids.length,'需 960×540 VP9 透明片')
  return ids.map((_,i)=>r.stdout.subarray(bytes*i,bytes*(i+1)))
}
function fit(images) {
  let l=960,t=540,r=0,b=0
  for (const data of images) {
    assert(data[3]<10, '未解到 alpha')
    for(let i=3;i<data.length;i+=4) {
      if (data[i]<42) continue
      const x=(i>>2)%960, y=Math.floor((i>>2)/960)
      l=Math.min(x,l);r=Math.max(x,r);t=Math.min(y,t);b=Math.max(y,b)
    }
  }
  assert(r>l && b>t)
  const k=Math.min((w-10)/(r-l),(h-16)/(b-t))
  return [Math.round(960*k), Math.round(w/2-(l+r)*k/2), Math.round(h-11-b*k)]
}
async function sheet(key,src,ids,n,dir,track) {
  const images=decode(src,ids)
  const [width,dx,dy]=key==='turn'||key==='right'?fit(images):[480,-32,-4]
  const height=Math.round(width*9/16)
  const atlas=Buffer.alloc(w*h*4*16)
  const k=width/1280, frames=[]
  for (let i=0;i<ids.length;i++) {
    const img=await sharp(images[i],{raw:{width:960,height:540,channels:4}})
      .resize(width,height,{fit:'fill'}).raw().toBuffer()
    const left=Math.max(0,dx),right=Math.min(w,width+dx)
    const offset=w*4*h*Math.floor(i/4)+i%4*w
    for(let y=Math.max(0,dy);y<Math.min(h,height+dy);y++) {
      const p=(y-dy)*width-dx
      img.copy(atlas,4*(offset+y*w*4+left),4*(p+left),4*(p+right))
    }
    const f=ids[i]
    const pins=track(f).map(([x,y,a,s,v])=>[x*k+dx,y*k+dy,a,s*k,+v].map(q=>+q.toFixed(3)))
    const frame={t:f-ids[0],pins}
    if(key==='idle'){
      let mask=''
      for(let y=4;y<h;y+=8)for(let x=4;x<w;x+=8)
        mask+=atlas[4*(offset+y*w*4+x)+3]>128?'1':'0'
      frame.mask=mask
    }
    frames.push(frame)
  }
  clips[key]={n,dir,frames}
  await sharp(atlas,{raw:{width:w*4,height:h*4,channels:4}})
    .png({palette:true,colours:256,dither:0,effort:2}).toFile(artwork(key))
  console.log(key,ids.join(','),fs.statSync(artwork(key)).size)
}
// V5.6 only supplies the ear fitting. The other two slots are layout samples.
function legacy(name) {
  return f=>{
    const [x,y,a]=window.LionTracks[name][f]
    const s=name==='greet'?window.GreetScale[f]:1
    return [[x,y,a,s,1],[x-88*s,y+33*s,a+8,.85*s,1],[x-170*s,y+43*s,0,.9*s,1]]
  }
}
async function main(){
  fs.mkdirSync(path.join(app,'pages'),{recursive:true})
  for (const file of ['project.config.json','app/app.js','app/app.json',
    'app/pages/stage.js','app/pages/stage.wxml','app/pages/stage.wxss']) {
    fs.writeFileSync(path.join(out,file),fs.readFileSync(path.join(__dirname,'sample',file)))
  }
  fs.mkdirSync(path.join(app,'assets'))
  stamps()
  const old=name=>path.join(root,'../v56/mobile',name+'.webm')
  if(direction) require('../library.js')
  const pins = key=>direction ? f=>window.Library[key].track[f][4] : legacy(key)
  await sheet('idle',old('idle'),[0,8,16,24,31,36,39,42,45,48,51,56,62,70,78,86],90,1,pins('idle'))
  await sheet('tap',old('tap'),[0,6,11,15,20,25,30,35,40,44,48,52,57,63,69,74],75,1,pins('tap'))
  if(direction){
    assert.equal(direction,'turn')
    for(const key of ['turn','right']){
      const part=window.Library[key]
      assert(part && part.n>=16)
      const ids=Array.from({length:16},(_,i)=>Math.round((part.n-1)*i/15))
      await sheet(key,path.join(root,part.src),ids,part.n,key==='turn'?-1:1,pins(key))
    }
  } else {
    await sheet('turn',old('greet'),Array.from({length:16},(_,i)=>45+5*i),76,1,legacy('greet'))
  }
  fs.writeFileSync(path.join(app,'frames.js'),'module.exports='+JSON.stringify({w,h,clips})+'\n')
}
main().catch(e=>{console.error(e);process.exitCode=1})
