'use strict'
window.EveShow = (() => {
  const yard=document.getElementById('yard')
  const sound=document.getElementById('sound')
  const caption=document.getElementById('cue')
  const acts=[[0,'闻鼓醒神'],[56,'碎步出狮'],[138,'抖鬃亮相'],[193,'探福'],[280,'跃起取福'],[365,'衔信送福'],[489,'沉身拜年'],[553,'福到门前']]
  let video, audible=true, generation=0
  function audio(on) {
    audible=on
    if(video) video.muted=!on
    sound.textContent=on?'关锣鼓':'听锣鼓'
    sound.setAttribute('aria-pressed',String(on))
  }
  sound.onclick=()=>audio(!audible)
  return {
    route(view) {
      generation++
      video=null
      sound.hidden=!['card','play','show'].includes(view)
      yard.classList.toggle('festival',!sound.hidden)
      document.body.classList.toggle('unseal',view==='read')
      yard.classList.remove('accent','taking')
    },
    play(v,failed) {
      video=v
      audio(audible)
      const id=++generation
      const play=()=>v.play().catch(err=>{
        if(id!==generation) return
        if(err.name!=='NotAllowedError')return failed()
        audio(false)
        v.play().catch(()=>{if(id===generation)failed()})
      })
      // Let the first alpha frame and the court composite before the audio clock runs.
      const deadline=performance.now()+2500
      let stable=0, last=0
      const ready=now=>{
        if(id!==generation)return
        stable=v.readyState>=3 && !v.seeking && now-last<48 ? stable+1 : 0
        last=now
        if(stable>=4 || now>=deadline)play()
        else requestAnimationFrame(ready)
      }
      requestAnimationFrame(ready)
    },
    cue(f) {
      const [,text]=acts.findLast(([t])=>f>=t)
      if(caption.textContent!==text)caption.textContent=text
      yard.classList.toggle('accent',(f>=160&&f<180)||(f>=317&&f<333)||(f>=550&&f<576))
      yard.classList.toggle('taking',f>=171&&f<339)
    }
  }
})()
