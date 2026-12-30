const paint=require('../paint')
const store=require('../store')
const spots=require('../spots')
const service=require('../service')
const tell=title=>wx.showToast({title,icon:'none'})
Page({
  data:{black:false,guided:false,publish:false,busy:false,frame:0,slot:null,choose:false,
    frames:['海棠金签','如意玉璧','方胜红笺']},
  onLoad(q){
    wx.hideShareMenu()
    this.token=q.invite
    this.id=store.id()
    this.strokes=[]
    const room=getApp().room
    const used=new Set(room&&room.token===q.invite?room.gifts.map(g=>g.slot):[])
    const free=spots.map(([x,y],slot)=>({x,y:(y-15)*2.08,slot})).filter(p=>!used.has(p.slot))
    this.setData({free})
  },
  onReady(){
    this.measure()
    paint.canvas(this,(c,w)=>{
      this.width=w
      c.width=c.height=1000
      this.ctx=c.getContext('2d')
      this.redraw()
    })
  },
  measure(){
    if(!this.data.confirming)this.createSelectorQuery().select('#canvas').boundingClientRect(r=>{this.rect=r}).exec()
  },
  onPageScroll(){this.measure()},
  redraw(){
    if(!this.ctx)return
    const c=this.ctx
    const red=c.createLinearGradient(0,0,440,1000)
    red.addColorStop(0,'#a52017');red.addColorStop(.55,'#cc3220');red.addColorStop(1,'#95130b')
    c.fillStyle=red;c.fillRect(0,0,1000,1000)
    c.fillStyle='rgba(254,215,123,.14)'
    for(let j=0;j<90;j++)c.fillRect((j*571)%1000,(j*j*137)%1000,4,2)
    if(this.data.guided&&!this.readyFu){
      c.globalAlpha=.18;paint.draw(c,{preset:true},0,0,1000);c.globalAlpha=1
    }
    paint.draw(c,{black:this.data.black,preset:this.readyFu,strokes:this.strokes},0,0,1000)
    this.ink=this.data.black?'#241517':paint.foil(c,0,0,380,1000)
  },
  start(e){
    if(!this.ctx||e.touches.length!==1||this.data.busy||this.data.confirming)return
    if(this.readyFu){this.readyFu=false;this.redraw()}
    this.finger=e.touches[0].identifier
    this.line=[]
    this.move(e)
  },
  move(e){
    if(!this.line||this.data.busy)return
    const t=e.touches.find(t=>t.identifier===this.finger)
    if(!t)return
    const px=Number.isFinite(t.x)?t.x:this.rect?t.clientX-this.rect.left:NaN
    const py=Number.isFinite(t.y)?t.y:this.rect?t.clientY-this.rect.top:NaN
    if(!Number.isFinite(px)||!Number.isFinite(py))return
    const project=n=>Math.round(Math.min(960,Math.max(40,n*1000/this.width)))
    const x=project(px),y=project(py),a=this.line[this.line.length-1]
    if(a&&a[0]===x&&a[1]===y)return
    const distance=a?Math.hypot(a[0]-x,a[1]-y):0
    const elapsed=Math.max(2,(e.timeStamp-this.lastTime)||16)
    this.lastTime=e.timeStamp
    const radius=a?Math.round(a[2]*.55+(11+26/(1+distance*.48/elapsed))*.45):16
    const p=[x,y,radius]
    this.ctx.fillStyle=this.ink
    if(a)paint.trace(this.ctx,a,p)
    else {this.strokes.push(this.line);paint.dot(this.ctx,x,y,radius)}
    this.line.push(p)
  },
  end(e){
    if(!this.line||!e.changedTouches.some(t=>t.identifier===this.finger))return
    if(e.type!=='touchcancel')this.move({touches:e.changedTouches,timeStamp:e.timeStamp})
    this.line=null
  },
  undo(){
    this.line=null
    if(this.readyFu)this.readyFu=false
    else if(this.strokes.length)this.strokes.pop()
    else this.strokes=this.previous||[]
    this.previous=null
    this.redraw()
  },
  clear(){this.line=null;this.readyFu=false;this.previous=this.strokes;this.strokes=[];this.redraw()},
  preset(){this.line=null;this.readyFu=true;this.redraw()},
  color(){this.setData({black:!this.data.black});this.redraw()},
  guide(){this.setData({guided:!this.data.guided});this.redraw()},
  from(e){this.name=e.detail.value.trim()},
  message(e){this.note=e.detail.value.trim()},
  consent(e){this.setData({publish:e.detail.value===true})},
  valid(){
    if(this.readyFu)return true
    if(!this.strokes.length){tell('请先写福或选现成福');return false}
    if(this.strokes.length>160||this.strokes.reduce((n,s)=>n+s.length,0)>12000){
      tell('笔迹过长，请撤销几笔再试');return false
    }
    return true
  },
  gift(){
    return {id:this.id,strokes:this.readyFu?[]:this.strokes,preset:!!this.readyFu,
      black:this.data.black,publish:this.data.publish,from:this.name||'',text:this.note||'',
      frame:this.data.frame,slot:this.data.slot}
  },
  finish(){
    if(!this.valid())return
    this.line=null
    this.setData({confirming:true},()=>{
      paint.canvas(this,c=>{
        c.width=300;c.height=480
        this.preview=c.getContext('2d')
        this.showFrame()
      },'#preview')
    })
  },
  edit(){this.setData({confirming:false,choose:false},()=>{this.measure();this.redraw()})},
  select(e){this.setData({frame:e.currentTarget.dataset.frame});this.showFrame()},
  showFrame(){
    if(!this.preview)return
    this.preview.clearRect(0,0,300,480)
    paint.charm(this.preview,this.gift(),150,0,286)
  },
  choose(){this.setData({choose:!this.data.choose})},
  auto(){this.setData({slot:null,choose:false})},
  branch(e){this.setData({slot:e.currentTarget.dataset.slot})},
  async send(){
    if(this.data.busy||!this.valid())return
    this.setData({busy:true})
    try{
      const id=await service.send(this.token,{...this.gift(),time:Date.now()})
      this.getOpenerEventChannel().emit('sent',id)
      wx.navigateBack()
    }catch(error){
      this.setData({busy:false})
      tell('未能送出，请检查网络和邀请后重试')
    }
  }
})
