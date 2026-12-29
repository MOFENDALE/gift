const assert=require('node:assert/strict')
const {writeFileSync}=require('node:fs')
const {join}=require('node:path')
const sharp=require('sharp')

async function pack(){
 const source=sharp(join(__dirname,'spring.png'))
 const {width,height,hasAlpha}=await source.metadata()
 assert(width===1448&&height===1086&&hasAlpha)
 const urls=[]
 for(const center of [373,1074]){
  const bytes=await source.clone().extract({left:center-336,top:4,width:672,height:1075})
   .resize({height:476}).webp({quality:93}).toBuffer()
  const {data,info}=await sharp(bytes).raw().toBuffer({resolveWithObject:true})
  const alpha=(x,y)=>data[(y*info.width+x)*4+3]
  assert(info.height===476&&info.channels===4)
  assert(alpha(info.width>>1,8)>160&&alpha(info.width>>1,238)>160)
  for(let y=0;y<476;y++)assert(alpha(0,y)<100&&alpha(info.width-1,y)<100)
  urls.push('data:image/webp;base64,'+bytes.toString('base64'))
 }
 writeFileSync(join(__dirname,'../art.js'),'window.special='+JSON.stringify(urls)+'\n')
}
pack()
