const {PGlite}=require('@electric-sql/pglite')
const {readFileSync}=require('node:fs')
const assert=require('node:assert/strict')
const service=require('./functions/baifu/service')
;(async()=>{
 const pg=new PGlite()
 await pg.exec("CREATE ROLE baifu_service; CREATE ROLE visitor")
 for(let i=0;i<2;i++)await pg.exec(readFileSync(__dirname+'/001.sql','utf8'))
 await pg.exec('SET ROLE visitor')
 await assert.rejects(pg.query('SELECT * FROM baifu.gifts'))
 await pg.exec('SET ROLE baifu_service')
 let t=0,clock=0
 const api=service(fn=>pg.transaction(fn),{
  text:async(_,s)=>s.includes('拒绝')?'risky':'pass',upload:async()=>'/proof',image:async()=>''+(++t),remove:async()=>{}
 },()=>clock)
 const act=(user,a,d)=>api.action({APPID:'wx422c723aa4f9343b',OPENID:user},a,d)
 const {yard:invite}=await act('owner','enroll')
 const gift={preset:false,black:false,publish:false,from:'试写',text:'私信',slot:2,strokes:[[[54,120,15],[400,600,12]]]}
 const send=(u,ticket,extra)=>act(u,'send',{invite,ticket,gift:{...gift,...extra}})
 const approve=trace_id=>api.media({errcode:0,trace_id:String(trace_id),result:{suggest:'pass'}})
 await assert.rejects(api.action({OPENID:'owner'},'yard'))
 await assert.rejects(send('a','bad',{strokes:[]}))
 const [a,b]=await Promise.all([send('a','1'),send('b','1',{publish:true})])
 assert.equal((await send('a','1')).id,a.id)
 await assert.rejects(send('a','1',{from:'伪造'}))
 assert.equal((await act('owner','yard')).gifts.length,0)
 await Promise.all([approve(1),approve(2)])
 const read=()=>act('owner','yard')
 const before=await read()
 assert.equal(before.gifts.length,2)
 assert(!('text' in before.gifts[0]))
 assert.equal(new Set(before.gifts.map(i=>i.slot)).size,2)
 const outsider=(await act('other','yard',{invite})).gifts
 assert(outsider[0].sealed&&!outsider[0].strokes&&outsider[1].strokes&&!outsider[1].from)
 await assert.rejects(act('owner','read',a))
 await assert.rejects(act('other','remove',a))
 await assert.rejects(act('owner','move',{items:[{id:a.id,slot:5},{id:b.id,slot:5}]}))
 await act('owner','move',{items:before.gifts.map((v,i)=>({id:v.id,slot:before.gifts[1-i].slot}))})
 await act('owner','report',a)
 clock=Date.parse('2027-02-05T18:00:00+08:00')
 const snapshot=await read()
 const ack=await act('owner','read',{id:a.id,version:snapshot.version})
 assert.equal(ack.version,(await read()).version,'首次导出使用的版本应有效')
 assert.equal((await read()).gifts[0].text,gift.text)
 await act('a','remove',a);await approve(1)
 await assert.rejects(send('a','1'))
 assert.equal((await send('b','2',{text:'拒绝'})).status,'rejected')
 await assert.rejects(send('b','2',{text:'改好'}))
 const fixed=await send('b','3',{text:'改好'})
 assert.equal((await send('b','3',{text:'改好'})).id,fixed.id)
 await api.media({errcode:0,trace_id:String(t),result:{suggest:'risky'}})
 assert.equal((await act('b','yard',{invite,receipt:fixed.id})).delivery.status,'rejected')
 assert(!(await act('other','yard',{invite,receipt:fixed.id})).delivery)
 for(let i=1;i<200;i++){await send('a','bulk'+i);await approve(t)}
 let rows=[],page
 do{page=await act('owner','yard',{offset:rows.length});rows.push(...page.gifts)}while(page.more)
 assert.equal(rows.length,200)
 assert.equal(rows.filter(i=>i.slot!==null).length,50)
 assert.equal(new Set(rows.map(i=>i.id)).size,200)
 const home=await act('owner','yard',{compact:true})
 assert.equal(home.gifts.length,200)
 assert.equal(home.gifts.filter(g=>g.strokes).length,50)
 assert(!home.more)
 const ids=home.gifts.slice(-25).map(g=>g.id)
 assert.equal((await act('owner','details',{ids,version:home.version})).gifts.length,25)
 await assert.rejects(act('other','details',{ids,version:home.version}))
 // 从实际写福页、院主页和导出页走云接口。仅替换微信 transport 和画布编码。
 const app={},calls=[]
 let user='owner',screen,lost=false,exports=0
 global.getApp=()=>app
 global.wx={hideShareMenu(){},getStorageSync(){},navigateBack(){},showToast(){},
  canvasToTempFilePath:r=>{exports++;r.success({tempFilePath:'offline'});r.complete()},
  cloud:{init(){},callFunction:async({data:{action,data}})=>{
   calls.push(action)
   const reply=await act(user,action,data)
   if(lost){lost=false;throw Error('丢失回执')}
   return {result:{ok:true,data:reply}}
  }}}
 global.Page=p=>{screen=p;p.setData=o=>Object.assign(p.data,o)}
 require('../app/config').envId=Symbol('offline')
 const client=require('../app/service')
 const room=await client.room()
 assert.deepEqual(calls,['yard'])
 assert.equal(room.gifts.length,200)
 assert.equal((await client.details(room,room.gifts.slice(-25)))[0].text,gift.text)
 require('../app/pages/yard')
 const tree=screen
 tree.room=app.room=room;tree.gifts=room.gifts;tree.data.night=true
 await tree.next()
 assert(tree.gifts[0].read)
 require('../app/pages/art')
 const art=screen
 art.room=room;art.data.count=200
 await art.exportArt()
 assert.equal(exports,1)
 assert.equal(art.data.file,'offline')
 user='writer'
 require('../app/pages/write')
 const write=screen
 write.onLoad({invite});write.readyFu=true
 let delivered
 write.getOpenerEventChannel=()=>({emit:(_,id)=>{delivered=id}})
 write.note='拒绝';await write.send()
 assert.match(write.data.sendError,/审核未通过/)
 const rejected=write.id
 write.note='修改';lost=true
 await write.send()
 assert.match(write.data.sendError,/连接失败/)
 assert.notEqual(write.id,rejected)
 const nextTicket=write.id,prior=t
 await write.send()
 assert.equal(write.id,nextTicket);assert.equal(t,prior)
 assert.equal((await client.room(invite,delivered)).delivery.status,'pending')
 await approve(t)
 const receipt=(await client.room(invite,delivered)).delivery
 assert.equal(receipt.status,'pass');assert.equal(receipt.slot,null)
 user='owner'
 await act('owner','remove',{id:ids[0]})
 assert(!await client.current(room))
 art.ctx={clearRect(){}}
 art.refresh=()=>{}
 await art.exportArt()
 assert.equal(exports,1);assert.equal(art.data.file,'')
 await assert.rejects(act('owner','details',{ids,version:home.version}))
 await assert.rejects(act('owner','read',{id:ids[1],version:home.version}))
 await pg.close()
 console.log('PGlite: role isolation, slot collision, rollback, first export after read, revoke, retry after rejection, lost receipt, compact 200 / 50 slots OK')
})().catch(e=>{console.error(e.message,e.code,e.stack.slice(0,450));process.exitCode=1})
