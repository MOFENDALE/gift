// 完全离线。组件生命周期测试仅使用不透明对象，不产生广告单元或权益。
const assert=require('node:assert/strict')
const config=require('../app/ads/config')
let component
global.Component=c=>{component=c}
function mount(placement){
  const ctx={...component.methods,data:{...component.data,placement},setData(p){Object.assign(this.data,p)}}
  component.lifetimes.attached.call(ctx)
  return ctx
}
async function run(){
  require('../app/ads/slot')
  for(const p of ['A','B','C','D'])assert.equal(mount(p).data.id,'')
  assert.equal(await require('../app/ads/reward').watch({}),'disabled')
  config.unit=()=>Object.freeze({})
  for(const file of ['slot','reward'])delete require.cache[require.resolve('../app/ads/'+file)]
  require('../app/ads/slot')
  const {watch}=require('../app/ads/reward')
  global.wx={canIUse:()=>true,getAppBaseInfo:()=>({SDKVersion:'3.8.0'})}
  for(const p of ['A','B']){
    const empty=mount(p)
    empty.collapse({detail:{errCode:1004}})
    empty.readyAd()
    assert(empty.data.collapsed&&!empty.data.loaded)
    const shown=mount(p)
    shown.readyAd()
    assert(shown.data.loaded)
    shown.collapse()
    assert(shown.data.collapsed)
    const cancel=mount(p)
    component.lifetimes.detached.call(cancel)
    cancel.readyAd()
    assert(!cancel.data.loaded)
  }
  let tick
  const timeout=global.setTimeout
  global.setTimeout=f=>{tick=f}
  const late=mount('A')
  global.setTimeout=timeout
  tick();late.readyAd()
  assert(late.data.collapsed&&!late.data.loaded)
  const page={}
  let close,destroyed=0
  wx.createRewardedVideoAd=()=>({onClose:f=>{close=f},onError(){},load:async()=>{},show:async()=>{},destroy(){destroyed++}})
  for(const [event,result] of [[null,'cancelled'],[{isEnded:false},'cancelled'],[{isEnded:true},'completed']]){
    const promise=watch(page)
    assert.equal(await watch(page),'busy')
    close(event);close(event)
    assert.equal(await promise,result)
  }
  assert.equal(destroyed,3)
  wx.createRewardedVideoAd=()=>{throw Error('unavailable')}
  assert.equal(await watch(page),'unavailable')
  assert(!page.cancelReward)
  console.log('Ads off, no fill, timeout, lifecycle and voluntary player status OK')
}
run()
