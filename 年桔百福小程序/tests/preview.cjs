const assert=require('node:assert/strict')
const local=new Map()
let envVersion='develop'
global.wx={
 getAccountInfoSync:()=>({miniProgram:{envVersion}}),
 getStorageSync:k=>structuredClone(local.get(k)),setStorageSync:(k,v)=>local.set(k,structuredClone(v)),removeStorageSync:k=>local.delete(k)
}
const cfg=require('../app/config')
const client=require('../app/service')
const fresh=()=>{delete require.cache[require.resolve('../app/service')];return require('../app/service')}
;(async()=>{
 assert(!cfg.envId&&!cfg.base)
 const invite=await client.change('enroll')
 const gift={id:'one',strokes:[[[144,87,13],[110,140,9]]],from:'临写',text:'新年',slot:3,publish:false}
 assert.equal((await client.room()).gifts.length,0)
 const first=await client.send(invite,gift)
 await client.send(invite,gift)
 await client.change('amend',{id:first,text:'健康'})
 client.actor(2)
 await assert.rejects(client.change('amend',{id:first,text:'二'}))
 await assert.rejects(client.change('withdraw',{id:first}))
 await client.send(invite,{...gift,id:'two',publish:true})
 client.actor(3)
 const guest=await client.room(invite)
 assert.equal(guest.gifts.length,2)
 assert(!guest.gifts[0].strokes&&guest.gifts[1].strokes)
 assert(guest.gifts.every(g=>!('text' in g)&&!('from' in g)))
 const home=await client.room()
 assert.equal(new Set(home.gifts.map(g=>g.slot)).size,2)
 assert(!('text' in home.gifts[0]))
 await client.change('eve')
 assert.equal((await fresh().room()).gifts[0].text,'健康')
 await client.change('read',{id:first})
 client.actor(1)
 await assert.rejects(client.change('amend',{id:first,text:'不同'}))
 await client.change('withdraw',{id:first})
 assert.equal((await client.room()).gifts.length,1)
 await client.change('remove',{id:'two'})
 for(const v of ['trial','release']){
  envVersion=v
  assert(!client.preview())
  await assert.rejects(client.room())
  await assert.rejects(client.send(invite,gift))
  await assert.rejects(client.change('eve'))
 }
 // 只注入内存哨兵，禁止向真实环境发出请求。
 envVersion='develop'
 cfg.envId=Symbol('isolated')
 let attempts=0,init=0
 wx.cloud={init:o=>{assert.equal(o.env,cfg.envId);init++},callFunction:async({name,data})=>{
  assert.equal(name,'baifu')
  assert.equal(data.action,'send')
  assert.equal(data.data.ticket,'one')
  if(++attempts===1)throw Error('offline')
  return {result:{ok:true,data:{status:'pending',id:'one'}}}
 }}
 const cloud=fresh()
 assert(!cloud.preview())
 await assert.rejects(cloud.send(invite,gift))
 assert.equal(await cloud.send(invite,gift),'one')
 assert.equal(init,1)
 assert.equal((await client.room()).gifts.length,0)
 console.log('Preview roles, edits, restore, release guards, CloudBase client failure and retry OK')
})()
