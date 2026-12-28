// 离线 file:// 的画布需要可直接解码的本地图片，分场景按需载入。
const sharp=require('sharp'), fs=require('node:fs')
async function pack(){
 for(let i=0;i<=6;i++){
  const src=i===6?'../v62/proof/red-walk-26.png':'art/'+i+'.png'
  const bytes=await sharp(src).webp({quality:92}).toBuffer()
  fs.writeFileSync('art/'+i+'.js','window.sheets['+i+']="data:image/webp;base64,'+bytes.toString('base64')+'"\n')
 }
}
pack()
