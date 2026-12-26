const { family, clips, names, masks, w, h } = require('../frames')

Page({
  data: {
    family, names, lion:'red', dataIndex:7, slot:0, wear:[-1,-1,-1],
    slots:['近耳','远耳','绣扣'], hint:'等金绣到窗前…', busy:true, error:false
  },
  onReady(){
    this.measure(true)
  },
  onResize(){
    if(this.canvas) this.measure(false)
  },
  measure(initial){
    this.createSelectorQuery().select('#stage').fields({node:true,size:true}).exec(rows=>{
      if(this.dead) return
      const view=rows && rows[0]
      if(!view || !view.node || !view.width || !view.height) return this.failed()
      this.view=view
      if(!initial) return
      const c=this.canvas=view.node
      c.width=w*2
      c.height=h*2
      this.ctx=c.getContext('2d')
      this.ctx.scale(2,2)
      this.load('idle','red')
    })
  },
  image(file){
    return new Promise((resolve,reject)=>{
      const img=this.canvas.createImage()
      img.onload=()=>resolve(img)
      img.onerror=reject
      img.src='/assets/'+file+'.png'
    })
  },
  failed(){
    this.loading=false
    this.pendingGift=null
    this.setData({busy:false,error:true,hint:'图集暂未就绪，点这里重试'})
  },
  retry(){
    if(this.data.error && !this.loading){
      if(this.canvas) this.load('idle',this.requested)
      else this.measure(true)
    }
  },
  async load(key,lion=this.data.lion){
    if(this.dead || this.loading) return
    const generation=this.generation
    this.requested=lion
    this.loading=true
    this.setData({busy:true,error:false})
    try{
      if(!this.bands) this.bands=await this.image('bands')
      if(this.dead) return
      const image=await this.image(lion+'-'+key)
      if(this.dead) return
      if(key==='idle') this.idle=image
      this.loading=false
      this.setData({lion})
      this.begin(this.visible && this.generation===generation ? key : 'idle',image)
    }catch(e){
      if(!this.dead) this.failed()
    }
  },
  begin(key,image){
    this.key=key
    this.sheet=key==='idle'?this.idle:image
    this.since=Date.now()
    this.frame=-1
    const hint={
      idle:'轻点狮脸，和它打个招呼',tap:'听见你啦',turn:'向左看',right:'向右看',gift:'给你一份春意'
    }[key]
    this.setData({busy:key!=='idle',hint})
    if(this.visible){
      this.draw(0)
      this.schedule()
    }
  },
  onShow(){
    this.visible=true
    if(this.idle && !this.loading && !this.data.error) this.begin('idle')
  },
  onHide(){
    this.cancel()
    this.generation=(this.generation||0)+1
    this.visible=false
    if(this.raf!=null) this.canvas.cancelAnimationFrame(this.raf)
    this.raf=null
    this.pendingGift=null
    this.sheet=null
  },
  onUnload(){
    this.onHide()
    this.dead=true
    this.sheet=this.idle=this.bands=this.canvas=this.view=this.ctx=null
  },
  schedule(){
    if(!this.visible || this.raf!=null) return
    this.raf=this.canvas.requestAnimationFrame(()=>{
      this.raf=null
      if(!this.visible || this.dead) return
      const clip=clips[this.key]
      const ticks=Math.max(0,Math.floor((Date.now()-this.since)*.03))
      if(this.key!=='idle' && ticks>=clip.n){
        if(this.pendingGift) this.applyGift()
        return this.begin('idle')
      }
      let i=0
      while(i+1<clip.frames.length && clip.frames[i+1]<=ticks%clip.n) i++
      if(i!==this.frame) this.draw(i)
      this.schedule()
    })
  },
  act(e){
    if(this.data.busy || this.loading || this.data.error || !this.visible) return
    const {kind,value}=e.currentTarget.dataset
    if(kind==='lion' && family.some(f=>f.id===value) && value!==this.data.lion) return this.load('idle',value)
    if(kind==='turn'||kind==='right'||kind==='tap') return this.load(kind)
    if(kind==='give'){
      this.pendingGift=[this.data.slot,this.data.dataIndex]
      return this.load('gift')
    }
    if(kind==='remove'){
      this.pendingGift=[this.data.slot,-1]
      this.applyGift()
      return this.draw(this.frame)
    }
    const k=Number(value)
    if(!Number.isInteger(k) || k<0) return
    if(kind==='index' && k<names.length) this.setData({dataIndex:k})
    if(kind==='slot' && k<3) this.setData({slot:k})
  },
  applyGift(){
    const [slot,gift]=this.pendingGift
    this.pendingGift=null
    const wear=this.data.wear.slice()
    wear[slot]=gift
    this.setData({wear,hint:gift<0?'已取下挂饰':names[gift]+' · '+(slot===1?'转身时可见':'已系好')})
  },
  touch(e){
    this.cancel()
    if(this.data.busy || this.data.error || !this.visible || e.touches.length!==1) return
    const pt=e.touches[0]
    const x=Math.floor(pt.x/this.view.width*w/4)
    const y=Math.floor(pt.y/this.view.height*h/4)
    if(!(x>=0 && x<w/4 && y>=0 && y<h/4)) return
    const hex=masks[this.data.lion][this.frame][y*w/16+(x>>2)]
    if(parseInt(hex,16)&(1<<(x%4))) this.down={x:pt.x,y:pt.y,id:pt.identifier,time:Date.now()}
  },
  cancel(){
    this.down=null
  },
  release(e){
    const pt=e.changedTouches && e.changedTouches[0], first=this.down
    this.cancel()
    if(!first || !pt || first.id!==pt.identifier || this.data.busy || !this.visible) return
    if(Date.now()-first.time<650 && Math.hypot(pt.x-first.x,pt.y-first.y)<10) this.load('tap')
  },
  draw(i){
    const c=this.ctx, clip=clips[this.key]
    this.frame=i
    if(this.key==='gift' && this.pendingGift && clip.frames[i]>=23) this.applyGift()
    c.clearRect(0,0,w,h)
    c.drawImage(this.sheet,i%4*w,(i>>2)*h,w,h,0,0,w,h)
    clip.pins[i].forEach(([x,y,angle,s,v],j)=>{
      const style=this.data.wear[j]
      if(style<0 || v<=0 || s<=0) return
      c.save()
      c.translate(x/4,y/4)
      c.rotate(angle*Math.PI/180)
      c.scale(s/4*(.18+.82*Math.sin(v*Math.PI/2)),s/4*(.86+.14*v))
      const a=Math.min(1,v*1.82)
      c.globalAlpha=a*a*(3-2*a)
      c.drawImage(this.bands,style*128,j*224,128,224,-64,-40,128,224)
      c.restore()
    })
  }
})
