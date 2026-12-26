// node check.cjs <pack 输出>。真实 Page 回调，软件 Canvas，自控时钟，不启动微信。
const assert=require('node:assert/strict')
const fs=require('node:fs')
const path=require('node:path')
const {createCanvas,Image}=require('@napi-rs/canvas')
const out=path.resolve(process.argv[2])
const app=path.join(out,'app')
const sample=path.join(__dirname,'sample')
const relative=path.relative(path.resolve(__dirname,'../../../..'),fs.realpathSync(out))
assert(relative.startsWith('..'+path.sep)||path.isAbsolute(relative),'请在新的库外目录验证，不要污染样包')
const {family,names,clips,w,h}=require(path.join(app,'frames.js'))
const {createHash}=require('node:crypto')
const file=p=>fs.readFileSync(path.join(app,p))
const {performance}=require('node:perf_hooks')
const canvas=createCanvas(1,1)
let p, scheduled, now=0, fail=false, hold=false, resume
let total=0, decoded=0
const timing=[]
const decodedSize=new Map()
const visibility={exposed:0,hidden:0,partial:0}
const limits=[w,h,0,0]
canvas.createImage=()=>{
  const image=new Image()
  const src=Object.getOwnPropertyDescriptor(Image.prototype,'src')
  Object.defineProperty(image,'src',{set(url){
    const finish=()=>{
      if(fail) return image.onerror(Error('试验缺图'))
      const start=performance.now()
      const load=image.onload
      image.onload=()=>{
        total+=1
        decoded+=image.width*image.height*4
        decodedSize.set(path.basename(url),image.width*image.height*4)
        timing.push([url,+(performance.now()-start).toFixed(2)])
        load()
      }
      src.set.call(image,file(url))
    }
    if(hold) resume=()=>new Promise(resolve=>{
      const loaded=image.onload
      image.onload=()=>{loaded();resolve()}
      finish()
    })
    else finish()
  }})
  return image
}
canvas.requestAnimationFrame=cb=>{assert(!scheduled);scheduled=cb;return 1}
canvas.cancelAnimationFrame=()=>{scheduled=null}
global.Page=page=>{p=page}
require(path.join(app,'pages/stage.js'))
p.setData=obj=>Object.assign(p.data,obj)
p.createSelectorQuery=()=>({
  select(){return this},fields(){return this},exec(cb){cb([{node:canvas,width:w,height:h}])}
})
Date.now=()=>now
const act=(kind,value)=>p.act({currentTarget:{dataset:{kind,value}}})
function point(x,y,dy=0){
  p.touch({touches:[{x,y}]})
  p.release({changedTouches:[{x,y:y+dy}]})
}
const tick=f=>{
  now=p.since+f/0.03+.01
  const cb=scheduled
  scheduled=null
  cb()
}
const digest=()=>createHash('sha256').update(canvas.data()).digest('hex')
const wait=async()=>{
  const end=performance.now()+5000
  while(p.loading){
    assert(performance.now()<end,'图集加载超时')
    await new Promise(setImmediate)
  }
}
async function main(){
  assert.equal(names.length,8)
  const proof=createCanvas(w*4,h*family.length*3), c=proof.getContext('2d')
  c.fillStyle='#ffedcc';c.fillRect(0,0,proof.width,proof.height)
  p.onShow();p.onReady();await wait()
  assert.equal(total,2)
  const cold=decoded
  const size=new Set()
  let drawn=0,liveBytes=0
  for(const [row,lion] of family.entries()){
    if(row) {act('lion',lion.id); await wait()}
    assert.equal(p.data.lion,lion.id)
    assert.equal(p.key,'idle')
    assert.equal(p.data.error,false)
    for(const invalid of [8,-1,1.1,'absent']) act('index',invalid)
    assert.equal(p.data.dataIndex,7)
    for(const key of Object.keys(clips)){
      const clip=clips[key]
      if(key==='tap'){
        point(-1,10);point(1,1);point(300,70);point(180,86,30);assert(!p.loading)
        point(180,86)
      }else if(key==='gift'){
        act('slot',0);act('index',7);act('give')
      }else if(key!=='idle') act(key)
      await wait()
      assert.equal(p.key,key)
      assert.equal(p.data.error,false)
      if(key!=='idle'){
        act('remove')
        act('turn')
        assert.equal(p.key,key)
      }
      const live=[...new Set([p.idle,p.sheet,p.bands])]
      liveBytes=Math.max(liveBytes,live.reduce((n,i)=>n+4*i.width*i.height,0))
      assert.deepEqual([p.sheet.width,p.sheet.height],[4*w,3*h])
      for(const [i,t] of clip.frames.entries()){
        tick(t)
        assert.equal(p.frame,i)
        const rgba=canvas.data()
        assert.equal(rgba[3],0)
        for(let y=0;y<h;y++) for(let x=0;x<w;x++){
          if(rgba[(y*2*w*2+x*2)*4+3]<160) continue
          limits[0]=Math.min(limits[0],x)
          limits[1]=Math.min(limits[1],y)
          limits[2]=Math.max(limits[2],x)
          limits[3]=Math.max(limits[3],y)
        }
        const pins=clip.pins[i]
        assert.equal(pins.length,3)
        for(const pin of pins) assert.equal(pin.length===5&&pin.every(Number.isFinite),true)
        if(key==='gift' && t===22) assert.equal(p.data.wear[0],0)
        if(key==='gift' && t===23) assert.equal(p.data.wear[0],7)
        drawn++
        if(key==='turn' || key==='right'){
          assert.deepEqual(p.data.wear,[0,1,2])
          const base=digest()
          if(i===0 && key==='turn'){
            for(const j of [0,1,2]){
              const tests=new Set()
              for(let style=-1;style<8;style++){
                p.data.wear[j]=style
                p.draw(0)
                tests.add(digest())
              }
              assert.equal(tests.size,9,'三槽各有八种不同挂饰及空位')
              p.data.wear[j]=j
            }
          }
          for(const [j,pin] of pins.entries()){
            p.data.wear[j]=-1
            p.draw(i)
            const same=digest()===base
            if(pin[4]===0){assert(same);visibility.hidden++}
            else if(pin[4]===1){assert(!same);visibility.exposed++}
            else {assert(!same,'收窄的挂饰仍应能看到');visibility.partial++}
            p.data.wear[j]=j
          }
          p.draw(i)
          assert.equal(digest(),base)
        }
        if(key==='idle' && i===0) size.add(digest())
        if([0,3,7,11].includes(i) && ['tap','turn','gift'].includes(key)){
          const y=row*3+['tap','turn','gift'].indexOf(key)
          c.drawImage(canvas,[0,3,7,11].indexOf(i)*w,y*h,w,h)
        }
      }
      tick(clip.n)
      assert.equal(p.frame,0)
      assert.equal(p.key,'idle')
      assert.equal(p.sheet,p.idle)
      if(key==='tap'){
        for(const slot of [0,1,2]) {
          act('slot',slot);act('index',slot);act('give');await wait()
          tick(125)
          assert.equal(p.data.wear[slot],slot)
        }
      }
    }
    const looks=new Set()
    for(let i=0;i<8;i++){
      act('index',i);act('give');await wait()
      tick(23)
      assert.equal(p.data.wear[0],i)
      looks.add(digest())
      tick(120)
    }
    assert.equal(looks.size,8,'八款近耳挂饰须可区分')
    for(let i=0;i<3;i++){act('slot',i);act('remove')}
    assert.deepEqual(p.data.wear,[-1,-1,-1])
  }
  assert.equal(size.size,family.length,'两狮不能使用同一张原画')
  assert(visibility.exposed && visibility.hidden && visibility.partial)
  assert.equal(drawn,120)
  assert.equal(visibility.exposed+visibility.hidden+visibility.partial,144)
  // 112% 宽舞台由左侧 -5% 起，检查窗景对实体的左右裁剪。
  assert(limits[0]*1.12>w*.05 && limits[2]*1.12<w*1.05 && limits[1]>0 && limits[3]<h-1)
  fail=true;act('turn');await wait()
  assert(p.data.error)
  fail=false;p.retry();await wait()
  assert(!p.data.error)
  hold=true;act('give');p.onHide()
  assert(!scheduled)
  p.onShow();await resume();await wait()
  assert.equal(p.key,'idle')
  assert.deepEqual(p.data.wear,[-1,-1,-1])
  act('tap');p.onUnload();await resume()
  assert(!scheduled && !p.canvas && !p.idle && !p.sheet && !p.bands)
  const files=fs.readdirSync(app,{recursive:true,withFileTypes:true}).filter(f=>f.isFile())
  const packaged=files.reduce((n,f)=>n+fs.statSync(path.join(f.parentPath,f.name)).size,0)
  assert(packaged<2*1024*1024)
  fs.writeFileSync(out+'-proof.png',proof.toBuffer('image/png'))
  const report={packaged,drawn,visibility,limits,cold,liveBytes,canvas:w*h*16,timing}
  const deck=fs.readdirSync(path.join(app,'assets'))
  let ui=0
  for(const file of ['yard.jpg','town.png','thumbs.png']){
    const img=new Image()
    await new Promise((resolve,reject)=>{
      img.onload=resolve
      img.onerror=reject
      img.src=fs.readFileSync(path.join(app,'assets',file))
    })
    ui+=img.width*img.height*4
    decodedSize.set(file,img.width*img.height*4)
  }
  assert.deepEqual([...decodedSize.keys()].sort(),deck.sort())
  const all=[...decodedSize.values()].reduce((a,b)=>a+b,0)
  report.rgbaEstimate={ui,idle:cold+ui+report.canvas,action:liveBytes+ui+report.canvas,all:all+report.canvas}
  if(process.argv[3]==='--match'){
    const expected=fs.readdirSync(sample,{recursive:true}).sort()
    assert.deepEqual(fs.readdirSync(out,{recursive:true}).sort(),expected,'交付包文件列表不同')
    for(const f of expected){
      if(!fs.statSync(path.join(out,f)).isFile()) continue
      assert(fs.readFileSync(path.join(out,f)).equals(fs.readFileSync(path.join(sample,f))),f)
    }
    report.same=true
  }
  fs.writeFileSync(out+'-node.json',JSON.stringify(report,null,2))
  console.log({...report,timing:timing.slice(0,5)})
}
main().catch(e=>{console.error(e);process.exitCode=1})
