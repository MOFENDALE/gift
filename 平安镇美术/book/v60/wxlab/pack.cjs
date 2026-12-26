// node pack.cjs <新库外目录> [pink | black | gold | white | jade | red]
// V5.8 wxlab 的图集方案。每次只读一段，保留相同的时间轴和扣位坐标。
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const {createHash} = require('node:crypto')
const {spawn} = require('node:child_process')
const sharp = require('sharp')
const { createCanvas, Path2D } = require('@napi-rs/canvas')
sharp.concurrency(1)
sharp.cache(false)
const root = path.resolve(__dirname, '..')
const repo = path.resolve(root, '../../..')
const [, , target, second = 'pink'] = process.argv
assert(target && !fs.existsSync(target), '目标须是新的库外目录')
const out = path.resolve(target)
const base = fs.realpathSync(path.dirname(out))
const rel = path.relative(repo, base)
assert(rel === '..' || rel.startsWith('..' + path.sep) || path.isAbsolute(rel), '不可写入仓库')
global.window = {}
global.Path2D = Path2D
require('../family.js')
require('../../v58/library.js')
require('../gifts/ornaments.js')
const ids = [...new Set(['red', second])]
if (second !== 'red') require('../motion/films.js')
const app = path.join(out, 'app')
const assets = path.join(app, 'assets')
const w = 320, h = 180
function describe(file){
  return {bytes:fs.statSync(file).size,sha256:createHash('sha256').update(fs.readFileSync(file)).digest('hex')}
}
const samples = {
  idle: [0,12,24,36,39,42,45,48,52,62,74,86],
  tap: [0,7,15,20,27,35,42,49,53,58,66,74],
  turn: [0,8,16,24,30,34,36,38,39,43,55,68],
  right: [0,8,16,24,30,34,36,38,39,43,55,68],
  gift: [0,12,22,23,34,46,60,75,85,94,105,119]
}
const clips = {}
const sources = []
assert(Object.hasOwn(window.Family, second), '未知款号')
const family = ids.map(id => {
  const lion = window.Family[id]
  assert(lion && lion.id === id)
  for (const [key, frames] of Object.entries(samples)) {
    const c = window.LionFilms ? window.LionFilms.get(id,key) : window.Library[key]
    const src = path.resolve(root, window.LionFilms ? '.' : '../v58',c.src)
    if (id !== 'red') assert.equal(src, path.resolve(root, 'films', id, key + '.webm'))
    assert(fs.existsSync(src), '待正式片 ' + src)
    const meta = { n: key === 'idle' ? 90 : c.n, frames, pins: frames.map(i => c.track[i][4]) }
    if (id === 'red') clips[key] = meta
    else assert.deepEqual(meta, clips[key], '同名帧的扣位需一致 ' + key)
    sources.push({ id, key, src, frames })
  }
  return {id, name: lion.name, short: lion.title.split('·')[1]}
})
const masks = {}

// 只采不透明内区，避免 file:// 画布读取限制，也避免把影子和空白当作轻点。
function mask(pix){
  let bits=''
  for(let y=2;y<h;y+=4) for(let x=0;x<w;x+=16){
    let nibble=0
    for(let i=0;i<4;i++){
      const p=4*(y*w+x+i*4+2)+3
      if([0,-4,4,-4*w,4*w].every(d=>pix[p+d]>160)) nibble|=1<<i
    }
    bits+=nibble.toString(16)
  }
  return bits
}

async function sheet({id,key,src,frames}) {
  const filter = 'select=' + frames.map(i => 'eq(n\\,' + i + ')').join('+')
  const child = spawn(process.env.FFMPEG || 'ffmpeg', [
    '-v','error','-threads','1','-c:v','libvpx-vp9','-i',src,'-an','-filter_threads','1',
    '-vf',filter,'-fps_mode','passthrough','-frames:v',String(frames.length),
    '-pix_fmt','rgba','-threads','1','-f','rawvideo','-'
  ], {stdio:['ignore','pipe','inherit'],windowsHide:true})
  const finished=new Promise(resolve=>{
    child.once('error',resolve)
    child.once('close',resolve)
  })
  // FFmpeg 的任意一块可能跨格。只存一张原幅，缩好后才复用它。
  const input = Buffer.alloc(960 * 540 * 4)
  const data = Buffer.alloc(w * h * 4 * frames.length)
  const append=async i=>{
    const pix = await sharp(input,{raw:{width:960,height:540,channels:4}})
      .resize(w,h).raw().toBuffer()
    let solid=0
    for(let j=3;j<pix.length;j+=4) if(pix[j]>220) solid++
    assert(pix[3]<10 && solid>w*h*.05 && solid<w*h*.65, id + key + frames[i] + ' 透明度异常')
    if(key==='idle') (masks[id]??=[]).push(mask(pix))
    for (let y = 0; y < h; y++) {
      const offset = ((i>>2)*h+y)*w*4+(i%4)*w
      pix.copy(data,offset*4,y*w*4,(y+1)*w*4)
    }
  }
  let filled=0,count=0
  try {
    for await(const chunk of child.stdout){
      for(let start=0;start<chunk.length;){
        const n=chunk.copy(input,filled,start)
        start+=n
        filled+=n
        if(filled===input.length){
          assert(count<frames.length,'意外的额外帧')
          await append(count++)
          filled=0
        }
      }
    }
    const result=await finished
    if(result instanceof Error) throw result
    assert.equal(result,0,'解码失败 '+id+' '+key)
    assert(filled===0 && count===frames.length,'采样帧不完整 '+id+' '+key)
  } finally {
    if(child.exitCode===null && !child.signalCode) child.kill()
    await finished
  }
  const file = path.join(assets,id+'-'+key+'.png')
  await sharp(data,{raw:{width:w*4,height:h*3,channels:4}})
    .png({palette:true,colours:256,dither:0,effort:3}).toFile(file)
  return {lion:id,clip:key,video:describe(src),atlas:describe(file)}
}

async function decoration(){
  const strip = createCanvas(8*128,3*224)
  const ctx = strip.getContext('2d')
  for(let i=0;i<8;i++){
    const points=[0,1,2].map(j=>[i*128+64,j*224+40,0,1,1])
    window.Ornaments.bands(ctx,points,[i,i,i],0)
  }
  const png = {palette:true,colours:256,dither:0,effort:3}
  const source=strip.toBuffer('image/png')
  await sharp(source).png(png).toFile(path.join(assets,'bands.png'))
  // 八个缩略窗不必各自解码一整张三槽大图。
  await sharp(source).extract({left:0,top:0,width:1024,height:224}).resize(384)
    .png(png).toFile(path.join(assets,'thumbs.png'))
  await sharp(path.resolve(root,'../v57/marks/C.svg')).resize(238).png(png)
    .toFile(path.join(assets,'town.png'))
  await sharp(path.resolve(root,'../v57/C/scene.webp'))
    .extract({left:0,top:728,width:1170,height:1053}).resize(700).jpeg({quality:84})
    .toFile(path.join(assets,'yard.jpg'))
}

async function main(){
  fs.mkdirSync(out)
  const sample = path.join(__dirname,'sample')
  fs.mkdirSync(path.join(app,'pages'), {recursive:true})
  for(const file of ['project.config.json','app/app.js','app/app.json',
    'app/pages/stage.js','app/pages/stage.wxml','app/pages/stage.wxss'])
    fs.writeFileSync(path.join(out,file),fs.readFileSync(path.join(sample,file)))
  fs.mkdirSync(assets)
  await decoration()
  const measured=[]
  for (const item of sources) {
    measured.push(await sheet(item))
    // 共享工作机可传 --expose-gc，逐段放掉已用缓冲。
    global.gc?.()
  }
  fs.writeFileSync(out+'-images.json',JSON.stringify(measured,null,2)+'\n')
  const meta = { w,h,family,clips,masks,names:window.Ornaments.names }
  fs.writeFileSync(path.join(app,'frames.js'),'module.exports='+JSON.stringify(meta)+'\n')
  const files=fs.readdirSync(app,{recursive:true,withFileTypes:true}).filter(f=>f.isFile())
  const bytes=files.reduce((n,f)=>n+fs.statSync(path.join(f.parentPath,f.name)).size,0)
  console.log('app',files.length,bytes)
  assert(bytes<2*1024*1024,'试样超过 2 MiB')
  const file = name=>fs.readFileSync(path.join(__dirname,name),'utf8')
  const body = file('sample/app/pages/stage.wxml')
    .replace(/<(\/?)view\b/g,'<$1div').replace(/<image\b/g,'<img').replaceAll('src="/assets/','src="app/assets/')
  fs.writeFileSync(path.join(out,'index.html'),file('web.tmpl').replace('<!--stage-->',body))
  fs.writeFileSync(path.join(out,'browser.js'),file('sample/browser.js'))
  const css=fs.readFileSync(path.join(app,'pages/stage.wxss'),'utf8')
    .replace(/(-?[\d.]+)rpx/g,'calc(var(--px) * $1)').replace(/^page\b/gm,'body')
  fs.writeFileSync(path.join(out,'style.css'),css)
}
main().catch(e=>{console.error(e);process.exitCode=1})
