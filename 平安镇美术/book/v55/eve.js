'use strict'
window.EveShow = (() => {
  const yard=document.getElementById('yard')
  const sound=document.getElementById('sound')
  const caption=document.getElementById('cue')
  const acts=[[0,'闻鼓醒神'],[56,'碎步出狮'],[138,'抖鬃亮相'],[193,'探福'],[280,'跃起取福'],[365,'衔信送福'],[489,'沉身拜年'],[553,'福到门前']]
  let video, audible=true
  function audio(on) {
    audible=on
    if(video) video.muted=!on
    sound.textContent=on?'关锣鼓':'听锣鼓'
    sound.setAttribute('aria-pressed',String(on))
  }
  sound.onclick=()=>audio(!audible)
  return {
    route(view) {
      video=null
      sound.hidden=!['card','play','show'].includes(view)
      yard.classList.toggle('festival',!sound.hidden)
      document.body.classList.toggle('unseal',view==='read')
      yard.classList.remove('accent','taking')
    },
    play(v,failed) {
      video=v
      audio(audible)
      v.play().catch(err=>{
        if(video!==v) return
        if(err.name!=='NotAllowedError')return failed()
        audio(false)
        v.play().catch(failed)
      })
    },
    cue(f) {
      const [,text]=acts.findLast(([t])=>f>=t)
      if(caption.textContent!==text)caption.textContent=text
      yard.classList.toggle('accent',(f>=160&&f<180)||(f>=317&&f<333)||(f>=550&&f<576))
      yard.classList.toggle('taking',f>=171&&f<339)
    }
  }
})()
