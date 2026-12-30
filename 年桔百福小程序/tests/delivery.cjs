// 实际跑客户端 service、环回 HTTP、后端路由和 SQLite。只替代微信的身份与审核接口。
const assert=require('node:assert/strict')
const http=require('node:http')
const ledger=require('../server/ledger.cjs')
const handler=require('../server/api.cjs')
const origin='https://yard.invalid'
let clock=0,trace=0,lost=true
const db=ledger(':memory:',()=>clock)
const server=http.createServer(handler(db,{
 login:async code=>code,text:async()=>'pass',image:async()=>String(++trace)
},origin,()=>clock))
const config=require('../app/config')
assert.equal(config.base,'')
config.base=origin
function device(code){
 delete require.cache[require.resolve('../app/service')]
 const client=require('../app/service')
 return fn=>{
  global.wx={login:({success})=>success({code}),request:async opt=>{
   try{
    const path=new URL(opt.url).pathname
    const result=await fetch('http://127.0.0.1:'+server.address().port+path,{
     method:opt.method,headers:opt.header,body:JSON.stringify(opt.data)
    })
    const data=await result.json()
    if(lost&&path==='/send'){lost=false;return opt.fail()}
    opt.success({statusCode:result.status,data})
   }catch(e){opt.fail()}
  }}
  return fn(client)
 }
}
async function run(){
 const a=device('host'),b=device('writer'),c=device('third')
 const {yard}=await a(s=>s.change('enroll'))
 const gift={id:'one',strokes:[[[120,120,12],[900,880,10]]],from:'写字人',text:'不可提前下发',preset:false,publish:false,black:true,frame:2,slot:5}
 assert.equal((await b(s=>s.room())).token,null)
 await assert.rejects(b(s=>s.send(yard,gift)),/网络/)
 const id=await b(s=>s.send(yard,gift))
 assert.equal(trace,1)
 assert.equal((await a(s=>s.room())).gifts.length,0)
 db.mediaChecked({trace_id:'1',errcode:0,result:{suggest:'pass'}})
 const snapshot=await a(s=>s.room())
 assert(await a(s=>s.current(snapshot)))
 const received=snapshot.gifts
 assert.equal(received.length,1)
 assert.equal(received[0].slot,5)
 assert(!('text' in received[0]))
 assert.deepEqual(received[0].strokes,gift.strokes)
 const foreign=(await c(s=>s.room(yard))).gifts[0]
 assert(foreign.sealed&&!foreign.strokes&&!foreign.from&&!foreign.text)
 await assert.rejects(c(s=>s.change('remove',{id})))
 clock=Date.parse('2027-02-05T18:00:00+08:00')
 const second=device('host')
 assert.equal((await second(s=>s.room())).gifts[0].text,gift.text)
 await second(s=>s.change('read',{id}))
 assert((await a(s=>s.room())).gifts[0].read)
 await b(s=>s.change('remove',{id}))
 assert(!await a(s=>s.current(snapshot)))
 assert.equal((await second(s=>s.room())).gifts.length,0)
 console.log('Client / loopback HTTP / SQLite: lost response, privacy, new session, read and revoke OK')
}
server.listen(0,'127.0.0.1',()=>run().finally(()=>{server.close();db.close()}))
