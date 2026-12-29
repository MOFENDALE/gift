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
    const svg = document.createElementNS('http://www.w3.org/2000/svg','svg')
    svg.style.cssText='pointer-events:none;position:absolute;inset:0;width:100%;height:100%;z-index:2'
    svg.setAttribute('viewBox','0 0 324 576')
    svg.setAttribute('preserveAspectRatio','none')
    svg.setAttribute('aria-hidden','true')
    const id = 'sprout'+ ++serial
    const fruit = r => r ? `<g data-fruit="" transform="translate(13 0)">
      <path d="M0 0q-1 4 2 8" stroke="#714819" stroke-width="1.2" fill="none"/>
      <g transform="translate(2 ${r+4})">
        <circle r="${r}" fill="url(#${id}fruit)" stroke="#aa5108" stroke-width=".45"/>
        <path d="M-3 -3l2 -3 4 1 -2 -1 -2 -1Z" fill="${dark}"/>
        <ellipse cx="-2" cy="-3" rx="1.7" ry=".88" fill="#fff3a2" opacity=".76"/>
        <path d="M-2 3h1M3 0h.8M1 2h.8M0 -3h.9" stroke="#ffc94b" stroke-width=".7"/>
      </g></g>` : ''
    const twigs = shoots[theme]
    svg.innerHTML = `<defs>
      <linearGradient id="${id}leaf" x2="0.8" y2="0.6"><stop stop-color="${dark}"/><stop offset=".62" stop-color="${light}"/><stop offset="1" stop-color="${rim}"/></linearGradient>
      <radialGradient id="${id}fruit" cx=".29" cy=".24" r=".83"><stop stop-color="#ffe86d"/><stop offset=".5" stop-color="#ff9803"/><stop offset="1" stop-color="#c64802"/></radialGradient>
      <radialGradient id="${id}sun"><stop stop-color="#ffd556" stop-opacity=".43"/><stop offset="1" stop-color="#ffbf38" stop-opacity="0"/></radialGradient>
    </defs>` + twigs.map(([x,y,s,a,r],i)=>`<g transform="translate(${x} ${y}) scale(${s} 1) rotate(${a})">
      <g data-stem=""><g data-gust="">
        <path d="M-2 0Q6 -2 17 1L20 2Q9 0 0 2Z" fill="#805321" stroke="#563c12" stroke-width=".5"/>
        <g transform="translate(6 0) rotate(-45) scale(.72 .9)">${leaf(dark,edge,light)}</g>
        ${fruit(r)}
        <g transform="translate(11 0) rotate(${i%3*12-9}) scale(${.74+i%4*.07} 1)">
          <g data-tip="">${leaf('url(#'+id+'leaf)',edge,rim)}</g></g>
        <g transform="translate(4 0) rotate(${r?152:42}) scale(.67 .83)">${leaf(dark,edge,light)}</g>
      </g></g></g>`).join('') +
      (night ? [[[26,63],[301,56]],[[15,131],[312,133]],[[23,117],[287,121]]][theme]
        : twigs.filter((_,i)=>i%3===1)).map(([x,y])=>`<circle data-light="" cx="${x}" cy="${y}" r="${night?52:28}" fill="url(#${id}sun)" opacity=".55"/>`).join('')
    view.append(svg)
    const stems = [...svg.querySelectorAll('[data-stem]')]
    svg.insertAdjacentHTML('beforeend',`<circle r="23" fill="url(#${id}sun)" opacity="0"/>`)
    const flash = svg.lastElementChild
    const sway = (node,angles,duration,extra={}) => node.animate(
      angles.map(angle=>({transform:'rotate('+angle+'deg)',easing:'ease-in-out'})),
      {duration,easing:'linear',...extra})
    function wind() {
      svg.getAnimations({subtree:true}).forEach(a=>a.cancel())
      if(reduced.matches)return
      stems.forEach((node,i)=>{
        const [x,,s]=twigs[i]
        const phase = -5200 + x*3 + (i%4)*120
        const loop = {iterations:Infinity,delay:phase}
        sway(node.firstElementChild,[0,0,4*s,-1*s,1*s,0,0,0],8200+i%3*380,loop)
        sway(node.querySelector('[data-tip]'),[0,3,-5,9,-3,2,0,0,0],4100+i%5*360,loop)
        const fruitNode=node.querySelector('[data-fruit]')
        if(fruitNode)fruitNode.animate([0,0,-6*s,3*s,-1*s,0,0,0].map(a=>({transform:'translate(13px,0) rotate('+a+'deg)'})),{...loop,duration:8200+i%3*380,delay:phase+160})
      })
      svg.querySelectorAll('[data-light]').forEach((c,i)=>c.animate(
        [{opacity:.24},{opacity:.88},{opacity:.44},{opacity:.72},{opacity:.24}],
        {duration:5700+i*660,iterations:Infinity,easing:'ease-in-out'}))
    }
    wind()
    reduced.addEventListener('change',wind)
    window.tug=(x,y)=>{
      if(reduced.matches)return
      const distances=twigs.map(([a,b,s])=>Math.hypot(x*3.24-a-12*s,y*5.76-b))
      const nearest=Math.min(...distances)
      if(nearest>82)return
      flash.setAttribute('cx', x*3.24)
      flash.setAttribute('cy', y*5.76)
      flash.getAnimations().forEach(a=>a.cancel())
      flash.animate([{opacity:0},{opacity:1,offset:.19},{opacity:0}],620)
      distances.forEach((d,i)=>{
        if(d>nearest+18)return
        const stem=stems[i]
        stem.getAnimations().forEach(a=>a.cancel())
        const a=14*(1-Math.min(d,54)/96)
        sway(stem,[0,a,-.59*a,.32*a,-.14*a,.05*a,0],870,{delay:(d-nearest)*4})
      })
    }
    const touch=e=>{
      if(e.target.closest('button,a,input,textarea,select,dialog'))return
      const box=view.getBoundingClientRect()
      window.tug(100*(e.clientX-box.left)/box.width,100*(e.clientY-box.top)/box.height)
    }
    view.addEventListener('pointerdown',touch)
    remove=()=>{
      view.removeEventListener('pointerdown',touch)
      reduced.removeEventListener('change',wind)
      svg.getAnimations({subtree:true}).forEach(a=>a.cancel())
      svg.remove()
    }
  }
})()
