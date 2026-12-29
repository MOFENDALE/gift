// shortcut: 仅供游客工程本机流程验收。正式小院必须改用服务端鉴权与服务端时间。
const HOME='pingan74:home'
const id=()=>Date.now().toString(36)+'-'+Math.random().toString(36).slice(2)
function ensure(){
  const current=wx.getStorageSync(HOME)
  if(current)return current
  const token=id()
  wx.setStorageSync(HOME,token)
  return token
}
function entries(token){
  if(!token||token!==wx.getStorageSync(HOME))throw Error('此邀请未连接跨设备服务')
  return wx.getStorageSync('pingan74:list:'+token)||[]
}
function items(token,publicOnly=false){
  return entries(token).filter(e=>!publicOnly||e.publish===true).map(e=>e.id)
}
const record=key=>wx.getStorageSync('pingan74:item:'+key)
function send(token,g){
  const keys=entries(token)
  if(keys.some(e=>e.id===g.id))return
  if(record(g.id))throw Error('编号冲突，请重新进入')
  wx.setStorageSync('pingan74:item:'+g.id,g)
  try{wx.setStorageSync('pingan74:list:'+token,keys.concat({id:g.id,publish:g.publish===true}))}
  catch(error){wx.removeStorageSync('pingan74:item:'+g.id);throw error}
}
function remove(token,key){
  const keys=entries(token)
  if(!keys.some(e=>e.id===key))return
  wx.setStorageSync('pingan74:list:'+token,keys.filter(e=>e.id!==key))
  try{wx.removeStorageSync('pingan74:item:'+key)}
  catch(error){wx.setStorageSync('pingan74:list:'+token,keys);throw error}
}
module.exports={HOME,id,ensure,items,record,send,remove}
