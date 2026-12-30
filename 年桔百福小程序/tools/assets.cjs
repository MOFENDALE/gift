const fs=require('node:fs')
const path=require('node:path')
const vm=require('node:vm')
const sharp=require('sharp')
const root=path.join(__dirname,'../../平安镇美术/book/v70')
const output=path.join(__dirname,'../app')
async function pack(){
  const tree=fs.readFileSync(path.join(root,'tree.js'),'utf8')
  const spots=vm.runInNewContext(tree+';points[0]',{window:{},charms:[]})
  fs.writeFileSync(path.join(output,'spots.js'),'module.exports='+JSON.stringify(spots.map(p=>p.map(n=>Number(n.toFixed(2)))))+'\n')
  const bytes=Buffer.from(fs.readFileSync(path.join(root,'art/0.js'),'utf8').match(/base64,([A-Za-z0-9+/=]+)/)[1],'base64')
  await sharp(bytes).jpeg({quality:92,mozjpeg:true}).toFile(path.join(output,'tree.jpg'))
  await sharp(bytes).resize(750,600,{position:'north'}).jpeg({quality:87,mozjpeg:true}).toFile(path.join(output,'cover.jpg'))
}
pack()
const dusk=fs.readFileSync(path.join(root,'art/3.js'),'utf8').match(/base64,([A-Za-z0-9+/=]+)/)[1]
sharp(Buffer.from(dusk,'base64')).jpeg({quality:90,mozjpeg:true}).toFile(path.join(output,'eve.jpg'))
