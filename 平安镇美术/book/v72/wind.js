;(() => {
  // 324 × 576 原画坐标。落笔处、朝向、下垂角、果径；枝梢止于原有枝端附近。
  const shoots = [
    [[126,104,-1,-23],[181,108,1,-35],[62,149,-1,12,6],[237,169,1,-14],[277,210,1,13,6],[47,210,-1,-24],[134,212,-1,26],[171,248,1,7],[71,277,-1,21],[249,279,1,18],[98,323,-1,19,6],[208,319,1,30]],
    [[141,137,-1,-21],[162,127,1,-25],[81,163,-1,12,6],[221,191,1,-18],[276,210,1,16],[49,236,-1,-24],[125,216,1,27],[186,228,-1,20],[133,264,1,12,6],[238,277,1,31],[71,311,-1,25],[195,317,1,23,6]],
    [[145,106,-1,-21],[183,113,1,-25],[90,150,-1,23,5],[212,148,1,2],[261,200,1,-12],[46,199,-1,-15],[118,204,1,32],[173,228,-1,18,6],[70,266,-1,24],[252,279,1,19],[83,310,-1,24,7],[195,316,1,17]]
  ]
  const pigments = [
    ['#e4de52','#899a24','#465909','#183818'],
    ['#dfc65e','#8c9430','#535f1e','#243d29'],
    ['#ede9a6','#8c9c46','#425c34','#162f29']
  ]
  const reduced = matchMedia('(prefers-reduced-motion: reduce)')
  let remove, colors = pigments[0], serial = 0
  function leaf(fill, edge, vein) {
    return `<path d="M0 0Q9 -11 21 -3Q16 -3 13 0Q8 5 0 0Z" fill="${fill}" stroke="${edge}" stroke-width=".55"/>
      <path d="M1 0Q10 -5 20 -3Q15 -3 11 1Q7 3 1 0" fill="${edge}" opacity=".42"/>
      <path d="M0 0Q9 -5 20 -3M8 -2.6L12 -1M4 -1.7L6 -4.3" stroke="${vein}" fill="none" stroke-width=".52" opacity=".78"/>`
  }
  window.veil = (x,y) => {
    const e = document.createElementNS('http://www.w3.org/2000/svg','svg')
    const [rim,light,dark,edge] = colors
    const turn = Math.round(x*7+y*3)%50-22
    e.setAttribute('viewBox','0 0 24 13')
    e.setAttribute('aria-hidden','true')
    e.style.cssText = 'position:absolute;left:21%;top:-4%;width:58%;height:21%;overflow:visible;pointer-events:none'
    e.innerHTML = `<g transform="translate(12 5) rotate(${turn}) scale(${x>50?-1:1} 1)">
      <path d="M-11 -3Q-5 -4 2 0L7 -2" fill="none" stroke="#603518" stroke-width="2.6"/>
      <path d="M-11 -3Q-5 -4 2 0L7 -2" fill="none" stroke="#c78c40" stroke-width=".9"/>
      <g transform="translate(3 -2) rotate(214) scale(.66 .78)">${leaf(dark,edge,light)}</g>
      <g transform="translate(-4 -2) rotate(23) scale(.8 .9)">${leaf(light,edge,rim)}</g></g>`
    return e
  }
  window.breeze = (view,theme,night) => {
    remove?.()
    colors = night ? ['#ffd26d','#a28929','#404723','#1e2422'] : pigments[theme]
    const [rim,light,dark,edge] = colors
    const layer=document.createElement('div')
    layer.style.cssText='pointer-events:none;position:absolute;inset:0;z-index:2'
    layer.setAttribute('aria-hidden','true')
    const twigs=shoots[theme], id='sprout'+ ++serial
    // 让 HTML 局部图层承担旋转，内部 SVG 路径只绘制静态细节。
    layer.innerHTML=`<svg width="0" height="0" style="position:absolute"><defs>
      <linearGradient id="${id}leaf" x2="0.8" y2="0.6"><stop stop-color="${dark}"/><stop offset=".62" stop-color="${light}"/><stop offset="1" stop-color="${rim}"/></linearGradient>
      <radialGradient id="${id}fruit" cx=".29" cy=".24" r=".83"><stop stop-color="#ffe86d"/><stop offset=".5" stop-color="#ff9803"/><stop offset="1" stop-color="#c64802"/></radialGradient>
    </defs></svg>`
    const square = (parent,x,y,r) => {
      const box=document.createElement('div')
      box.style.cssText=`position:absolute;left:${(x-r)/3.24}%;top:${(y-r)/5.76}%;width:${2*r/3.24}%;height:${2*r/5.76}%`
      parent.append(box)
      return box
    }
    const pane=(parent,ink='',cx=0,cy=0)=>{
      const box=document.createElement('div')
      box.style.cssText=`position:absolute;inset:0;transform-origin:${50+cx*100/72}% ${50+cy*100/72}%`
      if(ink)box.innerHTML=`<svg width="100%" height="100%" viewBox="-36 -36 72 72">${ink}</svg>`
      parent.append(box)
      return box
    }
    const sprigs=twigs.map(([x,y,s,a,r],i)=>{
      const base=square(layer,x,y,36)
      base.style.transform=`scaleX(${s}) rotate(${a}deg)`
      const stem=pane(base)
      const gust=pane(stem,`<path d="M-2 0Q6 -2 17 1L20 2Q9 0 0 2Z" fill="#805321" stroke="#563c12" stroke-width=".5"/>
        <g transform="translate(6 0) rotate(-45) scale(.72 .9)">${leaf(dark,edge,light)}</g>
        <g transform="translate(4 0) rotate(${r?152:42}) scale(.67 .83)">${leaf(dark,edge,light)}</g>`)
      const fruit=r && pane(gust,`<g transform="translate(13 0)">
        <path d="M0 0q-1 4 2 8" stroke="#714819" stroke-width="1.2" fill="none"/>
        <g transform="translate(2 ${r+4})">
          <circle r="${r}" fill="url(#${id}fruit)" stroke="#aa5108" stroke-width=".45"/>
          <path d="M-3 -3l2 -3 4 1 -2 -1 -2 -1Z" fill="${dark}"/>
          <ellipse cx="-2" cy="-3" rx="1.7" ry=".88" fill="#fff3a2" opacity=".76"/>
          <path d="M-2 3h1M3 0h.8M1 2h.8M0 -3h.9" stroke="#ffc94b" stroke-width=".7"/>
        </g></g>`,13)
      const tip=pane(gust,`<g transform="translate(11 0) rotate(${i%3*12-9}) scale(${.74+i%4*.07} 1)">
        ${leaf('url(#'+id+'leaf)',edge,rim)}</g>`,11)
      return {stem,gust,fruit,tip}
    })
    const glow=(x,y,r)=>{
      const box=square(layer,x,y,r)
      box.style.background='radial-gradient(closest-side,#ffd5566e,transparent)'
      box.style.opacity='.55'
      return box
    }
    const lights=(night ? [[[26,63],[301,56]],[[15,131],[312,133]],[[23,117],[287,121]]][theme]
      : twigs.filter((_,i)=>i%3===1)).map(([x,y])=>glow(x,y,night?52:28))
    const flash=glow(0,0,23)
    flash.style.opacity='0'
    view.append(layer)
    const lite=new URLSearchParams(window.reviewQuery||location.search).get('lite')==='1'
    const dialog=document.querySelector('dialog')
    const blocked=()=>document.hidden||dialog?.open
    // 换景和开窗不向浏览器查询整棵子树，避免为 getAnimations 强制刷新布局。
    const active=new Set()
    function animate(node,frames,timing){
      const a=node.animate(frames,timing)
      active.add(a)
      a.onfinish=a.oncancel=()=>active.delete(a)
    }
    function stop(node){
      for(const a of active)if(!node||a.effect.target===node){
        a.cancel()
        active.delete(a)
      }
    }
    const sway=(node,angles,duration,delay,iterations=1)=>animate(node,
      angles.map(a=>({transform:'rotate('+a+'deg)',easing:'ease-in-out'})),{duration,delay,iterations})
    function pause(){
      const stop=blocked()
      for(const a of active){
        if(stop)a.pause()
        else if(a.playState==='paused')a.play()
      }
    }
    function wind(){
      stop()
      if(reduced.matches||lite)return
      sprigs.forEach(({gust,tip,fruit},i)=>{
        const [x,y,s]=twigs[i]
        const phase=-3100+x*5+y*1.7
        const period=8800+i%4*270
        sway(gust,[0,0,4*s,-1.6*s,.7*s,0,0,0],period,phase,Infinity)
        sway(tip,[0,3,-5,8,-3,2,0,0,0],4600+i%5*280,phase+90,Infinity)
        if(fruit)sway(fruit,[0,0,-6*s,3*s,-1*s,0,0,0],period,phase+160,Infinity)
      })
      lights.forEach((c,i)=>animate(c,
        [{opacity:.24},{opacity:.88},{opacity:.44},{opacity:.72},{opacity:.24}],
        {duration:5700+i*660,delay:-900*i,iterations:Infinity,easing:'ease-in-out'}))
      pause()
    }
    const observer=new MutationObserver(pause)
    if(dialog)observer.observe(dialog,{attributes:true,attributeFilter:['open']})
    document.addEventListener('visibilitychange',pause)
    reduced.addEventListener('change',wind)
    wind()
    window.tug=(x,y)=>{
      if(reduced.matches||blocked())return
      const distances=twigs.map(([a,b,s])=>Math.hypot(x*3.24-a-12*s,y*5.76-b))
      const nearest=Math.min(...distances)
      if(nearest>82)return
      flash.style.left=(x-23/3.24)+'%'
      flash.style.top=(y-23/5.76)+'%'
      stop(flash)
      animate(flash,[{opacity:0},{opacity:1,offset:.19},{opacity:0}],620)
      distances.forEach((d,i)=>{
        if(lite?i!==distances.indexOf(nearest):d>nearest+18)return
        const {stem}=sprigs[i]
        stop(stem)
        const a=14*(1-Math.min(d,54)/96)
        sway(stem,[0,a,-.59*a,.32*a,-.14*a,.05*a,0],870,(d-nearest)*4)
      })
    }
    const touch=e=>{
      if(e.target.closest('button,a,input,textarea,select,dialog'))return
      const box=view.getBoundingClientRect()
      window.tug(100*(e.clientX-box.left)/box.width,100*(e.clientY-box.top)/box.height)
    }
    view.addEventListener('pointerdown',touch)
    remove=()=>{
      observer.disconnect()
      document.removeEventListener('visibilitychange',pause)
      view.removeEventListener('pointerdown',touch)
      reduced.removeEventListener('change',wind)
      stop()
      layer.remove()
    }
  }
})()
