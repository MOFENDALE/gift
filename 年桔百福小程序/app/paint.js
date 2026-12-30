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
// 一段仅绘制一个封闭轮廓，长距离快划也不在主线程反复描点。
function trace(c,a,b){
  const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)
  if(!d)return dot(c,...b)
  const x=dy/d,y=-dx/d
  c.beginPath()
  c.moveTo(a[0]+x*a[2],a[1]+y*a[2])
  c.lineTo(b[0]+x*b[2],b[1]+y*b[2])
  c.lineTo(b[0]-x*b[2],b[1]-y*b[2])
  c.lineTo(a[0]-x*a[2],a[1]-y*a[2])
  c.fill()
  dot(c,...b)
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
  c.fillStyle=g.black&&!mono?'#241517':w<120?'#ffe097':foil(c,0,0,380,1000)
  for(const path of g.preset?preset:g.strokes){
    dot(c,...path[0])
    for(let i=1;i<path.length;i++)trace(c,path[i-1],path[i])
  }
  c.restore()
}
function charm(c,g,x,y,size){
  c.save()
  c.translate(x,y)
  c.scale(size/100,size/100)
  const metal=foil(c,-45,28,88,94),ink='#8c1a11',jade=g.frame===1
  c.fillStyle=ink;c.fillRect(-2,0,4,150)
  c.fillStyle=metal;c.fillRect(-1,0,1,34)
    c.strokeStyle=metal;c.lineWidth=1.7
  for(const dx of [-3,3]){
    c.beginPath();c.moveTo(0,18);c.quadraticCurveTo(dx*7,10,dx,2)
    c.quadraticCurveTo(-dx*.5,0,0,18);c.stroke()
  }
  for(let i=-5;i<=5;i++){
    c.save();c.translate(0,135);c.rotate(i*.079)
    c.fillStyle=i%2?'#db4725':'#931306';c.fillRect(-1.55,0,3.1,23-Math.abs(i)*.6)
    c.restore()
  }
  function face(){
    c.beginPath()
    if(jade)c.arc(0,79,47,0,Math.PI*2)
    else if(g.frame===2){
      c.moveTo(0,29);c.lineTo(47,79);c.lineTo(0,129);c.lineTo(-47,79)
    }else{
      c.moveTo(-30,36);c.lineTo(30,36);c.quadraticCurveTo(30,47,42,47)
      c.lineTo(42,111);c.quadraticCurveTo(30,111,30,122)
      c.lineTo(-30,122);c.quadraticCurveTo(-30,111,-42,111)
      c.lineTo(-42,47);c.quadraticCurveTo(-30,47,-30,36)
    }
    c.closePath()
  }
  c.save();c.translate(1,2);face();c.fillStyle='rgba(55,12,2,.46)';c.fill();c.restore()
  const red=c.createLinearGradient(0,37,28,120)
  red.addColorStop(0,'#f05a2b');red.addColorStop(.5,'#cf3018');red.addColorStop(1,'#801509')
  face();c.fillStyle=red;c.fill()
  c.strokeStyle=metal;c.lineWidth=jade?10:4;c.stroke()
  if(jade){
    const glaze=c.createLinearGradient(-32,36,38,115)
    glaze.addColorStop(0,'#0c534e');glaze.addColorStop(.35,'#70b9a2');glaze.addColorStop(.8,'#0c4142');glaze.addColorStop(1,'#50867d')
    c.strokeStyle=glaze;c.lineWidth=7;c.stroke()
  }
  if(size>120){
    c.save();c.translate(0,79)
    for(let i=0;i<4;i++){
      c.rotate(Math.PI/2)
      if(jade){
        for(let j=-3;j<=3;j++) {
          c.save();c.rotate(j*Math.PI/16);c.fillStyle=metal;dot(c,0,-47,j?1:2);c.restore()
        }
      }else if(g.frame===2){
        c.fillStyle=metal;dot(c,0,-39,2)
      }else{
        c.strokeStyle=metal;c.lineWidth=.95
        c.beginPath();c.moveTo(-20,-37);c.lineTo(20,-37);c.stroke()
        c.fillStyle=metal;dot(c,-25,-37,1.75);dot(c,25,-37,1.75)
      }
    }
    c.restore()
  }
  for(const v of [25,132]){
    c.fillStyle=metal;dot(c,0,v,6);c.fillStyle='#27695e';dot(c,0,v,3.5);c.fillStyle='#f9f3d1';dot(c,-1,v-1,1)
  }
  const w=jade?57:g.frame===2?45:70
  draw(c,g,-w/2,79-w/2,w)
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
