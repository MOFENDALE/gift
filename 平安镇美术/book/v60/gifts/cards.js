// A 5:4 cover and a chat-sized wrapper. No account, letter or gift record is passed to the painter.
;(() => {
  'use strict'
  const O=window.Ornaments
  const source=new URL('plates.js',document.currentScript.src).href
  const lions=['red','black','gold','white','jade','pink']
  const cache=new Map()
  let ready
  async function image(id) {
    if(!O.plates) {
      ready??=new Promise((resolve,reject)=>{
        const script=document.createElement('script')
        script.src=source
        script.onload=resolve
        script.onerror=()=>{ready=null;reject(Error('无法打开画稿。'))}
        document.head.append(script)
      })
      await ready
    }
    if(!Object.hasOwn(O.plates,id)) throw Error('找不到这幅画稿。')
    if(!cache.has(id)) {
      const im=new Image()
      im.src=O.plates[id]
      cache.set(id,im.decode().then(()=>im))
    }
    return cache.get(id)
  }

  const tau=Math.PI*2
  function path(c,d,color,line,w=1) {
    if(typeof d==='string')d=new Path2D(d)
    if(color){c.fillStyle=color;c.fill(d)}
    if(line){c.strokeStyle=line;c.lineWidth=w;c.stroke(d)}
  }
  function spot(c,x,y,r,fill,stroke,w) {
    const shape=new Path2D()
    shape.arc(x,y,r,0,tau)
    path(c,shape,fill,stroke,w)
  }
  function shade(c,y,v,...colors) {
    const g=c.createLinearGradient(0,y,0,v)
    colors.forEach((s,i)=>g.addColorStop(i/(colors.length-1),s))
    return g
  }
  function ink(c,str,x,y,size,max,color,stroke=0) {
    const face='"Kaiti SC","KaiTi","STKaiti","Songti SC","SimSun",serif'
    c.font='bold '+size+'px '+face
    c.textAlign='center'
    c.textBaseline='middle'
    c.lineJoin='round'
    c.fillStyle=color
    if(stroke) {
      c.lineWidth=stroke
      c.strokeStyle=color
      c.strokeText(str,x,y,max)
    }
    c.fillText(str,x,y,max)
  }
  function nameplate(c,str,x,y,size,max,color) {
    const text=Array.from(str)
    if(text.length*size<=max*1.32) return ink(c,str,x,y,size,max,color)
    const mid=Math.ceil(text.length/2)
    const height=Math.min(35,max/mid)
    ink(c,text.slice(0,mid).join(''),x,y-height*.53,height,max,color)
    ink(c,text.slice(mid).join(''),x,y+height*.53,height,max,color)
  }
  function shou(c,x,y,r,color) {
    c.save()
    c.translate(x,y)
    c.scale(r/24,r/24)
    for(let i=0;i<5;i++){
      c.rotate(tau/5)
      path(c,'M0 0C-24 -25 24 -25 0 0Z',color)
    }
    spot(c,0,0,4.6,'#ffdb79')
    c.restore()
  }

  // The still shows one side. Pin both long pieces to two exposed stitches rather
  // than superimposing the hidden earring on a cheek; film slots have their own projection.
  function lion(c,im,wear,x,y,w) {
    c.save()
    c.translate(x,y)
    c.scale(w/640,w/640)
    c.drawImage(im,0,0,640,640)
    O.bands(c,[[226,305,6,1.07,1],[140,373,-5,.94,1],[96,436,0,.84,1]],wear,0)
    c.restore()
  }
  O.portrait=async(canvas,id,wear=[])=>{
    const im=await image(id)
    canvas.width=canvas.width
    lion(canvas.getContext('2d'),im,wear,0,0,canvas.width)
    return canvas
  }

  function ground(c,night) {
    path(c,'M-10 694Q273 626 630 646Q864 646 1010 600V811H-10Z',
      night?shade(c,631,800,'#efae5d','#ffe4af','#b8662c'):shade(c,622,800,'#fff1c8','#f8c990','#ed914e'),
      '#fff2b8',7)
    for(let j=0;j<3;j++) {
      const g=c.createRadialGradient(0,0,0,0,0,1)
      g.addColorStop(0,'#59222268');g.addColorStop(1,'#8b432200')
      c.save()
      c.translate(685,690+j*8);c.scale(332-j*33,70-j*12)
      c.fillStyle=g;c.fillRect(-1,-1,2,2)
      c.restore()
    }
  }

  function border(c,color) {
    c.strokeStyle=color;c.lineWidth=2.5
    c.strokeRect(22,22,956,756)
    for(let j=0;j<4;j++){
      c.save()
      c.translate(j%2?978:22,j>1?778:22)
      c.scale(j%2?-1:1,j>1?-1:1)
      path(c,'M0 76V52H15V15H52V0H76M38 0V38H0',null,color,3)
      path(c,'M15 -7L23 0L15 7L8 0Z',color)
      c.restore()
    }
  }
  function scroll(c,txt,x,y,w) {
    c.save()
    c.translate(x,y)
    c.scale(w/306,1)
    const d='M-152 -22Q-131 -22 -131 -39H131Q131 -22 152 -22V22Q131 22 131 39H-131Q-131 22 -152 22Z'
    path(c,d,shade(c,-39,40,'#ad2e1c','#d43a1c','#8b2118'),'#7d210e',9)
    path(c,d,null,'#ffd77c',4)
    c.restore()
    nameplate(c,txt,x,y+2,w>500?59:47,w-46,'#fff6cd')
  }

  function invite(c,im,scene,wear,from,name) {
    c.drawImage(scene,0,0,1000,800)
    const blue=c.createLinearGradient(0,0,680,95)
    blue.addColorStop(0,'#0a233ee6');blue.addColorStop(.51,'#162e4fa1');blue.addColorStop(1,'#17223700')
    c.fillStyle=blue
    c.fillRect(0,0,1000,800)
    ground(c,true)
    // A lacquer drum, with a brass tack for each section of the skin.
    c.save()
    c.translate(227,298)
    c.scale(.83,.83)
    spot(c,0,0,223,'#481a27','#eeb258',7)
    spot(c,0,0,204,shade(c,-208,220,'#d83e21','#b12029','#711831'),'#ffa34e',3)
    for(let i=0;i<44;i++){
      c.rotate(tau/44)
      spot(c,0,-213,4.5,'#ffcb6a')
      spot(c,-1,-214,1.7,'#ffffdb')
    }
    spot(c,0,0,191,null,'#ffd48abb',2)
    path(c,'M-81 -144Q0 -157 81 -144M-81 145Q0 158 81 145',null,'#ffe598',2.5)
    shou(c,0,-170,15,'#ffe995')
    shou(c,0,170,15,'#ffe995')
    const gold=shade(c,-140,120,'#ffcb6b','#fff5c8','#ffdf84')
    ink(c,'来系',-4,-69,134,260,gold,2.5)
    ink(c,'彩带',2,61,133,258,gold,2.5)
    c.restore()
    // A loop of silk passed in from the corner, with separate highlights.
    path(c,'M-55 515C92 666 196 416 328 541Q356 575 390 588Q285 565 334 629C173 465 69 720 -55 614Z',
      shade(c,501,656,'#b52333','#ff5d32','#820d22'),'#ffb756',4)
    path(c,'M-5 572C111 658 223 460 328 577',null,'#ffb97c',4)
    lion(c,im,wear,349,60,667)
    scroll(c,from+'邀你',217,582,328)
    nameplate(c,'给'+name+'添个福',232,713,51,343,'#711c15')
    border(c,'#ffdc91d1')
  }
  function letter(c,im,scene,wear,from,to,name) {
    c.drawImage(scene,0,0,1000,800)
    const tea=c.createLinearGradient(72,10,650,40)
    tea.addColorStop(0,'#fff1cb');tea.addColorStop(1,'#fff5d200')
    c.fillStyle=tea
    c.fillRect(0,0,1000,800)
    ground(c,false)
    // Laid paper peeks above the vermilion envelope.
    c.save()
    c.translate(212,323)
    c.rotate(-.075)
    path(c,'M-166 285V5L-8 -122L166 5V285Z','#841326','#f9be61',6)
    path(c,'M-142 -232H144V205H-142Z',shade(c,-222,185,'#fffde9','#fce3ab','#fff6cf'),'#ae622c',4)
    c.strokeStyle='#deab62';c.lineWidth=2.5;c.strokeRect(-130,-218,262,368)
    path(c,'M-127 -180L-91 -216M91 -216L129 -178M-63 -99H63',null,'#d4a15d',2)
    for (const x of [-78,79])shou(c,x,-100,10,'#d99a58')
    nameplate(c,to,-1,-152,62,230,'#712f23')
    ink(c,'亲启',0,-44,88,213,'#ac2614',1.8)
    path(c,'M-166 5V287H166V5L0 118Z',shade(c,18,265,'#ed5322','#b62019','#8e171b'),'#f9be61',5)
    path(c,'M-166 287L-18 115Q0 98 18 115L166 287Z',shade(c,88,285,'#d93515','#a81920'),'#ee984c',3)
    path(c,'M-152 34L-149 266H149L152 34',null,'#ffc65d',2.7)
    for(const s of [1,-1]){
      c.save()
      c.scale(s,1)
      path(c,'M8 137Q85 162 144 118M70 146Q81 126 104 118M102 137L126 147',null,'#ef974b',2)
      for(const [x,y,r] of [[86,128,11],[128,145,16],[116,132,8],[102,118,9]])
        shou(c,x,y,r,'#ffc672')
      c.restore()
    }
    spot(c,0,117,44,'#e79939','#973013',7)
    spot(c,0,117,37,'#ab2318','#ffe29c',3)
    shou(c,0,117,41,'#ffd274')
    nameplate(c,from+'寄',1,211,47,222,'#ffe6ac')
    c.restore()
    lion(c,im,wear,362,22,647)
    scroll(c,name+'来拜年',510,706,596)
    border(c,'#a94417a8')
  }

  const field=(s,defaultName)=>Array.from(String(s??'').trim()||defaultName).slice(0,12).join('')
  const versions=new WeakMap()
  O.paintCard=async(canvas,options)=>{
    const {type,lion:id,wear=[]}=options
    if(!lions.includes(id)||!['letter','invite'].includes(type))throw Error('请选择醒狮和卡面。')
    const token={}
    versions.set(canvas,token)
    const group=type==='invite'
    const name=field(options.name,window.Family?.[id]?.name||'小醒狮')
    const from=field(options.from,'我')
    const to=group?'':field(options.to,'亲友')
    const items=wear.slice(0,3)
    const title=group?from+'邀你给'+name+'系条彩带':to+'，'+from+'派'+name+'来给你拜年啦'
    const [im,scene]=await Promise.all([image(id),image(group?'A':'C')])
    if(versions.get(canvas)===token) {
      canvas.width=1000;canvas.height=800
      const c=canvas.getContext('2d')
      c.lineCap=c.lineJoin='round'
      if(group)invite(c,im,scene,items,from,name)
      else letter(c,im,scene,items,from,to,name)
      canvas.setAttribute('role','img')
      canvas.setAttribute('aria-label',title)
    }
    return {canvas,title}
  }
  O.card=async(el,options)=>{
    const card=document.createElement('div')
    card.className='og-card'
    const canvas=document.createElement('canvas')
    const brand=document.createElement('div')
    const logo=O.thumb(0,true)
    logo.style.cssText='width:17px;height:19px;object-fit:cover'
    brand.className='og-app'
    brand.append(logo,'平安镇')
    const heading=document.createElement('div')
    heading.className='og-line'
    const foot=document.createElement('div')
    foot.className='og-base'
    foot.textContent='小程序'
    card.append(brand,heading,canvas,foot)
    el.replaceChildren(card)
    const result=await O.paintCard(canvas,options)
    heading.textContent=result.title
    return result
  }
})()
