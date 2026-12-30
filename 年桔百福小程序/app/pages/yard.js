const paint=require('../paint')
const api=require('../service')
const spots=require('../spots')
const tell=title=>wx.showToast({title,icon:'none'})
Page({
 data:{online:api.online,loading:true,count:0,rows:[],owner:'',guest:false,home:false,book:false,letter:null,placing:false,night:false},
 onLoad(query){
  wx.hideShareMenu()
  this.invite=query.invite
  this.seq=0
  this.setData({guest:Object.prototype.hasOwnProperty.call(query,'invite')})
 },
 onShow(){return this.refresh()},
 onHide(){this.seq++;this.stop()},
 onUnload(){this.onHide();if(getApp().room===this.room)getApp().room=null},
 onPullDownRefresh(){return this.refresh().finally(()=>wx.stopPullDownRefresh())},
 onReady(){
  paint.canvas(this,(canvas,w)=>{
   this.createSelectorQuery().select('#canvas').boundingClientRect(r=>{this.bounds=r}).exec()
   this.width=w;canvas.width=750;canvas.height=1333
   this.ctx=canvas.getContext('2d');this.render()
  })
 },
 async refresh(){
  const seq=++this.seq
  this.stop()
  try{
   if(this.data.guest&&!this.invite)throw Error('邀请不完整')
   const room=await api.room(this.invite)
   if(seq!==this.seq)return
   this.room=getApp().room=room
   this.tiles=new Map()
   this.gifts=room.gifts
   const left=this.gifts.filter(g=>!g.read).length
   const night=room.mine&&room.revealed
   const key='receipt:'+room.token
   if(this.data.guest){
    const own=this.gifts.filter(g=>g.own)
    this.last=this.last||wx.getStorageSync(key)||own.length&&own[own.length-1].id
   }
   this.setData({loading:false,error:'',home:!!room.token,owner:room.owner||'',count:this.gifts.length,left,
    night,letter:null,placing:false,sent:!!this.last,ritual:night&&!this.data.night&&!!left})
   if(this.data.book)this.filter()
   this.render()
   if(this.arrived){
    const g=this.gifts.find(g=>g.id===this.last)
    if(g)this.swing(g)
    this.arrived=false
   }
  }catch(e){
   if(seq!==this.seq)return
   this.gifts=[];this.room=getApp().room=null
   this.setData({loading:false,error:e.message||'加载失败，请重试',letter:null,book:false,placing:false,home:false,rows:[]})
   this.render()
  }
 },
 async change(action,data){
  if(this.data.busy)return
  this.setData({busy:true})
  try{await api.change(action,data);await this.refresh()}
  catch(e){tell(e.message||'操作失败，请重试')}
  finally{this.setData({busy:false})}
 },
 welcome(){return this.change('enroll')},
 sign(){
  wx.showModal({title:'给小院署名',editable:true,placeholderText:'最多六个字，访客可见',success:r=>{
   if(r.confirm)this.change('sign',{name:(r.content||'').trim().slice(0,6)})
  }})
 },
 onShareAppMessage(){
  const room=this.room
  if(!room||!room.mine||!room.token)return {title:'平安镇 · 一棵年桔，满树祝福',path:'/pages/yard',imageUrl:'/cover.jpg'}
  return {title:(room.owner?room.owner+'的小院 · ':'')+'今年过年，想收一个你亲手写的福。免费参与',path:'/pages/yard?invite='+encodeURIComponent(room.token),imageUrl:'/cover.jpg'}
 },
 visit(){if(!api.online)wx.navigateTo({url:this.onShareAppMessage().path})},
 home(){wx.reLaunch({url:'/pages/yard'})},
 write(){
  if(!this.invite||!this.room)return
  wx.navigateTo({url:'/pages/write?invite='+encodeURIComponent(this.invite),events:{sent:id=>{
   this.last=id;this.arrived=true
   try{wx.setStorageSync('receipt:'+this.invite,id)}catch(e){tell('请保留本页以便撤回')}
  }}})
 },
 art(){if(this.room&&this.room.mine)wx.navigateTo({url:'/pages/art'})},
 stop(){clearTimeout(this.timer)},
 render(moving,angle=0){
  if(!this.ctx)return
  const c=this.ctx
  c.clearRect(0,0,750,1333)
  this.pins=[]
  if(this.data.book||this.data.letter)return
  const visible=(this.gifts||[]).filter(g=>spots[g.slot])
  const size=visible.length<=5?98:visible.length<=15?75:visible.length<=30?53:42
  for(const g of visible){
   const x=spots[g.slot][0]*7.5,y=spots[g.slot][1]*13.33
   const pin={x,y,g,size}
   this.pins.push(pin)
   this.draw(pin,g===moving?angle:0)
  }
 },
 draw({x,y,g,size},angle){
  const c=this.ctx
  c.save();c.translate(x,y);c.rotate(angle)
  const mark=g.sealed?{preset:true,frame:0}:g
  let tile=this.tiles.get(g)
  if(!tile&&wx.createOffscreenCanvas){
   try{
    tile=wx.createOffscreenCanvas({type:'2d',width:size*2,height:Math.ceil(size*3.2)})
    paint.charm(tile.getContext('2d'),mark,size,0,size*2)
    this.tiles.set(g,tile)
   }catch(e){tile=null}
  }
  if(tile)c.drawImage(tile,-size/2,0,size,size*1.6)
  else paint.charm(c,mark,0,0,size)
  if(this.data.night&&!g.read){
   c.fillStyle='#fff6c2';paint.dot(c,size*.38,size*.42,7)
  }
  c.restore()
 },
 swing(g){
  const pin=this.pins&&this.pins.find(p=>p.g===g)
  if(!pin)return
  this.stop()
  // 只在稀疏时回绘摆动，密集树上用定点光圈定位。
  const start=Date.now()
  const tick=()=>{
   const t=(Date.now()-start)/1000
   if(t>=1.25)return this.render()
   if(this.pins.length<=10)this.render(g,.3*Math.sin(14*t)*Math.exp(-3*t))
   const c=this.ctx
   c.strokeStyle='#fff2b9';c.lineWidth=4;c.beginPath()
   c.arc(pin.x,pin.y+pin.size*.79,pin.size*.67,0,Math.PI*2);c.stroke()
   this.timer=setTimeout(tick,this.pins.length<=10?33:650)
  }
  tick()
 },
 pick(e){
  if(!this.room||!this.room.mine||!this.pins.length)return
  const t=e.changedTouches[0]
  const x=Number.isFinite(t.x)?t.x:t.clientX-this.bounds.left
  const y=Number.isFinite(t.y)?t.y:t.clientY-this.bounds.top
  const dist=p=>Math.hypot(x*750/this.width-p.x,y*750/this.width-p.y-p.size*.79)
  const p=this.pins.reduce((a,b)=>dist(a)<dist(b)?a:b)
  if(dist(p)<Math.max(47,p.size*.65))this.show(p.g)
 },
 book(){this.stop();this.term='';this.limit=12;this.setData({book:true,unread:false,letter:null});this.render();this.filter()},
 filter(){
  const hits=this.gifts.filter(g=>(!this.data.unread||!g.read)&&(g.from||'一位朋友').includes(this.term||''))
  this.setData({rows:hits.slice(0,this.limit).map(g=>({id:g.id,name:g.from||'一位朋友',shown:g.slot!=null,read:g.read})),more:hits.length>this.limit})
 },
 search(e){this.term=e.detail.value.trim();this.limit=12;this.filter()},
 unread(){this.setData({unread:!this.data.unread});this.filter()},
 more(){this.limit+=12;this.filter()},
 select(e){this.show(this.gifts.find(g=>g.id===e.currentTarget.dataset.id))},
 skip(){this.setData({ritual:false})},
 eve(){if(!api.online)return this.change('eve')},
 next(){this.show(this.gifts.find(g=>!g.read)||this.gifts[0])},
 async show(g){
  if(!g||!this.room.mine||this.reading)return
  this.current=g
  this.stop()
  if(this.ctx)this.ctx.clearRect(0,0,750,1333)
  const open=this.data.night
  this.setData({ritual:false,letter:{from:g.from||'一位朋友',text:open?g.text||'新春大吉':'除夕夜，灯亮再拆。',shown:g.slot!=null,
   date:g.time?new Date(g.time).toLocaleDateString():''}},()=>{
    if(!this.data.letter)return
    paint.canvas(this,c=>{c.width=360;c.height=576;paint.charm(c.getContext('2d'),g,180,0,350)},'#closeup')
  })
  if(open&&!g.read){
   this.reading=true
   try{await api.change('read',{id:g.id});g.read=true;this.setData({left:this.gifts.filter(v=>!v.read).length});if(this.data.book)this.filter();this.render()}
   catch(e){tell('已读状态未保存，请重试')}
   finally{this.reading=false}
  }
 },
 close(){this.setData({letter:null});this.render()},
 back(){this.setData({book:false,letter:null,placing:false});this.render()},
 locate(){this.back();this.swing(this.current)},
 archive(){return this.change('move',{items:[{id:this.current.id,slot:null}]})},
 place(){
  this.back()
  this.setData({placing:true,targets:spots.map(([x,y],slot)=>({x,y,slot,taken:this.gifts.some(g=>g.slot===slot)}))})
 },
 move(e){
  const slot=e.currentTarget.dataset.slot,g=this.current
  const other=this.gifts.find(v=>v.slot===slot&&v!==g)
  const items=[{id:g.id,slot}]
  if(!other)return this.change('move',{items})
  items.push({id:other.id,slot:g.slot})
  wx.showModal({title:g.slot==null?'将原挂饰收进册中？':'交换两件挂饰？',content:'原有笔迹和留言都会保留。',success:r=>{if(r.confirm)this.change('move',{items})}})
 },
 arrange(){
  const items=this.gifts.filter(g=>g.slot!=null).sort((a,b)=>a.frame-b.frame).map((g,slot)=>({id:g.id,slot}))
  if(items.length)wx.showModal({title:'按福牌款式重新挂好？',content:'仅调整树上的位置。',success:r=>{if(r.confirm)this.change('move',{items})}})
 },
 report(){const id=this.current.id;wx.showModal({title:'举报这份祝福？',success:async r=>{
  if(r.confirm)try{await api.change('report',{id});tell('已提交举报')}catch(e){tell('未能提交，请重试')}
 }})},
 remove(){
  const id=this.data.guest?this.last:this.current.id
  wx.showModal({title:this.data.guest?'撤回刚送的福？':'删除这份福？',content:'笔迹和留言将一起删除，无法恢复。',success:async r=>{
   if(!r.confirm)return
   try{await api.change('remove',{id});this.last=null;if(this.invite)wx.removeStorageSync('receipt:'+this.invite);await this.refresh()}
   catch(e){tell('移除失败，请重试')}
  }})
 }
})
