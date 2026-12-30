const {unit}=require('./config')
// 每个页面最多一个未结束的请求。仅由已说明体验内容的自愿按钮调用。
function watch(page){
  const adUnitId=unit('C')
  if(!adUnitId||!wx.createRewardedVideoAd||!wx.getAppBaseInfo)return Promise.resolve('disabled')
  const [major,minor,patch]=wx.getAppBaseInfo().SDKVersion.split('.').map(Number)
  if(!(major>3||major===3&&(minor>7||minor===7&&patch>=7)))return Promise.resolve('disabled')
  if(page.cancelReward)return Promise.resolve('busy')
  return new Promise(resolve=>{
    let ad,finished=false
    function finish(status){
      if(finished)return
      finished=true
      clearTimeout(timer)
      delete page.cancelReward
      resolve(status)
      if(ad)ad.destroy()
    }
    const fail=()=>finish('unavailable')
    const timer=setTimeout(fail,10000)
    page.cancelReward=()=>finish('cancelled')
    try{
      ad=wx.createRewardedVideoAd({adUnitId,disableFallbackSharePage:true,multiton:true})
      ad.onClose(r=>finish(r&&r.isEnded===true?'completed':'cancelled'))
      ad.onError(fail)
      ad.load().then(()=>{
        if(!finished)return ad.show().then(()=>clearTimeout(timer))
      }).catch(fail)
    }catch(e){fail()}
  })
}
module.exports={watch}
