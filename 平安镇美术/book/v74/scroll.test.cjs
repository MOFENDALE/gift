const {chromium}=require('playwright')
const {readFileSync,writeFileSync}=require('node:fs')
const path=require('node:path')
const assert=require('node:assert/strict')
const code=readFileSync(path.join(__dirname,'scroll.js'),'utf8')
;(async()=>{
 const b=await chromium.launch({channel:'msedge'})
 try{
  const p=await b.newPage()
  await p.evaluate(()=>{window.sheets=[]})
  await p.addScriptTag({path:path.join(__dirname,'../v70/art/0.js')})
  const result=await p.evaluate(async code=>{
   const worker=new Worker(URL.createObjectURL(new Blob([code,'\n('+workerCheck.toString()+')()'],{type:'text/javascript'})))
   function workerCheck(){
    self.onmessage=async({data})=>{
     const scene=await createImageBitmap(await (await fetch(data)).blob())
     const marks=Array.from({length:25},(_,i)=>{
      const c=new OffscreenCanvas(512,512),t=c.getContext('2d')
      t.font='bold 425px '+['KaiTi','serif','sans-serif'][i%3]
      t.fillText('福',44,410)
      return c
     })
     const out=[]
     for(const [w,h] of [[360,480],[270,480],[450,360]]){
      for(const design of 'ABC')for(let n=1;n<=25;n++){
       const c=new OffscreenCanvas(w,h)
       const boxes=paintScroll(c,{marks:marks.slice(0,n),design,scene,page:1,pages:2})
       if(n!==boxes.length)throw Error('mark count')
       for(const [j,{x,y,size}] of boxes.entries()){
        if(!(x>=0&&y>=0&&size>0&&x+size<=w&&y+size<=h))throw Error('out of bounds')
        for(const s of boxes.slice(0,j))if(x<s.x+s.size&&s.x<x+size&&y<s.y+s.size&&s.y<y+size)throw Error('mark overlap '+n)
       }
       if([1,5,25].includes(n))out.push([design+'-'+w+'-'+n,await c.convertToBlob({type:'image/jpeg',quality:.94})])
       c.width=1
      }
     }
     for(const design of 'ABC'){
      const canvas=new OffscreenCanvas(3000,4000)
      paintScroll(canvas,{design,scene,marks})
      if(!(await canvas.convertToBlob({type:'image/jpeg'})).size)throw Error('empty export')
      canvas.width=1
     }
     postMessage(out)
    }
   }
   const files=await new Promise((resolve,reject)=>{
    worker.onerror=e=>reject(Error(e.message))
    worker.onmessage=e=>resolve(e.data)
    worker.postMessage(window.sheets[0])
   })
   worker.terminate()
   return Promise.all(files.map(async ([name,file])=>[name,await new Promise(resolve=>{const r=new FileReader();r.onload=()=>resolve(r.result.split(',')[1]);r.readAsDataURL(file)})]))
  },code)
  assert.equal(result.length,27)
  if(process.env.SCROLL_SHOTS)for(const [name,data] of result)writeFileSync(path.join(process.env.SCROLL_SHOTS,name+'.jpg'),Buffer.from(data,'base64'))
  console.log(b.version(),'225 layouts and 3 high-resolution Worker exports OK')
 }finally{await b.close()}
})()
