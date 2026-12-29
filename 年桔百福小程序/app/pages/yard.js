const store=require('../store')
const paint=require('../paint')
const spots=require('../spots')

Page({
  data:{home:false,guest:false,count:0,letter:null,error:'',sent:false},
  onLoad(query){
    this.guest=Object.prototype.hasOwnProperty.call(query,'invite')
    this.token=this.guest?query.invite:wx.getStorageSync(store.HOME)
    this.setData({guest:this.guest,home:!!this.token})
    wx.hideShareMenu()
  },
  onShow(){
    try{
      this.keys=(this.token||this.guest)?store.items(this.token):[]
      this.setData({count:this.keys.length,error:'',sent:!!this.last})
      if(this.ctx)this.render()
    }catch(error){this.setData({error:'邀请暂不可用。本地试送尚未连接跨设备服务。'})}
  },
  onReady(){
    paint.canvas(this,(canvas,w)=>{
      this.width=w
      canvas.width=750
      canvas.height=1333
      this.ctx=canvas.getContext('2d')
      this.render()
    })
  },
  loaded(){this.treeReady=true},
  welcome(){
    try{
      this.token=store.ensure()
      this.setData({home:true})
    }catch(error){wx.showToast({title:'本机无法保存',icon:'none'})}
  },
  onShareAppMessage(){
    return {title:'今年过年，想收一个你亲手写的福。',path:'/pages/yard?invite='+this.token,imageUrl:'/cover.jpg'}
  },
  visit(){wx.navigateTo({url:this.onShareAppMessage().path})},
  write(){
    wx.navigateTo({url:'/pages/write?invite='+this.token,events:{
      sent:id=>{this.last=id}
    }})
  },
  art(){wx.navigateTo({url:'/pages/art'})},
  render(){
    const c=this.ctx
    c.clearRect(0,0,750,1333)
    this.pins=[]
    if(!this.keys)return
    const edge=this.keys.length<=5?68:this.keys.length<=20?46:30
    this.keys.slice(0,50).forEach((key,i)=>{
      const g=store.record(key)
      if(!g)return
      const x=spots[i][0]*7.5,y=spots[i][1]*13.33
      this.pins.push({x,y:y+edge*.85,i})
      c.save()
      c.translate(x,y)
      c.strokeStyle='#9a2416';c.lineWidth=3;c.beginPath();c.moveTo(0,0);c.lineTo(0,edge*1.82);c.stroke()
      c.translate(0,edge*.85)
      c.rotate(Math.PI/4)
      c.fillStyle='#ae2016';c.strokeStyle='#f9ca74';c.lineWidth=2
      c.fillRect(-edge/2,-edge/2,edge,edge)
      c.strokeRect(-edge/2,-edge/2,edge,edge)
      c.rotate(-Math.PI/4)
      paint.draw(c,this.guest&&!g.publish?{preset:true}:g,-edge*.43,-edge*.43,edge*.86)
      c.restore()
    })
  },
  pick(e){
    if(this.guest||!this.pins||!this.pins.length)return
    const t=e.changedTouches[0]
    const dist=p=>Math.hypot(t.x*750/this.width-p.x,t.y*750/this.width-p.y)
    const p=this.pins.reduce((a,b)=>dist(a)<dist(b)?a:b)
    if(dist(p)<53)this.show(p.i)
  },
  eve(){this.revealed=true;this.show(0)},
  next(){this.show(this.index+1)},
  show(i){
    if(this.guest||!this.keys[i])return
    this.index=i
    const gift=store.record(this.keys[i])
    if(!gift)return
    this.setData({letter:{from:gift.from||'一位朋友',text:this.revealed?gift.text||'新春大吉':'除夕夜，灯亮再拆。',more:!!this.revealed&&i+1<this.keys.length}})
  },
  close(){this.setData({letter:null})},
  withdraw(){if(this.guest&&this.last)this.confirmRemoval(this.last)},
  remove(){if(!this.guest&&this.data.letter)this.confirmRemoval(this.keys[this.index])},
  confirmRemoval(id){
    wx.showModal({title:'从本机移除这份福？',content:'笔迹和留言将一起删除，无法恢复。',success:r=>{
      if(!r.confirm)return
      try{store.remove(this.token,id);this.last=null;this.close();this.onShow()}
      catch(error){wx.showToast({title:'删除失败，请重试',icon:'none'})}
    }})
  }
})
