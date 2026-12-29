// 使用归一化的真实采样坐标。半径只改变显示笔锋，不改变原始路径。
function dot(ctx,x,y,r){
  ctx.beginPath()
  ctx.arc(x,y,r,0,Math.PI*2)
  ctx.fill()
}
function trace(ctx,a,b){
  const d=Math.hypot(a[0]-b[0],a[1]-b[1])
  const n=Math.max(1,Math.ceil(d/7))
  for(let i=1;i<=n;i++){
    const t=i/n
    dot(ctx,a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t)
  }
}
function draw(ctx,g,x,y,w){
  ctx.save()
  ctx.translate(x,y)
  ctx.scale(w/1000,w/1000)
  ctx.fillStyle=g.black?'#241517':'#ffe097'
  if(g.preset){
    ctx.font='bold 820px serif'
    ctx.textAlign='center'
    ctx.textBaseline='middle'
    ctx.fillText('福',500,515)
  }else{
    for(const path of g.strokes){
      dot(ctx,...path[0])
      for(let i=1;i<path.length;i++)trace(ctx,path[i-1],path[i])
    }
  }
  ctx.restore()
}
function canvas(page,cb){
  page.createSelectorQuery().select('#canvas').fields({node:true,size:true}).exec(res=>{
    if(!res[0]||!res[0].node||!res[0].width){
      wx.showToast({title:'画布未就绪，请重进',icon:'none'})
      return
    }
    cb(res[0].node,res[0].width)
  })
}
module.exports={dot,trace,draw,canvas}
