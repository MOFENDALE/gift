// V7.4 的十三笔中心线，描红、现成福、服务端重绘共用，避免依赖设备字库。
  const paths=[
   [165,98,220,122,263,160,255,189],
   [79,303,128,311,290,263,324,280,285,354,202,465,111,550,54,593],
   [228,457,238,511,232,750,224,872,213,932],
   [252,484,308,502,359,558,362,584],
   [387,180,455,184,725,129,835,113,906,135,874,146],
   [457,294,475,321,493,470,494,486],
   [473,312,761,260,809,279,800,316,769,430],
   [488,454,627,431,748,414,808,432],
   [393,557,411,592,423,828,432,894],
   [415,593,715,541,854,534,897,569,877,812,853,902,813,860],
   [633,574,639,622,629,837],
   [435,720,701,684,789,688],
   [432,861,645,831,807,827,856,847]
  ]
const preset=paths.map(line=>{
  const points=[]
  for(let i=0;i<line.length;i+=2){
    points.push([line[i],line[i+1],!i?16:i===line.length-2?12:32])
  }
  return points
})
function dot(c,x,y,r){
  c.beginPath()
  c.arc(x,y,r,0,Math.PI*2)
  c.fill()
}
// 两个笔触圆的公切线，避免粗细快速变化时笔锋起疙瘩。
function trace(c,a,b){
  const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)
  const delta=a[2]-b[2]
  if(d<=delta)return
  c.beginPath()
  if(d<=-delta){
    c.moveTo(b[0]+b[2],b[1])
    c.arc(b[0],b[1],b[2],0,2*Math.PI)
  }else{
    const angle=Math.atan2(dy,dx),spread=Math.acos(delta/d)
    const lo=angle-spread,hi=angle+spread
    c.moveTo(a[0]+Math.cos(lo)*a[2],a[1]+Math.sin(lo)*a[2])
    c.arc(b[0],b[1],b[2],lo,hi)
    c.lineTo(a[0]+Math.cos(hi)*a[2],a[1]+Math.sin(hi)*a[2])
  }
  c.closePath()
  c.fill()
}
function foil(c,x,y,w,h){
  const g=c.createLinearGradient(x,y,x+w,y+h)
  ;['#d69838','#fff2aa','#edb750','#ffeca1','#cb8835'].forEach((s,i)=>g.addColorStop(i/4,s))
  return g
}
function draw(c,g,x,y,w,mono=false){
  c.save()
  c.translate(x,y)
  c.scale(w/1000,w/1000)
  c.strokeStyle=c.fillStyle=g.black&&!mono?'#241517':w<120?'#ffe097':foil(c,0,0,380,1000)
  c.lineCap=c.lineJoin='round'
  for(const path of g.preset?preset:g.strokes){
    dot(c,...path[0])
    // 等粗的连续段可一次描边，原始点和折角照留。
    for(let i=1;i<path.length;i++){
      const a=path[i-1]
      if(a[2]!==path[i][2]){trace(c,a,path[i]);continue}
      c.beginPath()
      c.lineWidth=2*a[2]
      c.moveTo(a[0],a[1])
      c.lineTo(path[i][0],path[i][1])
      while(i+1<path.length&&path[i+1][2]===a[2]){
        i++
        c.lineTo(path[i][0],path[i][1])
      }
      c.stroke()
    }
  }
  c.restore()
}
function charm(c,g,x,y,size,night=false){
  c.save()
  c.translate(x,y)
  c.scale(size/100,size/100)
  const jade=g.frame===1,diamond=g.frame===2,large=size>120
  const metal=foil(c,-45,28,88,94)
  const thread=night?'#ee6025':'#e4421d'
  c.fillStyle='#581614';c.fillRect(-2.1,0,4.2,145)
  c.fillStyle=thread;c.fillRect(-1.6,0,2.3,35)
  // 双股绳结、珠托和有收束的分丝穗。
  for(const sign of [-1,1]){
    c.beginPath();c.moveTo(0,21);c.quadraticCurveTo(sign*19,15,sign*8,10)
    c.quadraticCurveTo(sign*3,7,0,21)
    c.lineWidth=4;c.strokeStyle='#732113';c.stroke()
    c.lineWidth=2;c.strokeStyle=metal;c.stroke()
  }
  c.lineWidth=large?1.6:3.2
  for(let i=-6;i<=6;i+=large?1:2){
    c.strokeStyle=['#7f1712','#ef5933','#bc2313','#ff8e42'][(i+6)%4]
    c.beginPath();c.moveTo(i*.64,139);c.quadraticCurveTo(i*1.15-1,150,i*1.32,158-Math.abs(i)*.55);c.stroke()
  }
  c.fillStyle=metal;c.fillRect(-5,137,10,4)
  function face(){
    c.beginPath()
    if(jade)c.arc(0,79,44,0,Math.PI*2)
    else if(diamond){
      c.moveTo(0,31);c.lineTo(46,79);c.lineTo(0,127);c.lineTo(-46,79)
    }else{
      c.moveTo(-30,36);c.lineTo(30,36);c.quadraticCurveTo(30,47,42,47)
      c.lineTo(42,111);c.quadraticCurveTo(30,111,30,122)
      c.lineTo(-30,122);c.quadraticCurveTo(-30,111,-42,111)
      c.lineTo(-42,47);c.quadraticCurveTo(-30,47,-30,36)
    }
    c.closePath()
  }
  c.lineJoin='round'
  c.save();c.translate(-.9,3);face()
  c.lineWidth=jade?9:5;c.strokeStyle=jade?'#173e30':'#6e1d0d';c.stroke()
  c.translate(-1.2,1.8);face();c.strokeStyle='rgba(55,12,2,.24)';c.stroke();c.restore()
  const red=c.createLinearGradient(27,38,-33,127)
  red.addColorStop(0,night?'#ff9950':'#f6703e')
  red.addColorStop(.36,night?'#eb4520':'#d83119')
  red.addColorStop(1,g.black?'#b73518':'#8d0b11')
  face();c.fillStyle=red;c.fill()
  c.strokeStyle=metal;c.lineWidth=jade?10:4;c.stroke()
  if(jade){
    const glaze=c.createLinearGradient(-32,36,38,115)
    glaze.addColorStop(0,'#163c37');glaze.addColorStop(.35,'#8acaae');glaze.addColorStop(.8,'#0c4142');glaze.addColorStop(1,'#50867d')
    c.strokeStyle=glaze;c.lineWidth=7;c.stroke()
  }
  if(size>220){
    // 放大看才画洒金纸与边缘压痕，不给满树缩略图增加绘制指令。
    c.save();face();c.clip()
    c.strokeStyle='rgba(78,12,8,.21)';c.lineWidth=jade?14:7;c.stroke()
    c.fillStyle='rgba(255,209,121,.42)'
    for(let i=0;i<122;i++){
      c.fillRect((i*133%83)-42,34+i*i*17%89, .28+(i%4)*.15,.17+i%3*.12)
    }
    c.restore()
  }
  if(large){
    c.save();c.translate(0,79)
    for(let i=0;i<4;i++){
      c.rotate(Math.PI/2)
      c.fillStyle=metal
      if(jade){
        for(let j=-3;j<=3;j++) {
          c.save();c.rotate(j*Math.PI/16);dot(c,0,-44,j ? .65 : 2);c.restore()
        }
      }else if(diamond){
        c.beginPath();c.moveTo(-16,-24);c.lineTo(0,-40);c.lineTo(16,-24)
        c.strokeStyle=metal;c.lineWidth=.75;c.stroke();dot(c,0,-34,1.7)
      }else{
        c.strokeStyle=metal;c.lineWidth=.85
        c.beginPath();c.moveTo(-20,-37);c.lineTo(20,-37);c.stroke()
        for(const d of [-1,1]){dot(c,d*25,-37,1.6);dot(c,d*30,-33,.7)}
      }
    }
    c.restore()
  }
  for(const v of [24,133]){
    c.fillStyle=metal;dot(c,0,v,6);c.fillStyle='#17514a';dot(c,0,v,4);c.fillStyle='#a5d8ab';dot(c,1,v-1,2)
  }
  const w=jade?57:diamond?45:67
  c.translate(-w/2,79-w/2)
  c.scale(w/size,w/size)
  draw(c,g,0,0,size)
  c.restore()
}
function canvas(page,cb,selector='#canvas'){
  page.createSelectorQuery().select(selector).fields({node:true,size:true}).exec(res=>{
    if(!res[0]||!res[0].node||!res[0].width){
      wx.showToast({title:'画布未就绪，请重进',icon:'none'})
      return
    }
    cb(res[0].node,res[0].width)
  })
}
module.exports={dot,trace,draw,canvas,charm,foil}
