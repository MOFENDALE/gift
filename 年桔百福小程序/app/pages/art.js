const paint=require('../paint')
const store=require('../store')
Page({
  data:{index:0,count:0,pages:0,file:'',busy:false,publicOnly:true},
  onLoad(){wx.hideShareMenu()},
  onReady(){
    paint.canvas(this,(c,w)=>{
      this.canvas=c
      c.width=1536;c.height=2048
      this.ctx=c.getContext('2d')
      this.refresh()
    })
  },
  refresh(){
    if(!this.ctx)return
    try{
      this.keys=store.items(wx.getStorageSync(store.HOME),this.data.publicOnly)
      this.setData({count:this.keys.length,pages:Math.ceil(this.keys.length/25)})
      this.render(0)
    }catch(error){this.unavailable()}
  },
  unavailable(){
    this.keys=[]
    this.setData({file:'',count:0,pages:0})
    this.ctx.clearRect(0,0,1536,2048)
    wx.showToast({title:'作品未能读取，请重试',icon:'none'})
  },
  toggle(){this.setData({publicOnly:!this.data.publicOnly});this.refresh()},
  back(){this.render(this.data.index-1)},
  next(){this.render(this.data.index+1)},
  render(index){
    this.setData({index,file:''})
    let gifts
    try{gifts=this.keys.slice(index*25,index*25+25).map(store.record)}
    catch(error){return this.unavailable()}
    if(gifts.some(g=>!g||this.data.publicOnly&&g.publish!==true))return this.unavailable()
    const c=this.ctx
    const grad=c.createLinearGradient(0,0,1000,2048)
    grad.addColorStop(0,'#8e1614');grad.addColorStop(.35,'#b72519');grad.addColorStop(1,'#761010')
    c.fillStyle=grad;c.fillRect(0,0,1536,2048)
    c.strokeStyle='#edbb73';c.fillStyle='#ffdfa2';c.textAlign='center'
    for(const d of [46,60,84]){
      c.lineWidth=d===60?6:2
      c.strokeRect(d,d,1536-2*d,2048-2*d)
    }
    for(const x of [140,1396])for(const y of [140,1908]){
      c.beginPath();c.arc(x,y,56,0,Math.PI*2);c.stroke()
      c.font='56px serif';c.fillText('吉',x,y+19)
    }
    c.font='bold 115px serif';c.fillText('萬 福 迎 春',768,286)
    const n=Math.ceil(Math.sqrt(gifts.length)),step=1240/n
    gifts.forEach((gift,i)=>{
      const row=Math.floor(i/n),cols=Math.min(n,gifts.length-row*n)
      const x=768+(i%n-cols/2)*step,y=1024+(row-Math.ceil(gifts.length/n)/2)*step
      c.lineWidth=2;c.strokeRect(x+6,y+6,step-12,step-12)
      paint.draw(c,gift,x+step*.07,y+step*.07,step*.86)
    })
    c.font='55px serif';c.fillText('平安鎮　·　丁未新春',768,1816)
    c.font='36px serif';c.fillText(gifts.length?(index+1)+' / '+this.data.pages:'等一份亲手写的福',768,1900)
  },
  exportArt(){
    if(this.data.busy||!this.data.count)return
    this.setData({busy:true})
    wx.canvasToTempFilePath({canvas:this.canvas,width:1536,height:2048,destWidth:1536,destHeight:2048,fileType:'png',
      success:r=>this.setData({file:r.tempFilePath}),
      fail:()=>wx.showToast({title:'生成失败，请重试',icon:'none'}),
      complete:()=>this.setData({busy:false})})
  },
  save(){
    if(!this.data.file)return
    wx.saveImageToPhotosAlbum({filePath:this.data.file,
      success:()=>wx.showToast({title:'已存本页'}),
      fail:()=>wx.showToast({title:'未保存，请检查相册权限后重试',icon:'none'})})
  }
})
