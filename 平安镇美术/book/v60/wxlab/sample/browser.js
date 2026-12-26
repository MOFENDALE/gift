// 只适配本试样用到的节点和事件。动作、选位与合成仍执行小程序 Page。
window.require=()=>window.module.exports
window.Page=function(page){
  window.trial=page
  const canvas=document.querySelector('#stage')
  const data=page.data
  canvas.createImage=()=>{
    const img=new Image()
    const src=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src')
    Object.defineProperty(img,'src',{set(url){src.set.call(img,'app'+url)}})
    return img
  }
  canvas.requestAnimationFrame=fn=>requestAnimationFrame(fn)
  canvas.cancelAnimationFrame=id=>cancelAnimationFrame(id)
  page.createSelectorQuery=()=>({
    select(){return this},fields(){return this},
    exec(callback){callback([{node:canvas,...canvas.getBoundingClientRect().toJSON()}])}
  })
  for(const el of document.querySelectorAll('button')){
    const loop=el.getAttribute('wx:for')
    if(!loop) continue
    const name=loop.slice(2,-2)
    data[name].forEach((item,i)=>{
      const b=el.cloneNode(true)
      b.dataset.value=name==='family'?item.id:i
      if(name==='family') b.textContent=item.name+' · '+item.short
      if(name==='names'){
        b.querySelector('.strip').style.left=(-2.25*i)+'em'
        b.lastChild.textContent=item
      }
      if(name==='slots') b.firstChild.textContent=item
      el.before(b)
    })
    el.remove()
  }
  const buttons=document.querySelectorAll('button')
  const hint=document.querySelector('.notice')
  hint.onclick=()=>page.retry()
  hint.onkeydown=e=>{if(e.key==='Enter'||e.key===' ') page.retry()}
  buttons.forEach(b=>b.onclick=e=>page.act(e))
  page.setData=values=>{
    Object.assign(data,values)
    hint.textContent=data.hint
    hint.tabIndex=data.error?0:-1
    hint.setAttribute('role',data.error?'button':'status')
    document.querySelector('.give').textContent='试赠 · '+data.names[data.dataIndex]
    for(const b of buttons){
      const {kind,value}=b.dataset
      b.setAttribute('aria-disabled',String(data.busy || data.error))
      if(value===undefined) continue
      const selected=String(data[kind==='index'?'dataIndex':kind])===value
      b.classList.toggle('chosen',selected)
      b.setAttribute('aria-pressed',String(selected))
      if(kind==='slot') b.querySelector('text').textContent=data.names[data.wear[value]]||'未佩戴'
    }
  }
  const point=e=>{
    const box=canvas.getBoundingClientRect()
    return {x:e.clientX-box.left,y:e.clientY-box.top,identifier:e.pointerId}
  }
  canvas.onpointerdown=e=>page.touch({touches:e.isPrimary?[point(e)]:[]})
  canvas.onpointerup=e=>page.release({changedTouches:[point(e)]})
  canvas.onpointercancel=()=>page.cancel()
  window.onresize=()=>page.onResize()
  document.onvisibilitychange=()=>document.hidden?page.onHide():page.onShow()
  page.setData({})
  page.onShow()
  page.onReady()
}
