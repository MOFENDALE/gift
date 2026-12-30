const paint=require('../paint')
const api=require('../service')
const tell=title=>wx.showToast({title,icon:'none'})
const compose=require('../family')
Page({
  data:{design:"C",index:0,count:0,pages:0,file:'',busy:false,publicOnly:false,signed:false},
  onUnload(){this.closed=true;this.scene=this.ctx=this.canvas=this.keys=this.room=null},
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
  toggle(){if(!this.data.busy){this.setData({publicOnly:!this.data.publicOnly,signed:false});this.refresh()}},
  sign(){if(!this.data.busy&&!this.data.publicOnly){this.setData({signed:!this.data.signed});this.render(this.data.index)}},
  choose(e){
    const design=e.currentTarget.dataset.design
    if(this.data.busy||!this.ctx||design===this.data.design)return
    if(design==='B'&&!this.scene){
      if(this.pending)return
      this.pending=true
      const img=this.canvas.createImage()
      img.onload=()=>{
        if(this.closed)return
        this.pending=false
        this.scene=img
        this.setData({design,busy:false})
        this.render(this.data.index)
      }
      img.onerror=()=>{this.pending=false;this.setData({busy:false});tell('院景未能读取，请重试')}
      this.setData({busy:true})
      img.src='/tree.jpg'
      return
    }
    this.setData({design})
    this.render(this.data.index)
  },
  back(){this.render(this.data.index-1)},
  next(){this.render(this.data.index+1)},
  async render(index){
    if(this.data.busy||index<0||index>=Math.max(1,this.data.pages))return
    this.setData({index,file:'',saved:false,failed:false})
    this.ctx.clearRect(0,0,1536,2048)
    let gifts=this.keys.slice(index*25,index*25+25)
    try{
      if(api.online&&gifts.some(g=>!g.strokes)){
        this.setData({busy:true})
        gifts=await api.details(this.room,gifts)
        if(this.closed)return
      }
      const {publicOnly,signed,design,pages}=this.data
      if(gifts.some(g=>!g||publicOnly&&g.publish!==true))return this.unavailable()
      const marks=gifts.map(g=>({strokes:g.strokes,preset:g.preset,black:g.black,signature:!publicOnly&&signed?g.from:''}))
      compose(this.ctx,marks,design,index+1,pages,this.scene)
    }catch(error){
      this.setData({failed:true})
      tell('画稿未载入，请返回小院刷新')
    }finally{if(!this.closed&&this.data.busy)this.setData({busy:false})}
  },
  async stillValid(){
    try{
      if(await api.current(this.room))return true
      this.setData({file:''})
      getApp().room=await api.room()
      if(this.closed)return false
      this.setData({busy:false})
      this.refresh(this.data.index)
      tell('福字已更新，请重新生成')
    }catch(e){
      this.setData({busy:false,file:''})
      tell('请联网确认授权后重试')
    }
    return false
  },
  async exportArt(){
    if(this.data.busy||this.data.failed||!this.data.count)return
    this.setData({busy:true})
    if(api.online&&!await this.stillValid())return
    wx.canvasToTempFilePath({canvas:this.canvas,width:1536,height:2048,destWidth:1536,destHeight:2048,fileType:'png',
      success:r=>this.setData({file:r.tempFilePath,saved:false}),
      fail:()=>tell('生成失败，请重试'),
      complete:()=>this.setData({busy:false})})
  },
  async preview(){
    if(api.online&&!await this.stillValid())return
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
