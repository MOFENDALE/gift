const cloud=require('wx-server-sdk')
const {Pool}=require('pg')
const {randomUUID}=require('node:crypto')
const wechat=require('./wechat.cjs')
const paint=require('./paint')
const service=require('./service')
cloud.init({env:cloud.DYNAMIC_CURRENT_ENV})
let api,wx
function init(){
 if(api)return
 const env=process.env
 for(const key of ['PGHOST','PGPORT','PGDATABASE','PGUSER','PGPASSWORD'])if(!env[key])throw Error('PG configuration missing')
 wx=wechat(env)
 const pool=new Pool({max:2,connectionTimeoutMillis:4500,idleTimeoutMillis:10000,
  ssl:{rejectUnauthorized:true,ca:env.PG_CA?.replace(/\\n/g,'\n')}})
 pool.on('error',()=>console.error('PG connection unavailable'))
 async function transaction(run){
  const c=await pool.connect()
  try{
   await c.query('BEGIN')
   await c.query("SET LOCAL statement_timeout='6s'")
   const result=await run(c)
   await c.query('COMMIT')
   return result
  }catch(e){await c.query('ROLLBACK');throw e}
  finally{c.release()}
 }
 api=service(transaction,{
  text:wx.text,
  async upload(body){
   const canvas=require('@napi-rs/canvas').createCanvas(1000,1000),c=canvas.getContext('2d')
   c.fillStyle='#a72013';c.fillRect(0,0,1000,1000)
   paint.draw(c,body,0,0,1000)
   const {fileID}=await cloud.uploadFile({cloudPath:'pending/'+randomUUID()+'.png',fileContent:canvas.toBuffer('image/png')})
   return fileID
  },
  async image(user,fileID){
   const {fileList:[entry]}=await cloud.getTempFileURL({fileList:[{fileID,maxAge:1860}]})
   if(entry.status!==0||!entry.tempFileURL.startsWith('https://'))throw Error('proof unavailable')
   return wx.image(user,entry.tempFileURL)
  },
  async remove(fileID){
   try{
    const {fileList:[r]}=await cloud.deleteFile({fileList:[fileID]})
    if(r.status!==0)throw Error()
   }catch{console.error('pending cleanup failed')}
  }
 })
}
function http(statusCode,body){
 return {statusCode,headers:{'Content-Type':'text/plain','Cache-Control':'no-store'},body}
}
exports.main=async event=>{
 if(event?.httpMethod){
  try{
   init()
   const q=event.queryStringParameters||{}
   if(event.httpMethod==='GET')return http(200,wx.echo(q))
   if(event.httpMethod!=='POST'||typeof event.body!=='string'||event.body.length>262144)return http(400,'invalid')
   const body=event.isBase64Encoded?Buffer.from(event.body,'base64').toString():event.body
   const callback=wx.event(q,JSON.parse(body))
   if(callback)await api.media(callback)
   return http(200,'success')
  }catch{return http(503,'unavailable')}
 }
 try{
  init()
  const data=await api.action(cloud.getWXContext(),event.action,event.data)
  return {ok:true,data}
 }catch(e){
  const status=e.status||({'23505':409,'23503':400,'22P02':400}[e.code]||503)
  return {ok:false,status,error:({400:'请检查邀请和输入',403:'当前无权操作',409:'请求已变更，请刷新重试'})[status]||'服务暂不可用，请稍后重试'}
 }
}
