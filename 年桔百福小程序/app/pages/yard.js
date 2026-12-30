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
  const cap=wx.getMenuButtonBoundingClientRect&&wx.getMenuButtonBoundingClientRect()
  const top=cap&&cap.height?cap.top:44
  this.setData({top,bar:top+(cap&&cap.height||32)+8,guest:Object.prototype.hasOwnProperty.call(query,'invite'),dev:api.preview(),role:api.preview()?api.actor():0})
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
   const room=await api.room(this.invite,this.last)
   if(seq!==this.seq)return
   this.room=getApp().room=room
   this.current=null
   const previous=this.tiles
   this.tiles=new Map()
   if(previous&&this.gifts&&this.gifts.filter(g=>g.slot!=null).length===room.gifts.filter(g=>g.slot!=null).length){
    const old=new Map(this.gifts.filter(g=>g.id&&previous.has(g)).map(g=>[g.id,g]))
    for(const g of room.gifts){
     const prior=old.get(g.id)
     if(prior&&prior.frame===g.frame&&prior.publish===g.publish&&prior.sealed===g.sealed)this.tiles.set(g,previous.get(prior))
    }
   }
   this.gifts=room.gifts
   const left=this.gifts.filter(g=>!g.read).length
   const night=room.mine&&room.revealed
   const key=api.receipt(room.token)
   let status='',feedback='',canEdit=false
   if(this.data.guest){
    const own=this.gifts.filter(g=>g.own)
    this.last=(api.online||this.arrived?this.last||wx.getStorageSync(key):null)||own.length&&own[own.length-1].id
    const gift=own.find(g=>g.id===this.last)
    const receipt=room.delivery||gift
    status=room.delivery?.status||(gift?'pass':this.last?'unknown':'')
    canEdit=!api.online&&!!gift&&!gift.read
    if(status==='pass')feedback=(api.online?'已送达':'本机试送')+(receipt.slot==null?' · 已收入祝福册':' · 福已挂上树')
    else feedback=({pending:'审核中 · 通过后送达',rejected:'审核未通过，请修改后重发',removed:'这份福已移除',unknown:'尚未确认送达，请刷新'})[status]||''
    if(['pass','removed'].includes(status)&&getApp().retryGift?.id===this.last)getApp().retryGift=null
   }
   this.setData({loading:false,error:'',home:!!room.token,owner:room.owner||'',count:this.gifts.length,left,canEdit,status,feedback,
    night,letter:null,placing:false,sent:status==='pass'||status==='pending',ritual:night&&!this.data.night&&!!left})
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
 invitePreview(){if(api.preview()){this.stop();this.setData({inviteOpen:true});this.render()}},
 panel(){
  if(!api.preview())return
  if(!this.room||!this.room.token)return tell('先迎一棵年桔回家')
  if(this.data.guest)return this.home()
  const items=['访客一 · 写福','访客二 · 写福','第三方 · 查看公开内容',this.data.night?'回到白天':'模拟除夕']
  wx.showActionSheet({itemList:items,success:r=>{if(r.tapIndex===3)this.eve();else this.visit(r.tapIndex+1)}})
 },
 visit(role){
  if(!api.preview())return
  if(Number.isInteger(role))api.actor(role)
  this.back()
  wx.navigateTo({url:this.onShareAppMessage().path})
 },
 amend(){
  if(!api.preview()||!this.data.guest||!this.last||!this.data.canEdit)return
  wx.showModal({title:'重写我的留言',editable:true,placeholderText:'除夕拆开前可改，最多100字',success:r=>{
   if(r.confirm&&r.content)this.change('amend',{id:this.last,text:r.content})
  }})
 },
 home(){wx.reLaunch({url:'/pages/yard'})},
 write(){
  if(!this.invite||!this.room)return
  const retry=this.data.status==='rejected'?'&retry='+encodeURIComponent(this.last):''
  wx.navigateTo({url:'/pages/write?invite='+encodeURIComponent(this.invite)+retry,events:{sent:id=>{
   this.last=id;this.arrived=true
   try{wx.setStorageSync(api.receipt(this.invite),id)}catch(e){tell('请保留本页以便撤回')}
  }}})
 },
 async art(){
  const room=this.room
  if(!room||!room.mine||this.opening)return
  this.opening=true
  try{
   if(room.pendingRead)await room.pendingRead
   if(this.room===room)wx.navigateTo({url:'/pages/art'})
  }catch(e){tell('请刷新后再打开百福图')}
  finally{this.opening=false}
 },
 stop(){clearTimeout(this.timer)},
 render(){
  if(!this.ctx)return
  this.ctx.clearRect(0,0,750,1333)
  this.pins=[]
  if(this.data.book||this.data.letter||this.data.inviteOpen)return
  if(this.tileNight!==this.data.night){
   this.tileNight=this.data.night
   if(this.tiles)this.tiles.clear()
  }
  const visible=(this.gifts||[]).filter(g=>spots[g.slot])
  const width=visible.length<=5?98:visible.length<=15?72:visible.length<=30?52:42
  for(const g of visible){
   const [x,y]=spots[g.slot]
   this.pins.push({x:x*7.5,y:y*13.33,g,size:width})
  }
  // 手选相邻枝头时，仅缩小可能挡住彼此的两枚牌。
  if(width>42)for(let i=0;i<this.pins.length;i++){
   const p=this.pins[i]
   for(let j=0;j<i;j++){
    const q=this.pins[j],gap=Math.max(Math.abs(p.x-q.x),Math.abs(p.y-q.y))*.9
    if(gap<width){p.size=Math.min(p.size,gap);q.size=Math.min(q.size,gap)}
   }
  }
  this.pins.sort((a,b)=>a.y-b.y)
  const presets=new Map()
  for(const p of this.pins){
   // 仅共用同款现成字的牌面缓存，手迹始终按每份单独缓存。
   const key=p.g.sealed?'sealed':p.g.preset?[p.g.frame,p.g.black,Math.ceil(p.size)].join(':'):null
   if(key&&presets.has(key))this.tiles.set(p.g,presets.get(key))
   this.draw(p,0)
   if(key&&this.tiles.has(p.g))presets.set(key,this.tiles.get(p.g))
  }
 },
 draw({x,y,g,size},angle){
  const c=this.ctx,night=this.data.night
  c.save();c.translate(x,y)
  const tilt=Math.sin((g.slot+1)*13.4)*.042
  c.rotate(angle+tilt)
  const mark=g.sealed?{preset:true,frame:0}:g
  let tile=this.tiles.get(g)
  if(!tile&&wx.createOffscreenCanvas){
   try{
    const w=size<60?Math.ceil(size):Math.ceil(2*size)
    tile=wx.createOffscreenCanvas({type:'2d',width:w,height:Math.ceil(w*1.6)})
    paint.charm(tile.getContext('2d'),mark,w/2,0,w,night)
    this.tiles.set(g,tile)
   }catch(e){tile=null}
  }
  if(tile)c.drawImage(tile,-size/2,0,size,size*1.6)
  else paint.charm(c,mark,0,0,size,night)
  if(night&&!g.read){
   c.fillStyle='#652108';paint.dot(c,size*.37,size*.42,6)
   c.fillStyle='#fff6c2';paint.dot(c,size*.37,size*.42,4.5)
  }
  c.rotate(-angle-tilt)
  // 枝头的搭扣和压绳叶固定不随牌面摆动。
  c.scale(g.slot%2?-1:1,1)
  c.rotate(Math.sin(g.slot*53)*.37)
  c.fillStyle='#583510';c.fillRect(-14,-2,26,4)
  c.fillStyle=night?'#b17339':'#e5a84d';c.fillRect(-14,-2,23,1.4)
  c.fillStyle='#a5290f';c.fillRect(-3,-4,6,8)
  c.fillStyle='#f3bb5f';c.fillRect(0,-3,1.4,6)
  if(g.slot%3!==2){
   c.translate(-13,0)
   c.rotate(g.slot%4===1?-.5:0)
   const leaf=Math.min(1,size/65)
   c.scale(leaf,leaf)
   c.fillStyle=night?'#243b27':'#335321'
   c.beginPath();c.moveTo(0,0);c.quadraticCurveTo(13,-10,35,17)
   c.quadraticCurveTo(6,14,0,0);c.fill()
   c.fillStyle=night?'#747530':'#909d3b'
   c.beginPath();c.moveTo(0,0);c.quadraticCurveTo(19,-9,35,17)
   c.quadraticCurveTo(13,0,0,0);c.fill()
   c.strokeStyle=night?'#9d893b':'#c9bf68';c.lineWidth=1.15;c.stroke()
  }
  c.restore()
 },
 swing(g){
  const pins=this.pins,pin=pins&&pins.find(p=>p.g===g)
  if(!pin)return
  this.stop()
  const c=this.ctx,r=Math.ceil(pin.size*.9),x=Math.floor(pin.x)-r,y=Math.floor(pin.y)-14
  const w=r*2,h=w+20,start=Date.now()
  const nearby=pins.filter(p=>Math.abs(p.x-pin.x)<r+p.size*.65+1&&p.y<y+h+18&&p.y+p.size*1.64>y)
  const tick=()=>{
   if(pins!==this.pins)return
   const t=(Date.now()-start)/1000
   // 结束时用缓存合成一次，消除局部裁切边界的抗锯齿差异。
   if(t>=1.05)return this.render()
   const angle=.26*Math.cos(t*11)*Math.exp(-4*t)
   c.save();c.beginPath();c.rect(x,y,w,h);c.clip();c.clearRect(x,y,w,h)
   for(const p of nearby)this.draw(p,p===pin?angle:0)
   if(pins.length>10&&t<1){
    c.strokeStyle='rgba(255,240,173,'+(1-t)+')';c.lineWidth=3;c.beginPath()
    c.arc(pin.x,pin.y+pin.size*.79,pin.size*.67,0,Math.PI*2);c.stroke()
   }
   c.restore()
   this.timer=setTimeout(tick,32)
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
 book(){
  this.stop();this.term='';this.limit=12
  if(wx.setNavigationBarColor)wx.setNavigationBarColor({frontColor:'#000000',backgroundColor:'#ffefd0'})
  this.setData({book:true,unread:false,letter:null});this.render();this.filter()
 },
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
 next(){return this.show(this.gifts.find(g=>!g.read)||this.gifts[0])},
 async show(g){
  if(!g||!this.room?.mine||this.reading)return
  const room=this.room
  if(!g.strokes&&api.online){
   this.reading=true
   const seq=this.seq
   wx.showLoading({title:'正在取福',mask:true})
   try{
    const [full]=await api.details(room,[g])
    if(room!==this.room||seq!==this.seq)return
    g=full
   }catch(e){return tell(e.message)}
   finally{this.reading=false;wx.hideLoading()}
  }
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
   try{
    room.pendingRead=api.change('read',{id:g.id,version:room.version})
    const ack=await room.pendingRead
    if(ack?.version)room.version=ack.version
    if(room!==this.room)return
    this.gifts.find(v=>v.id===g.id).read=true
    this.setData({left:this.gifts.filter(v=>!v.read).length})
    if(this.data.book)this.filter()
   }
   catch(e){tell('已读状态未保存，请重试')}
   finally{this.reading=false;delete room.pendingRead}
  }
 },
 close(){this.setData({letter:null});this.render()},
 back(){
  if(this.data.book&&wx.setNavigationBarColor)wx.setNavigationBarColor({frontColor:'#ffffff',backgroundColor:'#482414'})
  this.setData({book:false,letter:null,placing:false,inviteOpen:false});this.render()
 },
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
   try{await api.change(this.invite&&!api.online?'withdraw':'remove',{id});this.last=null;if(this.invite){wx.removeStorageSync(api.receipt(this.invite));getApp().retryGift=null}await this.refresh()}
   catch(e){tell('移除失败，请重试')}
  }})
 }
})
