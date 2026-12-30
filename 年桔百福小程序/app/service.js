const store=require('./store')
const {base,envId}=require('./config')
const online=!!(envId||base)
let initialized=false
function preview(){
 return !online&&wx.getAccountInfoSync().miniProgram.envVersion==='develop'
}
let role=1
function actor(n){
 local()
 if(n!==undefined){
  if(![1,2,3].includes(n))throw Error('未知体验身份')
  role=n
 }
 return role
}
function receipt(token){return 'receipt:'+token+(online||role===1?'':':'+role)}
let session,logging
function local(){
 if(!preview())throw Error('尚未连接送福服务')
}
function post(path,data,token){
 return new Promise((resolve,reject)=>{
  if(!/^https:\/\/[^/]+/.test(base))return reject(Error('检查服务域名'))
  wx.request({url:base+'/'+path,method:'POST',timeout:9000,data,
   header:token?{Authorization:'Bearer '+token}:{},
   success:r=>{
    if(r.statusCode===200&&r.data&&typeof r.data==='object')return resolve(r.data)
    const e=Error(r.data&&r.data.error||'服务暂不可用')
    e.status=r.statusCode;reject(e)
   },fail:()=>reject(Error('网络中断，请重试'))})
 })
}
async function login(){
 if(!logging)logging=new Promise((resolve,reject)=>wx.login({
  timeout:8000,success:r=>r.code?resolve(r.code):reject(Error('微信登录失败')),fail:()=>reject(Error('微信登录失败'))
 })).then(code=>post('login',{code})).then(r=>{
  if(!r.token)throw Error('登录已失效')
  return session=r.token
 }).finally(()=>{logging=null})
 return logging
}
async function call(path,data){
 if(envId){
  if(base)throw Error('请只配置一个服务环境')
  let result
  try{
   if(!initialized){wx.cloud.init({env:envId,traceUser:false});initialized=true}
   result=(await wx.cloud.callFunction({name:'baifu',data:{action:path,data}})).result
  }catch(e){throw Error('连接失败，请检查网络后重试')}
  if(!result||result.ok!==true||!result.data)throw Error(result&&result.error||'服务暂不可用')
  return result.data
 }
 const token=session||await login()
 try{return await post(path,data,token)}catch(e){
  if(e.status!==401)throw e
  if(session===token)session=null
  return post(path,data,session||await login())
 }
}
function layout(gifts){
 const occupied=new Set(),waiting=[]
 for(const g of gifts){
  if(g.slot===null)continue
  if(!Number.isInteger(g.slot)||g.slot<0||g.slot>=50||occupied.has(g.slot))waiting.push(g)
  else occupied.add(g.slot)
 }
 let slot=0
 for(const g of waiting){
  while(occupied.has(slot))slot++
  g.slot=slot<50?slot++:null
 }
 return gifts
}
async function room(invite,lastId){
 if(online){
  const query=invite?{invite}:{}
  if(envId){
   query.compact=true
   if(invite)query.receipt=lastId||wx.getStorageSync(receipt(invite))||undefined
  }
  const result=await call('yard',query)
  if(!Array.isArray(result.gifts)||invite&&(result.yard!==invite||result.mine))throw Error('邀请已失效')
  while(result.more){
   const page=await call('yard',{...query,offset:result.gifts.length})
   if(page.version!==result.version||page.yard!==result.yard||!page.gifts.length||page.mine!==result.mine)throw Error('小院已更新，请刷新')
   result.gifts.push(...page.gifts)
   result.more=page.more
  }
  result.token=result.yard
  return result
 }
 local()
 const token=invite||wx.getStorageSync(store.HOME)
 const gifts=layout(token?store.items(token).map(store.record):[])
 const revealed=!invite&&!!wx.getStorageSync('eve:'+token)
 const last=invite&&wx.getStorageSync(receipt(token))
 return {token,mine:!invite,owner:wx.getStorageSync('name:'+token),revealed,
  gifts:gifts.map(g=>{
   if(invite){
    const own=g.actor===role||(!g.actor&&last===g.id)
    return g.publish||own?{id:g.id,own,read:own&&g.read,slot:g.slot,publish:g.publish,strokes:g.strokes,black:g.black,preset:g.preset,frame:g.frame}:{slot:g.slot,sealed:true}
   }
   if(!revealed)delete g.text
   return g
  })}
}
async function send(invite,gift){
 if(!invite)throw Error('缺少邀请')
 if(online){
  const r=await call('send',{invite,ticket:gift.id,gift})
  if(r.status==='rejected')throw Error('审核未通过，请修改后重发')
  if(!r.id||!['pending','pass'].includes(r.status))throw Error('未能送达，请检查内容')
  return r.id
 }
 local()
 const all=layout(store.items(invite).map(store.record))
 const free=Array.from({length:50},(_,i)=>i).filter(i=>!all.some(g=>g.slot===i))
 const previous=store.record(gift.id)
 if(previous&&previous.actor!==role)throw Error('送福编号冲突')
 store.send(invite,{...gift,actor:role,slot:free.includes(gift.slot)?gift.slot:(free.length?free[0]:null)})
 return gift.id
}
async function change(path,data={}){
 if(online)return call(path,data)
 local()
 const token=wx.getStorageSync(store.HOME)
 if(path==='enroll')return store.ensure()
 if(path==='withdraw'||path==='amend'){
  const g=store.record(data.id)
  if(!g||g.actor!==role||!store.items(token).includes(g.id))throw Error('仅可管理自己送出的福')
  if(path==='withdraw')return store.remove(token,g.id)
  if(g.read||typeof data.text!=='string'||data.text.length>100)throw Error('这份祝福不可修改')
  return wx.setStorageSync('pingan74:item:'+g.id,{...g,text:data.text})
 }
 if(path==='remove')return store.remove(token,data.id)
 if(path==='sign')return wx.setStorageSync('name:'+token,data.name)
 if(path==='eve')return wx.setStorageSync('eve:'+token,!wx.getStorageSync('eve:'+token))
 if(path==='move'||path==='read'){
  const updates=path==='move'?data.items:[{id:data.id,read:true}]
  const old=updates.map(item=>store.record(item.id))
  let i=0
  try{for(;i<updates.length;i++)wx.setStorageSync('pingan74:item:'+updates[i].id,{...old[i],...updates[i]})}
  catch(e){while(i--)wx.setStorageSync('pingan74:item:'+updates[i].id,old[i]);throw e}
  return
 }
 throw Error('需要连接服务')
}
async function current(snapshot){
 const data=await call('yard',envId?{checkOnly:true}:{})
 return data.mine&&data.yard===snapshot.token&&data.version===snapshot.version
}
async function details(snapshot,items){
 if(!envId)return items
 if(!snapshot.mine||items.length>25)throw Error('无法读取这页祝福')
 const missing=items.filter(g=>!g.strokes).map(g=>g.id)
 const found=new Map()
 while(missing.length){
  const page=await call('details',{ids:missing,version:snapshot.version})
  if(!page.mine||page.yard!==snapshot.token||page.version!==snapshot.version||!page.gifts.length)throw Error('请返回小院刷新')
  for(const gift of page.gifts){
   const i=missing.indexOf(gift.id)
   if(i<0||!gift.strokes)throw Error('请返回小院刷新')
   missing.splice(i,1);found.set(gift.id,gift)
  }
 }
 return items.map(g=>found.get(g.id)||g)
}
module.exports={online,room,send,change,current,details,preview,actor,receipt}
