// 预开声时沿用原片音轨。静音起播后才开声，避免切换正在送画的视频输出时钟。
;(() => {
  'use strict'
  function attach(video, src, {onBlocked}={}) {
    const events=new AbortController()
    const listen=(name,fn)=>video.addEventListener(name,fn,{signal:events.signal})
    let sound=null, muted=video.muted, ticket=0, corrected=0
    const stopped=()=>video.paused || video.ended || video.seeking || document.hidden

    function hush() {
      if(!sound)return
      ticket++
      sound.muted=true
      sound.pause()
    }
    function release() {
      if(!sound)return
      hush()
      sound.onerror=null
      sound.removeAttribute('src')
      sound.load()
      sound=null
    }
    function failed() {
      release()
      if(muted || events.signal.aborted)return
      muted=video.muted=true
      onBlocked?.()
    }
    // 本机 Edge 重新送音后约 75ms 音频时钟才走动。倍率换算到片内时间。
    function locate() {
      sound.playbackRate=video.playbackRate
      sound.currentTime=Math.min(video.duration||Infinity,video.currentTime+.075*video.playbackRate)
    }
    function start() {
      if(!sound || muted || !sound.paused || stopped())return
      const id=++ticket
      corrected=0
      locate()
      sound.muted=false
      sound.play().then(()=>{
        if(id===ticket)sync()
      },()=>{
        if(id===ticket)failed()
      })
    }
    function sync() {
      if(!sound || muted)return
      if(stopped()) {
        if(!sound.paused)hush()
        return
      }
      if(sound.paused || sound.seeking || sound.readyState<2)return
      const error=(sound.currentTime-video.currentTime)/video.playbackRate
      const now=performance.now()
      // 把定位后短暂的输出等待与持续漂移分开，避免连续 seek 卡在同一处。
      if((error<-.042 || error>.070) && now-corrected>125) {
        corrected=now
        locate()
      }
    }
    function mute(value) {
      if(events.signal.aborted)return
      muted=!!value
      if(muted) {
        video.muted=true
        hush()
        return
      }
      if(!sound) {
        if(video.paused || !video.muted) {
          video.muted=false
          return
        }
        if(window.navigator?.userActivation?.isActive===false) {
          failed()
          return
        }
        sound=document.createElement('audio')
        sound.preload='none'
        sound.muted=true
        sound.onerror=failed
        sound.src=src
      }
      start()
    }
    function destroy() {
      if(events.signal.aborted)return
      events.abort()
      video.muted=true
      release()
    }
    listen('playing',start)
    listen('pause',()=>{if(video.paused)hush()})
    listen('ended',hush)
    listen('waiting',()=>{if(video.readyState<3)hush()})
    listen('seeking',hush)
    listen('seeked',start)
    listen('ratechange',()=>{if(sound)sound.playbackRate=video.playbackRate})
    return {mute,sync,destroy}
  }
  window.LionVoice=Object.freeze({attach})
})()
