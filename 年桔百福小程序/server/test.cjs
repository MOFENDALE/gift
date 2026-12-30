const assert=require('node:assert/strict')
const {Readable}=require('node:stream')
const {randomBytes}=require('node:crypto')
const {join}=require('node:path')
const {tmpdir}=require('node:os')
const {mkdtempSync,unlinkSync,rmdirSync}=require('node:fs')
const cipher=require('@wecom/crypto')
const handler=require('./api.cjs'),ledger=require('./ledger.cjs'),wechat=require('./wechat.cjs')

async function test(){
 const appid='wx422c723aa4f9343b',key=randomBytes(32).toString('base64url').replaceAll('-','+').replaceAll('_','/'),token=randomBytes(18).toString('hex')
 const config={WX_APP_SECRET:randomBytes(18).toString('hex'),WX_PUSH_AES:key,WX_PUSH_TOKEN:token}
 const dir=mkdtempSync(join(tmpdir(),'pingan-')),file=join(dir,'db')
 let clock=0,db=ledger(file,()=>clock),index=0,proof,breakNetwork=false
 const provider=wechat(config,async(url,opts)=>{
  const req=new URL(url)
  const body=opts.body&&JSON.parse(opts.body)
  if(breakNetwork)throw Error('offline')
  function response(data){return {ok:true,json:async()=>data}}
  switch(req.pathname){
   case '/sns/jscode2session':
    assert.equal(req.searchParams.get('appid'),appid)
    return response({openid:req.searchParams.get('js_code'),session_key:'do-not-return'})
   case '/cgi-bin/stable_token':return response({access_token:'access',expires_in:7200})
   case '/wxa/msg_sec_check':return response({errcode:0,result:{suggest:body.content.includes('拒绝')?'risky':'pass'}})
   case '/wxa/media_check_async':
    proof=new URL(body.media_url).pathname
    return response({errcode:0,trace_id:String(++index)})
   default:throw Error('unsupported')
  }
 })
 const serve=()=>handler(db,provider,'https://test.invalid',()=>clock)
 let app=serve()
 async function post(url,data={},bearer,status=200,method='POST'){
  const req=Readable.from([Buffer.from(JSON.stringify(data))])
  Object.assign(req,{url,method,headers:{authorization:'Bearer '+bearer}})
  let code,result
  await app(req,{writeHead(c,h){code=c;assert.equal(h['Cache-Control'],'no-store')},end(b){result=b}})
  assert.equal(code,status,url)
  return Buffer.isBuffer(result)||result==='success'?result:JSON.parse(result)
 }
 async function login(code){
  const answer=await post('/login',{code})
  assert.deepEqual(Object.keys(answer),['token'])
  return answer.token
 }
 async function callback(trace_id,status=200,valid=true){
  const message={Event:'wxa_media_check',MsgType:'event',appid,version:2,trace_id,errcode:0,result:{suggest:'pass'}}
  const Encrypt=cipher.encrypt(key,JSON.stringify(message),appid)
  const timestamp=String(Math.floor(Date.now()/1000)),nonce='123'
  const msg_signature=valid?cipher.getSignature(token,timestamp,nonce,Encrypt):''
  return post('/push?'+new URLSearchParams({timestamp,nonce,msg_signature}),{Encrypt},null,status)
 }
 try{
  const a=await login('a'),b=await login('b'),c=await login('c')
  await post('/enroll',{user:'a'},null,401)
  const {yard:invite}=await post('/enroll',{},a)
  assert.equal((await post('/yard',{},b)).yard,null)
  await post('/sign',{name:'团团'},a)
  await post('/sign',{name:'拒绝'},a,400)
  const gift={strokes:[[[40,40,10],[140,222,17]]],frame:2,slot:8,preset:false,publish:false,black:false,from:'亲友',text:'私信'}
  const send={invite,gift,ticket:'first'}
  await post('/send',{...send,gift:{...gift,strokes:[[[10,10,10]]]}},b,400)
  breakNetwork=true
  await post('/send',send,b,503)
  breakNetwork=false
  const [first,again]=await Promise.all([post('/send',send,b),post('/send',send,b)])
  assert.deepEqual(first,again)
  assert.equal(index,1)
  assert.equal(first.status,'pending')
  const {id}=first
  assert.equal((await post(proof,{},null,200,'GET')).readUInt32BE(16),1000)
  await callback('1',400,false)
  assert.deepEqual((await post('/yard',{},a)).gifts,[])
  await callback('1')
  await post(proof,{},null,404,'GET')
  const room=await post('/yard',{now:Infinity},a)
  assert.equal(room.owner,'团团')
  assert.equal(room.gifts[0].slot,8)
  assert.equal(room.gifts[0].frame,2)
  assert(!('text' in room.gifts[0]))
  assert((await post('/yard',{invite},b)).gifts[0].own)
  const visible=(await post('/yard',{invite,user:'a'},c)).gifts[0]
  assert(visible.sealed&&!visible.strokes&&!visible.from&&!visible.text)
  await post('/read',{id},a,400)
  await post('/remove',{id},c,400)
  await post('/move',{items:[{id,slot:2}]},b,400)
  await post('/report',{id},a)
  assert.equal((await post('/send',{invite,ticket:'bad',gift:{...gift,text:'拒绝'}},b)).status,'rejected')
  const batch=await Promise.all(Array.from({length:5},(_,i)=>post('/send',{invite,ticket:'next'+i,gift:{...gift,publish:true}},c)))
  for(let i=2;i<=6;i++)await callback(String(i))
  await post('/move',{items:[{id,slot:0}]},a,409)
  assert.equal((await post('/yard',{},a)).gifts[0].slot,8)
  await post('/move',{items:[{id,slot:null},{id:batch[0].id,slot:8}]},a)
  assert.equal((await post('/yard',{},a)).gifts[0].slot,null)
  for(let i=6;i<200;i++){
   const receipt=db.submit('b',invite,String(i),gift)
   db.textChecked(receipt,'pass','trace'+i)
   db.mediaChecked({trace_id:'trace'+i,errcode:0,result:{suggest:'pass'}})
  }
  let page=[],result
  do{result=await post('/yard',{offset:page.length},a);page.push(...result.gifts)}while(result.more)
  assert.equal(page.length,200)
  assert.equal(new Set(page.filter(g=>g.slot!==null).map(g=>g.slot)).size,50)
  assert.equal(new Set(page.map(g=>g.id)).size,200)
  clock=Date.parse('2027-02-05T18:00:00+08:00')
  await post('/yard',{},a,401)
  const renewal=await login('a')
  await post('/read',{id},renewal)
  db.close()
  db=ledger(file,()=>clock)
  app=serve()
  const restored=await login('a')
  const letter=(await post('/yard',{},restored)).gifts[0]
  assert(letter.read&&letter.text===gift.text)
  const guest=await login('b')
  assert(!('text' in (await post('/yard',{invite},guest)).gifts[0]))
  await post('/remove',{id},guest)
  await callback('1')
  await post('/send',send,guest,400)
  assert(!(await post('/yard',{},restored)).gifts.some(g=>g.id===id))
  console.log('HTTP handler / signed encrypted callback / restart / 200 receipts OK (offline WeChat fixtures)')
 }finally{
  db.close()
  unlinkSync(file)
  rmdirSync(dir)
 }
}
test().catch(error=>{console.error(error);process.exitCode=1})
