// V5.8 金绣 · each track locates the centre of a fastening in the 1280 × 720 stage.
;(() => {
  'use strict'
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
  function draw(c,index,b,slot) {
    c.lineJoin=c.lineCap='round'
    c.rotate(b.a)
    if(slot!==2) {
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
  window.bands=function bands(ctx,track,wear,dt=0) {
    let current=states.get(ctx)
    if(!current) states.set(ctx,current=[])
    for (let slot=0;slot<3;slot++) {
      const index=wear[slot]
      const t=track?.[slot]
      if (!t || !cloth[index] || !(t[4]>0 && t[3]>0)) {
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
  window.swatch=function swatch(ctx,index) {
    if(!cloth[index]) return
    ctx.save()
    ctx.translate(60,37)
    draw(ctx,index,{a:0,q:[0,0,0]},0)
    ctx.restore()
  }
})()
