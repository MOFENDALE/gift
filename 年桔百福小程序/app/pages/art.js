const paint=require('../paint')
const api=require('../service')
const tell=title=>wx.showToast({title,icon:'none'})
function pageArt(c,gifts,index,total){
  const red=c.createLinearGradient(0,0,1536,2048)
  ;['#680d13','#b7211d','#a61916','#630e12'].forEach((s,i)=>red.addColorStop(i/3,s))
  c.fillStyle=red;c.fillRect(0,0,1536,2048)
  c.fillStyle='rgba(255,218,133,.26)'
  for(let j=1;j<320;j++)c.fillRect(j*937%1536,j*j*257%2048,1+j%4,2)
  const gold=paint.foil(c,0,0,1400,2048)
  c.strokeStyle=gold;c.fillStyle=gold;c.textAlign='center'
  for(const d of [36,47,71]){
    c.lineWidth=d===47?5:2
    c.strokeRect(d,d,1536-2*d,2048-2*d)
  }
  for(const x of [0,1536])for(const y of [0,2048]){
    c.save();c.translate(x,y);c.scale(x?-1:1,y?-1:1)
    c.lineWidth=4;c.beginPath()
    for(const [i,j] of [[71,225],[71,146],[121,146],[121,170],[97,170],[97,97],[170,97],[170,121],[146,121],[146,71],[225,71]]){
      if(i===71&&j===225)c.moveTo(i,j)
      else c.lineTo(i,j)
    }
    c.stroke()
    for(let k=0;k<5;k++)paint.dot(c,142+12*Math.sin(1.257*k),142+12*Math.cos(1.257*k),8)
    c.restore()
  }
  c.font='bold 107px serif';c.fillText('萬 福 迎 春',752,269)
  c.lineWidth=2;c.strokeRect(1102,169,60,113)
  c.font='42px serif';c.fillText('平',1132,218);c.fillText('安',1132,267)
  const n=gifts.length,cols=Math.ceil(Math.sqrt(n)),step=1240/cols
  gifts.forEach((gift,i)=>{
    const row=Math.floor(i/cols),items=Math.min(cols,n-row*cols)
    const [a,b]=n===5?[[0,0],[-1,-1],[1,-1],[-1,1],[1,1]][i]:
      [i%cols+(1-items)/2,row+(1-Math.ceil(n/cols))/2]
    const x=768+a*step,y=1024+b*step
    const round=n<=2||n===5
    for(const factor of [.484,.465]){
      const radius=step*factor
      c.lineWidth=factor>.48?3:1.5
      if(round){c.beginPath();c.arc(x,y,radius,0,2*Math.PI);c.stroke()}
      else c.strokeRect(x-radius,y-radius,radius*2,radius*2)
    }
    if(n===1){
      c.save();c.translate(x,y)
      for(let j=0;j<48;j++){
        c.rotate(Math.PI/24);c.beginPath()
        c.moveTo(-29,574);c.quadraticCurveTo(-22,543,0,534)
        c.quadraticCurveTo(22,543,29,574);c.quadraticCurveTo(0,553,-29,574);c.fill()
      }
      c.restore()
    }
    const size=step*(round ? .635 : .79)
    paint.draw(c,gift,x-size/2,y-size/2,size,true)
  })
  c.font='52px serif';c.fillText('平安鎮　·　丁未新春',768,1816)
  c.font='36px serif';c.fillText(n?(index+1)+' / '+total:'等一份亲手写的福',768,1890)
}
Page({
  data:{index:0,count:0,pages:0,file:'',busy:false,publicOnly:true},
  onLoad(){wx.hideShareMenu()},
  onReady(){
    paint.canvas(this,c=>{
      this.canvas=c
      c.width=1536;c.height=2048
      this.ctx=c.getContext('2d')
      this.refresh()
    })
  },
  onShow(){if(this.ctx&&getApp().room!==this.room)this.refresh(this.data.index)},
  refresh(index=0){
    if(!this.ctx)return
    const room=getApp().room
    if(!room||!room.mine)return this.unavailable()
    this.room=room
    this.keys=room.gifts.filter(g=>!this.data.publicOnly||g.publish===true)
    const pages=Math.ceil(this.keys.length/25)
    this.setData({count:this.keys.length,pages})
    this.render(Math.max(0,Math.min(index,pages-1)))
  },
  unavailable(){
    this.keys=[]
    this.setData({file:'',count:0,pages:0})
    this.ctx.clearRect(0,0,1536,2048)
    tell('请从自己的小院打开')
  },
  toggle(){if(!this.data.busy){this.setData({publicOnly:!this.data.publicOnly});this.refresh()}},
  back(){this.render(this.data.index-1)},
  next(){this.render(this.data.index+1)},
  render(index){
    if(this.data.busy||index<0||index>=Math.max(1,this.data.pages))return
    this.setData({index,file:'',saved:false})
    const gifts=this.keys.slice(index*25,index*25+25)
    if(gifts.some(g=>!g||this.data.publicOnly&&g.publish!==true))return this.unavailable()
    try{pageArt(this.ctx,gifts,index,this.data.pages)}
    catch(error){this.unavailable()}
  },
  async stillValid(){
    try{
      if(await api.current(this.room))return true
      this.setData({busy:false,file:''})
      getApp().room=await api.room()
      this.refresh(this.data.index)
      tell('福字已更新，请重新生成')
    }catch(e){
      this.setData({busy:false,file:''})
      tell('请联网确认授权后重试')
    }
    return false
  },
  async exportArt(){
    if(this.data.busy||!this.data.count)return
    this.setData({busy:true})
    if(api.online&&!await this.stillValid())return
    wx.canvasToTempFilePath({canvas:this.canvas,width:1536,height:2048,destWidth:1536,destHeight:2048,fileType:'png',
      success:r=>this.setData({file:r.tempFilePath,saved:false}),
      fail:()=>tell('生成失败，请重试'),
      complete:()=>this.setData({busy:false})})
  },
  preview(){
    if(this.data.file)wx.previewImage({urls:[this.data.file],showmenu:false,fail:()=>tell('请重新生成')})
  },
  async save(){
    if(!this.data.file||this.data.busy||this.data.saved)return
    this.setData({busy:true})
    if(api.online&&!await this.stillValid())return
    wx.saveImageToPhotosAlbum({filePath:this.data.file,
      success:()=>{this.setData({saved:true});wx.showToast({title:'已存本页'})},
      fail:e=>{
        if(/auth deny|authorize:fail/.test(e.errMsg))wx.showModal({title:'未保存',content:'需要允许写入相册，是否去设置？',
          confirmText:'去设置',success:r=>{if(r.confirm)wx.openSetting({})}})
        else tell('未保存，请稍后重试')
      },
      complete:()=>this.setData({busy:false})})
  }
})
