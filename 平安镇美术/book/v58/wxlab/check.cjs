// Exercise the actual Page callbacks on a software canvas. No simulated wx network or IDE.
const fs=require('node:fs')
const path=require('node:path')
const assert=require('node:assert/strict')
const {createCanvas,Image}=require('@napi-rs/canvas')
const root=path.resolve(process.argv[2])
const app=path.join(root,'app')
const {clips,w,h}=require(path.join(app,'frames.js'))
const canvas=createCanvas(1,1)
let page, pending, now=0, ready
const loaded=new Promise(resolve=>{ready=resolve})
const deadline=setTimeout(()=>{throw Error('图片未就绪')},8000)
let bytes=0
canvas.createImage=()=>{
  const image=new Image()
  const src=Object.getOwnPropertyDescriptor(Image.prototype,'src')
  Object.defineProperty(image,'src',{set(v){
    src.set.call(this,fs.readFileSync(path.join(app,v)))
    bytes+=this.width*this.height*4
  }})
  return image
}
canvas.requestAnimationFrame=cb=>{assert(!pending);pending=cb;ready();return 1}
canvas.cancelAnimationFrame=()=>{pending=null}
global.Page=p=>{page=p}
require(path.join(app,'pages/stage.js'))
page.setData=data=>Object.assign(page.data,data)
page.createSelectorQuery=()=>({
  select(){return this},fields(){return this},exec(cb){cb([{node:canvas,width:w,height:h}])}
})
function step(ms){
  now+=ms
  const cb=pending
  pending=null
  cb()
}
const touch=(x,y)=>page.touch({touches:[{x,y}]})
const option=(key,value)=>({currentTarget:{dataset:{[key]:value}}})
function test() {
  const proof=createCanvas(w*4,h*4), c=proof.getContext('2d')
  c.fillStyle='#fff3d9';c.fillRect(0,0,w*4,h*4)
  step(0)
  touch(5,5)
  assert.equal(page.key,'idle')
  touch(195,90)
  assert.equal(page.key,'tap')
  step(900)
  assert(page.index>0)
  step(1700)
  step(16)
  assert.equal(page.key,'idle')
  for(const [row,key] of ['idle','tap',clips.right?'right':'turn','turn'].entries()) {
    if(row>=2)page.turn(option('dir',row===2?1:-1))
    else page.start(key)
    assert.equal(page.key,key)
    const img=page.images[key]
    assert.deepEqual([img.width,img.height],[4*w,4*h])
    for(const [j,f] of clips[key].frames.entries()){
      step(f.t*1000/30-(now-page.since)+.1)
      assert.equal(page.index,j)
      assert.equal(f.pins.length,3)
      for(const pin of f.pins) assert(pin.every(Number.isFinite))
    }
    page.draw([0,6,0,11][row])
    const variants=new Set()
    for(let i=0;i<=3;i++) {
      page.dress(option('count',i))
      assert.equal(page.data.count,i)
      const b=canvas.toBuffer('image/png')
      variants.add(require('node:crypto').createHash('sha256').update(b).digest('hex'))
      c.drawImage(canvas,i*w,row*h,w,h)
    }
    const visible=clips[key].frames[page.index].pins.filter(p=>p[4]>0)
    assert.equal(variants.size,1+visible.length,key+' 挂饰合成')
    if(row===2)assert.equal(variants.size,4)
  }
  step(3000); step(16)
  touch(w-195,90)
  assert.equal(page.key,'tap')
  page.onHide();assert(!pending)
  page.onShow();step(0);assert.equal(page.key,'idle')
  step(3000);assert.equal(page.index,0)
  touch(5,5);assert.equal(page.key,'idle')
  page.onUnload();assert(!pending)
  const files=fs.readdirSync(app,{recursive:true,withFileTypes:true}).filter(e=>e.isFile())
  const packaged=files.reduce((n,f)=>n+fs.statSync(path.join(f.parentPath,f.name)).size,0)
  assert.equal(bytes,(Object.keys(clips).length*w*h*16+480*224)*4)
  console.log({packaged,rgba:bytes,canvas:w*h*16})
  assert(packaged<2*1024*1024)
  fs.writeFileSync(root+'-proof.png',proof.toBuffer('image/png'))
}
page.onShow()
page.onReady()
loaded.then(()=>{
  clearTimeout(deadline)
  Date.now=()=>now
  test()
}).catch(e=>{console.error(e);process.exitCode=1})
