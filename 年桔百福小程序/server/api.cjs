const http=require('node:http')
const {randomBytes}=require('node:crypto')
const ledger=require('./ledger.cjs')
const wechat=require('./wechat.cjs')
const opaque=()=>randomBytes(32).toString('hex')
function fail(status,message){throw Object.assign(Error(message),{status})}
function handler(db,wx,origin,now=Date.now){
 if(!origin||new URL(origin).origin!==origin||!origin.startsWith('https://'))throw Error('需要独立 HTTPS 域名')
 const sessions=new Map(),files=new Map(),sending=new Map()
 function issue(map,fields,ttl){
  for(const [k,v] of map)if(v.until<=now())map.delete(k)
  if(map.size>=10000)fail(503,'请求繁忙，请稍后重试')
  const key=opaque()
  map.set(key,{...fields,until:now()+ttl})
  return key
 }
 function valid(map,key){
  const entry=map.get(key)
  if(entry&&entry.until>now())return entry
 }
 async function platform(task){
  try{return await task()}catch{fail(503,'微信服务暂不可用，请稍后重试')}
 }
 async function moderate(user,id){
  const {from,text}=db.inspection(id,false)
  const verdict=await platform(()=>wx.text(user,[from,text].filter(Boolean).join('\n')))
  if(verdict!=='pass'){
   db.textChecked(id,verdict)
   return
  }
  const key=issue(files,{id},31*60000)
  try{
   const trace=await platform(()=>wx.image(user,origin+'/proof/'+key))
   db.textChecked(id,'pass',trace)
  }catch(error){files.delete(key);throw error}
 }
 async function action(path,data,bearer){
  if(path==='/login'){
   if(typeof data.code!=='string'||!data.code||data.code.length>256)fail(400,'登录凭据无效')
   const user=await platform(()=>wx.login(data.code))
   return {token:issue(sessions,{user},90*60000)}
  }
  const session=valid(sessions,/^Bearer ([a-f0-9]{64})$/.exec(bearer)?.[1])
  if(!session)fail(401,'请重新登录')
  const {user}=session
  switch(path){
   case '/yard':return db.yard(user,data.invite,data.offset)
   case '/enroll':return {yard:db.enroll(user)}
   case '/send':{
    const id=db.submit(user,data.invite,data.ticket,data.gift)
    const state=db.state(id)
    if(state.status==='pending'&&!state.queued){
     if(!sending.has(id))sending.set(id,moderate(user,id).finally(()=>sending.delete(id)))
     await sending.get(id)
    }
    return {id,status:db.state(id).status}
   }
   case '/move':db.move(user,data.items);break
   case '/read':db.read(user,data.id);break
   case '/remove':db.remove(user,data.id);break
   case '/report':db.report(user,data.id);break
   case '/sign':
    if(typeof data.name!=='string'||data.name.length>12)fail(400,'请检查署名')
    if(await platform(()=>wx.text(user,data.name,1))!=='pass')fail(400,'署名未通过检查')
    db.sign(user,data.name);break
   default:fail(404,'没有此操作')
  }
  return {ok:true}
 }
 return async(req,res)=>{
  function reply(code,body,type='application/json'){
   res.writeHead(code,{'Cache-Control':'no-store','Content-Type':type,'X-Content-Type-Options':'nosniff'})
   res.end(type==='application/json'?JSON.stringify(body):body)
  }
  try{
   const url=new URL(req.url,origin)
   const path=url.pathname,query=Object.fromEntries(url.searchParams)
   if(req.method==='GET'&&path==='/push')return reply(200,wx.echo(query),'text/plain')
   if(req.method==='GET'&&path.startsWith('/proof/')){
    const proof=valid(files,path.slice(7))
    if(!proof||db.state(proof.id).status!=='pending')fail(404,'未找到')
    return reply(200,db.inspection(proof.id).image,'image/png')
   }
   if(req.method!=='POST')fail(405,'不支持此操作')
   let size=0
   const chunks=[]
   for await(const chunk of req){
    if((size+=chunk.length)>256*1024)fail(413,'记录过大')
    chunks.push(chunk)
   }
   const data=JSON.parse(Buffer.concat(chunks).toString())
   if(!data||typeof data!=='object'||Array.isArray(data))fail(400,'请检查输入')
   if(path==='/push'){
    const event=wx.event(query,data)
    if(event)db.mediaChecked(event)
    return reply(200,'success','text/plain')
   }
   reply(200,await action(path,data,req.headers.authorization))
  }catch(e){
   if(e.status)return reply(e.status,{error:e.message})
   if(e.errcode===2067||e.code==='SQLITE_CONSTRAINT_UNIQUE')return reply(409,{error:'位置已变动，请刷新'})
   reply(400,{error:'请求无效或当前无权操作，请刷新'})
  }
 }
}
if(require.main===module){
 const env=process.env
 if(!env.PINGAN_DB||!require('node:path').isAbsolute(env.PINGAN_DB))throw Error('请指定私有数据库的绝对路径')
 const wx=wechat(env)
 const server=http.createServer({requestTimeout:15000},handler(ledger(env.PINGAN_DB),wx,env.PINGAN_ORIGIN))
 server.listen(Number(env.PORT||8080),'127.0.0.1')
}
module.exports=handler
