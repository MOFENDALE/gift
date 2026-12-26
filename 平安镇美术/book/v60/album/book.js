// 页内链接只接受 Family 的角色名，原图和四向设定均保留原文件。
;(() => {
  'use strict'
  const $ = id => document.getElementById(id)
  const ids = Object.keys(Family)
  const roman = '壹贰叁肆伍陆'
  const viewport = $('window'), img = $('art')
  let page, lion, drag, enlarged = false
  const focuses = {eye:[.60,.37], silk:[.26,.65], ear:[.34,.41]}
  // Only CSS width matters here. A high DPR must not load six large files on a phone.
  const thumbs = new ResizeObserver(entries => {
    for (const {target,contentRect} of entries) {
      if (!contentRect.width) continue
      const {thumb,art} = Family[target.dataset.id]
      const path = contentRect.width>300 ? art : thumb
      if (target.getAttribute('src')!==path) target.src = path
    }
  })

  for (const [i,id] of ids.entries()) {
    const {art,thumb,name,title} = Family[id]
    const tile = document.createElement('a')
    tile.href = '#art/'+id
    tile.className = 'portrait'
    tile.innerHTML = '<img alt=""><span><em></em><b></b><i></i></span>'
    tile.querySelector('em').textContent = roman[i]
    tile.querySelector('b').textContent = name
    tile.querySelector('i').textContent = title
    const photo = tile.querySelector('img')
    photo.dataset.id = id
    photo.decoding = 'async'
    photo.onerror = () => {
      thumbs.unobserve(photo)
      if (photo.getAttribute('src')===thumb) {
        photo.src = art
        return
      }
      const label = document.createElement('small')
      label.className = 'absent'
      label.textContent = '原画待入册'
      photo.replaceWith(label)
    }
    photo.src = thumb
    thumbs.observe(photo)
    $('portraits').append(tile)
  }

  function magnify(x,y) {
    enlarged = x!==undefined && img.naturalWidth>0
    viewport.classList.toggle('zoomed',enlarged)
    img.style.width = enlarged ? img.naturalWidth+'px' : ''
    img.style.height = enlarged ? img.naturalHeight+'px' : ''
    $('fit').setAttribute('aria-pressed',!enlarged)
    $('actual').setAttribute('aria-pressed',enlarged)
    viewport.scrollLeft = enlarged ? x*img.naturalWidth - viewport.clientWidth/2 : 0
    viewport.scrollTop = enlarged ? y*img.naturalHeight - viewport.clientHeight/2 : 0
  }
  $('fit').onclick = () => magnify()
  $('actual').onclick = () => magnify(.5,.5)
  for (const b of document.querySelectorAll('[data-detail]'))
    b.onclick = () => magnify(...focuses[b.dataset.detail])
  viewport.onpointerdown = e => {
    if (!e.isPrimary || e.button || !img.naturalWidth) return
    viewport.setPointerCapture(e.pointerId)
    drag = {id:e.pointerId,x:e.clientX,y:e.clientY,left:viewport.scrollLeft,top:viewport.scrollTop,moved:false}
  }
  viewport.onpointermove = e => {
    if (drag?.id!==e.pointerId) return
    const dx = e.clientX-drag.x, dy = e.clientY-drag.y
    if (Math.hypot(dx,dy)>6) drag.moved = true
    if (enlarged) viewport.scrollTo(drag.left-dx,drag.top-dy)
  }
  viewport.onpointerup = e => {
    if (drag?.id!==e.pointerId || drag.moved) return
    if (enlarged) return magnify()
    const r = viewport.getBoundingClientRect()
    const fit = Math.min(r.width/img.naturalWidth,r.height/img.naturalHeight)
    const x = .5+(e.clientX-r.left-r.width/2)/(fit*img.naturalWidth)
    const y = .5+(e.clientY-r.top-r.height/2)/(fit*img.naturalHeight)
    if (x>=0 && x<=1 && y>=0 && y<=1) magnify(x,y)
  }
  viewport.onlostpointercapture = () => {drag = null}
  viewport.onkeydown = e => {
    if (e.key==='Enter') enlarged ? magnify() : magnify(.5,.5)
  }
  function detail() {
    const {name,title,trait,art} = Family[lion]
    const turning = page==='turn'
    const src = turning ? 'art/'+lion+'-turn.jpg' : art
    const label = name + (turning ? ' · 四向设定' : ' · 原画')
    $('name').textContent = name
    $('title').textContent = title
    $('trait').textContent = trait
    $('number').textContent = roman[ids.indexOf(lion)]+' / 陆'
    $('watch').href = '#compare/'+lion
    $('show').href = '#greet/'+lion
    for (const b of document.querySelectorAll('[data-kind]')) {
      b.setAttribute('aria-pressed',b.dataset.kind===page)
      b.onclick = () => { location.hash = b.dataset.kind+'/'+lion }
    }
    for (const b of document.querySelectorAll('[data-detail]')) b.hidden = turning
    const save = $('save')
    save.textContent = turning ? '保存四向图' : '保存原图'
    save.removeAttribute('href')
    save.setAttribute('aria-disabled','true')
    $('size').textContent = ''
    $('noArt').hidden = true
    img.alt = label
    img.hidden = true
    magnify()
    img.onload = () => {
      img.hidden = false
      $('size').textContent = img.naturalWidth+' × '+img.naturalHeight
      save.href = src
      save.download = '平安镇-'+label.replace(' · ','-')+(turning ? '.jpg' : '.png')
      save.removeAttribute('aria-disabled')
    }
    img.onerror = () => {
      $('noArt').textContent = label+'待入册'
      $('noArt').hidden = false
    }
    img.src = src
  }
  function neighbor(step) {
    location.hash = page+'/'+ids[(ids.indexOf(lion)+ids.length+step)%ids.length]
  }
  $('prevLion').onclick = () => neighbor(-1)
  $('nextLion').onclick = () => neighbor(1)
  $('phone').onclick = () => {
    const compact = $('book').classList.toggle('phone')
    $('phone').textContent = compact ? '电脑宽度' : '手机宽度'
    $('phone').setAttribute('aria-pressed',compact)
    if (enlarged) magnify()
  }
  function route() {
    const [kind,id,partner,key] = location.hash.slice(1).split('/')
    page = ['turn','art','compare','greet'].includes(kind) ? kind : 'gallery'
    lion = ids.includes(id) ? id : ids[0]
    const reading = page==='art' || page==='turn'
    const watching = page==='compare' || page==='greet'
    for (const a of document.querySelectorAll('nav a')) {
      if (a.hash==='#'+(reading?'gallery':page)) a.setAttribute('aria-current','page')
      else a.removeAttribute('aria-current')
    }
    $('gallery').hidden = page!=='gallery'
    $('detail').hidden = !reading
    $('review').hidden = !watching
    AlbumFilms.close()
    if (reading) detail()
    else {
      img.onload = img.onerror = null
      img.removeAttribute('src')
    }
    if (watching) {
      const pair = !ids.includes(id) || ids.includes(partner)
      AlbumFilms.open(lion,ids.includes(partner)?partner:'pink',pair,
        page==='greet'?'greet':Object.hasOwn(Library,key)?key:'tap')
    }
    window.scrollTo(0,0)
  }
  document.addEventListener('keydown',e => {
    if (page!=='turn' && page!=='art') return
    if (e.key==='Escape') {
      if (enlarged) magnify()
      else location.hash = 'gallery'
    } else if (!enlarged && ['ArrowLeft','ArrowRight'].includes(e.key)) {
      e.preventDefault()
      neighbor(e.key==='ArrowLeft'?-1:1)
    }
  })
  addEventListener('hashchange',route)
  route()
})()
