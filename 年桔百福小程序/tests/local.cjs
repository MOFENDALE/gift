const assert=require('node:assert/strict')
const {createCanvas}=require('@napi-rs/canvas')
const ledger=require('../server/ledger.cjs')
const data=new Map()
let current,go,receipt
const app={}
global.getApp=()=>app
global.wx={
 getDeviceInfo:()=>({platform:'devtools'}),getAccountInfoSync:()=>({miniProgram:{envVersion:'develop'}}),
 showToast(){},
 hideShareMenu(){},getStorageSync:k=>structuredClone(data.get(k)),setStorageSync:(k,v)=>data.set(k,structuredClone(v)),
 removeStorageSync:k=>data.delete(k),navigateTo:r=>{go=r.url},navigateBack(){},
 canvasToTempFilePath:r=>{
  const bytes=r.canvas.toBuffer('image/png')
  assert.equal(bytes.readUInt32BE(16),1536)
  assert.equal(bytes.readUInt32BE(20),2048)
  r.success({tempFilePath:'/local.png'});r.complete()
 }
}
global.Page=p=>current=p
async function page(name,query={}){
 const filename=require.resolve('../app/pages/'+name)
 delete require.cache[filename]
 require(filename)
 const c=createCanvas(300,300)
 return boot(current)
 async function boot(p){
  p.setData=(o,done)=>{Object.assign(p.data,o);if(done)done()}
  p.getOpenerEventChannel=()=>({emit:(n,id)=>{receipt=id}})
  p.createSelectorQuery=()=>({select(){return this},boundingClientRect(cb){cb({left:0,top:0});return this},fields(){return this},exec(cb){if(cb)cb([{node:c,width:320}])}})
  p.onLoad(query);if(p.onShow)await p.onShow();p.onReady()
  return p
 }
}
;(async()=>{
const host=await page('yard')
await host.welcome();host.visit()
assert(go.includes('?invite='))
const token=host.room.token
assert((await page('yard',{invite:'unrelated'})).data.error)
const guest=await page('yard',{invite:token})
const sender=await page('write',{invite:token})
sender.guide();sender.preset();sender.undo();sender.clear()
sender.start({touches:[{identifier:1,x:20,y:10}]})
const timing=[]
for(let i=0;i<300;i++){
 const start=performance.now()
 sender.move({touches:[{identifier:1,x:i+1,y:160}]})
 timing.push(performance.now()-start)
}
sender.end({changedTouches:[{identifier:1,x:320,y:310}]})
sender.message({detail:{value:'一家团聚'}})
sender.finish();sender.select({currentTarget:{dataset:{frame:2}}})
sender.branch({currentTarget:{dataset:{slot:3}}})
await Promise.all([sender.send(),sender.send()])
const store=require('../app/store')
const gift=store.record(receipt)
assert.equal(gift.frame,2)
assert.equal(gift.slot,3)
assert.equal(gift.strokes[0].length,291)
assert.equal(gift.strokes[0][0][1],40)
assert.equal(gift.strokes[0].at(-1)[0],960)
await guest.refresh()
assert(guest.gifts[0].own)
const tree=await page('yard')
assert.equal(tree.pins.length,1)
assert(!('text' in tree.gifts[0]))
await tree.show(tree.gifts[0]);assert.equal(tree.data.letter.text,'除夕夜，灯亮再拆。')
await tree.eve();await tree.show(tree.gifts[0]);assert.equal(tree.data.letter.text,'一家团聚')
guest.last=receipt;guest.arrived=true
await guest.refresh();assert(!guest.data.canEdit)
await tree.refresh()
const art=await page('art')
assert.equal(art.data.count,1)
art.sign();assert(art.data.signed)
art.toggle();assert.equal(art.data.count,0);assert(!art.data.signed)
art.toggle();assert.equal(art.data.count,1)
art.exportArt();assert(art.data.file)
wx.saveImageToPhotosAlbum=r=>{r.success();r.complete()}
await art.save();assert.equal(art.data.saved,true)
art.toggle();assert(!art.data.saved&&!art.data.file)
for(let i=1;i<200;i++)store.send(token,{...gift,id:'sample'+i,slot:i>=50?null:i<=3?i-1:i,from:'朋友'+i,publish:i%2===1})
const t=performance.now()
const full=await page('yard')
const load=performance.now()-t
assert.equal(full.data.count,200)
assert.equal(full.pins.length,50)
assert(full.gifts[0].read)
full.book();assert.equal(full.data.rows.length,12)
full.search({detail:{value:'朋友199'}});assert.equal(full.data.rows.length,1)
await full.show(full.gifts[0]);await full.archive()
assert.equal(full.gifts[0].slot,null)
await full.show(full.gifts[199]);await full.move({currentTarget:{dataset:{slot:3}}})
assert.equal(full.gifts[199].slot,3)
const album=await page('art')
assert.equal(album.data.count,200)
album.toggle()
assert.equal(album.data.count,100)
album.toggle()
assert.equal(album.data.pages,8)
const a=performance.now()
album.render(7);album.exportArt()
console.log('Node software ms (move P95/full load/last PNG)',timing.sort((a,b)=>a-b)[284],load,performance.now()-a)
assert(album.data.file)
assert.equal(new Set(album.keys.map(g=>g.id)).size,200)
const extra=await page('write',{invite:token})
extra.preset();await extra.send()
guest.last=receipt;guest.arrived=true
await guest.refresh()
assert(guest.data.feedback.includes('已收入祝福册'))
assert.equal(guest.pins.length,50)
store.remove(token,receipt)
assert(!JSON.stringify(full.onShareAppMessage()).includes(gift.text))
store.remove(token,'sample1')
assert.equal((await page('yard')).data.count,199)
let date=0
const server=ledger(':memory:',()=>date)
const id=server.enroll('host')
const sent=server.submit('guest',id,'one',gift)
date=1000
assert.equal(server.submit('guest',id,'one',gift),sent)
assert.throws(()=>server.submit('guest',id,'one',{...gift,text:'tampered'}))
assert.deepEqual(server.view('host',id),[])
const check=server.inspection(sent)
assert.equal(check.image.readUInt32BE(16),1000)
assert.equal(check.text,gift.text)
const reply=(trace_id,suggest='pass',errcode=0)=>server.mediaChecked({trace_id,errcode,result:{suggest}})
server.textChecked(sent,'pass','first')
reply('wrong');reply('first','pass',-1008);reply('first','review')
assert.deepEqual(server.view('host',id),[])
reply('first')
assert.equal(server.view('host',id)[0].receivedAt,0)
assert(!('text' in server.view('host',id)[0]))
assert.deepEqual(server.view('guest',id),[{sealed:true}])
assert.throws(()=>server.remove('other',sent))
date=Date.parse('2027-02-05T18:00:00+08:00')
assert.equal(server.view('host',id)[0].text,'一家团聚')
assert.deepEqual(server.view('host',id,true),[{sealed:true}])
server.report('host',sent);server.remove('guest',sent)
reply('first')
assert.throws(()=>server.submit('guest',id,'one',gift))
assert.throws(()=>server.inspection(sent))
assert.deepEqual(server.view('host',id),[])
const denied=server.submit('guest',id,'two',gift)
server.textChecked(denied,'pass','second')
reply('second','risky');reply('second')
const blocked=server.submit('guest',id,'three',gift)
server.textChecked(blocked,'risky')
server.textChecked(blocked,'pass','third');reply('third')
const pending=server.submit('guest',id,'four',gift)
server.textChecked(pending,'pass','fourth')
server.remove('guest',pending);reply('fourth')
assert.deepEqual(server.view('host',id),[])
server.close()
console.log('Local Page/Canvas PNG + SQLite delivery checks passed')

})()
