// V6.0 · 2027 丁未. V5.8 ribbon geometry, ink and springs retained for styles 0–2.
;(() => {
  'use strict'
  const names = ['梅开如意','青竹平安','朱砂纳福','锦鲤有余','琉璃长明','桂月团圆','云帆顺遂','桃花结缘']
  const wishes = ['一枝梅报春，愿你事事如意。','竹报平安，出门回家都顺心。','把福系在身边，好事常来。','新岁有鱼，年年有余。','灯下有人等，归途总有光。','月下桂花香，盼你早团圆。','好风送行，所往皆顺遂。','桃花迎春风，愿你遇见好缘分。']
  const rad = Math.PI / 180
  const tau = 2 * Math.PI
  const ink = '#541825'
  const gold = ['#a5471e','#ffe899','#ffbc48','#bf551b','#ffe688']
  const cloth = [
    ['#401333','#984186','#dd81be','#8c2d77','#531849','#a0458e','#63205b'],
    ['#0a3539','#207367','#72d0b7','#187b74','#0b4549','#349484','#105454'],
    ['#671522','#cf321f','#ff8a59','#d52818','#8a1620','#ed5834','#a21319']
  ]
  const clamp = (n,lo,hi) => Math.max(lo, Math.min(n,hi))
  const paths = new Map()
  function paint(c,d,fill,stroke,w=1) {
    if (typeof d === 'string') {
      if (!paths.has(d)) paths.set(d,new Path2D(d))
      d = paths.get(d)
    }
    if (fill) { c.fillStyle=fill; c.fill(d) }
    if (stroke) { c.strokeStyle=stroke; c.lineWidth=w; c.stroke(d) }
  }
  function gradient(g,colors) {
    colors.forEach((color,i) => g.addColorStop(i/(colors.length-1),color))
    return g
  }
  function silk(c,x,y,u,v,colors=gold) {
    return gradient(c.createLinearGradient(x,y,u,v),colors)
  }
  function orb(c,x,y,r,fill,edge,w) {
    const p = new Path2D()
    p.arc(x,y,r,0,tau)
    paint(c,p,fill,edge,w)
  }
  function pearl(c,x,y,r,coral=false) {
    const g = c.createRadialGradient(x-r*.27,y-r*.39,0,x,y,r)
    orb(c,x,y,r,gradient(g,coral ? ['#fff8af','#ffb646','#b6311b','#671728'] :
      ['#dbffe9','#68e1c4','#1c9080','#0d3e4c']),ink,1.45)
    orb(c,x-r*.32,y-r*.41,.23*r,'#fffbd8')
  }
  function plum(c,x,y,r,enameled=false) {
    c.save()
    c.translate(x,y)
    c.scale(r,r)
    c.rotate(-.16)
    const petal='M0 .05C-.1 -.18 -.67 -.41 -.42 -.84Q-.27 -1.08 0 -.98Q.3 -1.08 .43 -.81C.64 -.43 .12 -.14 0 .05Z'
    for(let i=0;i<5;i++) {
      c.rotate(tau/5)
      if (enameled) {
        paint(c,petal,silk(c,0,-1,0,0,['#fff3b5','#ffb856','#bb4820','#ffde83']),ink,.095)
        paint(c,'M0 -.07Q-.68 -.59 -.22 -.87Q-.11 -.92 0 -.86Q.24 -.96 .33 -.68Q.38 -.41 0 -.07',
          silk(c,-.1,-.89,.1,-.1,['#ffb5a9','#ed4d74','#971749','#6e1a3f']),'#ffec98',.034)
        paint(c,'M-.25 -.57Q-.23 -.84 .08 -.78Q-.1 -.75 -.25 -.57','#fff9dc')
        paint(c,'M0 -.08L-.07 -.47L0 -.34L.1 -.53L.05 -.14','#ffb957')
        orb(c,.093,-.52,.049,'#fffdb4')
      } else {
        paint(c,petal,'#ffe889')
        paint(c,'M0 -.16Q-.23 -.55 0 -.8Q.23 -.55 0 -.16','#bc5450')
      }
    }
    orb(c,0,0,.29,'#ffc44b','#952928',.058)
    if(enameled) orb(c,0,0,.17,'#f44639','#ffe796',.04)
    else orb(c,-.046,-.08,.13,'#ffffda')
    c.restore()
  }

  function jade(c) {
    const ring = 'M0 -18C25 -18 25 18 0 18C-25 18 -25 -18 0 -18ZM0 -8C-11 -8 -11 8 0 8C11 8 11 -8 0 -8Z'
    paint(c,ring,silk(c,-13,-13,14,14,['#0c4e4b','#96edbc','#2db696','#096062','#0f393d','#63c598']),ink,2)
    paint(c,ring,null,'#ffd879',.85)
    paint(c,'M-15 0Q-14 -13 0 -15Q-11 -12 -15 0M2 15Q12 13 14 5Q14 13 2 15','#fffcc3')
    paint(c,'M0 12Q-4 6 -1 -11Q5 -4 0 12M2 7Q3 -5 13 -8Q10 2 2 7M-2 5Q-10 4 -12 -5Q-4 -3 -2 5',
      silk(c,-7,-10,9,5,['#fffbc8','#ffc34d','#d87020']),'#8c3c22',.8)
    for (const y of [-16,16]) {
      c.save()
      c.translate(0,y)
      paint(c,'M-6 -5Q0 -3 6 -5L5 5Q0 3 -5 5Z',silk(c,-5,0,5,0),ink,1.4)
      paint(c,'M-6 0H6',null,'#8c461c',1.2)
      c.restore()
    }
  }
  function braid(c) {
    const d='M-3 6L7 -4C19 -18 26 4 15 3C11 3 8 -1 4 -6L1 -9'
    for (let turn=0;turn<4;turn++) {
      c.rotate(Math.PI/2)
      paint(c,d,null,'#521126',7)
      paint(c,d,null,'#ffd37a',5.5)
      paint(c,d,null,'#d12a1d',4)
      paint(c,d,null,'#ff8152',1.3)
    }
    c.save()
    c.rotate(Math.PI/4)
    paint(c,'M-9 -9H9V9H-9Z',silk(c,-9,-9,9,9),ink,1.7)
    paint(c,'M-7 -7H7V7H-7Z','#a71b22')
    pearl(c,0,0,5,true)
    c.restore()
  }
  function clasp(c,index) {
    const eye='M-6 -9C-14 -31 14 -31 6 -9'
    paint(c,eye,null,ink,5.4)
    paint(c,eye,null,silk(c,-6,-20,6,-20),3.4)
    paint(c,'M-4 -22L-2 -23',null,'#fff4bf',1.65)
    orb(c,0,-24,3.6,'#f4ad45',ink,1.35)
    orb(c,-1,-25,1.2,'#fff8c4')
    if (index===0) plum(c,0,0,18.4,true)
    if (index===1) jade(c)
    if (index===2) braid(c)
    if (index>=3) brooch(c,index)
  }
  // Keep a complete state per canvas. Changing a single slot resets only its silk.
  const states=new WeakMap()
  const gravity=[.055,.29,.55], rate=[23,16,12], arm=[68,89,121]
  function advance(previous,t,index,dt) {
    const [x,y,degrees,s]=t
    const a=degrees*rad
    // Solve torsion at rest against the world vertical, even on a rolled shoulder.
    const rest=gravity.map(g=>{
      let q=0
      for(let i=0;i<4;i++) q-=(q+g*Math.sin(a+q))/(1+g*Math.cos(a+q))
      return q
    })
    if (!previous || previous.index!==index || !(dt>0 && dt<.2) ||
        Math.hypot(x-previous.x,y-previous.y)>115*s) {
      return {x,y,a,index,q:rest,v:[0,0,0],dx:0,dy:0}
    }
    const b=previous
    const da=Math.atan2(Math.sin(a-b.a),Math.cos(a-b.a))
    const ticks=Math.ceil(dt*120)
    const h=dt/ticks
    const follow=1-Math.exp(-dt*21)
    const dx=b.dx+((x-b.x)/s/dt-b.dx)*follow
    const dy=b.dy+((y-b.y)/s/dt-b.dy)*follow
    // Pivot acceleration, projected across each fold. Damping increases at the ferrule.
    const ax=clamp((dx-b.dx)/dt,-6000,6000)
    const ay=clamp((dy-b.dy)/dt,-6000,6000)
    for(let j=0;j<ticks;j++) {
      for(let i=0;i<3;i++) {
        const theta=b.a+da*j/ticks+b.q[i]
        const push=((ax+dx*5)*Math.cos(theta)+ay*Math.sin(theta))/arm[i]
        const target=(i ? .33*(b.q[i-1]-rest[i-1]) : 0)-gravity[i]*Math.sin(theta)
        const k=rate[i]*(index===2 ? .85 : 1)
        b.v[i]+=h*((target-b.q[i])*k*k-1.35*k*b.v[i]+push)
        const q=b.q[i]+h*b.v[i]-da*(.24+.25*i)/ticks
        b.q[i]=rest[i]+clamp(q-rest[i],-.25-.22*i,.25+.22*i)
        if (Math.abs(q-b.q[i])>1e-5) b.v[i]*=.4
      }
    }
    Object.assign(b,{x,y,a,dx,dy})
    return b
  }
  const curl=[.16,.115,.07], lengths=[118,103,87]
  function sections(index,b,side) {
    const rows=[]
    let x=0,y=11
    for(let i=0;i<=20;i++) {
      const u=i/20
      const q=b.q
      const sway=(q[0]*(1-u)**2+2*q[1]*u*(1-u)+q[2]*u*u)
      const fold=side*curl[index]*Math.cos(6.7*u-.6)
      const a=sway+fold
      const sn=Math.sin(a), cs=Math.cos(a)
      const w = (index===0 ? 25-6*Math.sin(3.3*u) : index===1 ? 17+3*Math.cos(5*u) : 17+9*Math.sin(3*u))
        *(.38+.62*Math.min(1,u*3.6))*(1-.09*Math.sin(7*u+b.q[2]))
      const step=lengths[index]/20
      rows.push({x,y,w,sn,cs,a})
      x-=step*sn
      y+=step*cs
    }
    return rows
  }
  function at(c,p,fn) {
    c.save()
    c.translate(p.x,p.y)
    c.rotate(p.a)
    fn()
    c.restore()
  }
  function point(d,p,x,y=0) {
    d.lineTo(p.x+p.cs*x-p.sn*y,p.y+p.sn*x+p.cs*y)
  }
  function cut(rows,index,inset) {
    const d=new Path2D()
    const tip=rows[20]
    for(const side of [-1,1]) {
      for(let i=0;i<=20;i++){
        const j=side<0?i:20-i
        const r=rows[j]
        point(d,r,(r.w-inset)*side,j===20 && index!==2 ? -inset*1.5 : 0)
      }
      if(side===1) break
      if(index===0) point(d,tip,0,-16-inset*1.25)
      if(index===1) point(d,tip,0,13-inset*1.33)
      if(index===2) {
        for(let j=-8;j<=8;j++) point(d,tip,(tip.w-inset)*Math.sin(j*Math.PI/16),(13-inset)*Math.cos(j*Math.PI/16))
      }
    }
    d.closePath()
    return d
  }
  function plumSpray(c) {
    paint(c,'M-8 35Q-14 20 0 4Q10 -14 5 -26M-8 17Q-4 10 -10 -10M5 -8L13 -19',null,'#fdb853',1.8)
    paint(c,'M-10 23Q0 10 9 17Q-4 20 -10 23M7 -12Q0 -20 -7 -15Q2 -9 7 -12','#fff0a1')
    plum(c,1,1,12.4)
    plum(c,-9,-20,5.4)
    plum(c,7,26,5.4)
    orb(c,9,-26,2.2,'#fffdb8')
    orb(c,-3,24,1.5,'#ffbe6a')
  }
  function bamboo(c) {
    const leaf=silk(c,-12,-30,9,34,['#ffffcb','#ffcb57','#fff3ae','#d98b36'])
    paint(c,'M-7 37Q-2 19 -3 6L-5 -9L-9 -25M-4 20L-9 19M-5 -9L-10 -9',null,'#ffe199',2.3)
    paint(c,'M-4 7Q8 -1 9 -20M-1 -3Q6 -17 1 -29M-4 18Q6 11 10 7',null,'#ffdb7b',1.35)
    paint(c,'M-3 7Q-17 7 -11 -6Q-9 3 -3 7M2 -5Q9 -24 1 -31Q1 -18 2 -5M3 0Q15 -10 10 -23Q5 -18 3 0M9 -4Q8 6 14 9Q15 -1 9 -4M-3 18Q9 17 12 28Q1 23 -3 18M-3 16Q2 9 12 8Q7 15 -3 16',leaf)
    paint(c,'M-2 10Q-11 13 -12 23Q-6 21 -2 10M-4 -10Q-11 -23 -3 -29Q-6 -18 -4 -10','#82edc2')
    paint(c,'M-10 35L0 41L10 35',null,'#f7c258',2)
  }
  function luck(c) {
    paint(c,'M0 -21Q5 -14 20 0Q8 9 0 21Q-9 10 -20 0Q-8 -11 0 -21Z','#931625','#ffc14d',1.6)
    paint(c,'M-11 18Q-11 24 -4 21Q0 20 0 25Q1 20 6 21Q13 23 12 18M-10 -19Q-9 -25 -4 -22L0 -26L6 -22Q11 -24 11 -20',null,'#ffca55',1.8)
    // Hand-laid seal strokes keep the 福 legible offline, independent of system fonts.
    paint(c,'M-9 -9L-7 -7M-11 -4L-5 -5L-12 3M-8 0L-8 9M-7 -1L-4 2M-2 -9H8M0 -6H7V-2H0ZM-2 1H9V9H-2ZM3.5 1V9M-2 5H9',
      null,'#fff0a3',2.05)
  }
  function fringe(c,index,v) {
    const y=index===1 ? 13 : 12
    c.translate(0,y)
    c.rotate(v*.36)
    const jade=index===1
    const n=jade?17:29
    const strand=jade ? ['#0a4a4c','#48b495','#b8ffcf','#41bead','#19525d'] : ['#791635','#da1821','#ff8851','#ef3222','#92132c']
    c.save()
    c.translate(0,11)
    c.scale(jade ? .79 : 1,n/29)
    const tail='M-3 0Q-7 7 -9 24L-5 22L-4 27L-2 24L0 29L3 24L6 26L6 22L9 24Q7 6 3 0Z'
    paint(c,tail,silk(c,-9,0,9,0,strand),ink,1.7)
    paint(c,'M-2 3L-4 21M1 4L1 22M3 6L5 18',null,'#ffdc7899',1.1)
    paint(c,'M-5 3Q0 5 5 3L5 8Q0 10 -5 8Z',silk(c,-5,0,5,0),ink,1.2)
    c.restore()
    paint(c,'M0 -3L0 13',null,ink,4)
    paint(c,'M0 -2L0 13',null,'#ffd764',2.2)
    pearl(c,0,6,5.3,!jade)
  }
  function ribbon(c,index,b,side) {
    const rows=sections(index,b,side)
    const outer=cut(rows,index,0)
    const inner=cut(rows,index,3)
    const tip=rows[20]
    if(index!==0) at(c,tip,()=>fringe(c,index,b.q[2]-b.q[0]))
    c.save()
    c.translate(2,3.2)
    paint(c,outer,'#3d071c52','#4d13252d',3)
    c.restore()
    paint(c,outer,silk(c,-8,8,tip.x+9,tip.y),ink,2)
    c.save()
    c.clip(inner)
    paint(c,inner,silk(c,0,14,tip.x,tip.y,cloth[index]))
    function fold(lo,hi,fill) {
      const d=new Path2D()
      for(let i=0;i<=20;i++) point(d,rows[i],rows[i].w*lo(i/20))
      for(let i=20;i>=0;i--) point(d,rows[i],rows[i].w*hi(i/20))
      d.closePath()
      paint(c,d,fill)
    }
    fold(()=>-.8,u=>-.62+.1*Math.cos(8*u),'#fff3b951')
    fold(u=>.7-.41*(1-u)**3,()=>1,'#240f3470')
    fold(()=>-.48,u=>-.5+.48*(1-u)**5,'#26072d90')
    fold(u=>.34-u*.6,u=>.34-u*.6+.13*Math.sin(6*u),'#fff8de45')
    fold(()=>.24,u=>.24+.23*Math.exp(-((u-.36)**2)*70),'#fff7ca36')
    at(c,rows[12],()=>[plumSpray,bamboo,luck][index](c))
    c.restore()
    paint(c,inner,null,'#5d1428',1)
  }
  // Five rigid charms. A bail pivots below the collar, the centre of mass
  // follows the middle spring and the silk / pendants have their own lag.
  const shades={
    3:['#112049','#2852ae','#8af8fa','#298dca','#132358'],
    4:['#a01824','#ff6133','#ffe175','#ff841e','#b62d1b'],
    5:['#514187','#9796ea','#fffce9','#9cd1fb','#413577'],
    6:['#09425e','#2f999c','#a8f3ca','#39b89c','#093650'],
    7:['#831440','#e44077','#ffcab7','#f78097','#ad1e50']
  }
  function wire(c,d,w=3.5) {
    paint(c,d,null,ink,w+1.4)
    paint(c,d,null,silk(c,-9,-11,14,33),w)
    paint(c,d,null,'#fff9ba',w*.24)
  }
  function bead(c,x,y,r,palette) {
    orb(c,x,y,r,gradient(c.createRadialGradient(x-r*.24,y-r*.4,0,x,y,r),
      [palette[2],palette[3],palette[1],palette[0]]),ink,1.3)
    orb(c,x-r*.25,y-r*.43,.23*r,'#fffdeb')
  }
  function drop(c,x,y,h,palette,w) {
    c.save()
    c.translate(x,y)
    c.scale(1,h/20)
    wire(c,'M0 0V20',2.2)
    c.restore()
    bead(c,x,y+h,w,palette)
  }
  function peach(c,r) {
    c.save()
    c.scale(r/20,r/20)
    c.rotate(-.25)
    for(let i=0;i<5;i++) {
      c.rotate(tau/5)
      paint(c,'M0 2Q-16 -10 -4 -20L0 -16L4 -20Q16 -11 0 2Z',
        silk(c,0,-19,0,0,['#ffb8bc','#fff3d5','#fa7295','#a92246']), '#922244',1.7)
      paint(c,'M-4 -13Q-5 -7 0 -1Q-3 -7 -4 -13M1 -1L3 -10L1 -6Z','#f77787')
      orb(c,-1,-7,1.35,'#fbc93a','#b55229',.5)
    }
    pearl(c,0,0,4,true)
    c.restore()
  }
  function brooch(c,i) {
    const p=shades[i]
    const Au=silk(c,-11,-16,11,14)
    if(i===3) {
      paint(c,'M0 -19Q7 -10 14 -4C30 19 -17 25 -16 5Q-19 -3 0 -19Z',Au,ink,2)
      paint(c,'M0 -15C27 6 8 17 -3 13C-25 7 -4 -10 0 -15',silk(c,-5,-11,6,15,p),ink,1.2)
      paint(c,'M-12 6Q-4 7 -5 1Q-5 -6 2 -6Q9 -5 6 1Q4 4 1 0M-8 10Q2 11 4 6Q10 7 12 1',null,'#fff396',2)
    } else if(i===4) {
      for(let n=0;n<8;n++) {
        c.rotate(tau/8)
        paint(c,'M-6 -6L-6 -14L0 -19L6 -14L6 -6Z',Au,ink,1.35)
        paint(c,'M-4 -9L0 -16L4 -9Z','#a7211d')
      }
      orb(c,0,0,11,'#ffefad',ink,1.3)
      bead(c,0,0,8,p)
    } else if(i===5) {
      paint(c,'M9 -15C-1 -15 -12 5 15 7C-2 31 -29 -1 -9 -14Q1 -20 9 -15Z',Au,ink,2)
      paint(c,'M-3 -12Q-13 -1 -3 8Q-17 2 -3 -12','#ffffea')
      paint(c,'M9 -15L12 -8L18 -6L12 -3L9 3L6 -3L1 -6L6 -8Z',silk(c,4,-11,16,3,p),ink,1.4)
      orb(c,9,-6,2,'#fffcd4')
    } else if(i===6) {
      paint(c,'M0 -20L7 -11L17 -8L14 6L0 19L-14 6L-17 -8L-7 -11Z',Au,ink,2)
      paint(c,'M0 -16L13 -6L10 5L0 14L-10 5L-13 -6Z',silk(c,-13,-10,10,13,p),ink,1.1)
      paint(c,'M0 -13L3 -3L10 0L2 2L0 12L-3 2L-10 0L-3 -3Z','#fffbd2')
      pearl(c,0,0,3.2,true)
    } else {
      paint(c,'M0 -4L19 -9Q17 6 5 8L-18 15Q-20 2 0 -4Z',silk(c,-14,11,14,-6,shades[6]),ink,2)
      peach(c,15)
    }
  }
  function tassel(c,p,r,h) {
    c.save()
    c.scale(r/10,h/36)
    const d='M-4 1Q-4 10 -11 32L-7 30L-6 34L-3 32L0 36L3 32L6 34L7 31L11 32Q5 12 4 1Z'
    paint(c,d,silk(c,-10,10,10,10,p),ink,1.55)
    paint(c,'M-3 9L-6 28M-1 9L-2 30M1 9L3 31M3 9L6 24',null,'#ffefa188',1.15)
    paint(c,'M-6 0Q0 -6 6 0L5 6Q0 9 -5 6Z',silk(c,-6,0,6,0),ink,1.6)
    c.restore()
  }
  function pendant(c,i,b) {
    c.save()
    c.translate(0,9)
    c.rotate(b.q[0])
    wire(c,'M0 1V32M-4 9Q-8 24 0 24Q8 24 4 9',2.6)
    bead(c,0,15,5.8,shades[i])
    c.translate(0,28)
    c.rotate(b.q[1]-b.q[0])
    const angle=b.q[2]-b.q[1]
    c.save()
    c.translate(0,[80,69,67,67,66][i-3])
    c.rotate(angle)
    if(i===3 || i===5) {
      if(i===3) wire(c,'M-6 -24Q-4 -10 0 -4',2.3)
      drop(c,0,-4,18,shades[i],6)
      if(i===5) drop(c,0,19,12,gold,4.2)
    } else {
      drop(c,0,0,8,shades[i],5.5)
      c.translate(0,14)
      tassel(c,shades[i],i===6?7:9,29)
    }
    c.restore()
    ;[koi,lamp,moon,junk,fan][i-3](c,angle)
    c.restore()
  }
  function koi(c,a) {
    // Side view with twin barbels and an independently hinged forked tail.
    const blue=silk(c,-20,0,32,34,['#103162','#2194b3','#98fff0','#2a7daa','#213567'])
    const edge='#521e26'
    c.save()
    c.translate(-6,56)
    c.rotate(.38*a)
    paint(c,'M-3 -4Q-17 -1 -22 10Q-28 20 -32 21Q-16 23 -7 15L0 8Q12 23 34 20Q25 16 21 9Q17 2 4 -3Z',
      silk(c,-26,8,25,13,shades[3]),ink,2.2)
    paint(c,'M-1 -1Q-11 14 -24 18M-4 -2Q-17 4 -20 12M0 3Q10 13 24 17M2 0Q14 4 17 10',null,'#ffe29b',1.6)
    c.restore()
    paint(c,'M9 9Q25 10 32 24Q28 24 27 27Q31 29 30 34Q26 31 22 36L12 25Z',blue,ink,1.9)
    paint(c,'M18 14L26 21M19 19L25 25M22 26L26 31',null,'#ffe68e',1.2)
    paint(c,'M-3 1C17 -1 28 18 21 34Q18 43 7 48Q-1 51 -3 59L-11 57Q-15 47 -6 36C-1 27 -16 19 -15 11Q-16 5 -3 1Z',
      silk(c,-16,12,24,23,['#f3c36d','#fffade','#ffffe8','#ffa056','#ba1420']),edge,2.5)
    paint(c,'M0 2Q9 1 14 8Q17 15 7 14L4 19L-2 15Q4 8 0 2M-4 28Q11 18 12 24L19 20C23 33 12 40 6 37Q4 31 -4 33M-8 41L-1 38L4 44Q-7 49 -5 55Q-14 48 -8 41',
      silk(c,-6,14,11,36,['#d22621','#ff7543','#f44820','#b31524']))
    paint(c,'M-11 17Q-2 24 7 12M-12 7Q-9 6 -5 6',null,'#9d3524',1.6)
    for(let i=0;i<4;i++){
      c.save()
      c.translate(2-i*i*.48,21+i*5.6)
      c.rotate(i*.33-.55)
      paint(c,'M0 0Q3 7 7 1Q10 7 14 1',null,'#8b3525ad',1.7)
      paint(c,'M0 -.6Q3 5 7 .4Q10 5 14 .4',null,'#ffe98e',1)
      c.restore()
    }
    paint(c,'M-2 24Q-15 36 -26 32Q-23 17 -2 24Z',blue,ink,2)
    paint(c,'M-5 25L-21 29M-7 24L-20 26',null,'#fff098',1.1)
    orb(c,-6,11,4.4,'#ffde54',ink,1.1)
    orb(c,-6.8,11,3.35,'#0c223a')
    orb(c,-7.5,9.8,1.33,'#fffbdf')
    wire(c,'M-12 6C-25 -10 -31 9 -25 9M-14 8C-26 2 -19 24 -32 17',1.6)
    paint(c,'M-15 6Q-13 4 -10 5',null,edge,2)
  }
  function lamp(c) {
    const lantern='M-15 1C-38 8 -40 55 -13 64Q0 72 13 64C40 55 38 8 15 1Z'
    paint(c,lantern,gradient(c.createRadialGradient(-7,25,5,0,33,37),
      ['#fffab0','#ffca42','#ff8419','#ed3923','#9c1025']),ink,2.6)
    for(const s of [-1,1]){
      c.save()
      c.scale(s,1)
      paint(c,'M8 3C22 16 22 55 8 64M13 3C33 17 33 50 13 63',null,'#a8311c',2.3)
      paint(c,'M7 3C21 16 21 55 7 64M12 3C32 17 32 50 12 63',null,'#ffeb86',1.15)
      paint(c,'M12 3L5 17L0 12L0 2Z M12 62L5 48L0 53L0 65Z','#ae2431','#ffc765',1)
      paint(c,'M2 16Q9 31 11 29Q14 47 2 48Q11 40 2 35Q-1 33 2 26Q5 29 2 16','#ff9c26')
      c.restore()
    }
    paint(c,'M0 14L1 27L12 32L2 36L0 46L-2 36L-12 32L-2 27Z','#fffed0')
    paint(c,'M-23 15Q-26 18 -26 30M-11 11L-13 18',null,'#fff9b8',2.8)
    for(const y of [1,64]){
      c.save()
      c.translate(0,y)
      paint(c,'M-16 -3Q0 -9 16 -3L17 4Q0 1 -17 4Z',silk(c,-14,0,14,0),ink,2)
      paint(c,'M-13 -1Q0 -4 13 -1',null,'#9c321f',1.2)
      for(const x of [-9,0,9])orb(c,x,x?0:-1,1.2,'#fff8b1')
      c.restore()
    }
  }
  function moon(c) {
    wire(c,'M19 53Q34 42 28 16Q23 9 19 9',1.45)
    const rim='M4 -2C-36 -2 -46 46 -18 62Q15 81 33 40Q15 58 -6 42Q-25 19 4 -2Z'
    paint(c,rim,silk(c,-32,40,12,2,['#7663ce','#d5d5fc','#fffccd','#7c91ed','#e6eeff']),ink,2.35)
    paint(c,'M-4 2Q-35 24 -9 45Q7 57 25 49M-29 33Q-27 54 -7 61',null,'#fffecb',2)
    for(const [x,y,r] of [[-17,14,1.7],[-24,24,2],[-25,32,1.2],[-19,48,1.6],[-8,55,1.3],[13,57,1.8]])
      orb(c,x,y,r,'#ffde67','#a96645',.75)
    const fur=silk(c,-3,10,27,48,['#fff9f0','#fffaea','#eabef0','#877ddf'])
    paint(c,'M9 20Q-11 3 -1 -3Q7 -4 13 14Q10 -6 20 -5Q30 -4 18 19Q32 26 21 36Q18 39 16 39Q19 44 24 46Q5 59 -7 47Q-11 41 0 38Q-9 30 0 22Z',fur,ink,2)
    paint(c,'M4 1L9 12Q4 9 4 1M18 1L16 13Q21 7 18 1','#fc8d95')
    paint(c,'M-2 28Q-9 32 -2 34Q0 31 -2 28','#e3627c')
    orb(c,7,26,3.6,ink)
    orb(c,6,24.5,1.19,'white')
    orb(c,13,32,3.2,'#f789a4')
    paint(c,'M3 39Q20 35 25 40M7 43L12 48',null,'#ab5192',1.7)
    plum(c,-24,47,7.5)
    plum(c,-14,56,5)
    plum(c,28,16,6)
  }
  function junk(c,a) {
    wire(c,'M0 -4V50M-20 17V49M18 10V51',2.4)
    paint(c,'M1 -3Q12 2 20 -1L14 2L16 5L1 3Z','#ff5138',ink,1.4)
    const canvas=silk(c,0,3,0,45,['#ffe28e','#fff5c7','#e8b14d','#d67019'])
    paint(c,'M-20 16L-18 43L-32 44Q-26 27 -20 16M16 9L17 44L32 42Q31 25 16 9Z',canvas,ink,2.2)
    paint(c,'M20 22L25 25M20 31L29 33M-25 29L-22 28M-28 38L-21 37',null,'#cb4f1d',1.35)
    paint(c,'M-7 5L3 5Q16 21 13 40L-14 43Q-17 22 -7 5Z',silk(c,-9,6,7,41,shades[6]),ink,2)
    paint(c,'M-10 12L7 13M-13 20L11 20M-14 28L13 28M-15 36L13 35',null,'#ffda79',1.65)
    paint(c,'M-4 11Q-10 19 -9 39Q-7 21 -1 12Z','#fff9a994')
    paint(c,'M-37 42Q-7 51 37 39Q32 51 20 58Q-5 64 -21 57Q-33 52 -37 42Z',
      silk(c,0,42,3,61,['#ffeba2','#f89839','#ce3720','#70232d']),ink,2.5)
    paint(c,'M-29 47Q-1 54 30 45M-26 50Q-3 57 25 50',null,'#ffe19a',1.6)
    for(let j=-1;j<=1;j++) {
      c.save()
      c.translate(j*18,57-Math.abs(j)*3)
      c.rotate(a*.18+j*.13)
      paint(c,'M-17 4Q-9 4 -6 -2Q2 -8 5 -1Q-3 -2 2 4Q9 9 15 1Q10 15 0 12Q-9 13 -17 4Z',
        silk(c,0,0,-1,12,['#eeffee','#6af1ef','#0596a8','#174475']),ink,1.4)
      paint(c,'M-13 5Q-7 5 -4 2Q1 12 9 7',null,'#ffffcc',1.4)
      c.restore()
    }
  }
  function fan(c) {
    const silkFan='M-41 17Q-24 -4 0 0Q24 -3 41 17L0 65Z'
    paint(c,silkFan,silk(c,-10,0,5,63,['#ba315a','#e56889','#ffceba','#ffebcd','#cf4973']),ink,2.5)
    c.save()
    c.clip(new Path2D(silkFan))
    c.translate(0,65)
    for(let i=-6;i<=6;i++) {
      c.save()
      c.rotate(i*.116)
      paint(c,'M0 0L-3 -71L4 -71Z',i%2?'#9b0a5552':'#fff1b157')
      paint(c,'M0 0L0 -29',null,'#ac4e31',1.5)
      paint(c,'M0 0L0 -27',null,'#ffe18f',.92)
      c.restore()
    }
    c.restore()
    paint(c,'M-37 19Q0 -7 37 19M-36 22Q0 -3 36 22',null,'#ffec9c',1.55)
    wire(c,'M-42 17L5 71M42 17L-5 71',2.9)
    paint(c,'M-27 22Q-13 22 1 33Q10 36 22 24M-10 26L-8 16M9 32L16 20',null,'#843043',1.9)
    paint(c,'M-16 20Q-23 14 -28 20Q-22 23 -16 20M8 26Q8 16 18 14Q17 22 8 26M-3 36Q1 46 9 39Z','#0e746d')
    for(const [x,y,r] of [[-12,21,7],[2,29,10],[19,23,5]]) {
      c.save()
      c.translate(x,y)
      peach(c,r)
      c.restore()
    }
    pearl(c,0,61,5,false)
  }
  function draw(c,index,b,slot) {
    c.lineJoin=c.lineCap='round'
    c.rotate(b.a)
    if (index>=3) {
      if(slot!==2) pendant(c,index,b)
      else drop(c,0,10,15,shades[index],4.4)
    } else if(slot!==2) {
      ribbon(c,index,b,slot===0?1:-1)
      paint(c,'M-11 8L-10 20Q0 24 10 20L11 8',silk(c,-11,15,11,15),ink,1.65)
      pearl(c,0,21,4.2,index===2)
    } else {
      c.scale(.91,.91)
      paint(c,'M0 7L0 26',null,ink,4.5)
      paint(c,'M0 7L0 26',null,'#ffdb6e',2.4)
      pearl(c,0,26,5,index===2)
    }
    orb(c,1,2,index===2?12:17,'#3408194f')
    clasp(c,index)
  }
  // Fade the completed motif once; translucent layers separately would reveal the underpainting.
  let stamp
  function partially(c,index,b,slot,visible) {
    if(!stamp) {
      const layer=c.canvas.ownerDocument?.createElement('canvas') ||
        (typeof OffscreenCanvas==='function' ? new OffscreenCanvas(480,480) : new c.canvas.constructor(480,480))
      layer.width=layer.height=480
      stamp=layer.getContext('2d',{willReadFrequently:true})
    }
    stamp.clearRect(0,0,480,480)
    stamp.save()
    stamp.translate(240,240)
    stamp.scale(1.5,1.5)
    draw(stamp,index,b,slot)
    stamp.restore()
    // A turning clasp first shows its narrow edge. Fade only the last sliver.
    const edge=Math.min(1,visible*1.82)
    c.globalAlpha*=edge*edge*(3-2*edge)
    c.scale(.18+.82*Math.sin(visible*Math.PI/2),.86+.14*visible)
    c.drawImage(stamp.canvas,-160,-160,320,320)
  }
  function bands(ctx,track,wear,dt=0) {
    let current=states.get(ctx)
    if(!current) states.set(ctx,current=[])
    for (let slot=0;slot<3;slot++) {
      const index=wear[slot]
      const t=track?.[slot]
      if (!t || !(Number.isInteger(index) && index>=0 && index<names.length) || !(t[4]>0 && t[3]>0)) {
        current[slot]=null
        continue
      }
      const b=current[slot]=advance(current[slot],t,index,dt)
      ctx.save()
      ctx.translate(b.x,b.y)
      ctx.scale(t[3],t[3])
      if(t[4]>=1) draw(ctx,index,b,slot)
      else partially(ctx,index,b,slot,t[4])
      ctx.restore()
    }
  }
  function swatch(ctx,index,stud=false) {
    if(!(Number.isInteger(index) && index>=0 && index<names.length)) return
    ctx.save()
    ctx.translate(60,stud?100:37)
    if(stud) ctx.scale(2,2)
    draw(ctx,index,{a:0,q:[0,0,0]},stud?2:0)
    ctx.restore()
  }
  function thumb(index,stud=false) {
    const canvas=document.createElement('canvas')
    canvas.width=180
    canvas.height=300
    canvas.setAttribute('aria-hidden','true')
    const ctx=canvas.getContext('2d')
    ctx.scale(1.5,1.5)
    swatch(ctx,index,stud)
    return canvas
  }
  window.Ornaments={names,wishes,bands,swatch,thumb}
})()
