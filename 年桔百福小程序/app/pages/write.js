const paint=require('../paint')
const store=require('../store')
Page({
  data:{black:false,guided:false,publish:false,busy:false},
  onLoad(q){
    wx.hideShareMenu()
    this.token=q.invite
    this.id=store.id()
    this.strokes=[]
  },
  onReady(){
    paint.canvas(this,(c,w)=>{
      this.width=w
      c.width=c.height=1000
      this.ctx=c.getContext('2d')
      this.redraw()
    })
  },
  redraw(){
    if(!this.ctx)return
    const c=this.ctx
    c.fillStyle='#a72013';c.fillRect(0,0,1000,1000)
    if(this.data.guided&&!this.readyFu){
      c.globalAlpha=.18;paint.draw(c,{preset:true},0,0,1000);c.globalAlpha=1
    }
    paint.draw(c,{black:this.data.black,preset:this.readyFu,strokes:this.strokes},0,0,1000)
  },
  start(e){
    if(!this.ctx||e.touches.length!==1||this.data.busy)return
    if(this.readyFu){this.readyFu=false;this.redraw()}
    this.finger=e.touches[0].identifier
    this.line=[]
    this.strokes.push(this.line)
    this.move(e)
  },
  move(e){
    if(!this.line||this.data.busy)return
    const t=e.touches.find(t=>t.identifier===this.finger)
    if(!t||!Number.isFinite(t.x)||!Number.isFinite(t.y))return
    const project=n=>Math.round(Math.min(960,Math.max(40,n*1000/this.width)))
    const x=project(t.x),y=project(t.y),a=this.line[this.line.length-1]
    if(a&&a[0]===x&&a[1]===y)return
    const distance=a?Math.hypot(a[0]-x,a[1]-y):0
    const radius=a?Math.round(a[2]*.6+Math.max(12,38-distance/3)*.4):19
    const p=[x,y,radius]
    this.ctx.fillStyle=this.data.black?'#241517':'#ffe097'
    if(a)paint.trace(this.ctx,a,p)
    else paint.dot(this.ctx,x,y,radius)
    this.line.push(p)
  },
  end(e){
    if(!this.line||!e.changedTouches.some(t=>t.identifier===this.finger))return
    this.move({touches:e.changedTouches})
    this.line=null
  },
  undo(){if(this.readyFu)this.readyFu=false;else this.strokes.pop();this.redraw()},
  clear(){this.readyFu=false;this.strokes=[];this.redraw()},
  preset(){this.readyFu=true;this.redraw()},
  color(){this.setData({black:!this.data.black});this.redraw()},
  guide(){this.setData({guided:!this.data.guided});this.redraw()},
  from(e){this.name=e.detail.value.trim()},
  message(e){this.note=e.detail.value.trim()},
  consent(e){this.setData({publish:e.detail.value})},
  send(){
    if(this.data.busy)return
    if(!this.readyFu&&!this.strokes.length)return wx.showToast({title:'请先写福或选现成福',icon:'none'})
    this.setData({busy:true})
    try{
      store.send(this.token,{id:this.id,strokes:this.readyFu?[]:this.strokes,preset:!!this.readyFu,
        black:this.data.black,publish:this.data.publish,from:this.name||'',text:this.note||'',time:Date.now()})
      this.getOpenerEventChannel().emit('sent',this.id)
      wx.navigateBack()
    }catch(error){
      this.setData({busy:false})
      wx.showToast({title:'未能保存，请检查邀请或本机空间',icon:'none'})
    }
  }
})
