const {timingSafeEqual}=require('node:crypto')
const appid='wx422c723aa4f9343b'
function check(condition){if(!condition)throw Error('invalid request')}
function wechat(env,request=fetch){
 const secret=env.WX_APP_SECRET,token=env.WX_PUSH_TOKEN,key=env.WX_PUSH_AES
 check(secret&&token&&key?.length===43)
 const wx=require('@wecom/crypto')
 let cached,expires=0,refreshing
 async function call(path,body){
  const response=await request('https://api.weixin.qq.com/'+path,{
   method:body?'POST':'GET',redirect:'error',signal:AbortSignal.timeout(6000),
   headers:{'content-type':'application/json'},body:body&&JSON.stringify(body)
  })
  check(response.ok)
  const data=await response.json()
  if(data.errcode===40001||data.errcode===42001)expires=0
  check(!data.errcode)
  return data
 }
 async function access(){
  if(Date.now()<expires)return cached
  if(!refreshing)refreshing=call('cgi-bin/stable_token',{grant_type:'client_credential',appid,secret})
   .then(data=>{
    check(data.access_token&&Number(data.expires_in)>60)
    cached=data.access_token
    expires=Date.now()+(data.expires_in-60)*1000
    return cached
   }).finally(()=>refreshing=null)
  return refreshing
 }
 async function audit(openid,scene,method,fields){
  return call('wxa/'+method+'?access_token='+encodeURIComponent(await access()),{openid,scene,version:2,...fields})
 }
 function verify(query,cipher){
  const {timestamp,nonce}=query
  check(timestamp&&nonce&&Math.abs(Date.now()/1000-Number(timestamp))<300)
  const signature=cipher?query.msg_signature:query.signature
  const expected=wx.getSignature(token,timestamp,nonce,cipher||'')
  check(typeof signature==='string'&&signature.length===expected.length&&timingSafeEqual(Buffer.from(signature),Buffer.from(expected)))
 }
 return {
  async login(code){
   const data=await call('sns/jscode2session?'+new URLSearchParams({appid,secret,js_code:code,grant_type:'authorization_code'}))
   check(typeof data.openid==='string'&&data.openid)
   return data.openid
  },
  async text(openid,content,scene=4){
   if(!content.trim())return 'pass'
   const data=await audit(openid,scene,'msg_sec_check',{content})
   check(data.errcode===0&&data.result?.suggest)
   return data.result.suggest
  },
  async image(openid,url){
   const data=await audit(openid,4,'media_check_async',{media_type:2,media_url:url})
   check(data.errcode===0&&data.trace_id)
   return data.trace_id
  },
  echo(query){
   verify(query)
   check(typeof query.echostr==='string')
   return query.echostr
  },
  event(query,body){
   check(typeof body.Encrypt==='string'&&body.Encrypt)
   verify(query,body.Encrypt)
   const {message,id}=wx.decrypt(key,body.Encrypt)
   check(id===appid)
   const event=JSON.parse(message)
   if(event.Event!=='wxa_media_check')return null
   check(event.appid===appid&&event.version===2&&event.MsgType==='event')
   return event
  }
 }
}
module.exports=wechat
