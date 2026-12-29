const sharp=require('sharp'),fs=require('node:fs')
async function pack(){
 const gifts=[]
 for(let i=0;i<10;i++){
  const a=Math.floor(i/5),j=i%5
  const edges=a?[0,439,884,1260,1721,2172]:[0,443,870,1305,1716,2172]
  const bytes=await sharp('set'+a+'.png').extract({left:edges[j],top:0,width:edges[j+1]-edges[j],height:724}).resize({height:476}).webp({quality:93}).toBuffer()
  gifts.push('data:image/webp;base64,'+bytes.toString('base64'))
 }
 fs.writeFileSync('pieces.js','window.pieces='+JSON.stringify(gifts)+'\n')
}
pack()
